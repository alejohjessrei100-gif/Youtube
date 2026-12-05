#!/usr/bin/env python3
"""Plan-driven renderer for "How long would X survive in today's world?" style videos.

Usage:
  python render.py PLAN.json frames T1 T2 ...      # PNG test frames -> <workdir>/test
  python render.py PLAN.json audio                 # synthesize SFX + mix with the voiceover -> <workdir>/mix.wav
  python render.py PLAN.json render                # full video (silent), chunked -> <workdir>/video_only.mp4
  python render.py PLAN.json resume                # same, but keep chunks already finished (after an interruption)
  python render.py PLAN.json mux OUT.mp4           # video_only.mp4 + mix.wav -> OUT.mp4
  python render.py PLAN.json all OUT.mp4           # audio + render + mux
See references/plan_format.md for the plan schema.
"""
import numpy as np, cv2, math, random, sys, subprocess, os, glob, json
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1920, 1080, 30
SS = 2
POP = os.environ.get('SEV_FONT', '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf')
MONO = os.environ.get('SEV_MONO', '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf')
if not os.path.exists(POP): POP = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
INK = (22, 22, 28)

def F(sz, mono=False): return ImageFont.truetype(MONO if mono else POP, int(sz * SS))
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def smooth(u): u = clamp(u); return u * u * (3 - 2 * u)
def back(u, c=2.0):
    u = clamp(u); return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2
def lerp_keys(keys, t):
    if t <= keys[0][0]: return tuple(keys[0][1:])
    if t >= keys[-1][0]: return tuple(keys[-1][1:])
    for a, b in zip(keys, keys[1:]):
        if a[0] <= t <= b[0]:
            u = smooth((t - a[0]) / (b[0] - a[0]))
            return tuple(a[i] + (b[i] - a[i]) * u for i in range(1, len(a)))

def tup(v):
    if isinstance(v, list): return tuple(tup(x) for x in v)
    return v

# ---------------------------------------------------------------- plan + assets
import importlib.util as _iu
_spec=_iu.spec_from_file_location('extras',os.path.join(os.path.dirname(os.path.abspath(__file__)),'extras.py'))
X=_iu.module_from_spec(_spec); _spec.loader.exec_module(X)
_fspec=_iu.spec_from_file_location('fx',os.path.join(os.path.dirname(os.path.abspath(__file__)),'fx.py'))
FX=_iu.module_from_spec(_fspec); _fspec.loader.exec_module(FX)
PAGES=[]; DASHES=[]; SHAKES=[]; BG_XF=[]; VARS={}; CUT_BASE={}
PLAN_PATH = '.'
PLAN = META = ITEMS = TRACKS = BG = DARK = HUD_KEYS = SFX = HUDS = None
NET = None
BGSRC = {}; CUT = {}
DUR = 0.0; NF = 0
WORK = '/tmp/sev_work'
_cache = {}

def key_green(path, out, despill=True):
    """Chroma-key a creature photographed on a flat green background -> cropped RGBA PNG.
    despill=True also runs the equivalent of ffmpeg `despill=type=green:mix=0.5` over the whole subject
    (green is capped at the average of red and blue). Pass False for subjects that really are green (a frog)."""
    im = cv2.imread(path)
    if im is None: raise SystemExit('cannot read ' + path)
    b, g, r = [im[:, :, i].astype(np.float32) for i in range(3)]
    ex = g - np.maximum(r, b)
    border = np.concatenate([ex[0, :], ex[-1, :], ex[:, 0], ex[:, -1]])
    m = float(np.median(border))
    if m < 12: raise SystemExit(f'{path}: background does not look like flat green (excess={m:.1f}); regenerate on solid green')
    hi, lo = 0.62 * m, 0.30 * m
    bgl = np.clip((ex - lo) / (hi - lo), 0, 1)
    cand = (bgl > 0.5).astype(np.uint8)
    n, lab = cv2.connectedComponents(cand)
    edge = set(np.unique(np.concatenate([lab[0, :], lab[-1, :], lab[:, 0], lab[:, -1]]))) - {0}
    # enclosed strong-green pockets (gaps between legs, inside an open mouth) are background seen through the body
    cnt = np.bincount(lab.ravel())
    edge |= set(int(i) for i in np.where(cnt > 150)[0] if i != 0)
    bgmask = np.isin(lab, list(edge)).astype(np.float32)
    near = cv2.dilate(bgmask, np.ones((5, 5), np.uint8))
    alpha = 1 - np.where(near > 0, np.maximum(bgl, bgmask), 0)
    alpha = np.where(bgmask > 0, 0, alpha)
    alpha = cv2.GaussianBlur(alpha, (0, 0), 0.8)
    spill = np.clip(g - np.maximum(r, b) * 1.02, 0, None)
    band = cv2.dilate(bgmask, np.ones((25, 25), np.uint8)) > 0          # fur/hair wisps next to the background keep a green cast
    alpha = np.where(band & (ex > 0.12 * m), alpha * (1 - np.clip((ex - 0.12 * m) / (0.3 * m), 0, 0.85)), alpha)
    g2 = g - spill * np.where((alpha < 0.999) | (ex > 0.25 * m) | band, 1, 0.0) * 0.95   # also despill green fringes inside the body (mouth, between teeth)
    if despill: g2 = np.minimum(g2, 0.5 * r + 0.5 * b)
    rgb = np.dstack([r, g2, b]).clip(0, 255)
    rgba = np.dstack([rgb, alpha * 255]).astype(np.uint8)
    ys, xs = np.where(alpha > 0.05)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    Image.fromarray(rgba[y0:y1 + 1, x0:x1 + 1], 'RGBA').save(out)
    return int(x0), int(y0)

def add_eye(im, cx, cy, r, dx=0.0, dy=0.0):
    k = 4
    patch = Image.new('RGBA', (int(r * 2.6 * k), int(r * 2.6 * k)), (0, 0, 0, 0))
    d = ImageDraw.Draw(patch)
    c = patch.size[0] / 2
    d.ellipse([c - r * k, c - r * k, c + r * k, c + r * k], fill=(252, 252, 250, 255), outline=(15, 15, 18, 255), width=int(r * 0.16 * k))
    pr = r * 0.46
    px, py = c + dx * r * k, c + dy * r * k
    d.ellipse([px - pr * k, py - pr * k, px + pr * k, py + pr * k], fill=(12, 12, 14, 255))
    d.ellipse([px - pr * k * 0.4 - pr * k * 0.2, py - pr * k * 0.55, px - pr * k * 0.0 - pr * k * 0.2, py - pr * k * 0.15], fill=(255, 255, 255, 255))
    patch = patch.resize((int(r * 2.6), int(r * 2.6)), Image.LANCZOS)
    im.alpha_composite(patch, (int(cx - patch.size[0] / 2), int(cy - patch.size[1] / 2)))

