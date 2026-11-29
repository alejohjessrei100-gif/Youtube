"""Sound for "Squirrel-Proof Feeder" (every effect and both beds are Mixkit sound effects, fetched by tools/assets/fetch_mixkit.py;
only the score is synthesized): the 1.25x voice; a night parking lot (city hum, crickets, a far siren), a 1974 porch (crickets,
a distant dog); SFX on cues (flashlight clicks, footsteps, radio, the grab, the flashlight clatter and roll, porch switch,
phone ticks, a chorus of clicks); a soft piano score, mystery then warm.
    node /tmp/fe.js > out/feeder/events.json; python tools/audio_flashes.py; tools/master.sh out/flashes/premaster.wav public/audio/flashes-mix.mp3"""
import json, subprocess, wave
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt

ROOT = Path(__file__).resolve().parent.parent
SR = 48000
TOTAL = 55.9
N = int(TOTAL * SR)
E = json.loads((ROOT / "out/feeder/events.json").read_text())
CUTS = E["cuts"] + [TOTAL]


def lp(x, f, o=2): return sosfilt(butter(o, min(f, SR * 0.45), "low", fs=SR, output="sos"), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, "high", fs=SR, output="sos"), x)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, min(hi, SR * 0.45)], "band", fs=SR, output="sos"), x)
def noise(n, seed): return np.random.default_rng(seed).standard_normal(n)
def tt(n): return np.arange(n) / SR
def db(x): return 10 ** (x / 20)
def rms(x): return float(np.sqrt(np.mean(x ** 2)) + 1e-12)


def env(n, a=0.005, r=0.05):
    e = np.ones(n)
    na, nr = max(1, int(a * SR)), max(1, int(r * SR))
    e[:na] = np.linspace(0, 1, na)
    e[-nr:] *= np.linspace(1, 0, nr)
    return e


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64)


def place(buf, clip, t, gain=1.0):
    i = int(t * SR)
    if i >= len(buf) or i + len(clip) <= 0:
        return
    a, b = max(0, i), min(len(buf), i + len(clip))
    buf[a:b] += clip[a - i: b - i] * gain


# ------------------------------------------------------------------ voice
v = np.zeros(N)
x = load(ROOT / "out/feeder/vo.wav")
v[: min(N, len(x))] = x[:N]
v = v / np.abs(v).max() * 0.7
VPEAK = np.abs(v).max()
SRMS = rms(v[np.abs(v) > 0.02])
duck = lp(np.abs(v), 3, 1)
duck /= duck.max() + 1e-9
t_all = tt(N)


def level(clip, under=8.0):
    c = clip / (np.abs(clip).max() + 1e-9) * VPEAK * db(-(under - 5))
    w = int(0.1 * SR)
    if len(c) > w:
        loud = max(rms(c[i: i + w]) for i in range(0, len(c) - w, w // 4))
        cap = SRMS * db(0)
        if loud > cap:
            c *= cap / loud
    return c


fx = np.zeros(N)
SFX = ROOT / "assets/sfx"
def P(name, at, under=8.0): place(fx, level(load(SFX / name), under), at)
def S(clip, at, under=8.0): place(fx, level(clip, under), at)


def gate(a, b, fade=0.12):
    return np.clip((t_all - a) / fade, 0, 1) * np.clip((b - t_all) / fade, 0, 1)


# synthesized one-shots
def click(seed=1):
    n = int(0.03 * SR)
    return (bp(noise(n, seed), 1500, 6000) + 0.6 * np.sin(2 * np.pi * 900 * tt(n))) * env(n, 0.001, 0.02)


def step(seed, hard=True):
    n = int(0.09 * SR)
    s = lp(noise(n, seed), 1800 if hard else 900) + 0.8 * np.sin(2 * np.pi * 95 * tt(n)) * np.exp(-tt(n) * 40)
    return s * env(n, 0.002, 0.07)


def scratch(dur=0.18, seed=1):
    n = int(dur * SR)
    s = bp(noise(n, seed), 2500, 7000) * env(n, 0.004, 0.04)
    return s * (0.6 + 0.4 * np.sin(tt(n) * 2 * np.pi * 38))


def whoosh(dur=0.32, f0=400, f1=2600, seed=5):
    n = int(dur * SR)
    nz = noise(n, seed)
    out = np.zeros(n)
    seg = n // 8
    for k in range(8):
        f = f0 + (f1 - f0) * (k / 7)
        out[k * seg:(k + 1) * seg] = bp(nz, f * 0.6, f * 1.4)[k * seg:(k + 1) * seg]
    return out * np.sin(np.linspace(0, np.pi, n)) ** 1.5


def rip(dur=0.35, seed=8):
    n = int(dur * SR)
    s = bp(noise(n, seed), 800, 6000)
    crackle = (np.random.default_rng(seed).random(n) < 0.02).astype(float)
    return (s * 0.6 + lp(crackle, 4000) * 4) * env(n, 0.005, 0.08)


def beep(f=1000, dur=0.12):
    n = int(dur * SR)
    return np.sin(2 * np.pi * f * tt(n)) * env(n, 0.003, 0.03)


def sting():
    n = int(1.2 * SR)
    t = tt(n)
    s = sum(np.sin(2 * np.pi * f * t) * a for f, a in [(55, 1.0), (82.4, 0.6), (116.5, 0.5), (164.8, 0.35)])
    return (s * np.exp(-t * 2.2) + 0.5 * lp(noise(n, 3), 400) * np.exp(-t * 6)) * env(n, 0.004, 0.2)


def jingle(seed=4):
    n = int(0.45 * SR)
    out = np.zeros(n)
    rng = np.random.default_rng(seed)
    for k in range(6):
        f = 2400 + rng.random() * 2600
        at = int(rng.random() * 0.25 * SR)
        m = n - at
        out[at:] += np.sin(2 * np.pi * f * tt(m)) * np.exp(-tt(m) * 18) * (0.5 + rng.random() * 0.5)
    return out


def chirp(f0, f1, dur):
    n = int(dur * SR)
    f = np.linspace(f0, f1, n)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.linspace(0, np.pi, n)) ** 2






cut = E["cuts"]
MK = ROOT / "assets/sfx/mixkit"
_mk = {}
def mk(i):
    if i not in _mk: _mk[i] = load(MK / f"{i}.mp3")
    return _mk[i]
def rate(x, r):
    n = max(2, int(len(x) / r)); return np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x)
