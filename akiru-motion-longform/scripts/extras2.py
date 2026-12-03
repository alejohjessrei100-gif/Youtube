"""Extra features (v4) for render.py, added after studying five reference videos.

New item kinds (all documented in references/plan_format.md, section "v4 features"):
  regionmap  real land-shape map card (lat/lon box) with pins, zones, route, optional stamp
  stamp      red rubber-stamp verdict ("BEATEN BY COLD")
  table      clipboard "SURVIVAL RECORD" / paper log with rows that appear one by one
  popup      alert window ("WEATHER ALERT") with typed text
  form       species form card with typed fields and a checkbox
  badge      LIVE viewer badge with a counting number, or a plain pill
  ticket     yellow admit-one ticket
  stars      star rating that fills in
  counter    big number that counts up
  scatter    many small icons (teeth, fish, eggs...) dropping in to show a count
  icon       hourglass, heart, sun, moon, sparkle, ...
  prop       flat vector props (tree, car, truck, boat, tank, person, hardhat, crown, ...)
  ring       hand-drawn circle / ellipse that draws itself around a detail
  credit     small "ILLUSTRATION" / "PHOTO: ..." caption
New page modes: cream, wood, blueprint, sunburst, sky, blur.  New page kind: horizon.

render.py reaches this module through extras.py (X.X2); everything else comes from R (the render module).
"""
import math, json, os, random, zlib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

R = None
SS = 2
INK = (22, 22, 28)
CREAM = (244, 238, 222)
RED = (214, 52, 52)
YEL = (255, 205, 60)
GRN = (108, 190, 96)

SPRITE_KINDS = ('regionmap', 'stamp', 'table', 'popup', 'form', 'badge', 'ticket', 'stars',
                'counter', 'scatter', 'icon', 'prop', 'ring', 'credit')
PAGE_MODES = ('cream', 'wood', 'blueprint', 'sunburst', 'sky')
ICONS = ('hourglass', 'heart', 'sun', 'moon', 'sparkle', 'qmark', 'excl', 'star', 'snow', 'drop')
PROPS = ('tree', 'cloud', 'car', 'truck', 'boat', 'tank', 'person', 'hardhat', 'crown', 'santa',
         'flask', 'sign', 'fish', 'tooth', 'egg')
SHAPES = ('tooth', 'fish', 'egg', 'star', 'dot')


def init(render_module):
    global R, SS
    R = render_module
    SS = R.SS


def S(v):
    return int(round(v * SS))


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smooth(u):
    u = clamp(u)
    return u * u * (3 - 2 * u)


def _key(it, *names):
    return json.dumps([it.get(n) for n in names], sort_keys=True, default=str)


def _fit(text, maxw, size, minsize=14):
    """Largest font size <= size whose text width fits maxw (logical px)."""
    tmp = ImageDraw.Draw(Image.new('RGBA', (4, 4)))
    s = size
    while s > minsize:
        bb = tmp.textbbox((0, 0), text, font=R.F(s))
        if (bb[2] - bb[0]) / SS <= maxw: break
        s -= 2
    return s


def _text(d, cx, cy, text, size, fill, anchor='mm', stroke=0, stroke_fill=INK):
    d.text((cx, cy), text, font=R.F(size), fill=fill, anchor=anchor, stroke_width=S(stroke), stroke_fill=stroke_fill)


def _new(w, h):
    return Image.new('RGBA', (S(w), S(h)), (0, 0, 0, 0))


def _paper(w, h, fill=CREAM, radius=18, ow=5):
    """Cream card with ink outline; returns (image, draw) with a 12px margin all round (shadow added later)."""
    im = _new(w + 24, h + 24)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([S(12), S(12), S(12 + w), S(12 + h)], radius=S(radius), fill=fill, outline=INK, width=S(ow))
    return im, d


# ------------------------------------------------------------------ small vector parts
def _blob(d, parts, fill, ow):
    """Draw shapes with ONE merged outline: first all in ink (grown by ow), then all in fill."""
    for p in parts:
        k = p[0]
        if k == 'c': d.ellipse([p[1] - p[3] - ow, p[2] - p[3] - ow, p[1] + p[3] + ow, p[2] + p[3] + ow], fill=INK)
        elif k == 'e': d.ellipse([p[1] - ow, p[2] - ow, p[3] + ow, p[4] + ow], fill=INK)
        elif k == 'r': d.rounded_rectangle([p[1] - ow, p[2] - ow, p[3] + ow, p[4] + ow], radius=p[5] + ow, fill=INK)
        elif k == 'p':
            d.polygon(p[1], fill=INK); d.line(list(p[1]) + [p[1][0]], fill=INK, width=int(2 * ow), joint='curve')
    for p in parts:
        k = p[0]
        if k == 'c': d.ellipse([p[1] - p[3], p[2] - p[3], p[1] + p[3], p[2] + p[3]], fill=fill)
        elif k == 'e': d.ellipse([p[1], p[2], p[3], p[4]], fill=fill)
        elif k == 'r': d.rounded_rectangle([p[1], p[2], p[3], p[4]], radius=p[5], fill=fill)
        elif k == 'p': d.polygon(p[1], fill=fill)


def _star_pts(cx, cy, ro, ri, n=5, rot=-90):
    pts = []
    for i in range(n * 2):
        r = ro if i % 2 == 0 else ri
        a = math.radians(rot + i * 180 / n)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def _heart_pts(cx, cy, s):
    pts = []
    for i in range(60):
        t = i / 60 * 2 * math.pi
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * s / 34, cy + y * s / 34))
    return pts


