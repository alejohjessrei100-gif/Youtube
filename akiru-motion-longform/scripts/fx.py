"""v5 visual upgrade (Dec 2026) for render.py.

  * Compositing: contact shadows under grounded cutouts (track "shadow": true), a 10-15% ambient colour match
    toward the current background (meta "tint", default 0.13; track "tint": 0 turns it off), idle micro-motion
    for cutouts that would otherwise stand still. Green despill lives in render.key_green.
  * Sensor POV overlays (plan "sensors": [{kind, t0, t1, ...}]): drone_hud, trailcam_hud, dashcam_hud, sonar_hud,
    phone_cam. They are drawn over the creatures and under the stickers.
  * Reactive survival clock (default HUD): YOU · NAME pill, monospace clock, pulsing status dot with the states
    SURVIVING / CATCH / STOPPED, and a RECORD TO BEAT micro-pill that flashes NEW RECORD! when it is passed.
  * Item kinds "you" (red circle + arrow + YOU label, can follow a track) and "tag" (tilted bold rectangle card).
  * Page mode "darkmap": the dark dig-site map transition (pin drop, dashed route, typed GPS readout).
See references/plan_format.md, section "v5 features".
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

R = None
W, H = 1920, 1080
INK = (22, 22, 28)
GREEN, AMBER, RED, GOLD = (90, 225, 125), (255, 178, 40), (255, 72, 60), (255, 204, 48)
SPRITE_KINDS = ('you', 'tag')
SENSORS = ('drone_hud', 'trailcam_hud', 'dashcam_hud', 'sonar_hud', 'phone_cam')
_c = {}


def init(r):
    global R
    R = r


def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def smooth(u): u = clamp(u); return u * u * (3 - 2 * u)
def cached(k, fn):
    if k not in _c: _c[k] = fn()
    return _c[k]
def FP(sz): return cached(('fp', sz), lambda: ImageFont.truetype(R.POP, int(sz)))
def FM(sz): return cached(('fm', sz), lambda: ImageFont.truetype(R.MONO, int(sz)))


# ================================================================ compositing polish
def bg_key_at(t):
    k = None
    for s in R.BG:
        if s[0] <= t: k = s[2]
    return k


def bg_gain(key):
    """Per-channel gain that pushes a cutout toward the background's ambient colour (cool snow, warm sunset)."""
    def f():
        a = R.BGSRC[key][::8, ::8].reshape(-1, 3).astype(np.float32).mean(0)[::-1]   # BGR -> RGB
        g = a / max(1.0, a.mean())
        return np.clip(1 + (g - 1) * 1.6, 0.7, 1.4).astype(np.float32)
    return cached(('gain', key), f)


def tint(spr, t, amt):
    if amt <= 0.001: return spr
    key = bg_key_at(t)
    if key is None: return spr
    g = bg_gain(key)
    a = np.asarray(spr).astype(np.float32)
    rgb = a[..., :3]
    a[..., :3] = rgb * (1 - amt) + np.clip(rgb * g, 0, 255) * amt
    return Image.fromarray(a.astype(np.uint8), 'RGBA')


def thermal(spr, mode):
    """Thermal-camera look for a cutout: 'cold' = dark grey shape, 'hot' = glowing white shape."""
    a = np.asarray(spr).astype(np.float32)
    g = a[..., :3] @ np.array([0.30, 0.59, 0.11], np.float32)
    g = g * 0.32 + 18 if mode == 'cold' else 255 - (255 - g) * 0.22
    a[..., :3] = np.clip(g, 0, 255)[..., None]
    return Image.fromarray(a.astype(np.uint8), 'RGBA')


