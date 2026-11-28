"""Mixes the final soundtrack: audio/voice.wav (+ music/*.mp3|wav if present) -> audio/mix.wav

- Music (only if a file is in music/): trimmed or looped to length, fade in 0.5 s / out 1 s,
  about 19 dB under the voice's speech level (RMS of 50 ms frames above -35 dBFS), rising to
  15 dB under in the last third.
- Effects: none (no ElevenLabs key; Mixkit could not be fetched). sfx/ cues would go here.
- First sound at 0.04 s or later.
- Master to -14 LUFS, true peak -1 dBTP (ffmpeg loudnorm, two passes), then measured with ebur128.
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

    # loudnorm pass 1
    p1 = subprocess.run(["ffmpeg", "-hide_banner", "-i", "audio/premaster.wav", "-af",
                         "loudnorm=I=-14:TP=-1:LRA=11:print_format=json", "-f", "null", "-"],
                        capture_output=True, text=True).stderr
    js = json.loads(p1[p1.rindex("{"):p1.rindex("}") + 1])
    af = (f"loudnorm=I=-14:TP=-1:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
          f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:"
          f"linear=true:print_format=json")
    p2 = subprocess.run(["ffmpeg", "-hide_banner", "-y", "-i", "audio/premaster.wav", "-af", af,
                         "-ar", str(SR), "-c:a", "pcm_s16le", "audio/mix.wav"], capture_output=True, text=True).stderr
    js2 = json.loads(p2[p2.rindex("{"):p2.rindex("}") + 1])
    notes.append(f"loudnorm type: {js2.get('normalization_type')}")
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
