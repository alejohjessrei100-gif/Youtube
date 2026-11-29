---
description: Full-timeline QA of a rendered mp4 (the user's phone render or your own)
---
Inputs: the mp4 and the user's notes if any.
```bash
V=out/review/<film>; mkdir -p $V/all $V/half
ffmpeg -v error -i "$MP4" -vf scale=270:480 -q:v 4 $V/all/f%04d.jpg                                   # every frame
ffmpeg -v error -i "$MP4" -vf "select=not(mod(n\,5)),scale=540:960" -vsync 0 -q:v 3 $V/half/f%04d.jpg  # 6 fps
python3 -I tools/qa/scan_spikes.py $V/all <cut frames +1, comma-separated>
python3 -I tools/qa/sheets.py $V/half $V/sheets 8 4
```
Review every spike at 30 fps (full size), every contact sheet, and crops of faces, hands and props at full resolution. Check sync (cuts, fast moves landing on words, audio). List each defect with its time and category (camera / set geometry / character / prop / lighting / caption / audio). For each, find the ROOT CAUSE in code (frame-grab the exact frame, then inspect the geometry or the timing) BEFORE changing anything. Report what ran, what was found, and what was not verified.