def load_plan(path):
    global PLAN_PATH, BG_XF, PLAN, META, ITEMS, TRACKS, BG, DARK, HUD_KEYS, SFX, HUDS, NET, DUR, NF, WORK
    X.init(sys.modules[__name__]); FX.init(sys.modules[__name__])
    base = os.path.dirname(os.path.abspath(path))
    PLAN = json.load(open(path))
    META = PLAN['meta']
    WORK = os.path.abspath(os.path.join(base, META.get('workdir', 'work')))
    os.makedirs(WORK, exist_ok=True)
    def rp(p): return p if os.path.isabs(p) else os.path.join(base, p)
    META['voiceover'] = rp(META['voiceover'])
    if not os.path.exists(META['voiceover']): raise SystemExit('voiceover not found: ' + META['voiceover'])
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', META['voiceover']], capture_output=True, text=True)
    DUR = float(out.stdout.strip()); NF = int(DUR * FPS)
    for key, p in PLAN['backgrounds'].items():
        im = cv2.imread(rp(p))
        if im is None: raise SystemExit('cannot read background ' + p)
        BGSRC[key] = cv2.resize(im, (2400, 1350), interpolation=cv2.INTER_LANCZOS4)
    for key, spec in PLAN['cutouts'].items():
        if 'flip_of' in spec: continue
        png = os.path.join(WORK, f'cut_{key}.png')
        key_green(rp(spec['src']), png, spec.get('despill', True))
        im = Image.open(png).convert('RGBA')
        CUT_BASE[key] = im.copy()
        if spec.get('eyes') and spec.get('blink', True):
            VARS[key] = X.build_variants(im, spec['eyes'])
            CUT[key] = VARS[key]['open']
        else:
            for e in spec.get('eyes', []): add_eye(im, *e)
            CUT[key] = im
    for key, spec in PLAN['cutouts'].items():
        if 'flip_of' in spec:
            o = spec['flip_of']; CUT[key] = CUT[o].transpose(Image.FLIP_LEFT_RIGHT); CUT_BASE[key] = CUT_BASE[o].transpose(Image.FLIP_LEFT_RIGHT)
            if o in VARS: VARS[key] = {k: v.transpose(Image.FLIP_LEFT_RIGHT) for k, v in VARS[o].items()}
    ITEMS = []
    for it in PLAN['items']:
        if it.get('k') == 'dash': continue
        it = dict(it)
        for kk in ('bg', 'fg', 'fill'):
            if kk in it and isinstance(it[kk], list): it[kk] = tuple(it[kk])
        ITEMS.append(it)
    TRACKS = [dict(tr) for tr in PLAN['tracks']]
    for tr in TRACKS: tr['keys'] = [list(k) + [0] * (5 - len(k)) if len(k) < 5 else k for k in tr['keys']]  # rotation is optional
    BG, BG_XF = X.normalize_bg(PLAN['bg'])
    _o = sorted(range(len(BG)), key=lambda i: BG[i][0]); BG = [BG[i] for i in _o]; BG_XF = [BG_XF[i] for i in _o]
    PAGES[:] = PLAN.get('pages', []); DASHES[:] = [i for i in PLAN['items'] if i.get('k') == 'dash']; SHAKES[:] = PLAN.get('shakes', [])
    DARK = [tuple(d) for d in PLAN['dark']]
    if 'hud' in PLAN: HUDS = [dict(h) for h in PLAN['hud']]
    else: HUDS = [{'name': META['hud_name'], 'in': META['hud_in'], 'out': META['hud_out'], 'red_at': META['hud_red_at'], 'keys': PLAN['hud_keys']}]
    for h in HUDS:
        h['keys'] = [tuple(k) for k in h['keys']]
        if 'hp_keys' in h: h['hp_keys'] = [tuple(k) for k in h['hp_keys']]
    SFX = PLAN.get('sfx', []); NET = PLAN.get('net'); PLAN_PATH = path

def cached(key, fn):
    if key not in _cache: _cache[key] = fn()
    return _cache[key]

LAND_GENERIC = [(0, 0), (140, 0), (170, 60), (130, 120), (60, 150), (40, 230), (90, 320), (0, 320)]

def shadowed(sprite, off=7):
    w, h = sprite.size
    out = Image.new('RGBA', (w + off * SS, h + off * SS), (0, 0, 0, 0))
    sh = Image.new('RGBA', sprite.size, (0, 0, 0, 0))
    sh.putalpha(sprite.split()[3].point(lambda v: int(v * 0.35)))
    out.alpha_composite(sh, (off * SS, off * SS))
    out.alpha_composite(sprite, (0, 0))
    return out

def sprite_label(text, bg, fg, size, icon=None):
    f = F(size)
    tmp = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
    bb = tmp.multiline_textbbox((0, 0), text, font=f, align='center', spacing=6 * SS)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pad_x, pad_y = 38 * SS, 22 * SS
    iw = (size * 1.15 * SS + 18 * SS) if icon else 0
    w, h = int(tw + pad_x * 2 + iw), int(th + pad_y * 2)
    im = Image.new('RGBA', (w + 24 * SS, h + 24 * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, y0 = 8 * SS, 8 * SS
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=26 * SS, fill=bg, outline=INK, width=6 * SS)
    d.multiline_text((x0 + pad_x + iw - bb[0], y0 + pad_y - bb[1]), text, font=f, fill=fg, align='center', spacing=6 * SS)
    if icon:
        r = size * 0.58 * SS
        cx, cy = x0 + pad_x + r * 0.6 + 4 * SS, y0 + h / 2
        col = (225, 50, 50) if icon == 'x' else (60, 185, 90)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col, outline=INK, width=5 * SS)
        s = r * 0.42
        if icon == 'x':
            d.line([cx - s, cy - s, cx + s, cy + s], fill='white', width=int(r * 0.3))
            d.line([cx - s, cy + s, cx + s, cy - s], fill='white', width=int(r * 0.3))
        else:
            d.line([cx - s, cy, cx - s * 0.2, cy + s * 0.8, cx + s, cy - s * 0.7], fill='white', width=int(r * 0.3), joint='curve')
    return shadowed(im)

def sprite_bigtext(text, fill, size, stroke=9):
    f = F(size)
    tmp = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
    bb = tmp.multiline_textbbox((0, 0), text, font=f, align='center', stroke_width=stroke * SS, spacing=4 * SS)
    w, h = int(bb[2] - bb[0] + 40 * SS), int(bb[3] - bb[1] + 40 * SS)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.multiline_text((20 * SS - bb[0], 20 * SS - bb[1]), text, font=f, fill=fill, align='center',
                     stroke_width=stroke * SS, stroke_fill=INK, spacing=4 * SS)
    return shadowed(im, 6)