# ------------------------------------------------------------------ icons
def sprite_icon(name, size=110):
    W = S(size); m = S(14)
    im = Image.new('RGBA', (W + 2 * m, W + 2 * m), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = cy = W / 2 + m
    ow = max(S(3), int(W * 0.045))
    u = W / 100.0
    if name == 'heart':
        _blob(d, [('p', _heart_pts(cx, cy + u * 2, W * 0.95))], (236, 64, 90), ow)
    elif name == 'star':
        _blob(d, [('p', _star_pts(cx, cy + u, W * 0.5, W * 0.22))], YEL, ow)
    elif name == 'sparkle':
        _blob(d, [('p', _star_pts(cx, cy, W * 0.5, W * 0.12, n=4))], (255, 232, 110), ow)
    elif name == 'sun':
        for i in range(12):
            a = math.radians(i * 30)
            d.line([cx + math.cos(a) * W * 0.36, cy + math.sin(a) * W * 0.36, cx + math.cos(a) * W * 0.5, cy + math.sin(a) * W * 0.5], fill=INK, width=int(ow * 2.2))
        _blob(d, [('c', cx, cy, W * 0.28)], YEL, ow)
    elif name == 'moon':
        r = W * 0.42
        mask = Image.new('L', im.size, 0); md = ImageDraw.Draw(mask)
        md.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
        md.ellipse([cx - r * 0.2, cy - r * 1.05, cx + r * 1.7, cy + r * 0.95], fill=0)
        grown = mask.filter(ImageFilter.MaxFilter(2 * ow + 1))
        ink = Image.new('RGBA', im.size, INK + (255,)); ink.putalpha(grown); im.alpha_composite(ink)
        body = Image.new('RGBA', im.size, (250, 236, 170, 255)); body.putalpha(mask); im.alpha_composite(body)
    elif name == 'qmark':
        _blob(d, [('c', cx, cy, W * 0.42)], (130, 205, 255), ow)
        _text(d, cx, cy + u * 2, '?', int(size * 0.62), INK)
    elif name == 'excl':
        _blob(d, [('c', cx, cy, W * 0.42)], (240, 90, 70), ow)
        _text(d, cx, cy + u * 2, '!', int(size * 0.62), 'white')
    elif name == 'snow':
        for i in range(3):
            a = math.radians(i * 60)
            for col, wd in ((INK, ow * 2.6), ((200, 235, 255), ow * 1.2)):
                d.line([cx - math.cos(a) * W * 0.46, cy - math.sin(a) * W * 0.46, cx + math.cos(a) * W * 0.46, cy + math.sin(a) * W * 0.46], fill=col, width=int(wd))
    elif name == 'drop':
        pts = [(cx, cy - W * 0.46)]
        for i in range(0, 181, 10):
            a = math.radians(i)
            pts.append((cx + math.sin(a) * W * 0.3, cy + W * 0.1 + (1 - math.cos(a)) * W * 0.18 + 0))
        pts = [(cx, cy - W * 0.46), (cx + W * 0.3, cy + W * 0.12), (cx + W * 0.15, cy + W * 0.38), (cx - W * 0.15, cy + W * 0.38), (cx - W * 0.3, cy + W * 0.12)]
        _blob(d, [('p', pts), ('c', cx, cy + W * 0.17, W * 0.28)], (90, 170, 245), ow)
    else:  # hourglass
        fw, fh = W * 0.34, W * 0.46
        top = [(cx - fw, cy - fh), (cx + fw, cy - fh), (cx + W * 0.04, cy), (cx - W * 0.04, cy)]
        bot = [(cx - W * 0.04, cy), (cx + W * 0.04, cy), (cx + fw, cy + fh), (cx - fw, cy + fh)]
        _blob(d, [('p', top), ('p', bot)], (225, 245, 255), ow)
        d.polygon([(cx - fw * 0.55, cy - fh * 0.55), (cx + fw * 0.55, cy - fh * 0.55), (cx, cy - W * 0.02)], fill=YEL)
        d.polygon([(cx - fw * 0.62, cy + fh * 0.92), (cx + fw * 0.62, cy + fh * 0.92), (cx, cy + fh * 0.4)], fill=YEL)
        for yy in (-fh - W * 0.03, fh + W * 0.03):
            d.rounded_rectangle([cx - fw - W * 0.06, cy + yy - W * 0.045, cx + fw + W * 0.06, cy + yy + W * 0.045], radius=S(4), fill=(200, 120, 60), outline=INK, width=ow)
    return R.shadowed(im, 5)


# ------------------------------------------------------------------ flat vector props
_DESIGN = {'tree': (100, 130), 'cloud': (100, 60), 'car': (100, 50), 'truck': (110, 60), 'boat': (100, 62),
           'tank': (120, 56), 'person': (50, 112), 'hardhat': (60, 38), 'crown': (60, 46), 'santa': (60, 62),
           'flask': (50, 70), 'sign': (70, 120), 'fish': (60, 30), 'tooth': (30, 38), 'egg': (30, 38)}


def sprite_prop(name, size=160, color=None, hat=None, text=''):
    dw, dh = _DESIGN[name]
    W = S(size); u = W / dw; m = S(12)
    im = Image.new('RGBA', (W + 2 * m, int(dh * u) + 2 * m), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ow = max(S(2), int(3.0 * u))

    def X(v): return m + v * u
    def Y(v): return m + v * u
    def c(x, y, r): return ('c', X(x), Y(y), r * u)
    def r_(x0, y0, x1, y1, rad=3): return ('r', X(x0), Y(y0), X(x1), Y(y1), rad * u)
    def e_(x0, y0, x1, y1): return ('e', X(x0), Y(y0), X(x1), Y(y1))
    def dome(cx, cy, rx, ry, n=24): return [(cx + rx * math.cos(math.pi * (1 - i / n)), cy - ry * math.sin(math.pi * (1 - i / n))) for i in range(n + 1)]
    def p(*pts): return ('p', [(X(a), Y(b)) for a, b in pts])
    def wheel(x, y, rr):
        _blob(d, [c(x, y, rr)], (58, 60, 68), ow)
        d.ellipse([X(x) - rr * u * 0.4, Y(y) - rr * u * 0.4, X(x) + rr * u * 0.4, Y(y) + rr * u * 0.4], fill=(200, 205, 212))

    col = tuple(color) if color else None
    if name == 'tree':
        _blob(d, [r_(42, 78, 58, 126, 3)], (150, 100, 60), ow)
        _blob(d, [c(50, 44, 34), c(28, 62, 24), c(72, 62, 24)], col or (86, 176, 84), ow)
    elif name == 'cloud':
        _blob(d, [c(28, 38, 18), c(50, 28, 24), c(74, 38, 18), r_(28, 36, 74, 56, 8)], col or (255, 255, 255), ow)
    elif name == 'car':
        _blob(d, [r_(2, 22, 98, 42, 7)], col or YEL, ow)
        _blob(d, [p((22, 22), (32, 5), (68, 5), (80, 22))], col or YEL, ow)
        d.polygon([(X(34), Y(9)), (X(64), Y(9)), (X(72), Y(21)), (X(28), Y(21))], fill=(190, 230, 250))
        d.line([X(49), Y(9), X(49), Y(21)], fill=INK, width=ow)
        wheel(26, 43, 9); wheel(74, 43, 9)
    elif name == 'truck':
        _blob(d, [r_(0, 6, 70, 44, 3)], (240, 240, 236), ow)
        _blob(d, [p((72, 16), (92, 16), (108, 32), (108, 46), (72, 46))], col or (70, 130, 220), ow)
        d.polygon([(X(77), Y(20)), (X(90), Y(20)), (X(100), Y(32)), (X(77), Y(32))], fill=(190, 230, 250))
        wheel(20, 48, 9); wheel(54, 48, 9); wheel(92, 48, 9)
    elif name == 'boat':
        _blob(d, [r_(34, 14, 66, 36, 3)], (250, 250, 246), ow)
        d.rectangle([X(40), Y(19), X(60), Y(28)], fill=(150, 210, 245))
        d.line([X(50), Y(14), X(50), Y(2)], fill=INK, width=ow)
        d.polygon([(X(50), Y(2)), (X(62), Y(6)), (X(50), Y(10))], fill=RED)
        _blob(d, [p((2, 34), (98, 34), (84, 58), (16, 58))], col or (220, 70, 70), ow)
        d.line([X(8), Y(41), X(92), Y(41)], fill=(255, 255, 255), width=int(3 * u))
    elif name == 'tank':
        olive = col or (98, 114, 72)
        _blob(d, [r_(78, 12, 118, 19, 2)], olive, ow)
        _blob(d, [p((16, 36), (102, 36), (94, 24), (24, 24))], olive, ow)
        _blob(d, [r_(38, 8, 80, 26, 6)], olive, ow)
        _blob(d, [r_(4, 34, 112, 54, 10)], (52, 56, 48), ow)
        for xx in (18, 38, 58, 78, 98): d.ellipse([X(xx) - 6 * u, Y(44) - 6 * u, X(xx) + 6 * u, Y(44) + 6 * u], fill=(120, 126, 112), outline=INK, width=max(1, ow // 2))
    elif name == 'person':
        _blob(d, [r_(13, 70, 23, 100, 3), r_(27, 70, 37, 100, 3)], (60, 70, 100), ow)
        _blob(d, [r_(10, 100, 24, 108, 3), r_(26, 100, 40, 108, 3)], (50, 50, 56), ow)
        _blob(d, [r_(8, 30, 42, 72, 8)], col or (80, 130, 210), ow)
        _blob(d, [r_(0, 32, 9, 64, 4), r_(41, 32, 50, 64, 4)], col or (80, 130, 210), ow)
        _blob(d, [c(25, 17, 13)], (240, 200, 160), ow)
        d.ellipse([X(19) - 1.5 * u, Y(16) - 1.5 * u, X(19) + 1.5 * u, Y(16) + 1.5 * u], fill=INK)
        d.ellipse([X(31) - 1.5 * u, Y(16) - 1.5 * u, X(31) + 1.5 * u, Y(16) + 1.5 * u], fill=INK)
        if hat == 'hardhat':
            _blob(d, [p(*dome(25, 11, 15, 11)), r_(7, 9, 43, 14, 2)], (255, 205, 40), ow)
        elif hat == 'cap':
            _blob(d, [('p', [(X(11), Y(11)), (X(14), Y(0)), (X(36), Y(0)), (X(39), Y(11))]), r_(8, 9, 50, 13, 2)], (220, 60, 60), ow)
        elif hat == 'hat':
            _blob(d, [r_(4, 7, 46, 12, 2), r_(14, -6, 36, 9, 3)], (120, 90, 60), ow)
    elif name == 'hardhat':
        _blob(d, [p(*dome(30, 28, 24, 22)), r_(2, 26, 58, 34, 3), r_(25, 4, 35, 18, 2)], col or (255, 205, 40), ow)
    elif name == 'crown':
        _blob(d, [p((4, 40), (4, 12), (18, 26), (30, 4), (42, 26), (56, 12), (56, 40))], col or (255, 205, 40), ow)
        for xx, yy in ((4, 12), (30, 4), (56, 12)): d.ellipse([X(xx) - 3 * u, Y(yy) - 3 * u, X(xx) + 3 * u, Y(yy) + 3 * u], fill=(235, 70, 70), outline=INK, width=max(1, ow // 2))
    elif name == 'santa':
        _blob(d, [p((6, 48), (50, 8), (54, 48))], col or (220, 50, 50), ow)
        _blob(d, [r_(2, 44, 58, 56, 5), c(50, 8, 7)], (252, 252, 250), ow)
    elif name == 'flask':
        _blob(d, [r_(18, 2, 32, 26, 2), p((18, 24), (32, 24), (46, 62), (4, 62))], (225, 245, 255), ow)
        d.polygon([(X(11), Y(48)), (X(39), Y(48)), (X(44), Y(60)), (X(6), Y(60))], fill=col or (110, 210, 110))
    elif name == 'sign':
        _blob(d, [r_(32, 40, 40, 118, 2)], (150, 100, 60), ow)
        _blob(d, [p((36, 2), (68, 34), (36, 66), (4, 34))], col or YEL, ow)
        _text(d, X(36), Y(35), text or '!', int(max(14, 20 * u / SS)), INK)
    elif name == 'fish':
        _blob(d, [p((38, 15), (58, 3), (58, 27)), e_(2, 2, 44, 28)], col or (70, 74, 82), ow)
        d.ellipse([X(11) - 2 * u, Y(11) - 2 * u, X(11) + 2 * u, Y(11) + 2 * u], fill=(250, 250, 250))
    elif name == 'tooth':
        _blob(d, [('p', [(X(4), Y(6)), (X(26), Y(6)), (X(24), Y(24)), (X(19), Y(36)), (X(15), Y(24)), (X(11), Y(36)), (X(6), Y(24))])], col or (252, 252, 248), ow)
    elif name == 'egg':
        _blob(d, [e_(3, 3, 27, 36)], col or (246, 236, 210), ow)
        d.ellipse([X(11) - 2 * u, Y(14) - 2 * u, X(11) + 2 * u, Y(14) + 2 * u], fill=(200, 180, 140))
        d.ellipse([X(19) - 2.4 * u, Y(24) - 2.4 * u, X(19) + 2.4 * u, Y(24) + 2.4 * u], fill=(200, 180, 140))
    return R.shadowed(im, 5)


# ------------------------------------------------------------------ stamp
def sprite_stamp(text, color=RED, size=84, rot=0):
    color = tuple(color)
    f = R.F(size)
    tmp = ImageDraw.Draw(Image.new('RGBA', (4, 4)))
    bb = tmp.multiline_textbbox((0, 0), text, font=f, align='center', spacing=S(4))
    tw, th = int(bb[2] - bb[0]), int(bb[3] - bb[1])
    px, py = S(30), S(18)
    w, h = tw + 2 * px, th + 2 * py
    im = Image.new('RGBA', (w + S(20), h + S(20)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, y0 = S(10), S(10)
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=S(12), outline=color + (235,), width=S(7))
    d.rounded_rectangle([x0 + S(11), y0 + S(11), x0 + w - S(11), y0 + h - S(11)], radius=S(6), outline=color + (235,), width=S(2))
    d.multiline_text((x0 + px - bb[0], y0 + py - bb[1]), text, font=f, fill=color + (235,), align='center', spacing=S(4))
    a = np.array(im.split()[3]).astype(np.float32)
    rng = np.random.RandomState(zlib.crc32(text.encode()) % 9999)
    a *= np.where(rng.rand(*a.shape) < 0.07, 0.25, 1.0)
    im.putalpha(Image.fromarray(a.astype(np.uint8)))
    return im.rotate(rot, resample=Image.BICUBIC, expand=True) if rot else im


# ------------------------------------------------------------------ region map
_land = None


def _land_rings():
    global _land
    if _land is None:
        _land = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'land.json')))
    return _land


def _proj(bbox, mw, mh):
    lat0, lat1, lon0, lon1 = bbox
    mid = (lat0 + lat1) / 2
    kx = math.cos(math.radians(mid))
    sx, sy = (lon1 - lon0) * kx, lat1 - lat0
    sc = min(mw / sx, mh / sy)
    ox, oy = (mw - sx * sc) / 2, (mh - sy * sc) / 2
    return (lambda lat, lon: (ox + (lon - lon0) * kx * sc, oy + (lat1 - lat) * sc)), sc


def _pin(d, x, y, s=1.0):
    r = S(15) * s
    d.polygon([(x - r * 0.8, y - r * 1.55), (x + r * 0.8, y - r * 1.55), (x, y)], fill=INK)
    d.ellipse([x - r - S(3), y - r * 2.7 - S(3), x + r + S(3), y - r * 0.4 + S(3)], fill=INK)
    d.polygon([(x - r * 0.7, y - r * 1.5), (x + r * 0.7, y - r * 1.5), (x, y - S(3))], fill=RED)
    d.ellipse([x - r, y - r * 2.7, x + r, y - r * 0.4], fill=RED)
    d.ellipse([x - r * 0.38, y - r * 1.9, x + r * 0.38, y - r * 1.2], fill=(255, 255, 255))


def _map_base(it):
    bbox = it['bbox']
    w = it.get('w', 640)
    mw, mh = w - 36, int((w - 36) * it.get('ratio', 0.66))
    cap_h = 70 if it.get('place') else 24
    h = mh + 36 + cap_h
    im, d = _paper(w, h)
    mapim = Image.new('RGBA', (S(mw), S(mh)), (152, 208, 236, 255))
    md = ImageDraw.Draw(mapim)
    P, sc = _proj(bbox, mw, mh)
    land = tuple(it.get('land', (146, 202, 112)))
    for ring in _land_rings():
        pts = [P(lat, lon) for lon, lat in ring]
        xs = [a for a, _ in pts]; ys = [b for _, b in pts]
        if max(xs) < -20 or min(xs) > mw + 20 or max(ys) < -20 or min(ys) > mh + 20: continue
        sp = [(a * SS, b * SS) for a, b in pts]
        if len(sp) >= 3:
            md.polygon(sp, fill=land)
            md.line(sp + [sp[0]], fill=INK, width=S(2.5), joint='curve')
    for z in it.get('zones', []):  # {"lat","lon","km"} translucent circle
        zx, zy = P(z['lat'], z['lon']); rr = z['km'] / 111.0 * sc
        ov = Image.new('RGBA', mapim.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        col = tuple(z.get('color', (255, 90, 70)))
        od.ellipse([S(zx - rr), S(zy - rr), S(zx + rr), S(zy + rr)], fill=col + (95,), outline=col + (230,), width=S(3))
        mapim.alpha_composite(ov)
    if it.get('scale_km'):
        km = it['scale_km']; L = km / 111.0 * sc * math.cos(math.radians((bbox[0] + bbox[1]) / 2))
        y = mh - 22
        md.line([S(16), S(y), S(16 + L), S(y)], fill=INK, width=S(5))
        md.line([S(16), S(y - 7), S(16), S(y + 7)], fill=INK, width=S(4)); md.line([S(16 + L), S(y - 7), S(16 + L), S(y + 7)], fill=INK, width=S(4))
        _text(md, S(16 + L / 2), S(y - 18), f'{km} KM', 22, INK, stroke=3, stroke_fill=(255, 255, 255))
    mask = Image.new('L', mapim.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, mapim.size[0] - 1, mapim.size[1] - 1], radius=S(10), fill=255)
    im.paste(mapim, (S(30), S(30)), mask)
    d.rounded_rectangle([S(30), S(30), S(30 + mw), S(30 + mh)], radius=S(10), outline=INK, width=S(4))
    if it.get('place'):
        txt = it['place']
        _text(d, S(12 + w / 2), S(30 + mh + 38), txt, _fit(txt, w - 60, 40), INK)
    return R.shadowed(im, 6), P, (S(30), S(30))


def sprite_regionmap(it, t):
    key = ('rmap', _key(it, 'bbox', 'w', 'ratio', 'place', 'zones', 'scale_km', 'land'))
    base, P, (ox, oy) = R.cached(key, lambda: _map_base(it))
    im = base.copy(); d = ImageDraw.Draw(im)
    lt = t - it['t0']
    if it.get('route'):
        pts = [P(a, b) for a, b in it['route']]
        r0, rd = it.get('route_t', 0.6), it.get('route_dur', 1.6)
        prog = smooth((lt - r0) / rd)
        segs = [(pts[i], pts[i + 1], math.dist(pts[i], pts[i + 1])) for i in range(len(pts) - 1)]
        total = sum(s[2] for s in segs) or 1
        run = total * prog; acc = 0
        for a, b, L in segs:
            if acc >= run: break
            f = min(1.0, (run - acc) / max(L, 1e-6)); acc += L
            ex, ey = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
            n = max(1, int(L * f / 14))
            for i in range(n):
                s0, s1 = i / n, (i + 0.55) / n
                d.line([ox + S(a[0] + (ex - a[0]) * s0), oy + S(a[1] + (ey - a[1]) * s0), ox + S(a[0] + (ex - a[0]) * s1), oy + S(a[1] + (ey - a[1]) * s1)], fill=(40, 90, 220), width=S(5))
    for i, pn in enumerate(it.get('pins', [])):
        u = clamp((lt - pn.get('t', 0.5 + 0.25 * i)) / 0.35)
        if u <= 0: continue
        px, py = P(pn['lat'], pn['lon'])
        sc = R.back(u, 1.8)
        _pin(d, ox + S(px), oy + S(py), sc)
        if pn.get('label'):
            f = R.F(24); bb = d.textbbox((0, 0), pn['label'], font=f)
            lx, ly = ox + S(px) + S(24), oy + S(py) - S(48)
            d.rounded_rectangle([lx, ly, lx + bb[2] - bb[0] + S(20), ly + S(36)], radius=S(8), fill=tuple(pn.get('bg', YEL)), outline=INK, width=S(3))
            d.text((lx + S(10) - bb[0], ly + S(18)), pn['label'], font=f, fill=INK, anchor='lm')
    if it.get('stamp_text'):
        st = it.get('stamp_t', 1.6)
        u = clamp((lt - st) / 0.22)
        if u > 0:
            spr = R.cached(('rmstamp', it['stamp_text'], str(it.get('stamp_color')), it.get('stamp_size', 60)), lambda: sprite_stamp(it['stamp_text'], it.get('stamp_color', RED), it.get('stamp_size', 60), it.get('stamp_rot', -8)))
            k = 1 + 0.9 * (1 - u)
            sp = spr.resize((max(2, int(spr.size[0] * k)), max(2, int(spr.size[1] * k))), Image.BILINEAR)
            sp.putalpha(sp.split()[3].point(lambda v: int(v * u)))
            im.alpha_composite(sp, (int(im.size[0] / 2 - sp.size[0] / 2), int(im.size[1] * 0.5 - sp.size[1] / 2)))
    return im


# ------------------------------------------------------------------ table / record
def _icon_circle(key, px):
    base = R.CUT.get(key)
    if base is None: return None
    ic = base.copy(); ic.thumbnail((int(px * 0.92), int(px * 0.92)))
    sq = Image.new('RGBA', (px, px), (232, 226, 210, 255))
    sq.alpha_composite(ic, ((px - ic.size[0]) // 2, (px - ic.size[1]) // 2))
    m = Image.new('L', (px, px), 0); ImageDraw.Draw(m).ellipse([0, 0, px - 1, px - 1], fill=255)
    out = Image.new('RGBA', (px, px), (0, 0, 0, 0)); out.paste(sq, (0, 0), m)
    ImageDraw.Draw(out).ellipse([0, 0, px - 1, px - 1], outline=INK, width=S(3))
    return out


def sprite_table(it, t):
    style = it.get('style', 'clipboard')
    rows = it.get('rows', []); empty = it.get('empty', 0)
    cols = it.get('cols')
    w = it.get('w', 560); rh = it.get('row_h', 58)
    n = len(rows) + empty
    icons = it.get('icons')
    title = it.get('title', 'SURVIVAL RECORD' if style == 'clipboard' else '')
    head_h = 62 if title else 0
    col_h = 44 if cols else 0
    pad = 22 if style == 'clipboard' else 14
    body_h = head_h + col_h + n * rh + 18
    board_h = body_h + (60 if style == 'clipboard' else 0)
    tw = w + (36 if style == 'clipboard' else 0)
    im, d = _paper(tw, board_h, fill=(168, 118, 76) if style == 'clipboard' else CREAM, radius=20)
    px0 = 12 + (18 if style == 'clipboard' else 0)
    py0 = 12 + (36 if style == 'clipboard' else 0)
    d.rounded_rectangle([S(px0), S(py0), S(px0 + w), S(py0 + body_h)], radius=S(8), fill=CREAM, outline=INK, width=S(4))
    if style == 'clipboard':
        d.rounded_rectangle([S(12 + tw / 2 - 70), S(12 + 4), S(12 + tw / 2 + 70), S(12 + 52)], radius=S(10), fill=(190, 194, 202), outline=INK, width=S(4))
        d.rounded_rectangle([S(12 + tw / 2 - 36), S(12 + 14), S(12 + tw / 2 + 36), S(12 + 28)], radius=S(6), fill=(110, 114, 124), outline=INK, width=S(3))
    y = py0
    if title:
        d.rounded_rectangle([S(px0), S(y), S(px0 + w), S(y + head_h)], radius=S(8), fill=(40, 40, 46), outline=INK, width=S(4))
        d.rectangle([S(px0 + 3), S(y + 30), S(px0 + w - 3), S(y + head_h - 2)], fill=(40, 40, 46))
        _text(d, S(px0 + w / 2), S(y + head_h / 2), title, _fit(title, w - 40, 32), CREAM)
        y += head_h
    ncol = len(rows[0]) if rows else (len(cols) if cols else 2)
    fr = it.get('fracs') or {1: [1.0], 2: [0.62, 0.38], 3: [0.44, 0.24, 0.32], 4: [0.34, 0.2, 0.2, 0.26]}.get(ncol, [1.0 / ncol] * ncol)
    off = (rh * 0.95 if icons else 0)
    inner = w - 2 * pad - off
    xs = [px0 + pad + off]
    for f in fr[:-1]: xs.append(xs[-1] + f * inner)
    if cols:
        for i, ctext in enumerate(cols):
            _text(d, S(xs[i]), S(y + col_h / 2), ctext, 22, (120, 112, 96), anchor='lm')
        d.line([S(px0 + 8), S(y + col_h), S(px0 + w - 8), S(y + col_h)], fill=INK, width=S(3))
        y += col_h
    reveal = it.get('reveal', 0.45)
    lt = t - it['t0']
    for i in range(n):
        ry = y + i * rh
        a = clamp((lt - 0.4 - i * reveal) / 0.25) if i < len(rows) else 1.0
        if i == it.get('hl', -1) and a > 0:
            d.rounded_rectangle([S(px0 + 6), S(ry + 5), S(px0 + w - 6), S(ry + rh - 5)], radius=S(8), fill=(255, 226, 120))
        if i < len(rows):
            if a <= 0: continue
            row = rows[i]
            dy = (1 - a) * 14
            layer = _new(tw + 24, rh)
            ld = ImageDraw.Draw(layer)
            for j, cell in enumerate(row):
                cx = xs[j]; maxw = (xs[j + 1] if j + 1 < len(xs) else px0 + w - pad) - cx - 8
                size = rh * (0.4 if j == 0 else 0.34)
                col = INK if j < 2 else (196, 60, 50)
                size = _fit(str(cell), maxw, int(size))
                ld.text((S(cx), S(rh / 2)), str(cell), font=R.F(size), fill=col, anchor='lm')
            if icons and i < len(icons) and icons[i]:
                ic = R.cached(('tic', icons[i], rh), lambda: _icon_circle(icons[i], S(rh * 0.7)))
                if ic is not None: layer.alpha_composite(ic, (S(px0 + pad - 4), S(rh / 2) - ic.size[1] // 2))
            if a < 0.999: layer.putalpha(layer.split()[3].point(lambda v: int(v * a)))
            im.alpha_composite(layer, (0, S(ry + dy)))
        else:
            for xx in range(int(px0 + pad), int(px0 + w - pad), 22):
                d.line([S(xx), S(ry + rh * 0.72), S(xx + 10), S(ry + rh * 0.72)], fill=(190, 182, 164), width=S(3))
        if i < n - 1: d.line([S(px0 + 10), S(ry + rh), S(px0 + w - 10), S(ry + rh)], fill=(214, 206, 186), width=S(2))
    return R.shadowed(im, 6)


# ------------------------------------------------------------------ popup / form
def sprite_popup(it, t):
    w = it.get('w', 560)
    tone = {'yellow': YEL, 'red': (235, 80, 70), 'blue': (110, 190, 250)}.get(it.get('tone', 'yellow'), YEL)
    body = it.get('body', '')
    lt = t - it['t0']
    ty = it.get('type', 0)
    if ty > 0: body = body[:int(len(body) * clamp((lt - 0.4) / ty))]
    lines = body.split('\n') if body else ['']
    h = 74 + 44 * max(2, len(lines)) + 26
    im, d = _paper(w, h, fill=(252, 250, 244), radius=16)
    d.rounded_rectangle([S(12), S(12), S(12 + w), S(12 + 74)], radius=S(16), fill=tone, outline=INK, width=S(5))
    d.rectangle([S(15), S(50), S(9 + w), S(84)], fill=tone)
    d.line([S(12), S(86), S(12 + w), S(86)], fill=INK, width=S(4))
    d.ellipse([S(30), S(30), S(68), S(68)], fill=INK)
    _text(d, S(49), S(50), it.get('sign', '!'), 34, tone)
    head = it.get('head', 'ALERT')
    _text(d, S(88), S(49), head, _fit(head, w - 120, 38), INK, anchor='lm')
    for i, ln in enumerate(lines):
        _text(d, S(40), S(120 + i * 44), ln, _fit(ln or ' ', w - 70, 30), (40, 100, 190) if it.get('blue_body', True) else INK, anchor='lm')
    return R.shadowed(im, 6)


def sprite_form(it, t):
    w = it.get('w', 470)
    fields = it.get('fields', [])
    lt = t - it['t0']
    rowh = 66
    h = 70 + len(fields) * rowh + (64 if it.get('checkbox') else 0) + 20
    im, d = _paper(w, h, fill=(250, 247, 238), radius=14)
    d.rounded_rectangle([S(12), S(12), S(12 + w), S(12 + 54)], radius=S(14), fill=(40, 40, 46), outline=INK, width=S(5))
    d.rectangle([S(15), S(40), S(9 + w), S(64)], fill=(40, 40, 46))
    _text(d, S(34), S(40), it.get('title', 'SPECIES FORM'), 26, CREAM, anchor='lm')
    per = it.get('type', 0.9)
    for i, f in enumerate(fields):
        y = 12 + 70 + i * rowh
        label, val = f[0], str(f[1])
        _text(d, S(34), S(y + 8), label, 18, (140, 132, 116), anchor='lm')
        u = clamp((lt - 0.4 - i * per) / per)
        shown = val[:int(len(val) * u + 0.001)] + ('|' if 0 < u < 1 else '')
        d.text((S(34), S(y + 38)), shown, font=R.F(_fit(val, w - 80 - (150 if it.get('photo') else 0), 32)), fill=INK, anchor='lm')
        d.line([S(34), S(y + 56), S(w - 10), S(y + 56)], fill=(190, 182, 164), width=S(3))
    if it.get('checkbox'):
        lab, on = it['checkbox'][0], it['checkbox'][1]
        y = 12 + 70 + len(fields) * rowh + 8
        d.rounded_rectangle([S(34), S(y), S(34 + 36), S(y + 36)], radius=S(5), fill='white', outline=INK, width=S(4))
        if on and lt > it.get('check_t', 2.5):
            d.line([S(40), S(y + 18), S(50), S(y + 29), S(66), S(y + 7)], fill=(50, 170, 80), width=S(7), joint='curve')
        _text(d, S(86), S(y + 19), lab, 26, INK, anchor='lm')
    ph = it.get('photo')
    if ph:
        src = R.CUT.get(ph)
        if src is None and ph in R.BGSRC:
            src = Image.fromarray(R.BGSRC[ph][:, :, ::-1]).convert('RGBA')
        if src is not None:
            bw, bh = 150, 112
            ph_im = src.copy(); ph_im.thumbnail((S(bw - 12), S(bh - 12)))
            card = Image.new('RGBA', (S(bw), S(bh)), (232, 226, 210, 255))
            card.alpha_composite(ph_im, ((S(bw) - ph_im.size[0]) // 2, (S(bh) - ph_im.size[1]) // 2))
            ImageDraw.Draw(card).rectangle([0, 0, S(bw) - 1, S(bh) - 1], outline=INK, width=S(4))
            im.alpha_composite(card, (S(w - bw + 2), S(12 + 76)))
    return R.shadowed(im, 6)


# ------------------------------------------------------------------ badge / ticket / stars / counter
def sprite_badge(it, t):
    lt = t - it['t0']
    kind = it.get('badge', 'live')
    if kind == 'live':
        a, b = it.get('from', 4019), it.get('to', 4210)
        v = int(a + (b - a) * smooth(lt / max(it.get('dur', 3.0), 0.1)))
        txt = f'{v:,}'
        size = it.get('size', 34)
        tmp = ImageDraw.Draw(Image.new('RGBA', (4, 4)))
        f = R.F(size)
        lw = (tmp.textbbox((0, 0), 'LIVE', font=f)[2]) / SS
        nw = (tmp.textbbox((0, 0), txt, font=f)[2]) / SS
        w = 56 + lw + 16 + nw + 22; h = size * 1.5
        im = _new(w + 24, h + 24); d = ImageDraw.Draw(im)
        d.rounded_rectangle([S(12), S(12), S(12 + w), S(12 + h)], radius=S(h / 2), fill=(30, 30, 36), outline=INK, width=S(4))
        pulse = 0.65 + 0.35 * math.sin(lt * 6)
        d.ellipse([S(34 - 11), S(12 + h / 2 - 11), S(34 + 11), S(12 + h / 2 + 11)], fill=(int(215 * pulse + 30), 40, 40))
        d.text((S(56), S(12 + h / 2)), 'LIVE', font=f, fill=(255, 90, 80), anchor='lm')
        d.text((S(56 + lw + 16), S(12 + h / 2)), txt, font=f, fill='white', anchor='lm')
        return R.shadowed(im, 5)
    txt = it.get('text', 'BADGE')
    return R.sprite_label(txt, tuple(it.get('bg', (255, 255, 255))), tuple(it.get('fg', INK)), it.get('size', 38))


def sprite_ticket(it):
    w, h = it.get('w', 400), it.get('h', 190)
    im = _new(w + 24, h + 24); d = ImageDraw.Draw(im)
    col = tuple(it.get('color', (255, 200, 40)))
    d.rounded_rectangle([S(12), S(12), S(12 + w), S(12 + h)], radius=S(16), fill=col, outline=INK, width=S(5))
    for yy in (12, 12 + h):
        d.ellipse([S(12 + w * 0.72 - 14), S(yy - 14), S(12 + w * 0.72 + 14), S(yy + 14)], fill=(0, 0, 0, 0))
    for yy in range(26, h, 22): d.line([S(12 + w * 0.72), S(yy), S(12 + w * 0.72), S(yy + 11)], fill=INK, width=S(3))
    txt = it.get('text', 'ADMIT 1')
    _text(d, S(12 + w * 0.36), S(12 + h * 0.4), txt, _fit(txt, w * 0.6, 48), INK)
    sub = it.get('sub', '')
    if sub: _text(d, S(12 + w * 0.36), S(12 + h * 0.72), sub, _fit(sub, w * 0.6, 26), (120, 70, 20))
    _text(d, S(12 + w * 0.86), S(12 + h / 2), it.get('stub', '$'), 56, INK)
    return R.shadowed(im, 6)


def sprite_stars(it, t):
    n, of = it.get('n', 4), it.get('of', 5)
    lt = t - it['t0']
    title = it.get('title', '')
    sz = it.get('size', 46)
    w = of * sz * 1.05 + 30
    h = sz * 1.2 + (40 if title else 0)
    im = _new(w + 24, h + 24); d = ImageDraw.Draw(im)
    d.rounded_rectangle([S(12), S(12), S(12 + w), S(12 + h)], radius=S(16), fill=(250, 247, 238), outline=INK, width=S(4))
    y0 = 12 + (sz * 0.62 + (38 if title else 0) * 0.9)
    if title: _text(d, S(12 + w / 2), S(12 + 24), title, _fit(title, w - 30, 26), INK)
    for i in range(of):
        cx = 12 + 15 + sz * 0.52 + i * sz * 1.05
        filled = i < n and lt > 0.3 + i * 0.25
        pts = _star_pts(S(cx), S(y0 - (5 if title else 0)), S(sz * 0.5), S(sz * 0.22))
        d.polygon(pts, fill=YEL if filled else (222, 216, 200)); d.line(pts + [pts[0]], fill=INK, width=S(3), joint='curve')
    return R.shadowed(im, 5)


def sprite_counter(it, t):
    a, b = it.get('from', 0), it.get('to', 100)
    v = a + (b - a) * smooth((t - it['t0'] - 0.2) / max(it.get('dur', 2.0), 0.1))
    v = round(v, it.get('decimals', 0)) if it.get('decimals', 0) else int(round(v))
    s = f'{v:,}' if not it.get('decimals', 0) else f'{v:,.{it["decimals"]}f}'
    txt = it.get('prefix', '') + s + it.get('suffix', '')
    return R.cached(('cnt', txt, str(it.get('fill')), it.get('size', 130)), lambda: R.sprite_bigtext(txt, tuple(it.get('fill', (255, 255, 255))), it.get('size', 130)))


# ------------------------------------------------------------------ scatter
def sprite_scatter(it, t):
    w, h = it.get('w', 800), it.get('h', 500)
    n = min(int(it.get('n', 100)), 420)
    shape = it.get('shape', 'tooth')
    lt = t - it['t0']
    spread = it.get('spread', 1.6)
    im = _new(w + 24, h + 24)
    rng = random.Random(int(it.get('seed', 7)))
    sz = it.get('icon_size', max(22, min(54, int((w * h / max(n, 1)) ** 0.5 * 0.62))))
    if shape == 'dot':
        spr = None
    else:
        spr = R.cached(('scat', shape, sz), lambda: sprite_prop(shape, sz) if shape in PROPS else sprite_icon('star', sz))
    cols = max(1, int(math.sqrt(n * w / h))); rows_ = max(1, math.ceil(n / cols))
    d = ImageDraw.Draw(im)
    for i in range(n):
        gx, gy = i % cols, i // cols
        x = 12 + (gx + 0.5 + rng.uniform(-0.3, 0.3)) * w / cols
        y = 12 + (gy + 0.5 + rng.uniform(-0.3, 0.3)) * h / rows_
        delay = rng.random() * spread
        u = clamp((lt - 0.15 - delay) / 0.4)
        if u <= 0: continue
        rot = rng.uniform(-40, 40)
        yy = y - (1 - R.back(u, 1.4)) * 70
        if spr is None:
            r = sz * 0.3
            d.ellipse([S(x - r), S(yy - r), S(x + r), S(yy + r)], fill=tuple(it.get('color', (250, 250, 250))), outline=INK, width=S(2))
        else:
            sp = spr.rotate(rot, resample=Image.BICUBIC, expand=True)
            sp = sp.resize((max(2, int(sp.size[0] * u)), max(2, int(sp.size[1] * u))), Image.BILINEAR)
            im.alpha_composite(sp, (int(S(x) - sp.size[0] / 2), int(S(yy) - sp.size[1] / 2)))
    return im


# ------------------------------------------------------------------ ring
def sprite_ring(it, t):
    w, h = it.get('w', 200), it.get('h', 200)
    lt = t - it['t0']
    m = 26
    im = _new(w + 2 * m, h + 2 * m); d = ImageDraw.Draw(im)
    u = smooth(lt / max(it.get('draw', 0.5), 0.05))
    col = tuple(it.get('color', YEL)); wd = it.get('width', 9)
    if u <= 0: return im
    box = [S(m), S(m), S(m + w), S(m + h)]
    a1 = -90 + 360 * u
    if u >= 0.999:
        d.ellipse(box, outline=INK, width=S(wd + 6)); d.ellipse(box, outline=col, width=S(wd))
    else:
        for col_, wd_ in ((INK, wd + 6), (col, wd)):
            d.arc(box, -90, a1, fill=col_, width=S(wd_))
    return im


# ------------------------------------------------------------------ dispatcher
def get_sprite(it, t):
    k = it['k']
    if k == 'regionmap': return sprite_regionmap(it, t)
    if k == 'stamp': return R.cached(('stamp', it['text'], str(it.get('color')), it.get('size', 84), it.get('srot', 0)), lambda: sprite_stamp(it['text'], it.get('color', RED), it.get('size', 84), it.get('srot', 0)))
    if k == 'table': return sprite_table(it, t)
    if k == 'popup': return sprite_popup(it, t)
    if k == 'form': return sprite_form(it, t)
    if k == 'badge': return sprite_badge(it, t)
    if k == 'ticket': return R.cached(('tk', _key(it, 'w', 'h', 'color', 'text', 'sub', 'stub')), lambda: sprite_ticket(it))
    if k == 'stars': return sprite_stars(it, t)
    if k == 'counter': return sprite_counter(it, t)
    if k == 'scatter': return sprite_scatter(it, t)
    if k == 'icon': return R.cached(('icon', it['name'], it.get('size', 110)), lambda: sprite_icon(it['name'], it.get('size', 110)))
    if k == 'prop':
        spr = R.cached(('prop', it['name'], it.get('size', 160), str(it.get('color')), it.get('hat'), it.get('text', '')), lambda: sprite_prop(it['name'], it.get('size', 160), it.get('color'), it.get('hat'), it.get('text', '')))
        return spr.transpose(Image.FLIP_LEFT_RIGHT) if it.get('flip') else spr
    if k == 'ring': return sprite_ring(it, t)
    if k == 'credit': return R.cached(('credit', it['text'], it.get('size', 24)), lambda: R.sprite_bigtext(it['text'].upper(), (232, 232, 232), it.get('size', 24), stroke=4))
    return None


# ------------------------------------------------------------------ page backgrounds + horizon + blur
def page_bg(mode):
    """Return a BGR uint8 array (H x W x 3) for a page mode."""
    import cv2
    H, W = R.H, R.W
    if mode == 'cream':
        return np.full((H, W, 3), (222, 232, 243), np.uint8)
    if mode == 'wood':
        im = np.zeros((H, W, 3), np.float32)
        yy = np.linspace(0, 1, H)[:, None]
        im[:, :, 0] = 34 + 12 * yy; im[:, :, 1] = 40 + 14 * yy; im[:, :, 2] = 52 + 16 * yy  # dark brown (BGR)
        rng = np.random.RandomState(3)
        for _ in range(260):
            y = rng.randint(0, H); cv2.line(im, (0, y), (W, y + rng.randint(-6, 6)), (30, 34, 46), 1)
        return im.astype(np.uint8)
    if mode == 'blueprint':
        im = np.full((H, W, 3), (150, 90, 30), np.uint8)
        for x in range(0, W, 40): cv2.line(im, (x, 0), (x, H), (175, 115, 50), 1)
        for y in range(0, H, 40): cv2.line(im, (0, y), (W, y), (175, 115, 50), 1)
        for x in range(0, W, 200): cv2.line(im, (x, 0), (x, H), (200, 140, 75), 2)
        for y in range(0, H, 200): cv2.line(im, (0, y), (W, y), (200, 140, 75), 2)
        return im
    if mode == 'sunburst':
        im = np.full((H, W, 3), (70, 70, 235), np.uint8)
        cx, cy = W // 2, H // 2
        for i in range(0, 360, 20):
            a0, a1 = math.radians(i), math.radians(i + 10)
            pts = np.array([[cx, cy], [cx + 2400 * math.cos(a0), cy + 2400 * math.sin(a0)], [cx + 2400 * math.cos(a1), cy + 2400 * math.sin(a1)]], np.int32)
            cv2.fillPoly(im, [pts], (90, 90, 245))
        return im
    if mode == 'sky':
        im = np.zeros((H, W, 3), np.float32)
        yy = np.linspace(0, 1, H)[:, None]
        im[:, :, 0] = 250 - 25 * yy; im[:, :, 1] = 215 + 15 * yy; im[:, :, 2] = 150 + 60 * yy  # BGR: light blue sky
        return im.astype(np.uint8)
    return np.full((H, W, 3), (222, 232, 243), np.uint8)


def apply_blur(canvas, pg, fade):
    """Page mode 'blur': blur (and optionally dim) everything beneath it, e.g. behind a map card."""
    amt = pg.get('amount', 16)
    bl = canvas.convert('RGB').filter(ImageFilter.GaussianBlur(amt * fade))
    dim = pg.get('dim', 0.0) * fade
    if dim > 0: bl = Image.eval(bl, lambda v: int(v * (1 - dim)))
    canvas.paste(bl.convert('RGBA'))


def page_horizon(layer, d, pg, lt):
    """Flat horizon scene: sky above, ground below, wobbly ink line. Fields: sky, ground, y (0..1), wave."""
    W, H = R.W, R.H
    sky = tuple(pg.get('sky', (206, 232, 248))); ground = tuple(pg.get('ground', (240, 212, 150)))
    y0 = int(H * pg.get('y', 0.64)); amp = pg.get('wave', 6)
    d.rectangle([0, 0, W, H], fill=sky)
    pts = [(x, y0 + amp * math.sin(x / 120.0 + lt * pg.get('flow', 0.0))) for x in range(0, W + 20, 20)]
    d.polygon(pts + [(W, H), (0, H)], fill=ground)
    d.line(pts, fill=INK, width=6, joint='curve')
