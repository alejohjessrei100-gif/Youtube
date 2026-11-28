"""Self-checks on the finished build. Writes qa/report.json and contact sheets.

- black frames and one-frame flicker (on the rendered frames)
- contact sheets of both videos every 0.5 s
- whisper on the finished sound against the script
- loudness of both files (-14 +/- 0.5 LUFS) and true peak
- the X file under 10 MB; streams, sizes, colour tags
"""
import glob, json, os, re, subprocess, sys
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
sys.path.insert(0, ROOT)
script = json.load(open("script.json"))
words = json.load(open("words.json"))
slug = script["slug"]
V916, V78 = f"out/{slug}_9x16.mp4", f"out/{slug}_x_7x8.mp4"
rep = {}

# --- black frames and flicker ---
files = sorted(glob.glob("frames/f_*.png"))
lum = []
small = []
for p in files:
    im = Image.open(p).convert("L").resize((108, 192))
    a = np.asarray(im, np.float32)
    lum.append(float(a.mean()))
    small.append(a)
black = [i + 1 for i, l in enumerate(lum) if l < 8]
flash22 = words[[s for s in script["scenes"] if s["function"] == "payoff"][0]["pops"][2]["word_index"]]["frame"]
intended = {flash22, flash22 + 1}
flicker = []
cuts = {words[s["start_word"]]["frame"] for s in script["scenes"]}
for i in range(1, len(small) - 1):
    f = i + 1
    d_prev = np.abs(small[i] - small[i - 1]).mean()
    d_next = np.abs(small[i + 1] - small[i]).mean()
    d_skip = np.abs(small[i + 1] - small[i - 1]).mean()
    if d_prev > 18 and d_next > 18 and d_skip < 6 and f not in intended:
        flicker.append(f)
rep["frames"] = len(files)
rep["black_frames"] = black
rep["one_frame_flicker"] = flicker
rep["intended_white_flash_frames"] = sorted(intended)
rep["min_mean_luma"] = round(min(lum), 1)

# --- streams ---
def info(p):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-i", p], capture_output=True, text=True).stderr
    return [l.strip() for l in e.splitlines() if "Stream #" in l or "Duration" in l]
rep["streams_9x16"] = info(V916)
rep["streams_7x8"] = info(V78)
rep["size_9x16_MB"] = round(os.path.getsize(V916) / 1048576, 2)
rep["size_7x8_MB"] = round(os.path.getsize(V78) / 1048576, 2)

# --- loudness ---
def loud(p):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    return {"I": float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1]), "TP": float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)[-1])}
rep["loudness_9x16"] = loud(V916)
rep["loudness_7x8"] = loud(V78)

# --- first sound ---
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", V916, "-ac", "1", "-ar", "48000", "-f", "f32le", "-"],
                     capture_output=True).stdout
au = np.frombuffer(raw, np.float32)
rep["first_sound_s"] = round(float(np.argmax(np.abs(au) > 10 ** (-50 / 20)) / 48000), 3)

# --- whisper on the finished sound ---
from faster_whisper import WhisperModel
import difflib
a16 = subprocess.run(["ffmpeg", "-v", "error", "-i", V916, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                     capture_output=True).stdout
a16 = np.frombuffer(a16, np.float32).copy()
model = WhisperModel("small.en", device="cpu", compute_type="int8", download_root="models/whisper")
segs, _ = model.transcribe(a16, language="en", temperature=0, word_timestamps=True, beam_size=5)
heard = [w for s in segs for w in s.words]
NUM = {"1": "one", "2": "two", "6": "six", "10": "ten", "18": "eighteen", "2020": "twentytwenty"}
nm = lambda x: NUM.get(re.sub(r"[^a-z0-9]", "", x.lower()), re.sub(r"[^a-z0-9]", "", x.lower()))
A = [nm(w["say"]) for w in words]
B = [nm(h.word) for h in heard if nm(h.word)]
sm = difflib.SequenceMatcher(a=A, b=B, autojunk=False)
diffs = [f"{t}: script [{' '.join(A[i1:i2])}] heard [{' '.join(B[j1:j2])}]" for t, i1, i2, j1, j2 in sm.get_opcodes() if t != "equal"]
rep["whisper_final_mismatches"] = diffs
rep["whisper_match_ratio"] = round(sm.ratio(), 4)
# word timing drift vs words.json (start times)
hs = [h for h in heard if nm(h.word)]
drift = []
for t, i1, i2, j1, j2 in sm.get_opcodes():
    if t == "equal":
        for k in range(i2 - i1):
            drift.append(abs(hs[j1 + k].start - words[i1 + k]["start"]))
rep["word_time_drift_max_s"] = round(max(drift), 3) if drift else None
rep["word_time_drift_median_s"] = round(float(np.median(drift)), 3) if drift else None

# --- contact sheets every 0.5 s ---
os.makedirs("qa/sheet_frames", exist_ok=True)
for tag, v in (("9x16", V916), ("7x8", V78)):
    d = f"qa/sheet_frames/{tag}"
    os.makedirs(d, exist_ok=True)
    for p in glob.glob(d + "/*.png"):
        os.remove(p)
    # one tile every 0.5 s, taken at t = 0, 0.5, 1.0 ... (frame 1, 16, 31 ...)
    subprocess.run(["ffmpeg", "-v", "error", "-i", v, "-vf", "select='not(mod(n\\,15))'", "-vsync", "vfr",
                    f"{d}/s_%04d.png"], check=True)
    imgs = sorted(glob.glob(d + "/*.png"))
    # name tiles by their source frame: tile k is at t = (k-1)*0.5 + 0.25 (fps filter centres)
    for half in range(0, len(imgs), 66):
        part = imgs[half:half + 66]
        subprocess.run([sys.executable, "sheet.py", f"qa/sheet_{tag}_{half // 66 + 1}.jpg", "--cols", "11",
                        "--width", "160", "--step", "0.5", "--start", str(half), *part], check=True, capture_output=True)
rep["sheets"] = sorted(glob.glob("qa/sheet_*_*.jpg"))
json.dump(rep, open("qa/report.json", "w"), indent=1)
for k, v in rep.items():
    print(f"{k}: {v}")