def sprite_calendar(word, num):
    w, h = 200 * SS, 230 * SS
    im = Image.new('RGBA', (w + 20 * SS, h + 20 * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, y0 = 8 * SS, 14 * SS
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h - 10 * SS], radius=22 * SS, fill=(252, 250, 244), outline=INK, width=6 * SS)
    d.rounded_rectangle([x0, y0, x0 + w, y0 + 70 * SS], radius=22 * SS, fill=(215, 50, 50), outline=INK, width=6 * SS)
    d.rectangle([x0 + 3 * SS, y0 + 40 * SS, x0 + w - 3 * SS, y0 + 68 * SS], fill=(215, 50, 50))
    d.line([x0 + 3 * SS, y0 + 70 * SS, x0 + w - 3 * SS, y0 + 70 * SS], fill=INK, width=5 * SS)
    f = F(40); bb = d.textbbox((0, 0), word, font=f)
    d.text((x0 + w / 2 - (bb[2] - bb[0]) / 2 - bb[0], y0 + 14 * SS - bb[1] + 4 * SS), word, font=f, fill='white')
    f = F(118 if len(str(num)) < 2 else 96); bb = d.textbbox((0, 0), str(num), font=f)
    d.text((x0 + w / 2 - (bb[2] - bb[0]) / 2 - bb[0], y0 + 84 * SS - bb[1]), str(num), font=f, fill=INK)
    for rx in (0.28, 0.72):
        d.rounded_rectangle([x0 + w * rx - 8 * SS, y0 - 12 * SS, x0 + w * rx + 8 * SS, y0 + 18 * SS], radius=8 * SS, fill=(235, 235, 235), outline=INK, width=4 * SS)
    return shadowed(im)

