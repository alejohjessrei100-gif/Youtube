"""Tiny 2.5D construction-paper compositor.

Every "paper piece" is a list of flat vector shapes drawn into its own RGBA cut-out,
then composited onto the stage with: a soft short drop-shadow onto whatever is
behind it, a 1-2px cut-edge micro-bevel, and a Multiply paper-grain (12%) that is
glued to the piece (so the fibre moves with the paper, not the camera).
"""
import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
SS = 2          # whole-canvas supersample (final 2x box downsample)
PS = 2          # extra per-piece mask supersample
GRAIN_OPACITY = 0.10
SHADOW_RGB = np.array([26, 32, 58], np.float32)


# ------------------------------------------------------------------ colours
def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# ------------------------------------------------------------------ matrices
def T(x, y):
    return np.array([[1, 0, x], [0, 1, y], [0, 0, 1]], float)


def Rot(deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], float)


def Sc(sx, sy=None):
    sy = sx if sy is None else sy
    return np.array([[sx, 0, 0], [0, sy, 0], [0, 0, 1]], float)


def pivot(M, px, py):
    return T(px, py) @ M @ T(-px, -py)


def apply(M, pts):
    p = np.asarray(pts, float)
    return p @ M[:2, :2].T + M[:2, 2]


def unit_scale(M):
    return math.sqrt(abs(np.linalg.det(M[:2, :2])))


# ------------------------------------------------------------------ geometry
def ellipse(cx, cy, rx, ry, n=72, a0=0.0, a1=2 * math.pi):
    t = np.linspace(a0, a1, n, endpoint=(a1 - a0) < 2 * math.pi - 1e-6)
    return np.stack([cx + rx * np.cos(t), cy + ry * np.sin(t)], 1)


