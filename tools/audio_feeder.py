"""Sound for "Squirrel-Proof Feeder": the 1.25x voice; a night parking lot (city hum, crickets, a far siren), a 1974 porch (crickets,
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
def pat(seed):
    n = int(0.05 * SR)
    return (lp(noise(n, seed), 2600) + 0.5 * np.sin(2 * np.pi * 180 * tt(n)) * np.exp(-tt(n) * 60)) * env(n, 0.001, 0.035)
def thump(seed=7, f=95, dur=0.3):
    n = int(dur * SR); return (lp(noise(n, seed), 400) + 0.9 * np.sin(2 * np.pi * f * tt(n))) * np.exp(-tt(n) * 16)
def puff(dur=0.35, seed=3):
    n = int(dur * SR); return lp(noise(n, seed), 1800) * np.exp(-tt(n) * 9) * env(n, 0.004, 0.1)
def crunch(seed=1):
    n = int(0.06 * SR); return (bp(noise(n, seed), 1200, 6500) + 0.5 * np.sin(2 * np.pi * 420 * tt(n)) * np.exp(-tt(n) * 80)) * np.exp(-tt(n) * 45)
def boing(f0=260, dur=0.35):
    n = int(dur * SR); t = tt(n); f = f0 * (1 + 0.8 * np.exp(-t * 9) * np.sin(2 * np.pi * 7 * t))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7) * env(n, 0.003, 0.08)
def tweet(f0=3200, dur=0.22, seed=1):
    n = int(dur * SR); t = tt(n); f = f0 * (1 + 0.25 * np.sin(2 * np.pi * 17 * t) + 0.3 * t / dur)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.linspace(0, np.pi, n)) ** 1.5
def squeak(f0=1500, dur=0.14):
    n = int(dur * SR); t = tt(n); f = np.linspace(f0, f0 * 1.7, n)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.linspace(0, np.pi, n)) ** 1.2
def slidesq(dur=0.4, seed=2):
    n = int(dur * SR); t = tt(n); f = np.linspace(2600, 900, n)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.6 + bp(noise(n, seed), 1500, 5000) * 0.4) * env(n, 0.01, 0.1)
def crack(seed=4):
    n = int(0.5 * SR); t = tt(n)
    return (bp(noise(n, seed), 300, 4500) * np.exp(-t * 7) + 0.7 * lp(noise(n, seed + 1), 900) * np.exp(-t * 14)) * env(n, 0.001, 0.15)
def whir(dur, f0=180, f1=900):
    n = int(dur * SR); t = tt(n); f = np.linspace(f0, f1, n)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.35 + bp(noise(n, 9), 400, 2500) * 0.5) * env(n, 0.04, 0.15)
def tink(f, dur=0.5):
    n = int(dur * SR); t = tt(n); return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2.01 * f * t)) * np.exp(-t * 9) * env(n, 0.001, 0.1)
def chime2(f, dur=1.4):
    n = int(dur * SR); t = tt(n)
    return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 2.8) * env(n, 0.003, 0.2)
def hmph(dur=0.6):
    n = int(dur * SR); t = tt(n); f = np.linspace(150, 95, n)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.5 * lp(noise(n, 5), 500)) * np.sin(np.linspace(0, np.pi, n)) ** 0.8
# the squirrels' patter (12 of them: kept quiet)
for k, s in enumerate(E["steps"]):
    S(pat(100 + k), s["t"], 24 if s["i"] else 19)
# every part building in: a thump and a puff of dust
for name, under in [("bag", 12), ("wire", 12), ("dome", 12), ("cone", 12), ("cage", 10), ("pole", 11), ("decoy", 9), ("table", 11), ("flag", 14)]:
    S(thump(3, 110, 0.3), E[name] + 0.3, under); S(puff(0.4, 6), E[name] + 0.32, 15)
# the hero's moments
S(whoosh(0.35, 300, 1700, 3), 3.15, 15); S(thump(9, 120, 0.2), 3.58, 14)            # lands on the branch
S(whoosh(1.3, 700, 2400, 4), E["slides"] + 0.05, 17)                                  # the zipline
S(whoosh(0.3, 500, 1800, 5), E["flips"] + 0.1, 15); S(boing(300, 0.45), E["drops"], 13)  # the dome flip
S(whir(E["stop"] - E["cone"], 160, 1100), E["cone"] + 0.25, 15)                       # the cone spins up
S(whoosh(0.5, 400, 2400, 6), E["throws"], 12); S(thump(11, 70, 0.4), E["grass"] + 0.05, 8); S(boing(220, 0.5), E["grass"] + 0.12, 13)
S(thump(8, 150, 0.25), E["stop"] + 0.0, 12); S(whir(0.3, 900, 120), E["stop"], 15)   # the stick wedges the cone
S(whoosh(0.4, 500, 2200, 7), 29.0, 16)
for a in (E["throws"] + 0.02,):
    pass
# eating: hero nibbles and the friends gnaw the branch
for a, b, g, ds in [(4.65, 5.4, 15, 0.14), (10.55, 11.05, 15, 0.14), (14.5, 15.1, 15, 0.14), (22.05, 22.75, 15, 0.14), (29.95, 30.75, 12, 0.045)]:
    k = 0; t0 = a
    while t0 < b: S(crunch(20 + k), t0, g); t0 += ds * (0.8 + 0.4 * ((k * 7) % 5) / 4); k += 1
for k in range(40): S(crunch(200 + k), 44.6 + 0.07 * k * (1 + 0.5 * ((k * 3) % 4)), 20)
S(crack(4), E["brk"] - 0.35, 11); S(crack(5), E["brk"], 6); S(thump(5, 60, 0.6), E["brk"] + 0.35, 7)
S(thump(12, 90, 0.3), E["brk"] + 0.62, 8)                                             # the feeder lands on the pole
for k, a in enumerate((34.5, 36.1)):
    S(slidesq(0.4, 20 + k), a, 14); S(boing(250 + 40 * k, 0.4), a + 0.42, 14)
S(squeak(1700, 0.16), 17.0, 17); S(squeak(1300, 0.16), 21.5, 17); S(squeak(1900, 0.18), 24.6, 17)
for k in range(11): S(squeak(1200 + 90 * k, 0.12), E["friendsA"][k] + 0.2, 20)
# birds: first visit, the cage bird, the pole birds
for a in (2.1, 2.5, 25.3, 26.0, 26.9, 44.2, 44.9, 45.6, 46.5): S(tweet(3000 + 200 * (int(a * 10) % 4), 0.2, int(a * 10)), a, 17)
# the peanut: roll, tick, grab pop
for k in range(12): S(pat(300 + k), E["nutA"] + 0.5 + 0.035 * k, 21)
S(boing(520, 0.2), 44.42, 17)
# lights tinks, the neighbour's hmph, the toast
for k in range(11): S(tink(660 * 2 ** ((k % 5) / 5), 0.5), E["lights"] + 0.02 + 0.07 * k, 17)
S(hmph(0.7), E["neighbor"] + 0.45, 12)
for k, f in enumerate([523.3, 659.3, 784.0, 1046.5]): S(chime2(f, 1.8), E["congrats"] + 0.05 + 0.09 * k, 11)
for k in range(5): S(squeak(1300 + 140 * k, 0.15), E["congrats"] + 0.3 + 0.13 * k, 16)
S(whoosh(0.4, 600, 2400, 8), E["flag"] + 0.05, 15)
# beds: day birds + a lawn-mower hum far off + insects; dusk: crickets and a soft wind
bed = np.zeros(N)
def seg(a, b, x, g): return x / rms(x) * SRMS * db(g) * gate(a, b, 0.2)
bed += seg(cut[0], cut[1], bp(noise(N, 61), 200, 1200) * (0.8 + 0.2 * np.sin(t_all * 0.7)), -34)
bird = np.zeros(N); rng = np.random.default_rng(5); at = 0.4
while at < cut[1] - 0.3:
    f0 = 2800 + rng.random() * 1800
    for j in range(3): place(bird, tweet(f0 * (1 + 0.06 * j), 0.12, int(at * 10) + j) * SRMS * db(-24), at + j * 0.14)
    at += 1.0 + rng.random() * 1.3
bed += bird
bed += seg(cut[1], TOTAL, lp(noise(N, 62), 400) * (0.7 + 0.3 * np.sin(t_all * 0.9)), -37)
cr = np.zeros(N); at = cut[1]
while at < TOTAL - 0.1:
    n = int(0.05 * SR); place(cr, np.sin(2 * np.pi * 4300 * tt(n)) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 60 * tt(n)))) * env(n, 0.005, 0.01) * SRMS * db(-19), at); at += 0.33 + rng.random() * 0.08
bed += cr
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
fx *= db(-4.5)
bed *= db(11); mus *= db(-8.2)
out = (v + fx + bed + mus) * np.clip((TOTAL - t_all) / 0.5, 0, 1)
with wave.open(str(ROOT / "out/feeder/premaster.wav"), "wb") as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR)
    f.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes())
R = lambda a: 20 * np.log10(np.sqrt(np.mean(a.astype(float) ** 2)) + 1e-9)
print("ok", round(len(out) / SR, 2), "s"); print("stem RMS dB  voice %.1f  fx %.1f  bed %.1f  music %.1f" % (R(v), R(fx), R(bed), R(mus)))
