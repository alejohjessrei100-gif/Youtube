"""Audio -> South Park viseme track (stepped on twos, 1-frame audio lead).

Pipeline: decode VO -> for every 2-frame pose window (12 poses / sec) measure level,
spectral colour and LPC formants -> pick one of the 10 library visemes -> light
de-chatter pass.  The window is read ONE FRAME EARLY (LEAD) so the mouth snaps
open just before the sound is heard, as the South Park skill specifies.
"""
import subprocess
import numpy as np

FPS = 24
LEAD = 1  # mouth leads audio by one frame

VISEMES = ["REST", "MBP", "AH", "EH", "OO", "EE", "FV", "L_TH", "SCREAM", "FROWN"]


def load_audio(path, sr=16000):
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
        check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy(), sr


def analyse(path, n_frames=120, hard_rest_from=None):
    x, sr = load_audio(path)
    wins = []
    for f in range(0, n_frames, 2):
        t0 = (f + LEAD) / FPS
        seg = x[int(t0 * sr):int((t0 + 2 / FPS) * sr)]
        if len(seg) < 200:
            wins.append(dict(f=f, rms=0.0, hi=0.0, cen=0.0, vc=0.0)); continue
        rms = float(np.sqrt(np.mean(seg ** 2)))
        spec = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2
        fr = np.fft.rfftfreq(len(seg), 1 / sr)
        tot = spec.sum() + 1e-12
        hi = float(spec[fr > 3500].sum() / tot)               # fricative-ness
        cen = float((spec * fr).sum() / tot)
        m = (fr > 120) & (fr < 3200)                           # vowel-ish band only
        vc = float((spec[m] * fr[m]).sum() / (spec[m].sum() + 1e-12))
        wins.append(dict(f=f, rms=rms, hi=hi, cen=cen, vc=vc))
    peak_rms = max(w["rms"] for w in wins)
    GATE = 0.004
    voiced = [w["vc"] for w in wins if w["rms"] >= GATE and w["hi"] <= 0.5]
    q15, q55, q85 = np.quantile(voiced, [0.15, 0.55, 0.85])

    shapes = []
    for i, w in enumerate(wins):
        r = w["rms"]
        prev_r = wins[i - 1]["rms"] if i else 0
        next_r = wins[i + 1]["rms"] if i + 1 < len(wins) else 0
        if r < GATE:
            # lips pressed just before a burst inside a word -> M/B/P
            shapes.append("MBP" if (next_r > 0.02 and prev_r > 0.008) else "REST"); continue
        if r < 0.45 * min(prev_r, next_r) and prev_r > 0.01 and next_r > 0.01:
            shapes.append("MBP"); continue
        if w["hi"] > 0.5 or w["cen"] > 3600:
            shapes.append("EE" if w["cen"] > 4800 else "FV"); continue
        lvl = r / peak_rms
        if w["vc"] <= q15: s = "OO"
        elif w["vc"] <= q55: s = "AH"
        elif w["vc"] <= q85: s = "EH"
        else: s = "EE"
        if s == "AH" and lvl < 0.3: s = "EH"
        if s in ("AH", "EH") and lvl > 0.8: s = "SCREAM"
        if s == "EH" and w["vc"] < q55 * 1.05 and 0.3 < lvl < 0.5: s = "L_TH"
        shapes.append(s)

    # trailing decay after the last loud syllable -> deadpan REST_NEUTRAL
    last_loud = max(i for i, w in enumerate(wins) if w["rms"] > 0.2 * peak_rms)
    for i in range(last_loud + 2, len(shapes)):
        shapes[i] = "REST"
    if hard_rest_from is not None:
        for i in range(len(shapes)):
            if wins[i]["f"] >= hard_rest_from:
                shapes[i] = "REST"
    # de-chatter: drop single-window flickers between two identical neighbours
    for i in range(1, len(shapes) - 1):
        if shapes[i - 1] == shapes[i + 1] != shapes[i] and shapes[i] not in ("MBP", "REST"):
            shapes[i] = shapes[i - 1]
    track = {}
    for w, s in zip(wins, shapes):
        track[w["f"]] = s
        track[w["f"] + 1] = s  # held for the full 2-frame step
    levels = {w["f"]: w["rms"] / (peak_rms + 1e-9) for w in wins}
    return track, levels


if __name__ == "__main__":
    import sys
    tr, lv = analyse(sys.argv[1])
    for f in range(0, 120, 2):
        print(f"{f:3d} {f/24:5.2f}s {tr[f]:7s} {'#' * int(lv[f] * 40)}")
