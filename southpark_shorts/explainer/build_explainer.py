#!/usr/bin/env python3
"""South Park-style explainer, 9:16 1080x1920 @ 24 fps, ~39.5 s, both voiceovers mixed in.

Timeline and captions come from explainer/timeline_final.json.
Characters: Cartman (character.py) and Kyle (kyle.py, reference-sheet sprites).
Mouths: lipsync.analyse() run on each character's own placed audio track.

    python3 explainer/build_explainer.py --preview 60,120,300,700,900
    python3 explainer/build_explainer.py            # full render -> output/explainer_9x16_24fps.mp4
"""
import argparse, copy, json, math, os, shutil, subprocess, sys, time, wave
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import engine, scene, character, kyle, animate, lipsync
from engine import Canvas, make_grain, hexrgb as C, poly, line, ellipse, rrect, capsule, T, Sc, SS, W, H

FPS = 24
TIMELINE = json.load(open(os.path.join(HERE, "timeline_final.json")))
TOTAL_S = 39.5
N = int(round(TOTAL_S * FPS))           # 948 frames
N_UNIQUE_CAP = N
ASSETS = os.path.join(ROOT, "assets")
CART_SRC = os.path.join(ROOT, "assets", "cartman_vo.mp3")
CART_WAV = "/root/.claude/uploads/8aa376a1-1c99-5bbf-b444-fb139ba3ba3c/1c3ba4fb-cartman_voiceover.wav"
KYLE_WAV = "/root/.claude/uploads/8aa376a1-1c99-5bbf-b444-fb139ba3ba3c/7a4ea77d-kyle_voiceover.wav"
TRACK_DIR = os.path.join(HERE, "work")
OUT = os.path.join(HERE, "output")
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

_G = {}
SM = Sc(SS)                    # screen px -> canvas px (for flat overlays drawn in screen units)
CAM_WIDE = scene.Cam(1.0, 0, 0)
CAM_CLOSE = scene.Cam(1.6, 0, -80)


# ------------------------------------------------------------------ audio placement
def _read_wav(path):
    with wave.open(path) as w:
        sr = w.getframerate(); ch = w.getnchannels(); n = w.getnframes()
        x = np.frombuffer(w.readframes(n), np.int16).astype(np.float32) / 32768.0
    if ch > 1:
        x = x.reshape(-1, ch).mean(1)
    return x, sr


def place(src, sr_src, segs, sr_out=44100):
    """segs: list of (file_start, file_end, t0). Copies each speech chunk to its timeline time."""
    out = np.zeros(int(TOTAL_S * sr_out) + sr_out, np.float32)
    for a, b, t0 in segs:
        ia, ib = int(a * sr_src), int(b * sr_src)
        chunk = src[ia:ib]
        if sr_src != sr_out:
            idx = np.linspace(0, len(chunk) - 1, int(len(chunk) * sr_out / sr_src)).astype(int)
            chunk = chunk[idx]
        o = int(t0 * sr_out)
        out[o:o + len(chunk)] += chunk[: len(out) - o]
    return out


