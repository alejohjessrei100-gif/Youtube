"""Burns captions with Pillow and encodes both videos.

out/<slug>_9x16.mp4  : 1080x1920, 30 fps, H.264 yuv420p BT.709, captions 52 px at 78%
out/<slug>_x_7x8.mp4 : caption-free frames cropped to 1080x1234 (top y 343), scaled to 1008x1152,
                       captions 48 px at 80%, two-pass, under 10 MB
out/cover.png (frame 1, no caption) and out/title.txt
Line 1 is not captioned while the title card shows it.
"""
import json, os, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FPS = 30
ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
script = json.load(open("script.json"))
words = json.load(open("words.json"))
chunks = json.load(open("chunks.json"))
slug = script["slug"]
total = len([f for f in os.listdir("frames") if f.endswith(".png") and not f.endswith(".tmp.png")])
dur = total / FPS
title_end = words[script["scenes"][1]["start_word"]]["frame"]  # first frame of scene 2
VF = "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"
TAGS = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]

# which chunk is on each frame
cap_at = [None] * (total + 2)
for k, c in enumerate(chunks):
    f0 = c["first_frame"]
    f1 = chunks[k + 1]["first_frame"] if k + 1 < len(chunks) else total + 1
    if c["line"] == 1 and f0 < title_end:
        continue
    for f in range(max(1, f0), min(f1, total + 1)):
        cap_at[f] = k


def font(size):
    ft = ImageFont.truetype("fonts/Nunito.ttf", size)
    try:
        ft.set_variation_by_axes([600])
    except Exception:
        pass
    return ft


def caption_layer(text, w, h, size, cy_frac):
    ft = font(size)
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    bb = d.textbbox((0, 0), text, font=ft)
    tw_, th_ = bb[2] - bb[0], bb[3] - bb[1]
    x = (w - tw_) / 2 - bb[0]
    y = h * cy_frac - th_ / 2 - bb[1]
    # soft dark shadow in two layers (wide glow + tight drop) so white reads on light scenes too
    wide = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(wide).text((x, y + 2), text, font=ft, fill=(11, 2, 49, 255), stroke_width=int(size * .12),
                              stroke_fill=(11, 2, 49, 255))
    wide = wide.filter(ImageFilter.GaussianBlur(size * .22))
    tight = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(tight).text((x, y + 3), text, font=ft, fill=(11, 2, 49, 235))
    tight = tight.filter(ImageFilter.GaussianBlur(size * .06))
    layer = Image.alpha_composite(Image.alpha_composite(Image.alpha_composite(layer, wide), wide), tight)
    ImageDraw.Draw(layer).text((x, y), text, font=ft, fill=(255, 255, 255, 255))
    return layer


CAP916 = {}
CAP78 = {}


def frame916(f):
    im = Image.open(f"frames/f_{f:05d}.png").convert("RGBA")
    k = cap_at[f]
    if k is not None:
        if k not in CAP916:
            CAP916[k] = caption_layer(chunks[k]["text"], 1080, 1920, 52, .78)
        im = Image.alpha_composite(im, CAP916[k])
    return im.convert("RGB")


def frame78(f, top=343):
    im = Image.open(f"frames/f_{f:05d}.png").convert("RGB").crop((0, top, 1080, top + 1234))
    im = im.resize((1008, 1152), Image.LANCZOS).convert("RGBA")
    k = cap_at[f]
    if k is not None:
        if k not in CAP78:
            CAP78[k] = caption_layer(chunks[k]["text"], 1008, 1152, 48, .80)
        im = Image.alpha_composite(im, CAP78[k])
    return im.convert("RGB")


def pipe(cmd, maker):
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    for f in range(1, total + 1):
        p.stdin.write(maker(f).tobytes())
    p.stdin.close()
    err = p.stderr.read().decode(errors="replace")
    if p.wait() != 0:
        sys.exit(f"ffmpeg failed: {err[-2000:]}")


def raw_in(w, h):
    return ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-"]


def main():
    os.makedirs("out", exist_ok=True)
    a = "audio/mix.wav"
    out916 = f"out/{slug}_9x16.mp4"
    if "--only78" not in sys.argv:
      pipe(raw_in(1080, 1920) + ["-i", a, "-map", "0:v", "-map", "1:a", "-vf", VF, "-c:v", "libx264", "-preset", "slow",
                               "-crf", "17", "-profile:v", "high", *TAGS, "-c:a", "aac", "-b:a", "192k",
                               "-t", f"{dur:.3f}", "-movflags", "+faststart", out916], frame916)
      print("wrote", out916, os.path.getsize(out916))

    out78 = f"out/{slug}_x_7x8.mp4"
    abr = 128
    vbr = int((9.2e6 * 8 / dur) / 1000) - abr  # aim ~9.2 MB, safely under 10 MB
    plog = "qa/x264_2pass"
    pipe(raw_in(1008, 1152) + ["-vf", VF, "-c:v", "libx264", "-preset", "slow", "-b:v", f"{vbr}k", "-pass", "1",
                               "-passlogfile", plog, *TAGS, "-an", "-f", "null", "/dev/null"], frame78)
    pipe(raw_in(1008, 1152) + ["-i", a, "-map", "0:v", "-map", "1:a", "-vf", VF, "-c:v", "libx264", "-preset", "slow",
                               "-b:v", f"{vbr}k", "-pass", "2", "-passlogfile", plog, *TAGS, "-c:a", "aac",
                               "-b:a", f"{abr}k", "-t", f"{dur:.3f}", "-movflags", "+faststart", out78], frame78)
    for ext in ("-0.log", "-0.log.mbtree"):
        if os.path.exists(plog + ext):
            os.remove(plog + ext)
    print("wrote", out78, os.path.getsize(out78), f"(video {vbr} kb/s)")

    shutil.copy("frames/f_00001.png", "out/cover.png")
    open("out/title.txt", "w").write(script["title"]["text"] + "\n")
    print("wrote out/cover.png, out/title.txt")


if __name__ == "__main__":
    main()