def contact_shadow(canvas, x, y, w, h, alpha=0.35, spread=0.74, fade=1.0):
    ew, eh = max(20, int(w * spread)), max(8, int(w * 0.075))
    a = alpha * fade
    if a < 0.01: return
    def mk():
        pad = int(eh * 1.6) + 6
        m = Image.new('L', (ew + 2 * pad, eh + 2 * pad), 0)
        ImageDraw.Draw(m).ellipse([pad, pad, pad + ew, pad + eh], fill=255)
        return m.filter(ImageFilter.GaussianBlur(eh * 0.55))
    m = cached(('sh', ew // 4, eh // 2), mk)
    lay = Image.new('RGBA', m.size, (0, 0, 0, 0))
    lay.putalpha(m.point(lambda v: int(v * a)))
    R.paste_clip(canvas, lay, x, y + h / 2 - h * 0.025)


def idle(tr, t):
    """Gentle bob/breath for cutouts whose keys do not move (3-5 s motion rule)."""
    ks = tr['keys']
    if tr.get('wob') or tr.get('idle') is False: return 0.0, 1.0
    if any(abs(k[1] - ks[0][1]) > 2 or abs(k[2] - ks[0][2]) > 2 or abs(k[3] - ks[0][3]) > 2 for k in ks): return 0.0, 1.0
    ph = tr['t0'] * 1.7
    return 3.0 * math.sin(2 * math.pi * 0.45 * t + ph), 1.0 + 0.012 * math.sin(2 * math.pi * 0.3 * t + ph)


# ================================================================ sensor POV overlays
def _fmt_clock(sec):
    sec = int(sec) % 86400
    return f'{sec // 3600:02d}:{sec % 3600 // 60:02d}:{sec % 60:02d}'


def _gps(lat, lon):
    return f"{abs(lat):.5f}°{'N' if lat >= 0 else 'S'}  {abs(lon):.5f}°{'W' if lon < 0 else 'E'}"


def _txt(d, xy, s, f, fill, anchor='la', stroke=2):
    d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0, 200))


def _vignette(strength):
    def mk():
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
        return (1 - strength * np.clip(r - 0.45, 0, 1) ** 1.5).astype(np.float32)[..., None]
    return cached(('vig', strength), mk)


def _noise(i):
    def mk():
        rng = np.random.default_rng(11)
        return [np.repeat(np.repeat(rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32), 2, 0), 2, 1)[..., None] for _ in range(4)]
    return cached('noise', mk)[i % 4]


def _grade(canvas, fn):
    a = np.asarray(canvas.convert('RGB')).astype(np.float32)
    canvas.paste(Image.fromarray(np.clip(fn(a), 0, 255).astype(np.uint8)).convert('RGBA'))


def _brackets(d, m=70, arm=90, w=5, col=(255, 255, 255, 230)):
    for (x, y, sx, sy) in [(m, m, 1, 1), (W - m, m, -1, 1), (m, H - m, 1, -1), (W - m, H - m, -1, -1)]:
        d.line([(x, y), (x + sx * arm, y)], fill=col, width=w)
        d.line([(x, y), (x, y + sy * arm)], fill=col, width=w)


