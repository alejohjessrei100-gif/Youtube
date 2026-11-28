"""Times every script word in a finished voice take.

Usage: python align_voice.py audio/voice_elevenlabs.mp3
Decodes to 16 kHz mono float32 with ffmpeg, runs faster-whisper small.en
(temperature 0, word timestamps), aligns whisper's words to script.json's words,
and writes words.json (script words with whisper times) and chunks.json.
Prints every mismatch so a misheard word can be reworded.
"""
import difflib, json, re, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel

NUM = {"1": "one", "2": "two", "6": "six", "10": "ten", "18": "eighteen", "2020": "twenty-twenty"}


def norm(w):
    w = w.lower().replace("’", "'")
    w = re.sub(r"[^a-z0-9'-]", "", w)
    return NUM.get(w, w).replace("-", "")


def decode(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", "16000",
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def main(path):
    script = json.load(open("script.json"))
    swords = script["words"]
    audio = decode(path)
    model = WhisperModel("small.en", device="cpu", compute_type="int8", download_root="models/whisper")
    segs, _ = model.transcribe(audio, language="en", temperature=0, word_timestamps=True,
                               beam_size=5, vad_filter=False, condition_on_previous_text=False)
    heard = []
    for s in segs:
        for w in s.words:
            # whisper may glue "twenty-twenty" or split "2020"; split on spaces only
            for part in w.word.strip().split():
                heard.append(dict(w=part, n=norm(part), start=w.start, end=w.end))

    # whisper writes numbers as digits ("2020", "18"); expand to compare
    def hnorm(x):
        n = x["n"]
        return {"2020": "twentytwenty", "18": "eighteen", "6": "six", "10": "ten",
                "1": "one", "2": "two"}.get(n, n)

    a = [norm(w["say"]) for w in swords]
    b = [hnorm(h) for h in heard]
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    times = [None] * len(a)
    problems = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                times[i1 + k] = (heard[j1 + k]["start"], heard[j1 + k]["end"])
        else:
            said = " ".join(swords[i]["show"] for i in range(i1, i2))
            got = " ".join(heard[j]["w"] for j in range(j1, j2))
            problems.append(f"{tag}: script [{said}] vs heard [{got}] at "
                            f"{heard[j1]['start'] if j1 < len(heard) else '?'} s")
            # spread the heard span over the script words so nothing is left untimed
            if i2 > i1 and j2 > j1:
                t0, t1 = heard[j1]["start"], heard[j2 - 1]["end"]
                step = (t1 - t0) / (i2 - i1)
                for k in range(i2 - i1):
                    times[i1 + k] = (t0 + k * step, t0 + (k + 1) * step)

    # fill any words whisper dropped entirely (between neighbours)
    for i, t in enumerate(times):
        if t is None:
            prev = next((times[j][1] for j in range(i - 1, -1, -1) if times[j]), 0.0)
            nxt = next((times[j][0] for j in range(i + 1, len(times)) if times[j]), prev + 0.3)
            times[i] = (prev, nxt)
            problems.append(f"untimed: [{swords[i]['show']}] placed {prev:.2f}-{nxt:.2f} s")

    words = [dict(i=w["i"], show=w["show"], say=w["say"], cue=w["cue"],
                  start=round(t[0], 3), end=round(t[1], 3), frame=round(t[0] * 30) + 1)
             for w, t in zip(swords, times)]
    chunks = []
    for c in script["chunks"]:
        ws = words[c["first_word"]:c["first_word"] + c["n_words"]]
        chunks.append(dict(id=c["id"], line=c["line"], text=c["show"], start=ws[0]["start"],
                           end=ws[-1]["end"], first_frame=ws[0]["frame"]))
    json.dump(words, open("words.json", "w"), indent=1)
    json.dump(chunks, open("chunks.json", "w"), indent=1)

    dur = len(audio) / 16000
    first, last = words[0]["start"], words[-1]["end"]
    wpm = len(words) / ((last - first) / 60)
    gaps = [(words[i + 1]["start"] - words[i]["end"], words[i]["show"], words[i + 1]["show"])
            for i in range(len(words) - 1)]
    gaps.sort(reverse=True)
    report = dict(file=path, duration=round(dur, 2), first_word=first, last_word_end=last,
                  tail_after_last_word=round(dur - last, 2), words=len(words),
                  wpm=round(wpm, 1), heard_words=len(heard), mismatches=problems,
                  longest_gaps=[f"{g:.2f}s after '{a_}' before '{b_}'" for g, a_, b_ in gaps[:6]],
                  heard_text=" ".join(h["w"] for h in heard))
    json.dump(report, open("qa/voice_report.json", "w"), indent=1)
    for k, v in report.items():
        if k != "heard_text":
            print(f"{k}: {v}")
    print("heard:", report["heard_text"])


if __name__ == "__main__":
    main(sys.argv[1])