def cutc(x, a=0.0, b=None, fade=0.015):
    i, j = int(a * SR), int((b if b is not None else len(x) / SR) * SR)
    y = x[i:j].copy(); nf = int(fade * SR)
    if len(y) > 2 * nf: y[:nf] *= np.linspace(0, 1, nf); y[-nf:] *= np.linspace(1, 0, nf)
    return y
def M(i, at, under, r=1.0, a=0.0, b=None): S(cutc(rate(mk(i), r), a, b), at, under)
rng = np.random.default_rng(11)
# the squirrels' patter: group each squirrel's run cycles into runs, play a slice of the scurrying clip per run
runs = []
by = {}
for s in E["steps"]: by.setdefault(s["i"], []).append(s["t"])
for i, ts in by.items():
    a = ts[0]; p = ts[0]
    for t in ts[1:] + [1e9]:
        if t - p > 0.25:
            if p - a > 0.08: runs.append((i, a, p))
            a = t
        p = t
for i, a, b in runs:
    dur = min(1.6, b - a + 0.1); off = rng.random() * max(0.0, 1.65 - dur)
    M(37, a, 18 if i == 0 else 23, 1.0 + 0.2 * (i % 3) / 3, off, off + dur)
# every part building in: a light pop as it appears, a thud as it lands
for name, thud, under in [("bag", 2151, 13), ("wire", 2151, 13), ("dome", 2151, 13), ("cone", 2151, 13), ("cage", 2182, 11), ("pole", 2182, 10), ("decoy", 3141, 9), ("table", 3141, 10)]:
    M(3005, E[name] + 0.02, 15); M(thud, E[name] + 0.3, under, 1.0, 0.0, 0.5)
M(2350, E["flag"] + 0.05, 14, 1.0, 0.0, 2.2)
# the hero's moments
M(1489, 3.15, 17, 1.3, 0.0, 0.9); M(2151, 3.58, 14, 1.2)
M(2888, E["slides"] + 0.05, 15); M(1489, E["slides"] + 0.1, 19, 1.5, 0.0, 1.0)         # the zipline
M(1490, E["flips"] + 0.1, 16, 1.2, 0.0, 1.0); M(2894, E["drops"], 13, 1.1)               # the dome flip
for k, d in enumerate([0.2, 1.6, 3.0, 4.3]): M(2647, E["cone"] + d, 18, 1.0 + 0.1 * k)  # the cone spins
M(1489, E["throws"], 12, 0.9, 0.0, 1.2); M(2498, E["grass"] + 0.05, 10, 1.0, 0.0, 0.9); M(736, E["grass"] + 0.15, 14)
M(2182, E["stop"], 12); M(2895, E["stop"] + 0.03, 16, 1.2)                               # the stick wedges the cone
M(1490, 29.0, 17, 1.0, 0.0, 0.9)
# squeaks
M(1010, 17.0, 16, 1.0, 0.0, 0.8); M(1018, 21.5, 17, 1.0, 0.0, 0.8); M(1013, 24.6, 17, 1.0, 0.0, 0.9)
for k in range(11): M(1019, E["friendsA"][k] + 0.2, 20, 0.85 + 0.06 * k)
# eating: the hero nibbles, the friends gnaw the branch, the squirrels at the cafe
for a, b, under in [(4.65, 5.4, 16), (10.55, 11.05, 17), (14.5, 15.1, 17), (22.05, 22.75, 16)]: M(2244, a, under, 1.0, 0.0, b - a)
M(2244, 29.95, 13, 1.0, 0.0, 0.95); M(122, 30.0, 15, 1.1, 0.0, 0.8); M(2244, 30.45, 14, 1.2, 0.0, 0.5)
M(120, 44.6, 19, 1.1, 0.0, 3.0); M(122, 46.0, 20, 1.0, 0.0, 1.6)
# the branch cracks and the feeder lands on the pole
M(2945, E["brk"] - 0.4, 12); M(2943, E["brk"] - 0.1, 8); M(3141, E["brk"] + 0.6, 10, 1.0, 0.0, 0.9); M(2182, E["brk"] + 0.62, 9)
for k, a in enumerate((34.5, 36.1)):
    M(395, a, 14, 1.3, 0.0, 0.7); M(736, a + 0.42, 14, 1.0 + 0.1 * k)