def _pill(d, x, y, text, fill, fg=(255, 255, 255), size=26, dot=None):
    f = FP(size)
    bb = d.textbbox((0, 0), text, font=f)
    tw, th = bb[2] - bb[0], size
    pad = 16
    off = 26 if dot else 0
    d.rounded_rectangle([x, y, x + tw + 2 * pad + off, y + th + 18], radius=(th + 18) // 2, fill=fill)
    if dot: d.ellipse([x + pad, y + (th + 18) / 2 - 7, x + pad + 14, y + (th + 18) / 2 + 7], fill=dot)
    d.text((x + pad + off - bb[0], y + 9 - bb[1] + (th - (bb[3] - bb[1])) / 2), text, font=f, fill=fg)
    return x + tw + 2 * pad + off


def drone_hud(canvas, s, t, lt, fade):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    _brackets(d)
    blink = (int(lt * 2) % 2) == 0
    _pill(d, 100, 95, s.get('tag', 'LIVE · POLICE'), (210, 30, 40, 235), dot=(255, 255, 255) if blink else (255, 150, 150))
    alt = s.get('alt', 120) + 1.5 * math.sin(lt * 0.9)
    _txt(d, (W / 2, 104), f"ALT {alt:5.1f} M   HDG {int(s.get('hdg', 312) + 2 * math.sin(lt * 0.4)):03d}°", FM(28), (255, 255, 255, 235), 'ma')
    lat, lon = s.get('lat', 33.6), s.get('lon', -99.2)
    _txt(d, (100, H - 120), _gps(lat + 0.00002 * lt, lon + 0.00003 * lt), FM(28), (255, 255, 255, 235))
    _txt(d, (100, H - 165), s.get('cam', 'CAM 1 · ' + ('THERMAL' if s.get('thermal') else 'EO')), FM(24), (255, 230, 120, 235))
    _txt(d, (W - 100, H - 120), s.get('zoom', '3x'), FP(44), (255, 255, 255, 240), 'rs')
    cx, cy = s.get('cx', W / 2), s.get('cy', H / 2)
    c = (255, 255, 255, 220)
    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        d.line([(cx + dx * 26, cy + dy * 26), (cx + dx * 80, cy + dy * 80)], fill=c, width=3)
    d.rectangle([cx - 10, cy - 10, cx + 10, cy + 10], outline=c, width=2)
    for i in range(-3, 4):                                   # pitch ladder on the left edge
        yy = H / 2 + i * 55 + (lt * 12) % 55
        d.line([(160, yy), (190 if i % 2 else 205, yy)], fill=(255, 255, 255, 150), width=2)
    if fade < 0.999: lay.putalpha(lay.split()[3].point(lambda v: int(v * fade)))
    canvas.alpha_composite(lay)


def trailcam_hud(canvas, s, t, lt, fade):
    fi = int(t * 30)
    def g(a):
        L = a @ np.array([0.30, 0.59, 0.11], np.float32)
        L = L[..., None] * _vignette(0.85) + _noise(fi) * 9
        nv = np.concatenate([L * 0.42, L * 1.08 + 8, L * 0.50], 2)
        return a * (1 - fade) + nv * fade
    _grade(canvas, g)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rectangle([0, H - 70, W, H], fill=(0, 0, 0, 170))
    if (int(lt * 1.6) % 2) == 0:
        d.ellipse([60, 52, 88, 80], fill=(235, 30, 30, 255))
    _txt(d, (100, 48), 'REC', FP(32), (255, 255, 255, 240))
    clock = s.get('clock', 2 * 3600 + 13 * 60) + lt
    _txt(d, (40, H - 54), s.get('label', 'TRAILCAM 04'), FM(30), (235, 235, 235, 240), stroke=0)
    _txt(d, (W / 2, H - 54), s.get('temp', '61°F'), FM(30), (235, 235, 235, 240), 'ma', stroke=0)
    _txt(d, (W - 40, H - 54), f"{s.get('date', '2026-03-14')}  {_fmt_clock(clock)}", FM(30), (235, 235, 235, 240), 'ra', stroke=0)
    if fade < 0.999: lay.putalpha(lay.split()[3].point(lambda v: int(v * fade)))
    canvas.alpha_composite(lay)


def dashcam_hud(canvas, s, t, lt, fade):
    v = _vignette(0.55)
    _grade(canvas, lambda a: a * (1 - fade + fade * v) * (1 + 0.04 * fade))
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    clock = s.get('clock', 11 * 3600 + 4 * 60) + lt
    _txt(d, (60, H - 80), f"{s.get('date', '2026/10/02')} {_fmt_clock(clock)}", FM(34), (255, 255, 255, 240), stroke=3)
    sp = R.lerp_keys([tuple(k) for k in s['speed']], t)[0] if s.get('speed') else 72
    _txt(d, (W - 60, H - 80), f'{int(round(sp)):3d} KM/H', FM(34), (255, 255, 255, 240), 'ra', stroke=3)
    _txt(d, (60, 60), s.get('label', 'FRONT CAM  ● REC'), FM(26), (255, 255, 255, 220), stroke=3)
    if s.get('gps'): _txt(d, (W / 2, H - 80), s['gps'], FM(26), (255, 255, 255, 210), 'ma', stroke=3)
    if fade < 0.999: lay.putalpha(lay.split()[3].point(lambda v: int(v * fade)))
    canvas.alpha_composite(lay)


def sonar_hud(canvas, s, t, lt, fade):
    tealg = np.array([0.80, 1.02, 1.15], np.float32)
    _grade(canvas, lambda a: a * (1 - 0.35 * fade) + np.clip(a * tealg, 0, 255) * 0.35 * fade)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    c = (120, 255, 230, 235)
    dep = R.lerp_keys([tuple(k) for k in s['depth']], t)[0] if s.get('depth') else 380
    rows = [f'DEPTH  {dep:6.1f} M', f"TEMP   {s.get('temp', 6.8):6.1f} °C", f"HDG    {int(s.get('hdg', 274) + 3 * math.sin(lt * 0.5)):6d} °",
            f"SPEED  {s.get('kn', 2.4) + 0.2 * math.sin(lt):6.1f} KN"]
    d.rounded_rectangle([70, 70, 470, 70 + 46 * len(rows) + 30], radius=14, fill=(0, 20, 30, 150), outline=c, width=2)
    for i, r in enumerate(rows): _txt(d, (95, 88 + i * 46), r, FM(30), c, stroke=0)
    cx, cy, rr = 230, H - 230, 150                             # mini sonar scope with a sweeping beam
    d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(0, 25, 30, 150), outline=c, width=2)
    for k in (0.33, 0.66): d.ellipse([cx - rr * k, cy - rr * k, cx + rr * k, cy + rr * k], outline=(120, 255, 230, 110), width=1)
    ang = lt * 2.2
    for j in range(16):
        a2 = ang - j * 0.05
        d.line([(cx, cy), (cx + rr * math.cos(a2), cy + rr * math.sin(a2))], fill=(120, 255, 230, int(150 * (1 - j / 16))), width=3)
    rng = random.Random(int(s['t0'] * 10))
    for _ in range(s.get('blips', 3)):
        ba, bd = rng.random() * 6.28, 0.3 + rng.random() * 0.6
        lit = clamp(1 - ((ang - ba) % 6.283) / 2.5)
        if lit > 0: d.ellipse([cx + rr * bd * math.cos(ba) - 6, cy + rr * bd * math.sin(ba) - 6, cx + rr * bd * math.cos(ba) + 6, cy + rr * bd * math.sin(ba) + 6], fill=(255, 230, 120, int(255 * lit)))
    for i in range(-6, 7):                                    # bearing tape
        x = W / 2 + i * 70 - (lt * 20) % 70
        d.line([(x, 70), (x, 90 if i % 2 else 100)], fill=c, width=2)
    d.polygon([(W / 2 - 10, 112), (W / 2 + 10, 112), (W / 2, 100)], fill=c)
    _txt(d, (W / 2, H - 70), s.get('label', 'SONAR · PASSIVE'), FM(26), c, 'ma', stroke=0)
    if fade < 0.999: lay.putalpha(lay.split()[3].point(lambda v: int(v * fade)))
    canvas.alpha_composite(lay)


