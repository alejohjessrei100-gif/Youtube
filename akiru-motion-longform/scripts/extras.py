"""Extra features for render.py (v2): blinking/looking eyes, rotating globe, paper-grid / space pages,
infographic bars + silhouette scale, polaroid photo, trading card, thinking bubble, dashed paths,
background styles, screen shake, pose switching.

render.py calls extras.init(render_module) once; everything here reaches the renderer through R.
Plan fields are documented in references/plan_format.md ("v2 features").
"""
import numpy as np, cv2, math, os, json, random
from PIL import Image, ImageDraw, ImageFont

R = None
_land = None
LOOKS = [(-0.5, -0.3), (0.5, -0.15), (0.0, 0.5), (0.45, 0.4), (-0.35, 0.45), (0.5, 0.0)]


X2 = None


def init(render_module):
    global R, X2
    R = render_module
    import importlib.util as _iu
    _sp = _iu.spec_from_file_location('extras2', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'extras2.py'))
    X2 = _iu.module_from_spec(_sp); _sp.loader.exec_module(X2)
    X2.init(render_module)


# ------------------------------------------------------------------ eyes
def _ring_color(im, cx, cy, r):
    a = np.array(im)
    h, w = a.shape[:2]
    ys, xs = np.mgrid[0:h, 0:w]
    d = np.hypot(xs - cx, ys - cy)
    m = (d > r * 1.25) & (d < r * 2.2) & (a[:, :, 3] > 200)
    if m.sum() < 10: return (110, 112, 118)
    return tuple(int(v) for v in np.median(a[m][:, :3], axis=0))


def add_eye_v2(im, cx, cy, r, dx=0.0, dy=0.0, lid=0.0, pupil=1.0, grow=1.0, lidcol=None):
    """Googly eye with optional eyelid (lid 0 open .. 1 closed), pupil scale and eye growth (surprise)."""
    r = r * grow
    k = 4
    size = int(r * 2.8 * k)
    patch = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(patch)
    c = size / 2
    d.ellipse([c - r * k, c - r * k, c + r * k, c + r * k], fill=(252, 252, 250, 255), outline=(15, 15, 18, 255), width=max(2, int(r * 0.16 * k)))
    pr = r * 0.46 * pupil
    px, py = c + dx * r * k, c + dy * r * k
    d.ellipse([px - pr * k, py - pr * k, px + pr * k, py + pr * k], fill=(12, 12, 14, 255))
    d.ellipse([px - pr * k * 0.6, py - pr * k * 0.55, px - pr * k * 0.2, py - pr * k * 0.15], fill=(255, 255, 255, 255))
    if lid > 0.02:
        col = (lidcol or (110, 112, 118)) + (255,)
        yline = c - r * k + 2 * r * k * lid
        mask = Image.new('L', (size, size), 0)
        ImageDraw.Draw(mask).ellipse([c - r * k, c - r * k, c + r * k, c + r * k], fill=255)
        lidlayer = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lidlayer)
        ld.rectangle([0, 0, size, yline], fill=col)
        lidlayer.putalpha(Image.composite(lidlayer.split()[3], Image.new('L', (size, size), 0), mask))
        patch.alpha_composite(lidlayer)
        d = ImageDraw.Draw(patch)
        half = math.sqrt(max(0.0, 1 - ((yline - c) / (r * k)) ** 2)) * r * k
        d.line([c - half, yline, c + half, yline], fill=(15, 15, 18, 255), width=max(3, int(r * 0.2 * k)))
        if lid >= 0.95:
            d.arc([c - r * k, c - r * k * 0.55, c + r * k, c + r * k * 0.55], 20, 160, fill=(15, 15, 18, 255), width=max(3, int(r * 0.2 * k)))
    s = int(size / k)
    patch = patch.resize((s, s), Image.LANCZOS)
    im.alpha_composite(patch, (int(cx - s / 2), int(cy - s / 2)))


STATES = ['open', 'blink', 'look0', 'look1', 'look2', 'look3', 'look4', 'look5', 'sus', 'wide', 'closed']


def build_variants(base, eyes):
    """base: RGBA creature without eyes; eyes: [[x,y,r,dx,dy],...] -> {state: RGBA}"""
    out = {}
    cols = [_ring_color(base, e[0], e[1], e[2]) for e in eyes]
    for st in STATES:
        im = base.copy()
        for e, col in zip(eyes, cols):
            x, y, r, dx, dy = e[:5]
            kw = {'lidcol': col}
            if st == 'blink' or st == 'closed': kw['lid'] = 1.0
            elif st == 'sus': kw['lid'] = 0.5
            elif st == 'wide': kw.update(pupil=0.6, grow=1.14)
            elif st.startswith('look'):
                ox, oy = LOOKS[int(st[4:])]
                dx, dy = max(-0.55, min(0.55, dx * 0.4 + ox)), max(-0.55, min(0.55, dy * 0.4 + oy))
            add_eye_v2(im, x, y, r, dx, dy, **kw)
        out[st] = im
    return out


