#!/usr/bin/env python3
"""Split a finished video into N parts at quiet gaps WITHOUT cutting speech.

Usage: python split_video.py video.mp4 N [out_prefix] [noise_db=-30] [min_gap=0.3]

Why not `-f segment` at fixed times: with `-c copy` a cut can only land on a keyframe, and the keyframes are not
where you ask (the render's -g 30 plus chunk joins put them anywhere). This script lists the real keyframes with
ffprobe, keeps only those that sit inside a quiet gap of the audio, picks the one nearest each n/N point, and cuts
with -ss/-t. It prints every cut so you can check it.
"""
import subprocess, re, sys, os
src, n = sys.argv[1], int(sys.argv[2])
pre = sys.argv[3] if len(sys.argv) > 3 else os.path.splitext(src)[0] + '_part'
db = sys.argv[4] if len(sys.argv) > 4 else '-30'; gap = sys.argv[5] if len(sys.argv) > 5 else '0.3'
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout)
kf = [float(l.split(',')[0]) for l in subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-skip_frame', 'nokey', '-show_entries', 'frame=pts_time', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout.split() if l[0].isdigit()]
err = subprocess.run(['ffmpeg', '-i', src, '-af', f'silencedetect=noise={db}dB:d={gap}', '-f', 'null', '-'], capture_output=True, text=True).stderr
ss = [float(x) for x in re.findall(r'silence_start: (-?[\d.]+)', err)]; se = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', err)]
gaps = list(zip(ss, se + [dur] * (len(ss) - len(se))))
ok = [k for k in kf if any(a + 0.05 <= k <= b - 0.05 for a, b in gaps)]
if not ok: sys.exit('no keyframe inside a quiet gap; re-render with a keyframe forced at the gap (-force_key_frames) or re-encode the cut')
cuts = []
for i in range(1, n):
    tgt = dur * i / n
    c = min(ok, key=lambda k: abs(k - tgt))
    if c not in cuts and 0 < c < dur: cuts.append(c)
cuts = sorted(cuts); edges = [0.0] + cuts + [dur]
print('keyframes:', len(kf), ' in quiet gaps:', len(ok)); print('cuts at', [round(c, 2) for c in cuts])
for i, (a, b) in enumerate(zip(edges, edges[1:]), 1):
    out = f'{pre}{i}.mp4'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', f'{a:.3f}', '-i', src, '-t', f'{b - a:.3f}', '-c', 'copy', '-avoid_negative_ts', 'make_zero', out], check=True)
    print(out, f'{a:.2f}-{b:.2f}s', f'{os.path.getsize(out)/2**20:.1f} MiB')