def sprite_stopwatch(angle):
    d_ = 240 * SS
    im = Image.new('RGBA', (d_ + 30 * SS, d_ + 50 * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = im.size[0] / 2, 40 * SS + d_ / 2 - 10 * SS
    R = d_ / 2 - 8 * SS
    d.rounded_rectangle([cx - 22 * SS, cy - R - 34 * SS, cx + 22 * SS, cy - R + 6 * SS], radius=8 * SS, fill=(225, 55, 55), outline=INK, width=5 * SS)
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(255, 205, 60), outline=INK, width=7 * SS)
    r2 = R * 0.78
    d.ellipse([cx - r2, cy - r2, cx + r2, cy + r2], fill=(255, 250, 235), outline=INK, width=4 * SS)
    for i in range(12):
        a = i * math.pi / 6
        d.line([cx + math.sin(a) * r2 * 0.82, cy - math.cos(a) * r2 * 0.82, cx + math.sin(a) * r2 * 0.95, cy - math.cos(a) * r2 * 0.95], fill=INK, width=4 * SS)
    a = math.radians(angle)
    d.line([cx, cy, cx + math.sin(a) * r2 * 0.75, cy - math.cos(a) * r2 * 0.75], fill=(215, 50, 50), width=7 * SS)
    d.ellipse([cx - 9 * SS, cy - 9 * SS, cx + 9 * SS, cy + 9 * SS], fill=INK)
    return shadowed(im)

def sprite_map(place='GULF OF MEXICO', preset='gulf'):
    w, h = 580 * SS, 430 * SS
    im = Image.new('RGBA', (w + 30 * SS, h + 30 * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, y0 = 10 * SS, 10 * SS
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=14 * SS, fill=(247, 240, 222), outline=INK, width=6 * SS)
    mx, my, mw, mh = x0 + 26 * SS, y0 + 26 * SS, w - 52 * SS, h - 110 * SS
    d.rectangle([mx, my, mx + mw, my + mh], fill=(150, 205, 238), outline=INK, width=4 * SS)
    def P(pts): return [(mx + px / 520 * mw, my + py / 320 * mh) for px, py in pts]
    land = LAND_GENERIC if preset != 'gulf' else [(0, 0), (520, 0), (520, 70), (470, 85), (415, 80), (395, 120), (385, 170), (400, 215), (372, 232), (350, 175), (335, 120), (300, 108), (262, 112), (225, 122), (185, 112), (140, 118), (100, 146), (80, 190), (92, 236), (130, 266), (170, 282), (210, 262), (250, 250), (290, 238), (325, 258), (360, 270), (350, 300), (300, 320), (0, 320)]
    d.polygon(P(land), fill=(112, 178, 98), outline=INK)
    d.line(P(land[3:-3]), fill=INK, width=4 * SS, joint='curve')
    if preset == 'gulf': d.ellipse([mx + 395 / 520 * mw, my + 255 / 320 * mh, mx + 440 / 520 * mw, my + 285 / 320 * mh], fill=(112, 178, 98), outline=INK, width=3 * SS)
    f = F(34, True); txt = place; bb = d.textbbox((0, 0), txt, font=f)
    d.text((x0 + w / 2 - (bb[2] - bb[0]) / 2 - bb[0], y0 + h - 70 * SS - bb[1]), txt, font=f, fill=INK)
    return shadowed(im)

def sprite_pin():
    im = Image.new('RGBA', (70 * SS, 100 * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = 35 * SS
    d.polygon([(cx - 22 * SS, 36 * SS), (cx + 22 * SS, 36 * SS), (cx, 94 * SS)], fill=(225, 50, 50), outline=INK)
    d.ellipse([cx - 27 * SS, 8 * SS, cx + 27 * SS, 62 * SS], fill=(225, 50, 50), outline=INK, width=5 * SS)
    d.ellipse([cx - 10 * SS, 26 * SS, cx + 10 * SS, 46 * SS], fill='white')
    return im

def sprite_gauge(val, label='BITE FORCE'):
    w, h = 460 * SS, 330 * SS
    im = Image.new('RGBA', (w + 30 * SS, h + 30 * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, y0 = 10 * SS, 10 * SS
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=28 * SS, fill=(252, 250, 244), outline=INK, width=6 * SS)
    cx, cy, R = x0 + w / 2, y0 + 235 * SS, 170 * SS
    for i in range(60):
        a0 = math.pi + i / 60 * math.pi; a1 = math.pi + (i + 1.2) / 60 * math.pi
        u = i / 59
        col = (70, 190, 100) if u < 0.5 else ((250, 200, 50) if u < 0.8 else (225, 55, 55))
        d.polygon([(cx + math.cos(a0) * R, cy + math.sin(a0) * R), (cx + math.cos(a1) * R, cy + math.sin(a1) * R),
                   (cx + math.cos(a1) * (R - 44 * SS), cy + math.sin(a1) * (R - 44 * SS)), (cx + math.cos(a0) * (R - 44 * SS), cy + math.sin(a0) * (R - 44 * SS))], fill=col)
    a = math.pi + val * math.pi
    d.line([cx, cy, cx + math.cos(a) * (R - 14 * SS), cy + math.sin(a) * (R - 14 * SS)], fill=INK, width=10 * SS)
    d.ellipse([cx - 16 * SS, cy - 16 * SS, cx + 16 * SS, cy + 16 * SS], fill=INK)
    f = F(42); bb = d.textbbox((0, 0), label, font=f)
    d.text((cx - (bb[2] - bb[0]) / 2 - bb[0], y0 + 22 * SS - bb[1]), label, font=f, fill=INK)
    if val > 0.95:
        f = F(44); bb = d.textbbox((0, 0), 'MAX!', font=f)
        d.text((cx - (bb[2] - bb[0]) / 2 - bb[0], y0 + 252 * SS - bb[1]), 'MAX!', font=f, fill=(215, 50, 50))
    return shadowed(im)

def sprite_scoreboard(left='DUNKLEOSTEUS', right='OCEAN', score='1 : 0'):
    w, h = 1120 * SS, 150 * SS
    im = Image.new('RGBA', (w + 24 * SS, h + 24 * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, y0 = 8 * SS, 8 * SS
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=30 * SS, fill=(24, 30, 36), outline=(250, 205, 60), width=6 * SS)
    for txt, cx, maxw in [(left, x0 + 250 * SS, 400 * SS), (right, x0 + w - 150 * SS, 280 * SS)]:
        fs = 40
        while True:   # shrink long names to fit their side of the board
            f = F(fs, True); bb = d.textbbox((0, 0), txt, font=f)
            if bb[2] - bb[0] <= maxw or fs <= 16: break
            fs -= 2
        d.text((cx - (bb[2] - bb[0]) / 2 - bb[0], y0 + h / 2 - (bb[3] - bb[1]) / 2 - bb[1]), txt, font=f, fill='white')
    d.rounded_rectangle([x0 + w / 2 - 105 * SS, y0 + 22 * SS, x0 + w / 2 + 105 * SS, y0 + h - 22 * SS], radius=18 * SS, fill=(10, 12, 14), outline=(60, 70, 80), width=3 * SS)
    f = F(76, True); txt = score; bb = d.textbbox((0, 0), txt, font=f)
    d.text((x0 + w / 2 - (bb[2] - bb[0]) / 2 - bb[0], y0 + h / 2 - (bb[3] - bb[1]) / 2 - bb[1]), txt, font=f, fill=(250, 205, 60))
    return shadowed(im)

def sprite_bubble(text, size=52):
    f = F(size)
    tmp = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
    bb = tmp.multiline_textbbox((0, 0), text, font=f, align='center')
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    w, h = int(tw + 80 * SS), int(th + 56 * SS)
    im = Image.new('RGBA', (w + 24 * SS, h + 90 * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, y0 = 8 * SS, 8 * SS
    tail = [(x0 + w * 0.2, y0 + h - 4 * SS), (x0 + w * 0.34, y0 + h - 4 * SS), (x0 + w * 0.16, y0 + h + 66 * SS)]
    d.polygon(tail, fill=INK)
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=34 * SS, fill='white', outline=INK, width=6 * SS)
    d.polygon([(tail[0][0] + 7 * SS, tail[0][1] - 5 * SS), (tail[1][0] - 7 * SS, tail[1][1] - 5 * SS), (tail[2][0] + 2 * SS, tail[2][1] - 12 * SS)], fill='white')
    d.multiline_text((x0 + 40 * SS - bb[0], y0 + 28 * SS - bb[1]), text, font=f, fill=INK, align='center')
    return shadowed(im)

def sprite_ruler(frac, length=980):
    L = int(length * SS * frac)
    im = Image.new('RGBA', (length * SS + 60 * SS, 90 * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if L < 4: return im
    x0, yy = 30 * SS, 45 * SS
    d.line([x0, yy, x0 + L, yy], fill=INK, width=14 * SS)
    d.line([x0, yy, x0 + L, yy], fill=(255, 205, 60), width=7 * SS)
    for xx in (x0, x0 + L):
        d.line([xx, yy - 26 * SS, xx, yy + 26 * SS], fill=INK, width=14 * SS)
        d.line([xx, yy - 24 * SS, xx, yy + 24 * SS], fill=(255, 205, 60), width=7 * SS)
    return im


def get_sprite(it, t):
    k = it['k']
    if k in X.SPRITE_KINDS: return X.get_sprite(it, t)
    if k in X.X2.SPRITE_KINDS: return X.X2.get_sprite(it, t)
    if k in FX.SPRITE_KINDS: return FX.get_sprite(it, t)
    if k == 'label': return cached(('l', it['text'], it['bg'], it['size'], it.get('icon')), lambda: sprite_label(it['text'], it['bg'], it['fg'], it['size'], it.get('icon')))
    if k == 'big': return cached(('b', it['text'], it['fill'], it['size']), lambda: sprite_bigtext(it['text'], it['fill'], it['size']))
    if k == 'cal': return cached(('c', it['word'], it['num']), lambda: sprite_calendar(it['word'], it['num']))
    if k == 'map': return cached(('map', it.get('place', 'GULF OF MEXICO'), it.get('preset', 'gulf')), lambda: sprite_map(it.get('place', 'GULF OF MEXICO'), it.get('preset', 'gulf')))
    if k == 'score': return cached(('score', it.get('left', META.get('hud_name', '')), it.get('right', 'OCEAN'), it.get('score', '1 : 0')), lambda: sprite_scoreboard(it.get('left', META.get('hud_name', '')), it.get('right', 'OCEAN'), it.get('score', '1 : 0')))
    if k == 'bubble': return cached(('bu', it['text']), lambda: sprite_bubble(it['text']))
    if k == 'watch': return sprite_stopwatch((t - it['t0']) * 300)
    if k == 'gauge':
        r0, r1 = it.get('ramp', [26.1, 29.4])
        v = smooth(clamp((t - r0) / max(r1 - r0, 1e-6))) * 0.97 if t < r1 else 1.0
        return sprite_gauge(v, it.get('label', 'BITE FORCE'))
    if k == 'ruler': return sprite_ruler(smooth((t - it['t0']) / 0.9))


def bg_one(key, t_local, dur, z0, z1, p0, p1):
    u = clamp(t_local / max(dur, 1e-6))
    z = z0 + (z1 - z0) * u
    px = p0 + (p1 - p0) * u
    cw, ch = 2400 / z, 1350 / z
    cx = 1200 + px * 2400
    x0 = int(clamp(cx - cw / 2, 0, 2400 - cw)); y0 = int((1350 - ch) / 2)
    crop = BGSRC[key][y0:y0 + int(ch), x0:x0 + int(cw)]
    return cv2.resize(crop, (W, H), interpolation=cv2.INTER_LINEAR)

def bg_frame(t):
    idx = 0
    for i, s in enumerate(BG):
        if s[0] <= t < s[1]: idx = i; break
        if s[0] <= t: idx = i   # gap or past the end: hold the last segment that has started
    s = BG[idx]
    fr = bg_one(s[2], t - s[0], s[1] - s[0], *s[3:])
    xf = BG_XF[idx]
    if idx > 0 and xf > 0 and t - s[0] < xf:
        p = BG[idx - 1]
        prev = bg_one(p[2], p[1] - p[0], p[1] - p[0], *p[3:])
        a = (t - s[0]) / xf
        fr = cv2.addWeighted(fr, a, prev, 1 - a, 0)
    d = lerp_keys(DARK, t)[0]
    if d > 0.001: fr = (fr.astype(np.float32) * (1 - d)).astype(np.uint8)
    return fr

# ---------------------------------------------------------------- compositing helpers
def paste(canvas, spr, cx, cy, scale=1.0, rot=0.0, alpha=1.0, ss=True):
    if scale <= 0.02 or alpha <= 0.01: return
    k = (1.0 / SS if ss else 1.0) * scale
    w, h = max(2, int(spr.size[0] * k)), max(2, int(spr.size[1] * k))
    im = spr.resize((w, h), Image.BILINEAR if (k > 0.5 or not ss) else Image.LANCZOS)
    if abs(rot) > 0.05: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 0.999:
        a = im.split()[3].point(lambda v: int(v * alpha)); im.putalpha(a)
    canvas.alpha_composite(im, (int(cx - im.size[0] / 2), int(cy - im.size[1] / 2))) if (cx - im.size[0] / 2 >= 0 and cy - im.size[1] / 2 >= 0 and cx + im.size[0] / 2 <= W and cy + im.size[1] / 2 <= H) else paste_clip(canvas, im, cx, cy)

def paste_clip(canvas, im, cx, cy):
    x, y = int(cx - im.size[0] / 2), int(cy - im.size[1] / 2)
    sx0, sy0 = max(0, -x), max(0, -y)
    sx1, sy1 = min(im.size[0], W - x), min(im.size[1], H - y)
    if sx1 <= sx0 or sy1 <= sy0: return
    canvas.alpha_composite(im.crop((sx0, sy0, sx1, sy1)), (x + sx0, y + sy0))

def pop_scale(t, t0, t1, stamp=False):
    a = back((t - t0) / (0.45 if stamp else 0.32), 3.2 if stamp else 2.2)
    if stamp: a = a * (1 + 0.5 * clamp(1 - (t - t0) / 0.18)) if t - t0 < 0.18 else a
    b = clamp((t1 - t) / 0.22)
    return a * b


def draw_net(canvas, t):
    if not NET: return
    t0, tset, tend = NET['t0'], NET['settle'], NET['end']
    if not (t0 <= t <= tend): return
    cxn = lerp_keys([(t0, NET.get('from_x', 2600)), (tset, NET.get('x', 900)), (tend + 0.1, NET.get('x', 900))], t)[0]
    sc = lerp_keys([(t0, 1.0), (tset, 1.05), (tset + 1.2, 1.2), (tend + 0.1, 1.2)], t)[0]
    cyn = NET.get('y', 600)
    Wn, Hn = 1500, 1100
    layer = np.zeros((Hn, Wn, 4), np.uint8)
    sp = 74
    for off in range(-Hn - Wn, Hn + Wn, sp):
        for sgn in (1, -1):
            pts = []
            for yy in range(0, Hn + 1, 40):
                xx = off + yy * sgn
                dx = 7 * math.sin(yy * 0.02 + t * 2.0 + off * 0.01)
                pts.append((int(xx + dx), yy))
            cv2.polylines(layer, [np.array(pts, np.int32)], False, (95, 165, 210, 235), 4, cv2.LINE_AA)
    mask = np.zeros((Hn, Wn), np.float32)
    cv2.ellipse(mask, (Wn // 2, Hn // 2), (640, 450), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
    rim = np.zeros((Hn, Wn, 4), np.uint8)
    cv2.ellipse(rim, (Wn // 2, Hn // 2), (640, 450), 0, 0, 360, (60, 110, 165, 255), 14, cv2.LINE_AA)
    layer[:, :, 3] = (layer[:, :, 3] * mask).astype(np.uint8)
    out = layer.copy()
    ra = rim[:, :, 3:4] / 255.0
    out[:, :, :3] = (layer[:, :, :3] * (1 - ra) + rim[:, :, :3] * ra).astype(np.uint8)
    out[:, :, 3] = np.maximum(layer[:, :, 3], rim[:, :, 3])
    im = Image.fromarray(out[:, :, [2, 1, 0, 3]], 'RGBA')
    if abs(sc - 1) > 0.01: im = im.resize((int(Wn * sc), int(Hn * sc)), Image.BILINEAR)
    paste_clip(canvas, im, cxn, cyn)

def hud_fight(t, seg):
    """Fight HUD: round label, fight timer MM:SS (keys = fight seconds) and the opponent's health bar (hp_keys 0..1)."""
    s = lerp_keys(seg['keys'], t)[0]
    hp = lerp_keys(seg.get('hp_keys', [(0, 1.0)]), t)[0]
    red = t >= seg.get('red_at', 1e9)
    w, h = 450 * SS, 128 * SS
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([4 * SS, 4 * SS, w - 4 * SS, h - 4 * SS], radius=22 * SS, fill=(14, 20, 18, 235), outline=(255, 90, 80) if red else (62, 98, 74), width=4 * SS)
    d.text((28 * SS, 14 * SS), seg['name'], font=F(22, True), fill=(255, 150, 140) if red else (150, 230, 170))
    cx, cy = 50 * SS, 80 * SS; col = (255, 90, 80) if red else (236, 240, 236)
    d.ellipse([cx - 19 * SS, cy - 19 * SS, cx + 19 * SS, cy + 19 * SS], outline=col, width=5 * SS)
    d.line([cx, cy, cx, cy - 12 * SS], fill=col, width=4 * SS); d.line([cx, cy, cx + 9 * SS, cy + 5 * SS], fill=col, width=4 * SS)
    mm, ss = int(s // 60), int(s % 60)
    d.text((80 * SS, 52 * SS), f'{mm:02d}:{ss:02d}', font=F(46, True), fill=col)
    x0, x1, y0, y1 = 252 * SS, 428 * SS, 82 * SS, 108 * SS
    d.text((x0, 52 * SS), seg.get('hp_label', 'T. REX HP'), font=F(18, True), fill=(200, 210, 200))
    d.rounded_rectangle([x0, y0, x1, y1], radius=8 * SS, fill=(50, 56, 54))
    hpc = (110, 220, 120) if hp > 0.6 else (255, 200, 60) if hp > 0.3 else (240, 80, 70)
    if hp > 0.01: d.rounded_rectangle([x0, y0, x0 + (x1 - x0) * min(hp, 1), y1], radius=8 * SS, fill=hpc)
    d.rounded_rectangle([x0, y0, x1, y1], radius=8 * SS, outline=(230, 230, 230), width=2 * SS)
    return im

def hud_era(t, seg):
    """Timeline HUD: a label (e.g. THIS TIMELINE), the year counting between keys (negative = BC) and a status line."""
    y = lerp_keys(seg['keys'], t)[0]
    status = ''
    for a, s in seg.get('status', []):
        if t >= a: status = s
    w, h = 450 * SS, 128 * SS
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([4 * SS, 4 * SS, w - 4 * SS, h - 4 * SS], radius=22 * SS, fill=(14, 18, 24, 235), outline=(80, 110, 150), width=4 * SS)
    d.text((28 * SS, 14 * SS), seg.get('name', 'THIS TIMELINE'), font=F(22, True), fill=(150, 200, 255))
    txt = f'{int(round(-y)):,} BC' if y < 0 else f'{int(round(y))} AD'
    d.text((28 * SS, 44 * SS), txt, font=F(44 if len(txt) < 13 else 38, True), fill=(240, 244, 248))
    d.text((28 * SS, 96 * SS), status, font=F(21, True), fill=(255, 205, 60))
    return im

def hud_sprite(t, seg):
    if seg.get('mode') == 'fight': return hud_fight(t, seg)
    if seg.get('mode') == 'era': return hud_era(t, seg)
    m = lerp_keys(seg['keys'], t)[0]
    d_, hh, mm = int(m // 1440), int((m % 1440) // 60), int(m % 60)
    red = t >= seg.get('red_at', 1e9)
    w, h = 450 * SS, 128 * SS
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([4 * SS, 4 * SS, w - 4 * SS, h - 4 * SS], radius=22 * SS, fill=(14, 20, 18, 235), outline=(255, 90, 80) if red else (62, 98, 74), width=4 * SS)
    d.text((28 * SS, 14 * SS), 'YOU  \u00b7  ' + seg['name'], font=F(22, True), fill=(255, 150, 140) if red else (150, 230, 170))
    cx, cy = 62 * SS, 78 * SS
    col = (255, 90, 80) if red else (236, 240, 236)
    d.ellipse([cx - 22 * SS, cy - 22 * SS, cx + 22 * SS, cy + 22 * SS], outline=col, width=5 * SS)
    d.line([cx, cy, cx, cy - 14 * SS], fill=col, width=4 * SS)
    d.line([cx, cy, cx + 10 * SS, cy + 6 * SS], fill=col, width=4 * SS)
    d.text((104 * SS, 48 * SS), f'{d_}D {hh:02d}:{mm:02d}', font=F(54, True), fill=(255, 100, 90) if red else (240, 244, 240))
    return im

def title_layer(t):
    end = META.get('title_end', 2.2)
    if t > end: return None
    a = clamp(t / 0.3) * clamp((end - 0.1 - t) / 0.5)
    if a <= 0.01: return None
    im = Image.new('RGBA', (W, 520), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for txt, sz, col, y in META.get('title_lines', []):
        f = ImageFont.truetype(POP, sz); bb = d.textbbox((0, 0), txt, font=f, stroke_width=8)
        d.text((W / 2 - (bb[2] - bb[0]) / 2 - bb[0], y - bb[1] - (bb[3] - bb[1]) / 2), txt, font=f, fill=tuple(col), stroke_width=8, stroke_fill=INK)
    if a < 0.999: im.putalpha(im.split()[3].point(lambda v: int(v * a)))
    return im

RNG = random.Random(7)
BUBBLES = [(RNG.random() * W, 40 + RNG.random() * 90, 5 + RNG.random() * 13, RNG.random() * 6.28, RNG.random() * 1000) for _ in range(16)]

def render_frame(t):
    bgr = bg_frame(t)
    canvas = Image.fromarray(bgr[:, :, ::-1]).convert('RGBA')
    if PAGES: X.draw_pages(canvas, t)
    b0, b1 = META.get('bubbles', [0, 0])
    if b0 <= t <= b1:
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        for x0, sp, r, ph, off in BUBBLES:
            y = H + 60 - ((sp * (t + off)) % (H + 140)); x = x0 + 22 * math.sin(t * 1.3 + ph)
            d.ellipse([x - r, y - r, x + r, y + r], outline=(255, 255, 255, 120), width=2)
        canvas.alpha_composite(ov)
    for tr in TRACKS:
        if not (tr['t0'] <= t <= tr['t1']): continue
        x, y, w, rot = lerp_keys(tr['keys'], t)
        amp, rate, ramp = tr.get('wob', [0, 1, 0])
        tg = tr.get('tangle')
        if tg and t > tg['t']: amp, rate, ramp = tg.get('amp', 26), tg.get('rate', 1.6), tg.get('rot', 7)
        y += amp * math.sin(2 * math.pi * rate * t + tr['t0'])
        iy, isc = FX.idle(tr, t); y += iy; w *= isc
        rot += ramp * math.sin(2 * math.pi * rate * t + tr['t0'] + 1.0)
        ck = X.pose_key(tr['c'], t)
        base = CUT[ck]
        if ck in VARS: base = VARS[ck][X.eye_state(tr, t)]
        w = max(8, w)
        spr = base.resize((int(w), int(w * base.size[1] / base.size[0])), Image.BILINEAR)
        spr = FX.thermal(spr, tr['thermal']) if tr.get('thermal') else FX.tint(spr, t, tr.get('tint', META.get('tint', 0.13)))
        if tr.get('swim'): spr = X.swim_warp(spr, t - tr['t0'], tr['swim'])
        if tr.get('feather'): spr = X.feather_edges(spr, tr['feather'])
        if abs(rot) > 0.05: spr = spr.rotate(rot, resample=Image.BICUBIC, expand=True)
        fi, fo = tr.get('fade_in', 0.2), tr.get('fade_out', 0.2)
        al = (clamp((t - tr['t0']) / fi) if fi > 0 else 1.0) * (clamp((tr['t1'] - t) / fo) if fo > 0 else 1.0)
        if al < 0.999: spr.putalpha(spr.split()[3].point(lambda v: int(v * al)))
        if tr.get('streaks') and -w * 0.4 < x < W + w * 0.4:
            ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
            for dy, ln in [(-60, 420), (-20, 520), (22, 460), (62, 380)]:
                sx = x + w * 0.45
                d.line([sx, y + dy, sx + ln, y + dy], fill=(255, 255, 255, 150), width=5)
            canvas.alpha_composite(ov)
        if tr.get('shadow'): FX.contact_shadow(canvas, x, y, spr.size[0], spr.size[1], tr.get('shadow_alpha', 0.35), fade=al)
        paste_clip(canvas, spr, x, y)
    draw_net(canvas, t)
    FX.draw_sensors(canvas, t)
    for dd in DASHES:
        if dd['t0'] <= t <= dd['t1']: X.draw_dash(canvas, dd, t)
    for it in ITEMS:
        if not (it['t0'] <= t <= it['t1']): continue
        spr = get_sprite(it, t)
        stamp = it.get('stamp', False)
        sc = 1.0 if it['k'] == 'ruler' else pop_scale(t, it['t0'], it['t1'], stamp)
        if it['k'] == 'ruler': sc = clamp((it['t1'] - t) / 0.2)
        bob = 5 * math.sin(2.2 * t + it['t0'])
        rot = it.get('rot', 0) + (8 * (1 - clamp((t - it['t0']) / 0.4)) * math.sin(14 * (t - it['t0'])))
        shake = 0
        sh = it.get('shake')
        if it['k'] == 'gauge' and sh and sh[0] <= t < sh[1]: shake = 8 * math.sin(60 * t)
        ix, iy = FX.follow_xy(it, t) if it.get('follow') else (it['x'], it['y'])
        paste(canvas, spr, ix + shake, iy + bob, sc, rot)
        if it['k'] == 'map':
            pu = clamp((t - it['t0'] - 0.5) / 0.5)
            if pu > 0:
                py = it['y'] - 60 - 140 * (1 - back(pu, 1.6))
                paste(canvas, cached('pin', sprite_pin), it['x'] - 40, py, clamp((it['t1'] - t) / 0.2), 0)
    for seg in HUDS:
        h0, h1 = seg['in'], seg['out']
        if h0 <= t <= h1 + 0.4:
            sl = smooth((t - h0) / 0.5) * (1 - smooth((t - h1) / 0.3))
            v5 = seg.get('mode') not in ('fight', 'era', 'classic')
            paste(canvas, FX.hud_v5(t, seg) if v5 else hud_sprite(t, seg), 1665, 95 + (FX.hud_offset_y(seg) if v5 else 0) - 190 * (1 - sl), 1.0, 0, ss=True)
    tl = title_layer(t)
    if tl: canvas.alpha_composite(tl, (0, 270))
    fr = np.array(canvas.convert('RGB'))
    if SHAKES: fr = X.apply_shake(fr, t, SHAKES)
    f = clamp(t / 0.3) * clamp((DUR - t) / 0.7)
    if f < 0.999: fr = (fr.astype(np.float32) * f).astype(np.uint8)
    return fr[:, :, ::-1]

# ---------------------------------------------------------------- audio
SR = 44100
def env_decay(n, k): return np.exp(-np.arange(n) / SR * k)
def mk_pop(f0=480, f1=1000, dur=0.09, amp=0.5):
    n = int(SR * dur); t = np.arange(n) / SR
    f = f0 * (f1 / f0) ** (t / dur)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return amp * np.sin(ph) * env_decay(n, 42) * np.minimum(1, t / 0.004)
def mk_bloop(dur=0.5):
    n = int(SR * dur); t = np.arange(n) / SR
    ph = 2 * np.pi * np.cumsum(260 * (0.45 ** (t / dur))) / SR
    return 0.5 * np.sin(ph) * env_decay(n, 7)
def mk_thud(f=70, dur=0.4, amp=0.7):
    n = int(SR * dur); t = np.arange(n) / SR
    ph = 2 * np.pi * np.cumsum(f * (1 + 1.5 * np.exp(-t * 30))) / SR
    return amp * np.sin(ph) * env_decay(n, 9)
def mk_ding(dur=0.8, f=880):
    n = int(SR * dur); t = np.arange(n) / SR
    return 0.3 * (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.76 * t)) * env_decay(n, 5)
def mk_boop():
    a = mk_pop(360, 330, 0.16, 0.45); b = mk_pop(280, 230, 0.2, 0.45)
    out = np.zeros(int(SR * 0.4)); out[:len(a)] += a; out[int(SR * 0.14):int(SR * 0.14) + len(b)] += b
    return out
def mk_blips(seed=3):
    r = np.random.RandomState(seed); out = np.zeros(int(SR * 0.7))
    for i in range(7):
        p = mk_pop(r.uniform(500, 800), r.uniform(1000, 1700), 0.05, 0.28)
        s = int(SR * (i * 0.07 + r.uniform(0, 0.03))); out[s:s + len(p)] += p
    return out


# ---- real sound effects (Mixkit WAVs in ../sfx or meta.sfx_dir); falls back to the synthesized ones when missing
_SAMP = {}
def sfx_dir():
    d = META.get('sfx_dir')
    cands = [d if (d and os.path.isabs(d)) else None, os.path.join(os.path.dirname(os.path.abspath(PLAN_PATH)), d) if d else None,
             os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'sfx')]
    for c in cands:
        if c and os.path.isdir(c): return c
    return None
def load_samp(name, dur=None, start=0.0, peak=0.8):
    """Mono float32 sample trimmed to [start, start+dur], 15 ms fade-out, peak-normalized so all files sit at similar loudness."""
    key = (name, dur, start)
    if key in _SAMP: return _SAMP[key]
    d = sfx_dir(); fn = os.path.join(d, name if name.endswith('.wav') else name + '.wav') if d else None
    if not fn or not os.path.exists(fn): _SAMP[key] = None; return None
    import scipy.io.wavfile as wf
    sr, a = wf.read(fn)
    a = a.astype(np.float32) / (32768.0 if a.dtype == np.int16 else 1.0)
    if a.ndim > 1: a = a.mean(1)
    a = a[int(start * sr):int((start + dur) * sr)] if dur else a[int(start * sr):]
    m = np.abs(a).max()
    if m > 1e-6: a = a / m * peak
    nf = min(len(a), int(0.015 * sr))
    if nf > 0: a[-nf:] *= np.linspace(1, 0, nf)
    _SAMP[key] = a.astype(np.float32); return _SAMP[key]
# synthesized kind -> (wav name, max seconds, gain)
REAL_MAP = {'pop': ('pop_soft', 0.45, 0.8), 'label': ('label_click', None, 0.9), 'bloop': ('bubble', 0.7, 0.8), 'blips': ('bubbles', None, 0.8),
            'thud': ('thud', 0.7, 1.0), 'ding': ('ding_service', None, 0.8), 'boop': ('neg_tap', 0.6, 0.8), 'stamp': ('stamp', None, 1.0)}


# ---- background music: sections per environment, RMS-matched, crossfaded, situation keys (dB), auto-ducked under the voice
def build_music(N, vo_mono):
    M = PLAN.get('music')
    if not M: return None
    import scipy.io.wavfile as wf
    base = os.path.dirname(os.path.abspath(PLAN_PATH))
    mdir = M.get('dir', '../music'); mdir = mdir if os.path.isabs(mdir) else os.path.join(base, mdir)
    xf = M.get('xfade', 1.5)
    # level_db is relative to the voice: measure the voiceover's RMS while speaking (20 ms windows above the gate)
    w = 882; fr = vo_mono[:len(vo_mono) // w * w].reshape(-1, w); r = np.sqrt((fr ** 2).mean(1))
    vo_rms = float(np.sqrt(np.mean(r[r > M.get('duck_threshold', 0.02)] ** 2))) if (r > M.get('duck_threshold', 0.02)).any() else 0.1
    target = vo_rms * 10 ** (M.get('level_db', -14) / 20)
    bed = np.zeros(N, np.float32); cache = {}
    for sec in M['sections']:
        fn = os.path.join(mdir, sec['file'] if sec['file'].endswith('.wav') else sec['file'] + '.wav')
        if fn not in cache:
            sr, a = wf.read(fn); a = a.astype(np.float32) / 32768.0
            cache[fn] = a.mean(1) if a.ndim > 1 else a
        tr = cache[fn][int(sec.get('start', 0) * SR):]
        i0 = int(max(0, sec['t0'] - xf / 2) * SR); i1 = min(N, int((sec['t1'] + xf / 2) * SR)); n = i1 - i0
        if n <= 0: continue
        reps = int(np.ceil(n / max(len(tr), 1)))
        seg = np.tile(tr, reps)[:n].copy()
        loud = seg[np.abs(seg) > 1e-4]
        rms = np.sqrt(np.mean(loud ** 2)) if len(loud) else 1.0
        seg *= target / max(rms, 1e-6) * 10 ** (sec.get('gain_db', 0) / 20)
        nf = min(int(xf * SR), n // 2)
        if nf > 0 and sec['t0'] > 0.01: seg[:nf] *= np.linspace(0, 1, nf)
        nfo = min(int(sec.get('fade_out', xf) * SR), n // 2)
        if nfo > 0: seg[-nfo:] *= np.linspace(1, 0, nfo)
        bed[i0:i1] += seg
    # situation automation: [[t, dB], ...] linear in dB
    keys = M.get('keys', [[0, 0]])
    tt = np.arange(N) / SR
    db = np.interp(tt, [k[0] for k in keys], [k[1] for k in keys])
    # ducking: VO envelope -> smoothed gate with attack/release
    hop = 441; env = np.sqrt(np.convolve(vo_mono ** 2, np.ones(hop) / hop, mode='same'))[::hop]
    gate = (env > M.get('duck_threshold', 0.02)).astype(np.float32)
    att, rel = np.exp(-1 / (M.get('attack', 0.06) * SR / hop)), np.exp(-1 / (M.get('release', 0.45) * SR / hop))
    sm = np.zeros_like(gate); g = 0.0
    for i, v in enumerate(gate):
        g = att * g + (1 - att) * v if v > g else rel * g + (1 - rel) * v; sm[i] = g
    duck = np.interp(tt, np.arange(len(sm)) * hop / SR, sm) * M.get('duck_db', -7)
    return bed * 10 ** ((db + duck) / 20)

def build_audio(out_path):
    vo_wav = os.path.join(WORK, 'vo.wav')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', META['voiceover'], '-ac', '2', '-ar', str(SR), vo_wav], check=True)
    import scipy.io.wavfile as wf
    sr, vo = wf.read(vo_wav)
    vo = vo.astype(np.float32) / 32768.0
    N = int(DUR * SR)
    if len(vo) < N: vo = np.vstack([vo, np.zeros((N - len(vo), 2), np.float32)])
    vo = vo[:N]
    sfx = np.zeros(N, np.float32)
    def put(t, s, g=1.0):
        i = int(t * SR)
        if i >= N: return
        s = s[:max(0, N - i)]; sfx[i:i + len(s)] += s * g
    real = META.get('sfx_real', True) and sfx_dir() is not None
    def put_kind(t, kind, g=1.0, e=None):
        e = e or {}
        if real and kind in REAL_MAP:
            nm, mx, gg = REAL_MAP[kind]; smp = load_samp(nm, e.get('dur', mx))
            if smp is not None: put(t, smp, g * gg); return
        if kind == 'pop': put(t, mk_pop(e.get('f0', 700), e.get('f1', 1100), e.get('dur', 0.12), e.get('amp', 0.4)), g)
        elif kind == 'bloop': put(t, mk_bloop(), g)
        elif kind == 'blips': put(t, mk_blips(), g)
        elif kind == 'thud': put(t, mk_thud(e.get('f', 70), e.get('dur', 0.4), e.get('amp', 0.7)), g)
        elif kind == 'ding': put(t, mk_ding(), g)
        elif kind == 'boop': put(t, mk_boop(), g)
    if META.get('auto_pops', True):
        for it in ITEMS:
            if it.get('nopop'): continue
            big = it['k'] in ('label', 'cal', 'big')
            if it.get('sfx'):   # per-item override: "sfx": "camera", optional "sfx_dur", "sfx_gain"
                smp = load_samp(it['sfx'], it.get('sfx_dur'))
                if smp is not None: put(it['t0'], smp, it.get('sfx_gain', 1.0))
            elif it.get('ding'): put_kind(it['t0'], 'ding', 0.8)
            elif it['k'] == 'big' and it.get('stamp'):
                if real: put_kind(it['t0'], 'stamp', 0.9)
            elif real: put_kind(it['t0'], 'label' if big else 'pop', 0.8 if big else 0.9)
            else: put(it['t0'], mk_pop(), 0.55 if big else 0.7)
            if it.get('icon') == 'x': put_kind(it['t0'] + 0.3, 'boop', 0.5)
    for e in SFX:
        k, t, g = e['kind'], e['t'], e.get('gain', 1.0)
        if k == 'file':   # {"kind":"file","file":"stamp","t":12.3,"gain":0.8,"dur":0.6,"start":0}
            smp = load_samp(e['file'], e.get('dur'), e.get('start', 0.0))
            if smp is None: print('WARN sfx file missing:', e['file']); continue
            put(t, smp, g)
        else: put_kind(t, k, g, e)
    rng = np.random.RandomState(1)
    amb = np.cumsum(rng.randn(N)).astype(np.float32); amb -= np.convolve(amb, np.ones(2000) / 2000, mode='same')
    amb /= (np.abs(amb).max() + 1e-6)
    amb *= META.get('ambience', 0.035) * np.minimum(1, np.arange(N) / (SR * 1.5)) * np.minimum(1, (N - np.arange(N)) / (SR * 1.5))
    sfx_m = np.clip(sfx * META.get('sfx_gain', 0.45), -1, 1) + amb
    mus = build_music(N, vo.mean(1))
    if mus is not None: sfx_m = sfx_m + mus
    mix = vo + sfx_m[:, None]
    pk = np.abs(mix).max()
    if pk > 0.98: mix = mix / pk * 0.98
    wf.write(out_path, SR, (mix * 32767).astype(np.int16))

def render_video(out, resume=False):
    """Render in chunks (default 20 s) so long videos survive interruptions; `resume` keeps finished chunks."""
    import shutil
    chunk = max(1, int(float(os.environ.get('SEV_CHUNK', 20)) * FPS))
    cdir = os.path.join(WORK, 'chunks')
    if not resume and os.path.isdir(cdir): shutil.rmtree(cdir)
    os.makedirs(cdir, exist_ok=True)
    files = []
    for ci, start in enumerate(range(0, NF, chunk)):
        end = min(NF, start + chunk)
        fn = os.path.join(cdir, f'c_{ci:03d}.mp4'); files.append(fn)
        if resume and os.path.exists(fn + '.ok'): continue
        p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-g', '30', fn], stdin=subprocess.PIPE)
        for i in range(start, end):
            p.stdin.write(np.ascontiguousarray(render_frame(i / FPS)).tobytes())
            if i % 60 == 0: print('frame', i, '/', NF, flush=True)
        p.stdin.close(); p.wait()
        if p.returncode != 0: raise SystemExit('ffmpeg failed on chunk %d' % ci)
        open(fn + '.ok', 'w').write('1')
    lst = os.path.join(cdir, 'list.txt')
    open(lst, 'w').write(''.join(f"file '{f}'\n" for f in files))
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', out], check=True)
    print('done', flush=True)

def mux(video, audio_wav, out):
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', video, '-i', audio_wav, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out], check=True)

if __name__ == '__main__':
    if len(sys.argv) < 3: print(__doc__); sys.exit(1)
    load_plan(sys.argv[1]); mode = sys.argv[2]
    vid = os.path.join(WORK, 'video_only.mp4'); mix_ = os.path.join(WORK, 'mix.wav')
    if mode == 'frames':
        os.makedirs(os.path.join(WORK, 'test'), exist_ok=True)
        for t in map(float, sys.argv[3:]):
            Image.fromarray(render_frame(t)[:, :, ::-1]).save(os.path.join(WORK, 'test', f'f_{t:06.2f}.png'))
    elif mode == 'audio': build_audio(mix_)
    elif mode == 'render': render_video(vid)
    elif mode == 'resume': render_video(vid, resume=True)
    elif mode == 'mux': mux(vid, mix_, sys.argv[3])
    elif mode == 'all':
        build_audio(mix_); render_video(vid); mux(vid, mix_, sys.argv[3])
