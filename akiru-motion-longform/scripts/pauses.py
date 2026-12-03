#!/usr/bin/env python3
"""List speech segments and pauses in a voiceover so script lines can be mapped to timestamps.

Usage: python pauses.py voiceover.mp3 [noise_db=-30] [min_pause=0.2]
Prints each speech segment as start-end (seconds). Sentence ends usually show as pauses >= 0.4 s;
commas show as shorter ones. Map your script sentence-by-sentence onto these segments.
"""
import subprocess, re, sys
f = sys.argv[1]; db = sys.argv[2] if len(sys.argv) > 2 else '-30'; d = sys.argv[3] if len(sys.argv) > 3 else '0.2'
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout)
err = subprocess.run(['ffmpeg', '-i', f, '-af', f'silencedetect=noise={db}dB:d={d}', '-f', 'null', '-'], capture_output=True, text=True).stderr
starts = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', err)]
ends = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', err)]
print(f'duration {dur:.2f}s, {len(starts)} pauses')
t = 0.0
for i, s in enumerate(starts):
    if s - t > 0.05: print(f'speech {t:6.2f} - {s:6.2f}')
    if i < len(ends): print(f'  pause {s:6.2f} - {ends[i]:6.2f}  ({ends[i]-s:.2f}s)'); t = ends[i]
if dur - t > 0.05: print(f'speech {t:6.2f} - {dur:6.2f}')