def phone_cam(canvas, s, t, lt, fade):
    ph_h = 960; ph_w = int(ph_h * 9 / 16)
    src_w = int(H * 9 / 16)
    sx = int(clamp(s.get('cx', W / 2) - src_w / 2, 0, W - src_w))
    shot = canvas.crop((sx, 0, sx + src_w, H)).resize((ph_w, ph_h), Image.BILINEAR)
    back = canvas.convert('RGB').resize((W // 8, H // 8), Image.BILINEAR).filter(ImageFilter.GaussianBlur(4)).resize((W, H), Image.BILINEAR)
    back = Image.eval(back, lambda v: int(v * 0.45)).convert('RGBA')
    shot = shot.convert('RGBA')
    sd = ImageDraw.Draw(shot)
    if (int(lt * 1.6) % 2) == 0: sd.ellipse([ph_w / 2 - 70, 40, ph_w / 2 - 50, 60], fill=(235, 30, 30, 255))
    _txt(sd, (ph_w / 2 - 40, 34), _fmt_clock(lt)[3:], FM(28), (255, 255, 255, 240))
    sd.ellipse([ph_w / 2 - 38, ph_h - 120, ph_w / 2 + 38, ph_h - 44], outline=(255, 255, 255, 230), width=6)
    sd.ellipse([ph_w / 2 - 28, ph_h - 110, ph_w / 2 + 28, ph_h - 54], fill=(235, 40, 40, 255))
    if s.get('label'): _txt(sd, (ph_w / 2, 90), s['label'], FP(26), (255, 255, 255, 240), 'ma')
    bez = 20
    frame = Image.new('RGBA', (ph_w + 2 * bez, ph_h + 2 * bez), (0, 0, 0, 0))
    fd = ImageDraw.Draw(frame)
    fd.rounded_rectangle([0, 0, frame.size[0] - 1, frame.size[1] - 1], radius=64, fill=(16, 16, 20, 255), outline=(70, 70, 78, 255), width=3)
    m = Image.new('L', shot.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, ph_w - 1, ph_h - 1], radius=48, fill=255)
    frame.paste(shot, (bez, bez), m)
    fd.rounded_rectangle([frame.size[0] / 2 - 60, bez + 10, frame.size[0] / 2 + 60, bez + 38], radius=14, fill=(10, 10, 12, 255))
    rot = 0.9 * math.sin(lt * 1.3) + 0.4 * math.sin(lt * 3.1)
    fr = frame.rotate(rot, resample=Image.BICUBIC, expand=True)
    ox = 7 * math.sin(lt * 1.7) + 3 * math.sin(lt * 4.3); oy = 6 * math.sin(lt * 1.1 + 1) + 3 * math.sin(lt * 3.7)
    sc = 0.85 + 0.15 * smooth(lt / 0.35)
    if sc < 0.999: fr = fr.resize((int(fr.size[0] * sc), int(fr.size[1] * sc)), Image.BILINEAR)
    out = canvas.copy()
    out.alpha_composite(back)
    R.paste_clip(out, fr, W / 2 + s.get('dx', 0) + ox, H / 2 + oy)
    canvas.paste(Image.blend(canvas, out, fade) if fade < 0.999 else out)


def draw_sensors(canvas, t):
    for s in R.PLAN.get('sensors', []):
        if not (s['t0'] <= t <= s['t1']): continue
        fd = s.get('fade', 0.15)
        fade = clamp((t - s['t0']) / fd) * clamp((s['t1'] - t) / fd) if fd > 0 else 1.0
        globals()[s['kind']](canvas, s, t, t - s['t0'], fade)


# ================================================================ reactive survival clock
def _state(seg, t):
    st = 'SURVIVING'
    for a, s in seg.get('states', []):
        if t >= a: st = s
    if t >= seg.get('red_at', 1e9): st = 'STOPPED'
    return st


def hud_v5(t, seg):
    SS = R.SS
    def P(v): return int(round(v * SS))
    m = R.lerp_keys(seg['keys'], t)[0]
    dd, hh, mm = int(m // 1440), int((m % 1440) // 60), int(m % 60)
    st = _state(seg, t)
    col = {'SURVIVING': GREEN, 'CATCH': AMBER, 'STOPPED': RED}[st]
    rec = seg.get('record')
    w, h = 470, 84
    im = Image.new('RGBA', (P(w + 10), P(h + (52 if rec else 0) + 10)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if st == 'CATCH':
        pulse = 0.5 + 0.5 * math.sin(t * 2 * math.pi * 3.0)
        d.rounded_rectangle([P(1), P(1), P(w + 9), P(h + 9)], radius=P(46), outline=AMBER + (int(90 + 140 * pulse),), width=P(5))
    d.rounded_rectangle([P(5), P(5), P(w + 5), P(h + 5)], radius=P(42), fill=(12, 14, 18, 215), outline=col + (230,) if st != 'SURVIVING' else (70, 90, 80, 200), width=P(3))
    cx, cy = P(44), P(5 + h / 2)
    if st == 'SURVIVING':
        ph = (t * 1.1) % 1.0
        rr = P(10 + 14 * ph)
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=GREEN + (int(200 * (1 - ph)),), width=P(3))
        r0 = P(10)
    elif st == 'CATCH':
        r0 = P(10 + 3 * (0.5 + 0.5 * math.sin(t * 2 * math.pi * 3)))
    else:
        r0 = P(11)
    d.ellipse([cx - r0, cy - r0, cx + r0, cy + r0], fill=col + (255,))
    f1 = R.F(19); fm = R.F(40, True); fs = R.F(16)
    d.text((P(76), P(14)), 'YOU  ·  ' + seg['name'], font=f1, fill=(200, 208, 204))
    d.text((P(76), P(36)), f'{dd}D {hh:02d}:{mm:02d}', font=fm, fill=RED if st == 'STOPPED' else (244, 246, 244))
    lab = {'SURVIVING': 'SURVIVING', 'CATCH': 'CATCH!', 'STOPPED': 'STOPPED'}[st]
    d.text((P(w - 18), P(18)), lab, font=fs, fill=col, anchor='ra')
    if rec:
        beat = rec.get('beat')
        new = beat is not None and t >= beat
        txt = 'NEW RECORD!' if new else 'RECORD TO BEAT  ·  ' + rec['text']
        fr = R.F(17)
        bb = d.textbbox((0, 0), txt, font=fr)
        pw = (bb[2] - bb[0]) / SS + 36
        x1 = w + 5; x0 = x1 - pw; y0 = h + 18; y1 = y0 + 36
        if new:
            fl = (t - beat) < 1.6 and (int((t - beat) * 6) % 2 == 0)
            fill, fg = ((255, 240, 150) if fl else GOLD) + (255,), INK
        else:
            fill, fg = (12, 14, 18, 200), GOLD
        d.rounded_rectangle([P(x0), P(y0), P(x1), P(y1)], radius=P(18), fill=fill, outline=GOLD + (230,), width=P(2))
        d.text((P((x0 + x1) / 2), P((y0 + y1) / 2)), txt, font=fr, fill=fg, anchor='mm')
    return im


def hud_offset_y(seg):
    """The sprite is pasted centred; keep the pill's top edge where the old clock's was."""
    return 26 if seg.get('record') else 0


# ================================================================ YOU pointer + tilted tag cards
def sprite_you(it):
    SS = R.SS
    def P(v): return int(round(v * SS))
    r = it.get('r', 120)
    side = it.get('side', 'tl')
    sx, sy = (-1 if 'l' in side else 1), (-1 if 't' in side else 1)
    reach = r + 170
    size = 2 * (reach + 90)
    im = Image.new('RGBA', (P(size), P(size)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = size / 2
    red = (232, 36, 36, 255)
    for k, wd in ((0, 9), (5, 4)):
        d.ellipse([P(c - r - k), P(c - r * 0.92 + k), P(c + r + k), P(c + r * 0.92 - k)], outline=red, width=P(wd))
    ang = math.atan2(sy, sx)
    ex, ey = c + (r + 8) * math.cos(ang), c + (r * 0.92 + 8) * math.sin(ang)
    lx, ly = c + sx * (r + 120), c + sy * (r + 105)
    d.line([P(lx), P(ly), P(ex), P(ey)], fill=red, width=P(10))
    a2 = math.atan2(ey - ly, ex - lx)
    for da in (2.6, -2.6):
        d.line([P(ex), P(ey), P(ex + 38 * math.cos(a2 + da)), P(ey + 38 * math.sin(a2 + da))], fill=red, width=P(10))
    f = R.F(it.get('size', 46))
    txt = it.get('text', 'YOU')
    bb = d.textbbox((0, 0), txt, font=f)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    bx0, by0 = P(lx) - tw / 2 - P(18), P(ly) - th / 2 - P(14)
    d.rounded_rectangle([bx0 + P(5), by0 + P(6), bx0 + tw + P(36) + P(5), by0 + th + P(28) + P(6)], radius=P(10), fill=(0, 0, 0, 140))
    d.rounded_rectangle([bx0, by0, bx0 + tw + P(36), by0 + th + P(28)], radius=P(10), fill=red, outline=(255, 255, 255, 255), width=P(4))
    d.text((P(lx), P(ly)), txt, font=f, fill=(255, 255, 255), anchor='mm')
    return im


def sprite_tag(it):
    SS = R.SS
    def P(v): return int(round(v * SS))
    f = R.F(it.get('size', 50))
    txt = it['text']
    tmp = ImageDraw.Draw(Image.new('RGBA', (4, 4)))
    lines = txt.split('\n')
    bbs = [tmp.textbbox((0, 0), ln, font=f) for ln in lines]
    tw = max(b[2] - b[0] for b in bbs); lh = max(b[3] - b[1] for b in bbs)
    gap = P(10)
    th = lh * len(lines) + gap * (len(lines) - 1)
    padx, pady = P(30), P(20)
    bw, bh = tw + 2 * padx, th + 2 * pady
    off = P(9)
    im = Image.new('RGBA', (bw + off + P(8), bh + off + P(8)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    bg = tuple(it.get('bg', (255, 205, 60))); fg = tuple(it.get('fg', INK))
    d.rectangle([P(4) + off, P(4) + off, P(4) + bw + off, P(4) + bh + off], fill=INK)
    d.rectangle([P(4), P(4), P(4) + bw, P(4) + bh], fill=bg, outline=INK, width=P(6))
    y = P(4) + pady
    for ln, b in zip(lines, bbs):
        d.text((P(4) + bw / 2, y + lh / 2), ln, font=f, fill=fg, anchor='mm'); y += lh + gap
    return im


def get_sprite(it, t):
    if it['k'] == 'you': return cached(('you', it.get('r', 120), it.get('side', 'tl'), it.get('text', 'YOU'), it.get('size', 46)), lambda: sprite_you(it))
    if it['k'] == 'tag': return cached(('tag', it['text'], str(it.get('bg')), str(it.get('fg')), it.get('size', 50)), lambda: sprite_tag(it))


def follow_xy(it, t):
    for tr in R.TRACKS:
        if tr['c'] == it['follow'] and tr['t0'] <= t <= tr['t1']:
            x, y, w, _ = R.lerp_keys(tr['keys'], t)[:4]
            fx, fy = it.get('fx', 0.0), it.get('fy', 0.0)
            return x + fx * w, y + fy * w
    return it['x'], it['y']


# ================================================================ dark dig-site map transition (page mode "darkmap")
def _darkmap_base(pg):
    X2 = R.X.X2
    bbox = pg['bbox']
    P, sc = X2._proj(bbox, W * 1.1, H * 1.1)
    im = Image.new('RGB', (int(W * 1.1), int(H * 1.1)), (9, 18, 30))
    d = ImageDraw.Draw(im)
    for gx in range(0, im.size[0], 80): d.line([(gx, 0), (gx, im.size[1])], fill=(18, 34, 52), width=1)
    for gy in range(0, im.size[1], 80): d.line([(0, gy), (im.size[0], gy)], fill=(18, 34, 52), width=1)
    for ring in X2._land_rings():
        pts = [P(lat, lon) for lon, lat in ring]
        xs = [a for a, _ in pts]; ys = [b for _, b in pts]
        if max(xs) < -50 or min(xs) > im.size[0] + 50 or max(ys) < -50 or min(ys) > im.size[1] + 50: continue
        if len(pts) >= 3:
            d.polygon(pts, fill=(30, 46, 58))
            d.line(pts + [pts[0]], fill=(80, 190, 220), width=2)
    vg = np.asarray(im).astype(np.float32)
    yy, xx = np.mgrid[0:im.size[1], 0:im.size[0]].astype(np.float32)
    r = np.sqrt(((xx - im.size[0] / 2) / (im.size[0] / 2)) ** 2 + ((yy - im.size[1] / 2) / (im.size[1] / 2)) ** 2)
    vg *= (1 - 0.6 * np.clip(r - 0.5, 0, 1))[..., None]
    return Image.fromarray(vg.astype(np.uint8)), P


def page_darkmap(canvas, pg, lt, fade):
    base, P = cached(('dmap', tuple(pg['bbox'])), lambda: _darkmap_base(pg))
    dur = pg['t1'] - pg['t0']
    z = 1.0 + 0.06 * clamp(lt / max(dur, 0.1))                 # slow push-in
    cw, ch = base.size[0] / 1.1 / z * 1.0, base.size[1] / 1.1 / z
    x0 = (base.size[0] - cw) / 2; y0 = (base.size[1] - ch) / 2
    view = base.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BILINEAR).convert('RGBA')
    def M(lat, lon):
        px, py = P(lat, lon)
        return (px - x0) * W / cw, (py - y0) * H / ch
    d = ImageDraw.Draw(view)
    route = pg.get('route') or []
    if len(route) >= 2:
        pts = [M(a, b) for a, b in route]
        prog = smooth((lt - 0.2) / 1.1)
        segs = [(pts[i], pts[i + 1], math.dist(pts[i], pts[i + 1])) for i in range(len(pts) - 1)]
        total = sum(s[2] for s in segs) or 1; run = total * prog; acc = 0
        for a, b, L in segs:
            if acc >= run: break
            f = min(1.0, (run - acc) / max(L, 1e-6)); acc += L
            n = max(1, int(L * f / 22))
            for i in range(n):
                s0, s1 = i / n * f, (i + 0.55) / n * f
                d.line([a[0] + (b[0] - a[0]) * s0, a[1] + (b[1] - a[1]) * s0, a[0] + (b[0] - a[0]) * s1, a[1] + (b[1] - a[1]) * s1], fill=(255, 205, 60), width=6)
        sx, sy = pts[0]
        d.ellipse([sx - 9, sy - 9, sx + 9, sy + 9], fill=(120, 140, 160), outline=(255, 255, 255), width=2)
    lat, lon = pg['pin']
    px, py = M(lat, lon)
    u = clamp((lt - 1.1) / 0.35)
    if u > 0:
        drop = (1 - R.back(u, 1.8)) * 160
        ph = (lt * 1.2) % 1.0
        rr = 14 + 60 * ph
        d.ellipse([px - rr, py - rr * 0.5, px + rr, py + rr * 0.5], outline=(255, 80, 70, int(220 * (1 - ph))), width=3)
        R.X.X2._pin(d, px, py - drop, 1.25 / R.SS * 2)
    lab = pg.get('label', '')
    if lab:
        f = FP(54)
        bb = d.textbbox((0, 0), lab, font=f)
        d.rectangle([W / 2 - (bb[2] - bb[0]) / 2 - 30, 92, W / 2 + (bb[2] - bb[0]) / 2 + 30, 92 + 84], fill=(255, 205, 60), outline=INK, width=5)
        d.text((W / 2, 134), lab, font=f, fill=INK, anchor='mm')
    if pg.get('run'):
        _pill(d, 90, 96, pg['run'], (232, 36, 36, 255), size=34)
    g = _gps(lat, lon)
    n = int(len(g) * clamp((lt - 0.9) / 0.8))
    d.rounded_rectangle([W / 2 - 330, H - 150, W / 2 + 330, H - 82], radius=12, fill=(0, 0, 0, 170), outline=(80, 190, 220), width=2)
    d.text((W / 2 - 300, H - 116), 'GPS  ' + g[:n] + ('_' if int(lt * 4) % 2 == 0 else ' '), font=FM(30), fill=(120, 255, 230), anchor='lm')
    if pg.get('sub'):
        d.text((W / 2, H - 200), pg['sub'], font=FP(34), fill=(230, 236, 240), anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0))
    if fade < 0.999: view.putalpha(view.split()[3].point(lambda v: int(v * fade)))
    canvas.alpha_composite(view)