def rrect(cx, cy, w, h, r, n=8):
    r = min(r, w / 2, h / 2)
    pts = []
    for (ox, oy, a0) in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90),
                         (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for t in np.linspace(a0, a0 + 90, n):
            pts.append((cx + ox + r * math.cos(math.radians(t)),
                        cy + oy + r * math.sin(math.radians(t))))
    return np.array(pts)


def capsule(p0, p1, r0, r1=None, n=14):
    r1 = r0 if r1 is None else r1
    p0, p1 = np.array(p0, float), np.array(p1, float)
    phi = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    a = [(p1[0] + r1 * math.cos(phi + t), p1[1] + r1 * math.sin(phi + t))
         for t in np.linspace(-math.pi / 2, math.pi / 2, n)]
    b = [(p0[0] + r0 * math.cos(phi + t), p0[1] + r0 * math.sin(phi + t))
         for t in np.linspace(math.pi / 2, 3 * math.pi / 2, n)]
    return np.array(a + b)


def clip_poly(pts, p0, nrm):
    """Sutherland-Hodgman: keep the part of pts with dot(p-p0, nrm) <= 0."""
    pts = [np.array(p, float) for p in pts]
    p0, nrm = np.array(p0, float), np.array(nrm, float)
    out = []
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        da, db = np.dot(a - p0, nrm), np.dot(b - p0, nrm)
        if da <= 0:
            out.append(a)
        if (da < 0 < db) or (db < 0 < da):
            out.append(a + (b - a) * (da / (da - db)))
    return np.array(out) if len(out) >= 3 else np.zeros((0, 2))


def jagged_disc(cx, cy, r, bumps=11, amp=0.07, n=88):
    t = np.linspace(0, 2 * math.pi, n, endpoint=False)
    rr = r * (1 + amp * np.sin(bumps * t))
    return np.stack([cx + rr * np.cos(t), cy + rr * np.sin(t)], 1)


# shape constructors -----------------------------------------------------------
def poly(color, pts):
    return ("poly", color, np.asarray(pts, float))


def line(color, pts, width, closed=False):
    return ("line", color, np.asarray(pts, float), width, closed)


def text(color, xy, size, string, bold=True):
    return ("text", color, xy, size, string, bold)


# ------------------------------------------------------------------ paper grain
def make_grain(path, size=1024, seed=7):
    """Seamless matte construction-paper tooth: fibres + low/high frequency mottling.
    Saved as an 8-bit PNG (used as a Multiply layer, mean ~0.86)."""
    if os.path.exists(path):
        return np.asarray(Image.open(path).convert("L"), np.float32) / 255.0
    rng = np.random.default_rng(seed)

    def band(sigma):
        n = rng.standard_normal((size, size))
        fy = np.fft.fftfreq(size)[:, None]
        fx = np.fft.fftfreq(size)[None, :]
        k = np.exp(-(fx ** 2 + fy ** 2) * (2 * (math.pi * sigma) ** 2))
        o = np.real(np.fft.ifft2(np.fft.fft2(n) * k))
        return o / o.std()

    g = 0.62 * band(1.2) + 0.30 * band(4.0) + 0.18 * band(14.0)
    fib = Image.new("L", (size, size), 128)
    d = ImageDraw.Draw(fib)
    for _ in range(5200):
        x, y = rng.uniform(0, size, 2)
        a = rng.uniform(0, math.pi)
        ln = rng.uniform(6, 26)
        dx, dy = math.cos(a) * ln, math.sin(a) * ln
        v = int(rng.choice([96, 108, 150, 164]))
        for ox in (-size, 0, size):
            for oy in (-size, 0, size):
                d.line([(x + ox, y + oy), (x + ox + dx, y + oy + dy)], fill=v, width=1)
    fib = np.asarray(fib.filter(ImageFilter.GaussianBlur(0.6)), np.float32) / 128.0 - 1.0
    out = 0.86 + 0.07 * g + 0.20 * fib
    out = np.clip(out, 0.55, 1.0)
    Image.fromarray((out * 255).astype(np.uint8)).save(path)
    return out.astype(np.float32)


# ------------------------------------------------------------------ canvas
_FONTS = {}


def _font(size, bold):
    key = (int(size), bold)
    if key not in _FONTS:
        p = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold \
            else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
        _FONTS[key] = ImageFont.truetype(p, max(6, int(size)))
    return _FONTS[key]


class Canvas:
    def __init__(self, base, grain):
        self.img = base.astype(np.float32)
        self.grain = grain
        self.gT = grain.shape[0]

    @staticmethod
    def solid(rgb, grain):
        return Canvas(np.tile(np.array(rgb, np.float32), (H * SS, W * SS, 1)), grain)

    def piece(self, shapes, M, shadow=(0.32, 5, 10, 6), bevel=True, ps=PS, opacity=1.0,
              soft=0.0, grain=True, anchor=None):
        """shadow = (strength, dx, dy, blur) in the piece's local units."""
        u = unit_scale(M)
        tr = []
        lo = np.array([1e18, 1e18]); hi = -lo
        pad = 0.0
        for s in shapes:
            if s[0] == "text":
                p = apply(M, [s[2]])
                tr.append((s, p))
                sz = s[3] * u
                lo = np.minimum(lo, p[0] - sz); hi = np.maximum(hi, p[0] + sz * (len(s[4]) * 0.9 + 1))
                continue
            p = apply(M, s[2])
            if len(p) == 0:
                continue
            tr.append((s, p))
            lo = np.minimum(lo, p.min(0)); hi = np.maximum(hi, p.max(0))
            if s[0] == "line":
                pad = max(pad, s[3] * u)
        if not tr:
            return
        sh = shadow if shadow else (0, 0, 0, 0)
        reach = (abs(sh[1]) + abs(sh[2]) + 3 * sh[3]) * u + soft * u * 3 + pad + 3
        x0 = max(0, int(math.floor(lo[0] - reach))); y0 = max(0, int(math.floor(lo[1] - reach)))
        x1 = min(W * SS, int(math.ceil(hi[0] + reach))); y1 = min(H * SS, int(math.ceil(hi[1] + reach)))
        if x1 <= x0 or y1 <= y0:
            return
        bw, bh = x1 - x0, y1 - y0
        im = Image.new("RGBA", (bw * ps, bh * ps), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        for s, p in tr:
            col = tuple(int(c) for c in s[1]) + (255,)
            q = (p - (x0, y0)) * ps
            if s[0] == "poly":
                d.polygon([tuple(v) for v in q], fill=col)
            elif s[0] == "line":
                w = max(1, int(round(s[3] * u * ps)))
                pts = [tuple(v) for v in q] + ([tuple(q[0])] if s[4] else [])
                d.line(pts, fill=col, width=w, joint="curve")
                if not s[4]:
                    for v in (q[0], q[-1]):
                        d.ellipse([v[0] - w / 2, v[1] - w / 2, v[0] + w / 2, v[1] + w / 2], fill=col)
            else:
                f = _font(s[3] * u * ps, s[5])
                d.text(tuple(q[0]), s[4], font=f, fill=col, anchor="lm")
        if ps > 1:
            im = im.resize((bw, bh), Image.BOX)
        arr = np.asarray(im, np.float32)
        a = arr[..., 3] / 255.0
        rgb = arr[..., :3]
        if soft > 0:
            a = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(
                ImageFilter.GaussianBlur(soft * u)), np.float32) / 255.0
        a = a * opacity
        reg = self.img[y0:y1, x0:x1]

        if sh[0] > 0:  # cut-paper drop shadow onto everything already placed
            am = Image.fromarray((np.asarray(im.getchannel("A"), np.uint8)))
            dx, dy = int(round(sh[1] * u)), int(round(sh[2] * u))
            sm = Image.new("L", am.size, 0)
            sm.paste(am, (dx, dy))
            sm = sm.filter(ImageFilter.GaussianBlur(max(0.5, sh[3] * u)))
            sa = (np.asarray(sm, np.float32) / 255.0 * sh[0] * opacity)[..., None]
            reg[:] = reg * (1 - sa) + SHADOW_RGB * sa

        if grain:
            ax, ay = anchor if anchor is not None else (x0, y0)
            gy = (np.arange(y0, y1) - int(ay)) % self.gT
            gx = (np.arange(x0, x1) - int(ax)) % self.gT
            g = self.grain[np.ix_(gy, gx)][..., None]
            rgb = rgb * (1 - GRAIN_OPACITY + GRAIN_OPACITY * g)

        if bevel:  # 0.5mm paper thickness: light top edge, dark bottom edge
            k = max(1, int(round(0.9 * SS)))
            up = np.zeros_like(a); dn = np.zeros_like(a)
            up[k:] = a[:-k]; dn[:-k] = a[k:]
            top = np.clip(a - up, 0, 1)[..., None]
            bot = np.clip(a - dn, 0, 1)[..., None]
            rgb = rgb * (1 + 0.10 * top - 0.14 * bot)

        a3 = a[..., None]
        reg[:] = reg * (1 - a3) + np.clip(rgb, 0, 255) * a3

    def finish(self, vignette=None):
        im = self.img.reshape(H, SS, W, SS, 3).mean((1, 3))
        if vignette is not None:
            im = im * vignette
        return np.clip(im + 0.5, 0, 255).astype(np.uint8)



class Sprite:
    """A reference-pixel sprite. Sloc maps rig-local units -> sprite pixels."""
    def __init__(self, path, Sloc):
        from PIL import Image as _I
        self.img = _I.open(path).convert("RGBA")
        self.Sloc = np.asarray(Sloc, float)


def _inv(M):
    return np.linalg.inv(M)


def _canvas_sprite(self, spr, M, shadow=None, opacity=1.0, grain=True, anchor=None, bevel=False, **_):
    """Composite a sprite whose local->canvas matrix is M (same convention as piece())."""
    Sg = spr.Sloc
    G = Sg @ _inv(M)                     # canvas px -> sprite px
    F = M @ _inv(Sg)                     # sprite px -> canvas px
    w, h = spr.img.size
    corners = apply(F, [(0, 0), (w, 0), (w, h), (0, h)])
    u = unit_scale(M)
    sh = shadow if shadow else (0, 0, 0, 0)
    reach = (abs(sh[1]) + abs(sh[2]) + 3 * sh[3]) * u + 3
    lo = corners.min(0) - reach; hi = corners.max(0) + reach
    x0 = max(0, int(math.floor(lo[0]))); y0 = max(0, int(math.floor(lo[1])))
    x1 = min(W * SS, int(math.ceil(hi[0]))); y1 = min(H * SS, int(math.ceil(hi[1])))
    if x1 <= x0 or y1 <= y0:
        return
    bw, bh = x1 - x0, y1 - y0
    Gr = G @ T(x0, y0)
    data = (Gr[0, 0], Gr[0, 1], Gr[0, 2], Gr[1, 0], Gr[1, 1], Gr[1, 2])
    out = spr.img.transform((bw, bh), Image.AFFINE, data, resample=Image.BILINEAR)
    arr = np.asarray(out, np.float32)
    rgb = arr[..., :3]
    a = arr[..., 3] / 255.0 * opacity
    reg = self.img[y0:y1, x0:x1]
    if sh[0] > 0:
        am = Image.fromarray((arr[..., 3]).astype(np.uint8))
        dx, dy = int(round(sh[1] * u)), int(round(sh[2] * u))
        sm = Image.new("L", am.size, 0); sm.paste(am, (dx, dy))
        sm = sm.filter(ImageFilter.GaussianBlur(max(0.5, sh[3] * u)))
        sa = (np.asarray(sm, np.float32) / 255.0 * sh[0] * opacity)[..., None]
        reg[:] = reg * (1 - sa) + SHADOW_RGB * sa
    if grain:
        ax, ay = anchor if anchor is not None else (x0, y0)
        gy = (np.arange(y0, y1) - int(ay)) % self.gT
        gx = (np.arange(x0, x1) - int(ax)) % self.gT
        g = self.grain[np.ix_(gy, gx)][..., None]
        rgb = rgb * (1 - GRAIN_OPACITY + GRAIN_OPACITY * g)
    a3 = a[..., None]
    reg[:] = reg * (1 - a3) + np.clip(rgb, 0, 255) * a3


Canvas.sprite = _canvas_sprite


def vignette(strength=0.10):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
    return (1 - strength * np.clip(r - 0.55, 0, 1) ** 2 / 0.6)[..., None]
