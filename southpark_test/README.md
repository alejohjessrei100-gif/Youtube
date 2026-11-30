# South Park–style Cartman test (120 frames @ 24fps)

`python3 build.py` → `output/southpark_cartman_test_24fps.mp4` (needs numpy, Pillow, ffmpeg).
`python3 build.py --preview 0,40,90` renders single frames to `preview/`.

- `lipsync.py` audio → 10-shape viseme track (1-frame lead, 2-frame holds)
- `animate.py` beat sheet as CONSTANT keyframes, evaluated on even frames only (12 poses/sec)
- `character.py` / `scene.py` paper-cutout rig and multi-plane bus-stop set
- `engine.py` cut-paper compositor (drop shadows, edge bevel, 12% Multiply grain)
