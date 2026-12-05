#!/usr/bin/env python3
"""Validate a plan.json before rendering: coverage, timing, collisions, missing files.

Usage: python check_plan.py plan.json
Exit code 0 even with warnings; read the output. Fix every ERROR; judge each WARN.
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R

R.load_plan(sys.argv[1])
errs, warns = [], []
dur = R.DUR
print(f'duration {dur:.2f}s  ({R.NF} frames)  items={len(R.ITEMS)} tracks={len(R.TRACKS)}')

# background coverage
bg = sorted(R.BG, key=lambda b: b[0])
if bg[0][0] > 0.01: errs.append(f'backgrounds start at {bg[0][0]}, not 0')
for a, b in zip(bg, bg[1:]):
    if abs(a[1] - b[0]) > 0.02: errs.append(f'background gap/overlap between {a[1]} and {b[0]}')
if bg[-1][1] < dur - 0.05: errs.append(f'backgrounds end at {bg[-1][1]} but the voiceover is {dur:.2f}s')
for b in bg:
    if b[1] <= b[0]: errs.append(f'bg segment {b[2]!r} has t1 <= t0 ({b[0]}..{b[1]})')
    if b[2] not in R.BGSRC: errs.append(f'bg uses unknown background key {b[2]!r}')
# tracks
for tr in R.TRACKS:
    for cc in ([c[1] for c in tr['c']] if isinstance(tr['c'], list) else [tr['c']]):
        if cc not in R.CUT: errs.append(f"track uses unknown cutout {cc!r}")
    ks = [k[0] for k in tr['keys']]
    if ks != sorted(ks): errs.append(f"track {tr['c']} t0={tr['t0']}: keys not in time order")
    if tr['t1'] > dur + 0.3: warns.append(f"track {tr['c']} ends at {tr['t1']} after the audio ends")
    if ks[0] > tr['t0'] + 0.15 or ks[-1] < tr['t1'] - 0.15: warns.append(f"track {tr['c']} t0={tr['t0']}: keys do not span t0..t1 (pose is held outside the keys)")
# items
HUDR = (1430, 20, 1900, 170)
def bbox(it):
    spr = R.get_sprite(it, (it['t0'] + it['t1']) / 2)
    w, h = spr.size[0] / R.SS, spr.size[1] / R.SS
    w -= 24; h -= 24
    return it['x'] - w / 2, it['y'] - h / 2, it['x'] + w / 2, it['y'] + h / 2
def inter(a, b):
    return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])
boxes = []
for i, it in enumerate(R.ITEMS):
    name = f"item#{i} {it['k']} {it.get('text', it.get('num', ''))!r} t={it['t0']}-{it['t1']}"
    if it['t1'] <= it['t0']: errs.append(name + ': t1 <= t0')
    if it['t0'] > dur: errs.append(name + ': starts after the audio ends')
    if it['t1'] > dur + 0.3: warns.append(name + ': ends after the audio ends')
    try: b = bbox(it)
    except Exception as e: errs.append(name + f': cannot build sprite ({e})'); continue
    boxes.append((it, b, name))
    if b[0] < -5 or b[1] < -5 or b[2] > R.W + 5 or b[3] > R.H + 5: warns.append(name + ': partly outside the frame')
    for seg in R.HUDS:
        if it['t1'] > seg['in'] and it['t0'] < seg['out'] and inter(b, HUDR): warns.append(name + ': overlaps the survival clock area')
# overlapping stickers visible together
for i in range(len(boxes)):
    for j in range(i + 1, len(boxes)):
        a, ba, na = boxes[i]; b, bb, nb = boxes[j]
        ov = min(a['t1'], b['t1']) - max(a['t0'], b['t0'])
        if ov > 0.4 and inter(ba, bb) and 'ruler' not in (a['k'], b['k']): warns.append(f'{na}  overlaps  {nb}  for {ov:.1f}s')
# pops too close
pops = sorted((it['t0'], it['k'], it.get('text', '')) for it in R.ITEMS if not it.get('nopop'))
for a, b in zip(pops, pops[1:]):
    if b[0] - a[0] < 0.45: warns.append(f'stickers pop {b[0]-a[0]:.2f}s apart ({a[2] or a[1]!r} @ {a[0]}, {b[2] or b[1]!r} @ {b[0]}): voice has no room')
# long stretches with no sticker
ts = sorted([it['t0'] for it in R.ITEMS] + [d['t0'] for d in R.DASHES] + [p['t0'] for p in R.PAGES] + [b[0] for b in R.BG if b[0] > 0] + [dur])
last = 0.0
for t in ts:
    if t - last > 9: warns.append(f'no new sticker between {last:.1f}s and {t:.1f}s ({t-last:.1f}s of the same screen)')
    last = max(last, t)
# v2: scene-change density (new background / page every <=3 s is the target)
cuts = sorted([b[0] for b in R.BG] + [p['t0'] for p in R.PAGES])
if dur > 20:
    avg = dur / max(1, len(cuts))
    print(f'scene changes: {len(cuts)} (avg every {avg:.1f}s)')
    if avg > 4.0: warns.append(f'only {len(cuts)} scene changes in {dur:.0f}s (avg {avg:.1f}s): add more bg segments / pages (target 1.5-3 s)')
for p in R.PAGES:
    if p.get('kind') in ('scale', 'bars'):
        for c in [p.get('cut')] + [b.get('cut') for b in p.get('bars', [])]:
            if c and c not in R.CUT: errs.append(f'page uses unknown cutout {c!r}')
for it in R.ITEMS:
    if it['k'] in ('photo',) and it['src'] not in R.BGSRC: errs.append(f"photo uses unknown background key {it['src']!r}")
    if it['k'] == 'card' and it.get('img') not in R.CUT and it.get('img') not in R.BGSRC: errs.append(f"card img {it.get('img')!r} unknown")
# v4 item kinds: required fields and known names
for i, it in enumerate(R.ITEMS):
    k = it['k']; nm = f"item#{i} {k}"
    if k == 'regionmap':
        bb = it.get('bbox')
        if not (isinstance(bb, list) and len(bb) == 4 and bb[0] < bb[1] and bb[2] < bb[3]): errs.append(nm + ': bbox must be [lat_min, lat_max, lon_min, lon_max]')
    if k == 'prop' and it.get('name') not in R.X.X2.PROPS: errs.append(f"{nm}: unknown prop {it.get('name')!r} (known: {', '.join(R.X.X2.PROPS)})")
    if k == 'icon' and it.get('name') not in R.X.X2.ICONS: errs.append(f"{nm}: unknown icon {it.get('name')!r} (known: {', '.join(R.X.X2.ICONS)})")
    if k == 'scatter' and it.get('shape', 'tooth') not in R.X.X2.SHAPES: errs.append(f"{nm}: unknown shape {it.get('shape')!r} (known: {', '.join(R.X.X2.SHAPES)})")
    if k == 'scatter' and it.get('n', 100) > 420: warns.append(nm + ': n > 420, only 420 icons are drawn (put the real count in a counter/label)')
    if k == 'table':
        for ic in it.get('icons') or []:
            if ic and ic not in R.CUT: errs.append(f'{nm}: icon cutout {ic!r} unknown')
        if it.get('rows') and len(set(len(r) for r in it['rows'])) > 1: errs.append(nm + ': rows have different numbers of cells')
    if k == 'form' and it.get('photo') and it['photo'] not in R.CUT and it['photo'] not in R.BGSRC: errs.append(f"{nm}: photo {it['photo']!r} unknown")
    if k == 'ring' and not (it.get('w') and it.get('h')): warns.append(nm + ': ring without w/h uses 200x200')
    if k in ('stamp', 'counter', 'credit') and k != 'counter' and not it.get('text'): errs.append(nm + ': needs text')
for p in R.PAGES:
    if p.get('mode') == 'blur' and (p['t1'] - p['t0']) < 0.5: warns.append('blur page shorter than 0.5 s')
    if p.get('mode') in ('cream', 'wood'): warns.append(f"{p['mode']} page at {p['t0']:.1f}s: v5 forbids flat slideshow breaks; float text over a background, map or sensor POV")
# v5: a sensor POV in the first 15 s, a dark map transition before every run
SEN = R.PLAN.get('sensors', [])
if SEN and not any(s['t0'] < 15 for s in SEN): warns.append('no sensor POV (drone/trailcam/dashcam/sonar/phone) in the first 15 s')
if R.PLAN.get('sensors') is not None:
    for s in SEN:
        if s.get('kind') not in ('drone_hud', 'trailcam_hud', 'dashcam_hud', 'sonar_hud', 'phone_cam'): errs.append(f"sensor at {s['t0']}: unknown kind {s.get('kind')!r}")
for it in R.ITEMS:
    if it.get('kind') == 'bubble': warns.append(f"bubble at {it['t0']:.1f}s: v5 drops engagement slides; keep the comment prompt as a floating tag")
# pacing against the reference videos (5 survival explainers: 16-26 full-frame changes/min, median shot 2-3.3 s, holds > 10 s only on explainer pages)
if dur > 20:
    per_min = len(cuts) / dur * 60
    print(f'full-frame changes: {per_min:.1f}/min (reference videos: 16-26/min)')
    if per_min < 12: warns.append(f'only {per_min:.1f} scene changes/min; the reference videos run 16-26/min')
    if per_min > 32: warns.append(f'{per_min:.1f} scene changes/min is busier than every reference (max ~26/min)')
    ev = sorted(set(cuts + [0.0, dur]))
    for a, b in zip(ev, ev[1:]):
        if b - a > 12: warns.append(f'same background/page for {b-a:.1f}s ({a:.1f}-{b:.1f}); references hold 12+ s only once or twice per video, on an animated explainer page')
# clock
for seg in R.HUDS:
    ks = [k[0] for k in seg['keys']]
    if ks != sorted(ks): errs.append(f"clock {seg['name']}: keys not in time order")
    if seg['out'] > dur + 0.5: warns.append(f"clock {seg['name']} hides after the audio ends")
# empty stretches: no visible creature, page or large graphic on screen
def tr_visible(tr, t):
    if not (tr['t0'] <= t <= tr['t1']): return False
    x, y, w, _ = R.lerp_keys(tr['keys'], t)[:4]
    ck = R.X.pose_key(tr['c'], t); base = R.CUT.get(ck)
    if base is None: return False
    h = w * base.size[1] / base.size[0]
    vis = max(0, min(x + w / 2, R.W) - max(x - w / 2, 0)) * max(0, min(y + h / 2, R.H) - max(y - h / 2, 0))
    return vis > 0.3 * w * h
def big_item(it):
    try: b = bbox(it)
    except Exception: return False
    return (b[2] - b[0]) * (b[3] - b[1]) > 0.04 * R.W * R.H and it['k'] not in ('ruler', 'dash')
empty = []
t = 0.0
while t < dur:
    ok = any(tr_visible(tr, t) for tr in R.TRACKS) or any(p['t0'] <= t <= p['t1'] for p in R.PAGES) \
        or any(it['t0'] <= t <= it['t1'] and big_item(it) for it in R.ITEMS) or (R.NET and R.NET['t0'] <= t <= R.NET['end'])
    if not ok:
        if empty and abs(empty[-1][1] - t) < 1e-6: empty[-1][1] = t + 0.5
        else: empty.append([t, t + 0.5])
    t += 0.5
tot = sum(b - a for a, b in empty)
for a, b in empty:
    msg = f'nothing but background on screen from {a:.1f}s to {b:.1f}s ({b-a:.1f}s): add a creature track, page or large graphic'
    if b - a > 15: errs.append(msg)
    elif b - a > 4: warns.append(msg)
if tot > 0: print(f'empty screen time: {tot:.1f}s of {dur:.0f}s')
# a creature that starts fully off-screen at a hard cut leaves empty frames
for tr in R.TRACKS:
    x, y, w, _ = R.lerp_keys(tr['keys'], tr['t0'])[:4]
    base = R.CUT.get(R.X.pose_key(tr['c'], tr['t0']))
    if base is None: continue
    h = w * base.size[1] / base.size[0]
    if x + w / 2 < 0 or x - w / 2 > R.W or y + h / 2 < 0 or y - h / 2 > R.H:
        cut = any(abs(s[0] - tr['t0']) < 0.35 and R.BG_XF[i] == 0 for i, s in enumerate(R.BG))
        warns.append(f"track {tr['c']} t0={tr['t0']} starts fully off-screen" + (' right at a hard cut (empty frames until it enters): start it partly on-screen or delay the cut' if cut else ' (empty until it enters)'))
for e in errs: print('ERROR', e)
for w in warns: print('WARN ', w)
print(f'{len(errs)} errors, {len(warns)} warnings')
sys.exit(1 if errs else 0)
