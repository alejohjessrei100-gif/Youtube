"""Download the Mixkit sound effects used by the films into assets/sfx/mixkit/ (preview mp3s, from the public pages).
Mixkit License: free for commercial and personal projects, no attribution; the files themselves may not be redistributed
or sold on their own, so they are NOT committed (assets/sfx/mixkit is git-ignored). Run this once on a new machine:
    python3 tools/assets/fetch_mixkit.py
"""
import subprocess, sys
from pathlib import Path
OUT = Path(__file__).resolve().parent.parent.parent / "assets/sfx/mixkit"
# id: title on mixkit.co (https://mixkit.co/free-sound-effects/)
SFX = {
    1920: "Grass step", 37: "Cartoon insect running fast", 2182: "Wood hard hit", 3141: "Small wood plank pile drop", 2151: "Soft quick punch",
    2498: "Body impact falling into the sand", 2359: "Silly pop cluster", 3005: "Explainer video pops whoosh light pop", 2357: "Bubble pop up alert notification",
    1489: "Air woosh", 1490: "Fast whoosh transition", 2350: "Magic sparkle whoosh", 1493: "Swirling whoosh", 2894: "Boing hit sound", 736: "Cartoon spring sound",
    2895: "Metallic boing hit", 2647: "Spinning whistle toy", 395: "Cartoon falling whistle", 2888: "Funny video game slide", 1019: "Mouse squeak", 1018: "Little squeak",
    1010: "Cartoon panic squeak", 1013: "Rubber fast squeak", 2943: "Tree branch brake", 2945: "Twig breaking", 2244: "Chewing something crunchy",
    120: "Eating crunchy food with mouth open", 122: "Eating crispy cookies", 23: "Little bird calling chirp", 21: "Double little bird chirp", 67: "Melodic songbird chirp",
    2702: "Bird flying away", 2694: "Small bird flutter", 2464: "Morning sound in a garden", 2475: "Crickets at night in nature", 2352: "Magic glitter or particles",
    3083: "Magic sparkle touch", 937: "Happy bells notification", 2255: "Cartoon positive sound", 2256: "Kids cartoon close bells", 518: "Small group cheer and applause",
    2876: "Funny fail low tone", 744: "Trombone disappoint", 3062: "Magic wand sparkle",
}
OUT.mkdir(parents=True, exist_ok=True)
for i, title in SFX.items():
    f = OUT / f"{i}.mp3"
    if f.exists() and f.stat().st_size > 2000: continue
    url = f"https://assets.mixkit.co/active_storage/sfx/{i}/{i}-preview.mp3"
    r = subprocess.run(["curl", "-sfL", "-m", "60", "-o", str(f), url])
    print(("ok  " if r.returncode == 0 else "FAIL"), i, title)
    if r.returncode != 0: sys.exit(1)