def write_wav(path, x, sr=44100):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    pcm = (np.clip(x, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())


def build_tracks():
    cart, sr_c = _read_wav(CART_WAV)
    kyl, sr_k = _read_wav(KYLE_WAV)
    seg = {s["id"]: s for s in TIMELINE["segments"]}
    cart_segs = [(seg[k]["file_start"], seg[k]["file_end"], seg[k]["t0"]) for k in ("C-A", "C-B", "C-C1", "C-C2")]
    kyle_segs = [(0.00, 14.47, seg["K-A"]["t0"]), (seg["K-C"]["file_start"], seg["K-C"]["file_end"], seg["K-C"]["t0"])]
    # file offsets: the Cartman file segments are in file seconds; K-A starts at file 0 of kyle
    c_audio = place(cart, sr_c, [(0.00, 8.78, 0.00), (9.28, 14.45, seg["C-B"]["t0"]),
                                 (14.81, 19.14, seg["C-C1"]["t0"]), (19.50, 20.56, seg["C-C2"]["t0"])])
    k_audio = place(kyl, sr_k, [(0.00, 14.47, seg["K-A"]["t0"]), (14.99, 17.22, seg["K-C"]["t0"])])
    os.makedirs(TRACK_DIR, exist_ok=True)
    cp = os.path.join(TRACK_DIR, "cartman_timeline.wav")
    kp = os.path.join(TRACK_DIR, "kyle_timeline.wav")
    write_wav(cp, c_audio); write_wav(kp, k_audio)
    mix = np.clip(c_audio + k_audio, -1, 1)
    mixp = os.path.join(TRACK_DIR, "mix_timeline.wav")
    write_wav(mixp, mix)
    return cp, kp, mixp


# ------------------------------------------------------------------ poses
def base_pose(**over):
    p = copy.deepcopy(animate.BASE)
    p.update(x=0.0, hop=0.0, rot=0.0, scale=1.0, shoe=0, shrug=0, head_dx=0.0, head_dy=0.0,
             head_tilt=0.0, puff=1.0, mouth="REST", tongue_jit=0, brows=None,
             near=animate.NEAR_HANG, far=animate.FAR_HANG,
             eyes=dict(lid=("open",), gaze=(0, 0), pr=11, wide=1.0))
    p.update(over)
    return p


EYE_NEUTRAL = dict(lid=("open",), gaze=(0, 0), pr=11, wide=1.0)
EYE_PIN = dict(lid=("open",), gaze=(0, 0), pr=4.5, wide=1.12)          # shocked: tiny pinpoint pupils
EYE_DOWN = dict(lid=("half", 0.34), gaze=(0, 0.9), pr=11, wide=1.0)    # deadpan, looking at the phone
EYE_BORED = animate.EYE_BORED
EYE_SMUG = animate.EYE_SMUG
EYE_FURY = animate.EYE_COCKY
BLINK = animate.BLINK


def blink_now(t):
    u = int(round(t * FPS)) // 2
    return (u % 40) in (18,)           # one 2-frame blink every ~3.3 s


def cartman_pose(state, t):
    s = state
    p = base_pose(eyes=s.get("eyes", EYE_NEUTRAL), brows=s.get("brows"), near=s.get("near", animate.NEAR_HANG),
                  far=s.get("far", animate.FAR_HANG), scale=s.get("scale", 1.0), x=s.get("x", 0.0),
                  head_tilt=s.get("tilt", 0.0), head_dy=s.get("dy", 0.0))
    if blink_now(t) and not s.get("no_blink"):
        p["eyes"] = BLINK
    return p


def kyle_pose(state, t):
    s = state
    p = base_pose(eyes=s.get("eyes", EYE_NEUTRAL), brows=s.get("brows"), near=s.get("near", animate.NEAR_HANG),
                  far=s.get("far", animate.FAR_HANG), scale=s.get("scale", 1.0), x=s.get("x", 0.0),
                  head_tilt=s.get("tilt", 0.0), head_dy=s.get("dy", 0.0))
    if blink_now(t) and not s.get("no_blink"):
        p["eyes"] = BLINK
    return p


# ------------------------------------------------------------------ scene schedule
def scene_at(t):
    """Returns dict: bg, chars [(who, cam, state)], overlay."""
    if t >= 38.9:
        return dict(bg="black", chars=[], overlay=None)
    if t < 4.7:
        return dict(bg="cabin", chars=[("C", CAM_WIDE, dict(x=-120, eyes=EYE_SMUG, brows=animate.BROW_COCKY,
                                                             near=animate.NEAR_POINT))], overlay="phone")
    if t < 9.2:
        return dict(bg="cabin", chars=[("C", CAM_CLOSE, dict(eyes=EYE_SMUG, brows=animate.BROW_COCKY,
                                                             near=animate.NEAR_POINT))], overlay=None)
    if t < 12.2:
        return dict(bg="cabin", chars=[("K", CAM_CLOSE, dict(eyes=EYE_FURY, brows=animate.BROW_ANGRY,
                                                             near=animate.NEAR_SHRUG_A, far=animate.FAR_SHRUG_A))],
                    overlay=None)
    if t < 24.2:
        return dict(bg="cutaway", chars=[], overlay=None)
    if t < 29.4:
        return dict(bg="cabin", chars=[("C", CAM_CLOSE, dict(eyes=EYE_PIN, brows=animate.BROW_UP,
                                                             near=animate.NEAR_SHRUG_A, far=animate.FAR_SHRUG_A))],
                    overlay=None)
    if t < 32.4:
        return dict(bg="cabin", chars=[("K", CAM_CLOSE, dict(eyes=EYE_BORED, brows=None))], overlay=None)
    if t < 34.6:
        return dict(bg="phone", chars=[], overlay="price")
    if t < 36.7:
        return dict(bg="cabin", chars=[("C", CAM_CLOSE, dict(eyes=EYE_FURY, brows=animate.BROW_ANGRY,
                                                             near=animate.NEAR_HIP))], overlay=None)
    if t < 37.8:
        return dict(bg="cabin", chars=[("K", CAM_WIDE, dict(x=-205, scale=0.82, eyes=EYE_NEUTRAL, brows=None)),
                                       ("C", CAM_WIDE, dict(x=205, scale=0.82, eyes=EYE_NEUTRAL, brows=None))],
                    overlay=None)
    return dict(bg="cabin", chars=[("C", CAM_CLOSE, dict(eyes=EYE_DOWN, brows=None, near=animate.NEAR_HANG))],
                overlay=None)


# ------------------------------------------------------------------ backgrounds
def build_cabin(grain):
    cv = Canvas.solid(C("#C9D3DE"), grain)
    S = SM
    cv.piece([poly(C("#B4C0CE"), rrect(0, 0, 1200, 0, 0)) if False else poly(C("#B4C0CE"), [(0, 1230), (1080, 1230), (1080, 1420), (0, 1420)])],
             S, shadow=None, bevel=False, ps=1, grain=True)
    # window: flat frame, sky, flat white clouds (no shadows)
    cv.piece([poly(C("#E9EEF3"), rrect(540, 470, 840, 600, 70))], S, shadow=None, bevel=False, ps=1)
    cv.piece([poly(C("#9CC3E6"), rrect(540, 470, 800, 560, 56))], S, shadow=None, bevel=False, ps=1)
    cl = []
    for (x, y, s) in ((380, 540, 1.0), (700, 430, 0.8), (640, 610, 1.1)):
        cl.append(poly(C("#F4F8FC"), ellipse(x, y, 150 * s, 36 * s, 40)))
        cl.append(poly(C("#F4F8FC"), ellipse(x + 90 * s, y - 18 * s, 90 * s, 30 * s, 36)))
    cv.piece(cl, S, shadow=None, bevel=False, ps=1)
    # overhead bin + seat tops (below the feet line)
    cv.piece([poly(C("#E3E8EE"), rrect(540, 110, 1000, 150, 36))], S, shadow=None, bevel=False, ps=1)
    cv.piece([poly(C("#3E5A7A"), rrect(270, 1690, 560, 460, 60)),
              poly(C("#3E5A7A"), rrect(810, 1690, 560, 460, 60)),
              poly(C("#2E4A68"), rrect(540, 1960, 1100, 120, 20))], S, shadow=None, bevel=False, ps=1)
    return cv.img.copy()


def build_cutaway(grain):
    cv = Canvas.solid(C("#1E2B4F"), grain)
    S = SM
    cv.piece([poly(C("#A9C4E2"), [(0, 1100), (1080, 1100), (1080, 1920), (0, 1920)])], S, shadow=None, bevel=False, ps=1)
    cv.piece([poly(C("#3C8F8A"), ellipse(540, 2350, 1250, 1250, 120))], S, shadow=None, bevel=False, ps=1)
    cv.piece([poly(C("#5BAE6A"), ellipse(330, 1420, 130, 34, 40)), poly(C("#5BAE6A"), ellipse(780, 1500, 160, 40, 40))],
             S, shadow=None, bevel=False, ps=1)
    stars = [poly(C("#FFFFFF"), ellipse(x, y, 3, 3, 8)) for x, y in
             ((120, 180), (300, 90), (860, 140), (960, 330), (180, 520), (900, 620), (80, 760), (1000, 820))]
    cv.piece(stars, S, shadow=None, bevel=False, ps=1)
    # satellite (space, top)
    sat = [poly(C("#B8C2CC"), rrect(540, 380, 120, 84, 10)),
           poly(C("#2E4A7D"), rrect(400, 380, 120, 150, 6)), poly(C("#2E4A7D"), rrect(680, 380, 120, 150, 6)),
           line(C("#8FA3BF"), [(400, 330), (680, 430)], 4), poly(C("#B8C2CC"), ellipse(540, 330, 30, 30, 24))]
    cv.piece(sat, S, shadow=None, bevel=False, ps=1)
    # small South Park plane: fuselage, tail, dome on the roof
    plane = [poly(C("#F4F6F8"), capsule((330, 930), (750, 930), 48, 40)),
             poly(C("#D92B2B"), [(730, 930), (790, 860), (790, 930)]),
             poly(C("#BFE6F5"), ellipse(540, 884, 44, 28, 28)),
             poly(C("#2E4A7D"), ellipse(540, 885, 20, 14, 16))]
    cv.piece(plane, S, shadow=None, bevel=False, ps=1)
    # cell tower on the ground
    tower = [poly(C("#8A8F98"), [(616, 1110), (664, 1110), (640, 1010)]),
             line(C("#5F646D"), [(620, 1070), (660, 1040)], 5), line(C("#5F646D"), [(660, 1070), (620, 1040)], 5)]
    cv.piece(tower, S, shadow=None, bevel=False, ps=1)
    return cv.img.copy()


def dash_lines(pts, offset, dash=46, gap=30, width=12, color="#F7C600"):
    out = []
    pts = np.asarray(pts, float)
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        L = np.linalg.norm(b - a)
        if L < 1:
            continue
        d = (b - a) / L
        period = dash + gap
        s = -(offset % period)
        while s < L:
            s0, s1 = max(0, s), min(L, s + dash)
            if s1 > s0:
                out.append(line(C(color), [tuple(a + d * s0), tuple(a + d * s1)], width))
            s += period
    return out


# ------------------------------------------------------------------ rendering
def _init():
    grain = make_grain(os.path.join(ASSETS, "paper_grain.png"))
    cp, kp, mp = build_tracks()
    tc, _ = lipsync.analyse(cp, N, hard_rest_from=None)
    tk, _ = lipsync.analyse(kp, N, hard_rest_from=None)
    _G.update(grain=grain, vig=engine.vignette(0.10), track={"C": tc, "K": tk},
              cabin=build_cabin(grain), cutaway=build_cutaway(grain))
    _G["font_caps"] = ImageFont.truetype(FONT_B, 74)
    _G["font_price"] = ImageFont.truetype(FONT_B, 230)
    _G["font_flight"] = ImageFont.truetype(FONT_B, 112)
    _G["caps"] = build_captions()


def build_captions():
    caps = []
    for s in TIMELINE["segments"]:
        if s["speaker"] == "both" or "text" not in s:
            continue
        words = s["text"].replace("—", " ").split()
        groups = [words[i:i + 4] for i in range(0, len(words), 4)]
        span = s["t1"] - s["t0"]
        step = span / max(1, len(groups))
        for j, g in enumerate(groups):
            caps.append((s["t0"] + j * step, s["t0"] + (j + 1) * step, " ".join(g)))
    return caps


def caption_at(t):
    for a, b, txt in _G["caps"]:
        if a <= t < b:
            return txt
    return None


def draw_caption(img, txt):
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    words = txt.split()
    lines = [txt] if len(txt) <= 18 else [" ".join(words[:len(words) // 2 + len(words) % 2]), " ".join(words[len(words) // 2 + len(words) % 2:])]
    y = 1440 - (len(lines) - 1) * 46
    for ln in lines:
        d.text((540, y), ln, font=_G["font_caps"], fill=(255, 255, 255), anchor="mm",
               stroke_width=5, stroke_fill=(0, 0, 0))
        y += 92
    return np.asarray(im)


def render_frame(fp):
    """fp = even frame index (stepped on twos)."""
    t = fp / FPS
    sp = scene_at(t)
    if sp["bg"] == "black":
        return np.zeros((H, W, 3), np.uint8)
    if sp["bg"] == "phone":
        flash = (fp // 2) % 2 == 0
        bgc = "#E0262B" if flash else "#17171C"
        txt = "#FFFFFF" if flash else "#E0262B"
        im = Image.new("RGB", (W, H), engine.hexrgb(bgc))
        d = ImageDraw.Draw(im)
        d.text((540, 860), "$24.99", font=_G["font_price"], fill=engine.hexrgb(txt), anchor="mm")
        d.text((540, 1040), "/ FLIGHT", font=_G["font_flight"], fill=engine.hexrgb(txt), anchor="mm")
        img = np.asarray(im)
    else:
        cv = Canvas(_G[sp["bg"]].copy(), _G["grain"])
        if sp["bg"] == "cutaway":
            ph = (fp - 12 * FPS) if False else None
            t1 = max(0.0, t - 12.2); t2 = max(0.0, t - 17.8)
            off1 = int(t1 * 12) * 12
            off2 = int(t2 * 12) * 12
            seg1 = dash_lines([(540, 975), (640, 1100)], off1)
            seg2 = dash_lines([(540, 890), (540, 430)], off2) + dash_lines([(540, 430), (600, 1120)], off2)
            if t >= 12.2:
                cv.piece(seg1 if t < 17.8 else seg2 * 0 + seg1, SM, shadow=None, bevel=False, ps=1, grain=False)
            if t >= 17.8:
                cv.piece(seg2, SM, shadow=None, bevel=False, ps=1, grain=False)
        if sp["bg"] == "cabin" and sp["overlay"] == "phone":
            # paper phone prop with a stepped loading wheel
            a0 = (fp // 2) * 30 % 360
            arc = [(690 + 58 * math.cos(math.radians(a0 + k * 12)), 1010 + 58 * math.sin(math.radians(a0 + k * 12)))
                   for k in range(0, 26)]
            prop = [poly(C("#2B2B33"), rrect(690, 1010, 300, 540, 44)),
                    poly(C("#E6EEF5"), rrect(690, 1010, 260, 480, 30)),
                    line(C("#F4524A"), arc, 14)]
            cv.piece(prop, SM, shadow=None, bevel=False, ps=1, grain=False)
        for who, cam, state in sp["chars"]:
            if who == "C":
                pose = cartman_pose(state, t); rig = character
                pose["mouth"] = _G["track"]["C"].get(fp, "REST")
            else:
                pose = kyle_pose(state, t); rig = kyle
                pose["mouth"] = _G["track"]["K"].get(fp, "REST")
            for name, shapes, M, kw in rig.build(pose, cam.layer(1.0)):
                if isinstance(shapes, engine.Sprite):
                    cv.sprite(shapes, M, anchor=(M[0, 2], M[1, 2]), **kw)
                else:
                    cv.piece(shapes, M, anchor=(M[0, 2], M[1, 2]), **kw)
        img = cv.finish(_G["vig"])
    cap = caption_at(t)
    if cap:
        img = draw_caption(img, cap)
    return img


def _job(args):
    fp, outdir = args
    Image.fromarray(render_frame(fp)).save(os.path.join(outdir, f"f_{fp:05d}.png"), compress_level=1)
    return fp


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", help="comma list of frames")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    t0 = time.time()
    if a.preview:
        out = os.path.join(HERE, "preview"); os.makedirs(out, exist_ok=True)
        _init()
        for fr in map(int, a.preview.split(",")):
            fp = fr - fr % 2
            Image.fromarray(render_frame(fp)).save(os.path.join(out, f"e_{fr:05d}.png"))
            print("frame", fr, f"{time.time() - t0:.0f}s", flush=True)
        return

    framedir = os.path.join(HERE, "frames"); shutil.rmtree(framedir, ignore_errors=True); os.makedirs(framedir)
    os.makedirs(OUT, exist_ok=True)
    _init()
    unique = list(range(0, N, 2))
    with Pool(a.workers, initializer=_init) as pool:
        for i, fp in enumerate(pool.imap_unordered(_job, [(fp, framedir) for fp in unique])):
            print(f"\rposes {i + 1}/{len(unique)} ({time.time() - t0:.0f}s)", end="", flush=True)
    print()
    for fp in unique:
        shutil.copyfile(os.path.join(framedir, f"f_{fp:05d}.png"), os.path.join(framedir, f"f_{fp + 1:05d}.png"))
    mix = os.path.join(TRACK_DIR, "mix_timeline.wav")
    mp4 = os.path.join(OUT, "explainer_9x16_24fps.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "24", "-start_number", "0",
                    "-i", os.path.join(framedir, "f_%05d.png"), "-i", mix,
                    "-map", "0:v", "-map", "1:a", "-t", f"{N / FPS}",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-preset", "slow", "-r", "24",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", mp4], check=True)
    print("wrote", mp4, f"({time.time() - t0:.0f}s)")


if __name__ == "__main__":
    main()
