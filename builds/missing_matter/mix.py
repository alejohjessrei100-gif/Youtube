"""Mixes the final soundtrack: audio/voice.wav (+ music/*.mp3|wav if present) -> audio/mix.wav

- Music (only if a file is in music/): trimmed or looped to length, fade in 0.5 s / out 1 s,
  about 19 dB under the voice's speech level (RMS of 50 ms frames above -35 dBFS), rising to
  15 dB under in the last third.
- Effects: none (no ElevenLabs key; Mixkit could not be fetched). sfx/ cues would go here.
- First sound at 0.04 s or later.
- Master to -14 LUFS with a gain + peak limiter at -2.5 dBFS (headroom so AAC stays under -1 dBTP), measured with ebur128.
"""
import glob, json, re, subprocess, sys
import numpy as np
import soundfile as sf

SR = 48000


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def db(x):
    return 20 * np.log10(max(x, 1e-12))


def speech_rms(v):
    n = int(SR * .05)
    fr = v[:len(v) // n * n].reshape(-1, n)
    rms = np.sqrt((fr ** 2).mean(1))
    keep = rms[20 * np.log10(np.maximum(rms, 1e-12)) > -35]
    return float(np.sqrt((keep ** 2).mean())) if len(keep) else float(np.sqrt((v ** 2).mean()))


def main():
    voice = load("audio/voice.wav")
    out = voice.copy()
    notes = []
    music = sorted(glob.glob("music/*.mp3") + glob.glob("music/*.wav"))
    if music:
        m = load(music[0])
        reps = int(np.ceil(len(out) / len(m)))
        m = np.tile(m, reps)[:len(out)]
        sr_ = speech_rms(voice)
        mr = float(np.sqrt((m ** 2).mean())) or 1e-9
        t = np.arange(len(out)) / SR
        dur = len(out) / SR
        under = np.where(t < dur * 2 / 3, -19.0, -19.0 + 4.0 * np.clip((t - dur * 2 / 3) / 1.0, 0, 1))
        gain = (sr_ / mr) * 10 ** (under / 20)
        fade = np.clip(t / .5, 0, 1) * np.clip((dur - t) / 1.0, 0, 1)
        out = out + m * gain * fade
        notes.append(f"music: {music[0]} at -19 dB under speech, -15 dB in the last third")
    else:
        notes.append("music: none (music/ is empty)")
    notes.append("effects: none")
    first = np.argmax(np.abs(out) > 10 ** (-50 / 20)) / SR
    notes.append(f"first sound at {first:.3f} s")
    if first < .04:
        pad = int((.04 - first) * SR) + 1
        out = np.concatenate([np.zeros(pad, np.float32), out])[:len(out)]
        notes.append("padded start to 0.04 s")
    sf.write("audio/premaster.wav", out, SR, subtype="FLOAT")

    # master: gain + peak limiter (-2.5 dBFS, headroom so AAC stays under -1 dBTP),
    # gain adjusted until integrated loudness is -14.0 LUFS
    g = -14.0 - measure("audio/premaster.wav")["integrated_LUFS"]
    for it in range(4):
        af = f"volume={g:.2f}dB,alimiter=limit=0.75:attack=1:release=60:level=false"
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", "audio/premaster.wav", "-af", af,
                        "-ar", str(SR), "-c:a", "pcm_s16le", "audio/mix.wav"], check=True)
        m = measure("audio/mix.wav")
        notes.append(f"pass {it + 1}: gain {g:+.2f} dB -> {m}")
        if abs(m["integrated_LUFS"] + 14.0) <= .1:
            break
        g += -14.0 - m["integrated_LUFS"]
    meas = measure("audio/mix.wav")
    notes.append(f"measured: {meas}")
    open("qa/mix_report.txt", "w").write("\n".join(notes) + "\n")
    print("\n".join(notes))


def measure(path):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    i = re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1]
    tp = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)[-1]
    return {"integrated_LUFS": float(i), "true_peak_dBTP": float(tp)}


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--measure":
        print(measure(sys.argv[2]))
    else:
        main()