def _h(n):  # deterministic pseudo random in 0..1
    n = (n * 2654435761) & 0xFFFFFFFF
    n ^= n >> 15
    n = (n * 2246822519) & 0xFFFFFFFF
    return (n % 10007) / 10007.0


def eye_state(tr, t):
    for a, b, name in tr.get('emote', []):
        if a <= t < b: return {'wide': 'wide', 'sus': 'sus', 'closed': 'closed', 'blink': 'blink'}.get(name, 'open')
    if tr.get('eyes') == 'static': return 'open'
    seed = int(tr['t0'] * 100) & 0xFFFF
    u = t + _h(seed) * 3.0
    per = 3.3
    k = int(u // per)
    ph = u - k * per
    jit = _h(seed + k) * 1.1
    ph2 = ph - jit
    if 0 <= ph2 < 0.13: return 'blink'
    if _h(seed + k * 7) < 0.25 and 0.26 <= ph2 < 0.39: return 'blink'
    slot = int((t + _h(seed) * 2) // 1.6)
    rr = _h(seed * 3 + slot)
    if rr < 0.4: return 'look%d' % int(rr / 0.4 * len(LOOKS))
    return 'open'


# ------------------------------------------------------------------ background styles, shake, pose switching
STYLE = {
    'push': (1.0, 1.18, 0.0, 0.0), 'pull': (1.2, 1.0, 0.0, 0.0), 'still': (1.0, 1.0, 0.0, 0.0),
    'panl': (1.15, 1.15, 0.05, -0.05), 'panr': (1.15, 1.15, -0.05, 0.05),
    'punch': (1.3, 1.45, 0.03, -0.03), 'drift': (1.08, 1.08, -0.02, 0.02),
}


def normalize_bg(raw):
    """bg entries may be lists [t0,t1,key,z0,z1,p0,p1] or dicts {t0,t1,key,style,xf}. Returns (tuples, xf list)."""
    segs, xfs = [], []
    for b in raw:
        if isinstance(b, dict):
            z0, z1, p0, p1 = STYLE.get(b.get('style', 'push'), STYLE['push'])
            z0, z1 = b.get('z0', z0), b.get('z1', z1)
            p0, p1 = b.get('p0', p0), b.get('p1', p1)
            segs.append((b['t0'], b['t1'], b['key'], z0, z1, p0, p1)); xfs.append(b.get('xf', 0.3))
        else:
            segs.append(tuple(b[:7])); xfs.append(b[7] if len(b) > 7 else 0.3)
    return segs, xfs


def apply_shake(fr, t, shakes):
    amp = 0.0
    for s in shakes:
        t0, a, d = s[0], s[1], max(s[2] if len(s) > 2 else 0.4, 1e-6)
        if t0 <= t <= t0 + d: amp = max(amp, a * (1 - (t - t0) / d))
    if amp < 0.5: return fr
    dx, dy = amp * math.sin(t * 91), amp * math.cos(t * 77)
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    return cv2.warpAffine(fr, M, (R.W, R.H), borderMode=cv2.BORDER_REPLICATE)


def pose_key(c, t):
    if isinstance(c, list):
        k = c[0][1]
        for a, name in c:
            if t >= a: k = name
        return k
    return c


# ------------------------------------------------------------------ pages (full-frame backgrounds drawn over the photo bg)
def _grid_paper():
    im = np.full((R.H, R.W, 3), (222, 232, 243), np.uint8)  # BGR cream
    for x in range(0, R.W, 48): cv2.line(im, (x, 0), (x, R.H), (205, 218, 232), 1)
    for y in range(0, R.H, 48): cv2.line(im, (0, y), (R.W, y), (205, 218, 232), 1)
    return im


def _space():
    im = np.zeros((R.H, R.W, 3), np.float32)
    yy = np.linspace(0, 1, R.H)[:, None]
    im[:, :, 0] = 40 + 30 * (1 - yy); im[:, :, 1] = 22 + 14 * (1 - yy); im[:, :, 2] = 14 + 8 * (1 - yy)
    rng = random.Random(5)
    for _ in range(170):
        x, y, r = rng.randrange(R.W), rng.randrange(R.H), rng.choice([1, 1, 1, 2])
        cv2.circle(im, (x, y), r, (225, 225, 235), -1, cv2.LINE_AA)
    return im.astype(np.uint8)


def _silhouette(cut_key, width, col=(40, 40, 44)):
    base = R.CUT_BASE.get(cut_key) if hasattr(R, 'CUT_BASE') else None
    img = base if base is not None else R.CUT[cut_key]
    a = img.split()[3]
    h = int(width * img.size[1] / img.size[0])
    a = a.resize((int(width), h), Image.LANCZOS)
    sil = Image.new('RGBA', a.size, col + (255,))
    sil.putalpha(a)
    return sil


def draw_pages(canvas, t):
    for pg in R.PAGES:
        t0, t1 = pg['t0'], pg['t1']
        if not (t0 <= t <= t1): continue
        fd = max(float(pg.get('fade', 0.25)), 1e-6)
        fade = min(1.0, (t - t0) / fd) * min(1.0, (t1 - t) / fd)
        mode = pg.get('mode', 'paper')
        key = ('page', mode)
        if mode == 'blur':
            X2.apply_blur(canvas, pg, fade); continue
        if mode == 'darkmap':
            R.FX.page_darkmap(canvas, pg, t - t0, fade); continue
        if mode in X2.PAGE_MODES: bgim = R.cached(key, lambda: X2.page_bg(mode))
        elif mode == 'space': bgim = R.cached(key, _space)
        else: bgim = R.cached(key, _grid_paper)
        layer = Image.fromarray(bgim[:, :, ::-1]).convert('RGBA')
        d = ImageDraw.Draw(layer)
        lt = t - t0
        if pg.get('kind') == 'horizon': X2.page_horizon(layer, d, pg, lt)
        if pg.get('title'):
            f = ImageFont.truetype(R.POP, 56)
            bb = d.textbbox((0, 0), pg['title'], font=f)
            d.text((R.W / 2 - (bb[2] - bb[0]) / 2 - bb[0], 110 - bb[1]), pg['title'], font=f, fill=(255, 255, 255) if mode in ('space', 'wood', 'blueprint', 'sunburst') else (34, 34, 40))
        if pg.get('kind') == 'scale':
            _page_scale(layer, d, pg, lt)
        elif pg.get('kind') == 'bars':
            _page_bars(layer, d, pg, lt)
        if fade < 0.999:
            layer.putalpha(layer.split()[3].point(lambda v: int(v * fade)))
        canvas.alpha_composite(layer)


def _scale_bar(d, x0, x1, y, col=(250, 205, 60)):
    ink = (22, 22, 28)
    d.line([x0, y, x1, y], fill=ink, width=14); d.line([x0, y, x1, y], fill=col, width=7)
    for xx in (x0, x1):
        d.line([xx, y - 22, xx, y + 22], fill=ink, width=12); d.line([xx, y - 20, xx, y + 20], fill=col, width=6)


def _page_scale(layer, d, pg, lt):
    W = pg.get('width', 1120)
    sil = _silhouette(pg['cut'], W)
    sc = R.back(min(1.0, lt / 0.5), 1.4)
    if sc > 0.02:
        s2 = sil.resize((max(2, int(sil.size[0] * sc)), max(2, int(sil.size[1] * sc))), Image.BILINEAR)
        layer.alpha_composite(s2, (int(R.W / 2 - s2.size[0] / 2), int(pg.get('y', 400) - s2.size[1] / 2)))
    u = R.smooth((lt - 0.5) / 0.9)
    x0 = R.W / 2 - W / 2; x1 = x0 + W * u
    yb = pg.get('y', 400) + sil.size[1] / 2 + 70
    if u > 0.01:
        _scale_bar(d, x0, x1, yb)
        f = ImageFont.truetype(R.POP, 54)
        txt = pg.get('label', '')
        bb = d.textbbox((0, 0), txt, font=f)
        if u > 0.95: d.text((R.W / 2 - (bb[2] - bb[0]) / 2 - bb[0], yb + 36 - bb[1]), txt, font=f, fill=(34, 34, 40))


def _page_bars(layer, d, pg, lt):
    bars = pg['bars']
    mx = max(b['value'] for b in bars)
    x0, maxw, y = 420, 1100, 300
    f = ImageFont.truetype(R.POP, 50)
    fs = ImageFont.truetype(R.MONO, 22)
    for i, b in enumerate(bars):
        u = R.smooth((lt - 0.4 - i * 0.6) / 0.8)
        yy = y + i * 190
        if 'cut' in b:
            icon = _silhouette(b['cut'], 230, (50, 50, 56) if pg.get('mode', 'paper') != 'space' else (200, 210, 225))
            layer.alpha_composite(icon, (int(210 - icon.size[0] / 2), int(yy + 40 - icon.size[1] / 2)))
        d.text((110, yy + 78), b['name'], font=fs, fill=(70, 70, 76) if pg.get('mode', 'paper') != 'space' else (230, 230, 240))
        w = maxw * b['value'] / mx * u
        col = tuple(b.get('color', [250, 205, 60]))
        if w > 4:
            d.rounded_rectangle([x0, yy + 10, x0 + w, yy + 70], radius=8, fill=col, outline=(22, 22, 28), width=5)
            if u > 0.9:
                txt = f"{b['value']:g} {b.get('unit', '')}"
                d.text((x0 + w + 24, yy + 8), txt, font=f, fill=(34, 34, 40) if pg.get('mode', 'paper') != 'space' else (255, 255, 255))


# ------------------------------------------------------------------ globe
def _land_mask():
    global _land
    if _land is None:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'land.json')
        rings = json.load(open(path))
        LW, LH = 2048, 1024
        m = np.zeros((LH, LW), np.uint8)
        for r in rings:
            pts = np.array([[(lon + 180) / 360 * (LW - 1), (90 - lat) / 180 * (LH - 1)] for lon, lat in r], np.int32)
            cv2.fillPoly(m, [pts], 255)
        _land = cv2.GaussianBlur(m, (0, 0), 0.8).astype(np.float32) / 255.0
    return _land


def _globe_grid(n):
    xs = (np.arange(n) - n / 2 + 0.5) / (n / 2)
    X, Y = np.meshgrid(xs, xs)
    rho = np.hypot(X, Y)
    return X, -Y, rho


def _project(lat, lon, lat0, lon0, rad):
    phi, lam, phi0, lam0 = map(math.radians, (lat, lon, lat0, lon0))
    cosc = math.sin(phi0) * math.sin(phi) + math.cos(phi0) * math.cos(phi) * math.cos(lam - lam0)
    x = math.cos(phi) * math.sin(lam - lam0)
    y = math.cos(phi0) * math.sin(phi) - math.sin(phi0) * math.cos(phi) * math.cos(lam - lam0)
    return rad + x * rad, rad - y * rad, cosc


def _globe_cam(it, t):
    if 'focus' in it:
        k = it['focus']
        v = R.lerp_keys([(a[0], a[1], a[2]) for a in k], t)
        return v[0], v[1]
    return it.get('lat0', 20), it.get('lon0', -100) + it.get('spin', 8) * (t - it['t0'])


def sprite_globe(it, t):
    SS = R.SS
    size = int(it.get('size', 560))
    n = size * SS
    pad = 50 * SS
    lat0, lon0 = _globe_cam(it, t)
    X, Y, rho = _globe_grid(n)
    inside = rho <= 1.0
    rho_c = np.clip(rho, 1e-6, 1.0)
    c = np.arcsin(rho_c)
    phi0, lam0 = math.radians(lat0), math.radians(lon0)
    lat = np.arcsin(np.clip(np.cos(c) * math.sin(phi0) + Y * np.sin(c) * math.cos(phi0) / rho_c, -1, 1))
    lon = lam0 + np.arctan2(X * np.sin(c), rho_c * math.cos(phi0) * np.cos(c) - Y * np.sin(c) * math.sin(phi0))
    land = _land_mask()
    LH, LW = land.shape
    mx = (((lon + math.pi) % (2 * math.pi)) / (2 * math.pi) * (LW - 1)).astype(np.float32)
    my = ((math.pi / 2 - lat) / math.pi * (LH - 1)).astype(np.float32)
    lm = cv2.remap(land, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    shade = (0.62 + 0.38 * np.sqrt(np.clip(1 - rho * rho, 0, 1)))[:, :, None]
    ocean = np.array(it.get('ocean', [60, 118, 214]), np.float32)
    landc = np.array(it.get('land', [112, 190, 90]), np.float32)
    rgb = (ocean[None, None, :] * (1 - lm[:, :, None]) + landc[None, None, :] * lm[:, :, None]) * shade
    gl = np.degrees(lon) % 30
    gl = np.minimum(gl, 30 - gl)
    gla = np.degrees(lat) % 30
    gla = np.minimum(gla, 30 - gla)
    line = ((gl < 0.35) | (gla < 0.35)) & (lm < 0.5)
    rgb[line] = rgb[line] * 0.85 + 255 * 0.15
    alpha = (inside * 255).astype(np.uint8)
    img = np.dstack([rgb.clip(0, 255).astype(np.uint8), alpha])
    sprite = Image.new('RGBA', (n + 2 * pad, n + 2 * pad), (0, 0, 0, 0))
    glow = Image.new('RGBA', sprite.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([pad - 10 * SS, pad - 10 * SS, pad + n + 10 * SS, pad + n + 10 * SS], fill=(120, 190, 255, 60))
    sprite.alpha_composite(glow)
    sprite.alpha_composite(Image.fromarray(img, 'RGBA'), (pad, pad))
    d = ImageDraw.Draw(sprite)
    d.ellipse([pad, pad, pad + n, pad + n], outline=(15, 20, 40, 255), width=5 * SS)
    rad = n / 2
    # arcs
    for a in it.get('arcs', []):
        u = R.clamp((t - a['t0']) / max(0.01, a['t1'] - a['t0']))
        if u <= 0: continue
        _draw_arc(d, a, u, lat0, lon0, rad, pad, SS, t)
    # pins
    pin = R.cached('pin', R.sprite_pin)
    for p in it.get('pins', []):
        if t < p.get('t', it['t0']): continue
        px, py, cc = _project(p['lat'], p['lon'], lat0, lon0, rad)
        if cc < 0.08: continue
        s = R.back((t - p.get('t', it['t0'])) / 0.4, 2.0) * p.get('scale', 0.55)
        w, h = int(pin.size[0] * s), int(pin.size[1] * s)
        if w < 4: continue
        pi = pin.resize((w, h), Image.LANCZOS)
        sprite.alpha_composite(pi, (int(pad + px - w / 2), int(pad + py - h)))
        if 'cut' in p:
            cu = R.CUT[p['cut']]
            cw = int(p.get('cut_w', 110) * SS * s / 0.55)
            ci = cu.resize((cw, int(cw * cu.size[1] / cu.size[0])), Image.LANCZOS)
            sprite.alpha_composite(ci, (int(pad + px + 12 * SS), int(pad + py - h - ci.size[1] * 0.4)))
        if 'label' in p:
            f = R.F(22, True)
            bb = d.textbbox((0, 0), p['label'], font=f)
            tw, th = bb[2] - bb[0], bb[3] - bb[1]
            lx, ly = pad + px - tw / 2, pad + py + 8 * SS
            d.rounded_rectangle([lx - 10 * SS, ly - 4 * SS, lx + tw + 10 * SS, ly + th + 10 * SS], radius=8 * SS, fill=(252, 250, 244, 255), outline=(22, 22, 28, 255), width=3 * SS)
            d.text((lx - bb[0], ly - bb[1] + 3 * SS), p['label'], font=f, fill=(22, 22, 28, 255))
    return R.shadowed(sprite)


def _draw_arc(d, a, u, lat0, lon0, rad, pad, SS, t):
    la1, lo1 = map(math.radians, a['from']); la2, lo2 = map(math.radians, a['to'])
    v1 = np.array([math.cos(la1) * math.cos(lo1), math.cos(la1) * math.sin(lo1), math.sin(la1)])
    v2 = np.array([math.cos(la2) * math.cos(lo2), math.cos(la2) * math.sin(lo2), math.sin(la2)])
    om = math.acos(max(-1, min(1, float(v1 @ v2)))) or 1e-6
    pts = []
    N = 60
    for i in range(int(N * u) + 1):
        s = i / N
        v = (math.sin((1 - s) * om) * v1 + math.sin(s * om) * v2) / math.sin(om)
        lat = math.degrees(math.asin(max(-1, min(1, v[2])))); lon = math.degrees(math.atan2(v[1], v[0]))
        px, py, cc = _project(lat, lon, lat0, lon0, rad)
        pts.append((pad + px, pad + py, cc))
    col = tuple(a.get('color', [255, 205, 60])) + (255,)
    for i in range(len(pts) - 1):
        if (i // 2) % 2 == 0 and pts[i][2] > 0.05 and pts[i + 1][2] > 0.05:
            d.line([pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1]], fill=(22, 22, 28, 255), width=9 * SS)
            d.line([pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1]], fill=col, width=5 * SS)


# ------------------------------------------------------------------ photo (polaroid), card, thinking bubble
def _crop(img_rgb, ratio):
    h, w = img_rgb.shape[:2]
    cw = min(w, int(h * ratio)); ch = int(cw / ratio)
    if ch > h: ch = h; cw = int(h * ratio)
    x0, y0 = (w - cw) // 2, (h - ch) // 2
    return img_rgb[y0:y0 + ch, x0:x0 + cw]


def sprite_photo(it):
    SS = R.SS
    w = int(it.get('w', 600)) * SS
    ratio = {'wide': 16 / 9, '4:3': 4 / 3, 'square': 1.0}.get(it.get('ratio', '4:3'), 4 / 3)
    src = R.BGSRC[it['src']]
    cr = _crop(src, ratio)
    ph = int(w / ratio)
    pic = Image.fromarray(cv2.resize(cr, (w, ph), interpolation=cv2.INTER_AREA)[:, :, ::-1]).convert('RGBA')
    m = 22 * SS
    cap = it.get('caption')
    capH = 74 * SS if cap else 22 * SS
    fw, fh = w + 2 * m, ph + m + capH
    im = Image.new('RGBA', (fw + 30 * SS, fh + 30 * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, y0 = 10 * SS, 10 * SS
    d.rectangle([x0, y0, x0 + fw, y0 + fh], fill=(250, 248, 240), outline=(22, 22, 28), width=4 * SS)
    im.alpha_composite(pic, (x0 + m, y0 + m))
    if 'person' in it:
        fx, fy, hf = it['person']
        px, py, hh = x0 + m + fx * w, y0 + m + fy * ph, hf * ph
        col = (250, 205, 60, 255)
        d.ellipse([px - hh * 0.11, py - hh * 0.5, px + hh * 0.11, py - hh * 0.5 + hh * 0.22], fill=col, outline=(22, 22, 28, 255), width=2 * SS)
        d.rounded_rectangle([px - hh * 0.13, py - hh * 0.27, px + hh * 0.13, py + hh * 0.1], radius=int(hh * 0.05), fill=col, outline=(22, 22, 28, 255), width=2 * SS)
        d.rectangle([px - hh * 0.1, py + hh * 0.1, px + hh * 0.1, py + hh * 0.5], fill=col, outline=(22, 22, 28, 255), width=2 * SS)
    if cap:
        f = R.F(20, True)
        d.text((x0 + m, y0 + m + ph + 22 * SS), cap, font=f, fill=(60, 60, 64))
    return R.shadowed(im)


def sprite_card(it):
    SS = R.SS
    cw, ch = 340 * SS, 450 * SS
    n = int(it.get('slots', 0))
    tw = cw + (n * 150 * SS if n else 0) + 40 * SS
    im = Image.new('RGBA', (tw, ch + 50 * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, y0 = 14 * SS, 14 * SS
    d.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=22 * SS, fill=(250, 248, 240), outline=(22, 22, 28), width=5 * SS)
    ix0, iy0, ix1, iy1 = x0 + 22 * SS, y0 + 22 * SS, x0 + cw - 22 * SS, y0 + ch - 100 * SS
    d.rectangle([ix0, iy0, ix1, iy1], fill=tuple(it.get('card_bg', [150, 205, 240])), outline=(22, 22, 28), width=4 * SS)
    key = it.get('img')
    if key in R.CUT:
        cu = R.CUT[key]
        if 'crop' in it:
            fx0, fy0, fx1, fy1 = it['crop']
            cu = cu.crop((int(cu.size[0] * fx0), int(cu.size[1] * fy0), int(cu.size[0] * fx1), int(cu.size[1] * fy1)))
        bw, bh = ix1 - ix0 - 8 * SS, iy1 - iy0 - 8 * SS
        s = min(bw / cu.size[0], bh / cu.size[1])
        cu = cu.resize((int(cu.size[0] * s), int(cu.size[1] * s)), Image.LANCZOS)
        im.alpha_composite(cu, (int((ix0 + ix1) / 2 - cu.size[0] / 2), int(iy1 - cu.size[1] - 4 * SS)))
    elif key in R.BGSRC:
        pic = _crop(R.BGSRC[key], (ix1 - ix0) / (iy1 - iy0))
        pic = Image.fromarray(cv2.resize(pic, (int(ix1 - ix0 - 8 * SS), int(iy1 - iy0 - 8 * SS)), interpolation=cv2.INTER_AREA)[:, :, ::-1]).convert('RGBA')
        im.alpha_composite(pic, (int(ix0 + 4 * SS), int(iy0 + 4 * SS)))
    txt = it.get('name', 'YOU')
    fs = 56
    while True:
        f = R.F(fs)
        bb = d.textbbox((0, 0), txt, font=f)
        if bb[2] - bb[0] <= cw - 40 * SS or fs <= 20: break
        fs -= 2
    d.text((x0 + cw / 2 - (bb[2] - bb[0]) / 2 - bb[0], y0 + ch - 82 * SS - bb[1]), txt, font=f, fill=(22, 22, 28))
    for i in range(n):
        sx = x0 + cw + 24 * SS + i * 140 * SS
        d.rounded_rectangle([sx, y0 + 90 * SS, sx + 120 * SS, y0 + 330 * SS], radius=18 * SS, fill=(40, 34, 30), outline=(120, 110, 100), width=4 * SS)
        f2 = R.F(90, True); bb = d.textbbox((0, 0), '?', font=f2)
        d.text((sx + 60 * SS - (bb[2] - bb[0]) / 2 - bb[0], y0 + 130 * SS - bb[1]), '?', font=f2, fill=(230, 230, 230))
        f3 = R.F(22, True); st = it.get('slot_text', '??:??'); bb = d.textbbox((0, 0), st, font=f3)
        d.text((sx + 60 * SS - (bb[2] - bb[0]) / 2 - bb[0], y0 + 285 * SS - bb[1]), st, font=f3, fill=(180, 180, 180))
    return R.shadowed(im)


def sprite_think(it, t):
    SS = R.SS
    text = it.get('text', 'THINKING...')
    done = t >= it.get('t_done', 1e9)
    if done: text = it.get('done_text', '...OK')
    f = R.F(46)
    tmp = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
    bb = tmp.textbbox((0, 0), text, font=f)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    ic = 84 * SS
    w, h = int(tw + ic + 110 * SS), int(max(th, ic) + 70 * SS)
    im = Image.new('RGBA', (w + 40 * SS, h + 140 * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, y0 = 14 * SS, 14 * SS
    for (cx, cy, r) in [(x0 + 60 * SS, y0 + h + 40 * SS, 12 * SS), (x0 + 34 * SS, y0 + h + 90 * SS, 8 * SS)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill='white', outline=(22, 22, 28), width=4 * SS)
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=int(h / 2), fill='white', outline=(22, 22, 28), width=6 * SS)
    cx, cy = x0 + 44 * SS + ic / 2, y0 + h / 2
    if done:
        d.ellipse([cx - ic / 2, cy - ic / 2, cx + ic / 2, cy + ic / 2], fill=(60, 185, 90), outline=(22, 22, 28), width=5 * SS)
        s = ic * 0.22
        d.line([cx - s * 1.3, cy, cx - s * 0.3, cy + s * 1.1, cx + s * 1.4, cy - s], fill='white', width=int(ic * 0.13), joint='curve')
    else:
        d.ellipse([cx - ic / 2, cy - ic / 2, cx + ic / 2, cy + ic / 2], outline=(22, 22, 28), width=5 * SS)
        ang = (t * 420) % 360
        d.arc([cx - ic / 2 + 6 * SS, cy - ic / 2 + 6 * SS, cx + ic / 2 - 6 * SS, cy + ic / 2 - 6 * SS], ang, ang + 110, fill=(60, 120, 220), width=9 * SS)
    d.text((x0 + 44 * SS + ic + 20 * SS - bb[0], cy - th / 2 - bb[1]), text, font=f, fill=(22, 22, 28))
    return R.shadowed(im)


# ------------------------------------------------------------------ dashed paths / sniff lines (drawn straight onto the canvas)
def draw_dash(canvas, it, t):
    pts = np.array(it['pts'], np.float32)
    seg = np.hypot(*(pts[1:] - pts[:-1]).T)
    total = float(seg.sum())
    dur = max(float(it.get('draw', 1.0)), 1e-6)
    u = R.smooth((t - it['t0']) / dur)
    if u <= 0.002: return
    amp, freq = it.get('wave', 0), it.get('wave_freq', 0.05)
    N = max(8, int(total / 6))
    xs, ys = [], []
    cum = np.concatenate([[0], np.cumsum(seg)])
    for i in range(int(N * u) + 1):
        s = i / N * total
        j = min(np.searchsorted(cum, s, side='right') - 1, len(seg) - 1)
        q = (s - cum[j]) / max(seg[j], 1e-6)
        p = pts[j] + (pts[j + 1] - pts[j]) * q
        if amp:
            nrm = (pts[j + 1] - pts[j]); nrm = np.array([-nrm[1], nrm[0]]) / max(np.hypot(*nrm), 1e-6)
            p = p + nrm * amp * math.sin(s * freq - t * 8)
        xs.append(p[0]); ys.append(p[1])
    ov = np.zeros((R.H, R.W, 4), np.uint8)
    on, off = it.get('dash', [26, 16])
    shift = (t * 40) % (on + off)
    acc = -shift
    P = list(zip(xs, ys))
    for i in range(len(P) - 1):
        a = np.hypot(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1])
        if (acc % (on + off)) < on:
            p1 = (int(P[i][0]), int(P[i][1])); p2 = (int(P[i + 1][0]), int(P[i + 1][1]))
            cv2.line(ov, p1, p2, (28, 22, 22, 255), 11, cv2.LINE_AA)
            cv2.line(ov, p1, p2, tuple(it.get('color', [60, 205, 255])[::-1]) + (255,), 6, cv2.LINE_AA)
        acc += a
    fade = R.clamp((it['t1'] - t) / 0.25)
    if fade < 0.999: ov[:, :, 3] = (ov[:, :, 3] * fade).astype(np.uint8)
    canvas.alpha_composite(Image.fromarray(ov[:, :, [2, 1, 0, 3]], 'RGBA'))
    if it.get('end') == 'arrow' and u > 0.98 and len(P) > 3:
        ex, ey = P[-1]; dx, dy = P[-1][0] - P[-4][0], P[-1][1] - P[-4][1]
        ang = math.atan2(dy, dx)
        ov2 = np.zeros((R.H, R.W, 4), np.uint8)
        tri = np.array([[ex + math.cos(ang) * 30, ey + math.sin(ang) * 30], [ex + math.cos(ang + 2.5) * 28, ey + math.sin(ang + 2.5) * 28], [ex + math.cos(ang - 2.5) * 28, ey + math.sin(ang - 2.5) * 28]], np.int32)
        cv2.fillPoly(ov2, [tri], tuple(it.get('color', [60, 205, 255])[::-1]) + (255,)); cv2.polylines(ov2, [tri], True, (28, 22, 22, 255), 4, cv2.LINE_AA)
        canvas.alpha_composite(Image.fromarray(ov2[:, :, [2, 1, 0, 3]], 'RGBA'))


SPRITE_KINDS = ('globe', 'photo', 'card', 'think')


def get_sprite(it, t):
    k = it['k']
    if k == 'globe': return sprite_globe(it, t)
    if k == 'photo': return R.cached(('photo', it['src'], it.get('w', 600), it.get('ratio', '4:3'), it.get('caption'), str(it.get('person'))), lambda: sprite_photo(it))
    if k == 'card': return R.cached(('card', it.get('img'), it.get('name'), it.get('slots'), str(it.get('crop'))), lambda: sprite_card(it))
    if k == 'think': return sprite_think(it, t)
    return None


# ------------------------------------------------------------------ swim + feather (track options)
def swim_warp(spr, lt, o):
    """Body wave so a creature swims instead of sliding. Track option "swim": {"amp": px, "rate": Hz, "tail": "left"|"right", "waves": 1.0}.
    The wave grows from the head (still) to the tail (full amplitude). amp ~ 3-6% of the sprite width looks natural."""
    a = np.array(spr)
    h, w = a.shape[:2]
    amp = float(o.get('amp', 0.04 * w)); rate = float(o.get('rate', 1.1)); waves = float(o.get('waves', 1.0))
    x = np.linspace(0, 1, w, dtype=np.float32)
    u = x if o.get('tail', 'left') == 'right' else 1 - x          # 0 at the head, 1 at the tail
    off = (amp * (u ** 1.6) * np.sin(2 * np.pi * (rate * lt - waves * u))).astype(np.float32)
    pad = int(abs(amp)) + 2
    src = cv2.copyMakeBorder(a, pad, pad, 0, 0, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
    mx, my = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h + 2 * pad, dtype=np.float32))
    out = cv2.remap(src, mx, (my - off[None, :]).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    return Image.fromarray(out, 'RGBA')


def feather_edges(spr, px):
    """Soft fade on the sprite's outer edges (px wide) so cropped close-ups do not show a hard cut line. Track option "feather": px."""
    px = int(max(1, px))
    a = np.array(spr).astype(np.float32)
    h, w = a.shape[:2]
    ramp = lambda n: np.clip(np.minimum(np.arange(n), np.arange(n)[::-1]) / float(px), 0, 1)
    m = np.minimum(ramp(h)[:, None], ramp(w)[None, :])
    a[:, :, 3] *= m
    return Image.fromarray(a.astype(np.uint8), 'RGBA')
