#!/usr/bin/env python3
"""Render check frames for a plan and tile them into labelled contact sheets.

Usage: python contact_sheet.py plan.json [t1 t2 ...]
With no times it picks one frame ~0.7 s after each sticker/background change (max 36).
Prints the sheet paths (JPEG, 9 frames per sheet, timestamp burned in); view them to review the video.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R
from PIL import Image, ImageDraw

R.load_plan(sys.argv[1])
if len(sys.argv) > 2: times = [float(x) for x in sys.argv[2:]]
else:
    cand = [b[0] + 0.5 for b in R.BG] + [it['t0'] + 0.7 for it in R.ITEMS] + [tr['t0'] + 0.8 for tr in R.TRACKS]
    cand = sorted(t for t in cand if 0.3 < t < R.DUR - 0.3)
    times = []
    for t in cand:
        if not times or t - times[-1] > 1.4: times.append(t)
    if len(times) > 36:
        step = len(times) / 36.0; times = [times[int(i * step)] for i in range(36)]
tw, th = 640, 360
outs = []
for si in range(0, len(times), 9):
    chunk = times[si:si + 9]
    sheet = Image.new('RGB', (3 * tw, ((len(chunk) + 2) // 3) * th))
    for i, t in enumerate(chunk):
        fr = Image.fromarray(R.render_frame(t)[:, :, ::-1]).resize((tw, th))
        d = ImageDraw.Draw(fr); d.rectangle([0, th - 26, 92, th], fill=(0, 0, 0)); d.text((6, th - 20), f'{t:6.2f}s', fill='white')
        sheet.paste(fr, ((i % 3) * tw, (i // 3) * th))
    p = os.path.join(R.WORK, f'sheet_{si // 9}.jpg'); sheet.save(p, quality=88); outs.append(p)
print('\n'.join(outs))
