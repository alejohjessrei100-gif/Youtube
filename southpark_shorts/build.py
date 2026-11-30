#!/usr/bin/env python3
"""South Park-style Cartman test render: 120 frames @ 24fps, 1080x1920 (9:16 YouTube Shorts),
stepped on twos, voiceover muxed in sync.

    python3 build.py                       # full render -> output/southpark_cartman_shorts_24fps.mp4
    python3 build.py --preview 0,20,40     # only render those frames to preview/

Needs: python3, numpy, Pillow, ffmpeg.
"""
import argparse, os, shutil, subprocess, sys, time
from multiprocessing import Pool
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import engine, scene, character, kyle, animate, lipsync
CHARS = {'cartman': character, 'kyle': kyle}
WHO = os.environ.get('WHO', 'cartman')
from engine import Canvas, make_grain

AUDIO = os.path.join(HERE, "assets", "cartman_vo.mp3")
GRAIN = os.path.join(HERE, "assets", "paper_grain.png")
FRAMES = os.path.join(HERE, "frames")
OUT = os.path.join(HERE, "output")

_G = {}


def _init():
    grain = make_grain(GRAIN)
    track, levels = lipsync.analyse(AUDIO, animate.N_FRAMES)
    _G.update(grain=grain, track=track, levels=levels, vig=engine.vignette(0.10),
              bg={1: scene.build_background(scene.SHOT1, grain), 2: scene.build_background(scene.SHOT2, grain)})


def render_frame(f):
    pose = animate.pose_at(f, _G["track"], _G["levels"])
    cam = scene.SHOT1 if pose["shot"] == 1 else scene.SHOT2
    cv = Canvas(_G["bg"][pose["shot"]].img.copy(), _G["grain"])
    scene.draw_flakes(cv, cam, f - f % 2)
    for name, shapes, M, kw in CHARS[WHO].build(pose, cam.layer(1.0)):
        if isinstance(shapes, engine.Sprite):
            cv.sprite(shapes, M, anchor=(M[0, 2], M[1, 2]), **kw)
        else:
            cv.piece(shapes, M, anchor=(M[0, 2], M[1, 2]), **kw)
    scene.draw_foreground(cv, cam)
    return cv.finish(_G["vig"])


def _job(args):
    f, outdir = args
    Image.fromarray(render_frame(f)).save(os.path.join(outdir, f"frame_{f:05d}.png"), compress_level=1)
    return f


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", help="comma list of frames to render to ./preview")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    t0 = time.time()
    if a.preview:
        out = os.path.join(HERE, "preview"); os.makedirs(out, exist_ok=True)
        _init()
        for f in map(int, a.preview.split(",")):
            Image.fromarray(render_frame(f)).save(os.path.join(out, f"p_{f:05d}.png"))
            print("frame", f, f"{time.time() - t0:.1f}s", flush=True)
        return

    shutil.rmtree(FRAMES, ignore_errors=True); os.makedirs(FRAMES); os.makedirs(OUT, exist_ok=True)
    unique = list(range(0, animate.N_FRAMES, 2))                 # 60 unique poses = 12 / sec
    with Pool(a.workers, initializer=_init) as pool:
        for i, f in enumerate(pool.imap_unordered(_job, [(f, FRAMES) for f in unique])):
            print(f"\rposes {i + 1}/{len(unique)}  ({time.time() - t0:.0f}s)", end="", flush=True)
    print()
    for f in unique:                                             # hold every pose for exactly 2 frames
        shutil.copyfile(os.path.join(FRAMES, f"frame_{f:05d}.png"), os.path.join(FRAMES, f"frame_{f + 1:05d}.png"))

    mp4 = os.path.join(OUT, f"southpark_{WHO}_shorts_24fps.mp4")
    dur = animate.N_FRAMES / animate.FPS
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "24", "-start_number", "0",
                    "-i", os.path.join(FRAMES, "frame_%05d.png"), "-i", AUDIO,
                    "-map", "0:v", "-map", "1:a", "-t", f"{dur}",
                    "-af", f"afade=t=out:st={dur - 0.04}:d=0.04",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-preset", "slow",
                    "-r", "24", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", mp4], check=True)
    print("wrote", mp4, f"({time.time() - t0:.0f}s)")


if __name__ == "__main__":
    main()