# birds
for k, a in enumerate((2.1, 2.5, 25.3, 26.0, 26.9, 44.2, 44.9, 45.6, 46.5)): M([23, 21, 67][k % 3], a, 17, 1.0 + 0.05 * (k % 4), 0.0, 0.9)
M(2702, 2.95, 18, 1.0, 0.0, 1.6); M(2702, 27.85, 18, 1.0, 0.0, 1.6); M(2694, 24.9, 20, 1.0, 0.0, 1.2); M(2694, 43.7, 20, 1.0, 0.0, 1.2)
# the peanut rolls and is grabbed
for k in range(10): M(1920, E["nutA"] + 0.5 + 0.045 * k, 24, 1.3 + 0.03 * k, 0.0, 0.1)
M(2357, 44.42, 15)
# the lights come on, the neighbour glares, the toast
M(3062, E["lights"] + 0.05, 15, 1.0, 0.0, 1.8); M(3083, E["lights"] + 0.55, 17, 1.0, 0.0, 1.4)
M(2876, E["neighbor"] + 0.45, 11)
M(2255, E["congrats"] + 0.0, 13); M(937, E["congrats"] + 0.05, 13); M(518, E["congrats"] + 0.35, 16, 1.0, 0.0, 4.5)
# beds: a garden in the morning, crickets at dusk (Mixkit field recordings)
bed = np.zeros(N)
def segm(a, b, x, g): return x / rms(x) * SRMS * db(g) * gate(a, b, 0.3)
def fitbed(x, dur, start):
    n = int(dur * SR); y = x[int(start * SR):]
    if len(y) < n: y = np.tile(x, int(np.ceil(n / len(x)) + 1))[int(start * SR):]
    return y[:n]
d1 = fitbed(mk(2464), cut[1], 8.0); b1 = np.zeros(N); b1[: len(d1)] = d1; bed += segm(cut[0], cut[1], b1, -29)
d2 = fitbed(mk(2475), TOTAL - cut[1] + 0.5, 10.0); b2 = np.zeros(N); i0 = int(cut[1] * SR); k2 = min(len(d2), N - i0); b2[i0:i0 + k2] = d2[:k2]; bed += segm(cut[1], TOTAL, b2, -30)
def pluck(f, dur=0.5):
    n = int(dur * SR); t = tt(n); return (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(4 * np.pi * f * t) + 0.25 * np.sin(6 * np.pi * f * t)) * np.exp(-t * 7) * env(n, 0.002, 0.1)
def phrase(t0, t1, beat, seq, gdb):
    out = np.zeros(N); k = 0
    while t0 + k * beat < t1:
        f = seq[k % len(seq)]
        if f: place(out, lp(pluck(f), 3200), t0 + k * beat)
        k += 1
    out *= gate(t0, t1, 0.3)
    return out / (rms(out[out != 0]) + 1e-9) * SRMS * db(gdb)
mus = phrase(0.2, E["cage"], 0.3, [261.6, 0, 329.6, 392.0, 0, 329.6, 293.7, 0, 349.2, 440.0, 0, 349.2], -21)
mus += phrase(E["cage"], E["decoy"], 0.27, [293.7, 349.2, 440.0, 349.2, 329.6, 392.0, 493.9, 392.0], -21)
mus += phrase(E["decoy"], cut[1], 0.32, [261.6, 392.0, 329.6, 392.0, 349.2, 440.0, 392.0, 523.3], -20)
mus += phrase(cut[1], TOTAL, 0.38, [261.6, 329.6, 392.0, 523.3, 440.0, 392.0, 349.2, 329.6], -19)
mus *= db(-6) ** np.clip(duck * 1.3, 0, 1)
fx *= db(0) ** np.clip(duck * 1.3, 0, 1)
fx *= db(-2.3)
bed *= db(9); mus *= db(-8.2)
out = (v + fx + bed + mus) * np.clip((TOTAL - t_all) / 0.5, 0, 1)
with wave.open(str(ROOT / "out/feeder/premaster.wav"), "wb") as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR)
    f.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes())
R = lambda a: 20 * np.log10(np.sqrt(np.mean(a.astype(float) ** 2)) + 1e-9)
print("ok", round(len(out) / SR, 2), "s"); print("stem RMS dB  voice %.1f  fx %.1f  bed %.1f  music %.1f" % (R(v), R(fx), R(bed), R(mus)))
