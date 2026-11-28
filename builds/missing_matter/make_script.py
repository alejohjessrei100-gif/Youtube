"""Builds script.json from the lines and scenes below, and checks the rules.

Run: python make_script.py
Checks: 2-4 words per caption chunk, say/show same word count, 170-215 words,
hinge question by 12 s (at 177 wpm), scenes 18-23, pops/cuts resolve to real words.
"""
import json, re, sys

WPM = 177  # planning rate; voice.py measures the real timing
SEC_PER_WORD = 60 / WPM

# Each line: show form (digits) and say form (numbers spelled for the voice).
# "|" marks caption chunks. Say form only differs where a number is written.
LINES = [
    ("Half of all | normal matter | went missing.", None),
    ("This is the stuff | you're made of, | not dark matter.", None),
    ("Big Bang math says | how much should exist, | but half | wasn't there.", None),
    ("So where | did it go?", None),
    ("First, astronomers counted | every star | and the gas | between them.", None),
    ("That's only about | a tenth | of what should exist.", None),
    ("Add the gas | around galaxies | and inside giant clusters, | and it's still | under a fifth.", None),
    ("Every other trick | in the book | got it to | about 6 in 10.",
     "Every other trick | in the book | got it to | about six in ten."),
    ("The rest | had to be hiding | where we couldn't see.", None),
    ("The best guess | was hot gas, | spread thin | between the galaxies.", None),
    ("So one team | pointed an X-ray telescope | at a distant quasar.", None),
    ("They stared at it | for 18 days, | the longest X-ray | look ever | at such a source.",
     "They stared at it | for eighteen days, | the longest X-ray | look ever | at such a source."),
    ("And oxygen | in the hot gas | left a fingerprint | in its light.", None),
    ("Twice, at 2 | places along the way.",
     "Twice, at two | places along the way."),
    ("Then in 2020, | a radio telescope | weighed it | a different way.",
     "Then in twenty-twenty, | a radio telescope | weighed it | a different way."),
    ("Flashes called | fast radio bursts | became cosmic | weigh stations.", None),
    ("Just 6 bursts | were enough | to find all | of the missing matter.",
     "Just six bursts | were enough | to find all | of the missing matter."),
    ("It never | went missing. | It was hiding | between the galaxies.", None),
]

# Scene backgrounds (vertical two-colour gradients from the direction).
KINDS = {
    "space":   ["#0b0231", "#210974"],
    "body":    ["#19005d", "#cc0076"],
    "night":   ["#4997f3", "#0c0335"],
    "room":    ["#0098a7", "#651970"],
    "sky":     ["#3c7bfd", "#00f6fd"],
    "reaction": ["#9104f9", "#dd3bc4"],
    "chart":   ["#f7f099", "#73fdd3"],
}

# Scenes: (line no., word in that line that starts the scene [, occurrence]),
# kind, function, what it shows, pops as (line no., word [, occurrence], what pops).
SCENES = [
    dict(start=(1, "Half"), kind="space", function="title card / hook",
         shows="Hero atom with a face, centre; its right half is missing (a clean flat cut, "
               "the missing half drawn as faint glowing dots drifting off). Shocked face. "
               "Title over it 18-35% down on sunburst rays. Slow push in.",
         pops=[]),
    dict(start=(2, "This"), kind="room", function="stakes: it's you",
         shows="The 'you' person, arms out; tiny glowing atoms twinkle across their body. "
               "A dark-matter blob (dim purple, no face) floats at right.",
         pops=[(2, "you're", "atoms on the person glow brighter, sparkles"),
               (2, "not", "red pill 'NOT dark matter' slams on the blob; blob shrinks away")]),
    dict(start=(3, "Big"), kind="reaction", function="impossible fact",
         shows="A Big Bang burst at top left; a tall glass jar labelled 'should exist' fills to "
               "the top with glowing dots; then half the dots drain out through the bottom.",
         pops=[(3, "Big", "orange rectangle 'Big Bang' / white 'math'"),
               (3, "much", "jar fills to the brim"),
               (3, "half", "jar drains to half; orange counter top left '50%' / 'MISSING'")]),
    dict(start=(4, "So"), kind="night", function="hinge question",
         shows="The 'you' person, shocked, looks up at the half-empty jar. Fast push in.",
         pops=[(4, "So", "speech bubble 'So where did it go?'")]),
    dict(start=(5, "First,"), kind="space", function="idea that fails 1",
         shows="Star field; a magnifier sweeps across, each star it passes gets a small tick; "
               "glowing gas clouds between the stars light up.",
         pops=[(5, "counted", "tick marks start appearing on stars"),
               (5, "gas", "gas clouds between stars glow")]),
    dict(start=(6, "That's"), kind="chart", function="idea that fails 1: result",
         shows="The jar again, now filled only to the bottom tenth.",
         pops=[(6, "tenth", "jar level rises to 10%; running counter top left becomes '10%' / 'FOUND'")]),
    dict(start=(7, "Add"), kind="space", function="idea that fails 2",
         shows="A spiral galaxy; a soft halo of gas glows around it; camera pans right to a "
               "cluster of galaxies wrapped in hot gas.",
         pops=[(7, "gas", "halo glow grows around the galaxy"),
               (7, "clusters,", "cluster gas glow appears")]),
    dict(start=(7, "and", 2), kind="chart", function="idea that fails 2: result",
         shows="Jar level rises a little, stops below the 20% mark.",
         pops=[(7, "fifth.", "counter rolls 10% -> 18%, white tag 'under 1/5'")]),
    dict(start=(8, "Every"), kind="room", function="idea that fails 3",
         shows="A row of different telescopes with faces (radio dish, optical tube, satellite) "
               "each fires a beam; the jar fills more with each.",
         pops=[(8, "trick", "telescopes light up one after another")]),
    dict(start=(8, "got"), kind="chart", function="idea that fails 3: result",
         shows="The jar, beams from the telescopes pouring dots in; level climbs past half.",
         pops=[(8, "6", "counter rolls 18% -> '60%'; jar level stops at the 6-of-10 mark")]),
    dict(start=(9, "The"), kind="space", function="the gap",
         shows="Dark map of glowing dots (galaxies) with large dark gaps; the magnifier scans "
               "an empty gap and finds nothing.",
         pops=[(9, "hiding", "small white tag '?' bounces in the empty magnifier")]),
    dict(start=(10, "The"), kind="night", function="what scientists think",
         shows="Same map, camera pushes in: faint thin threads of hot gas appear stretched "
               "between the galaxy dots (cosmic web).",
         pops=[(10, "gas,", "white tag 'hot gas'; threads begin to glow"),
               (10, "between", "threads glow fully between the galaxies")]),
    dict(start=(11, "So"), kind="space", function="the test",
         shows="An X-ray telescope satellite with big round eyes turns to point at a distant "
               "quasar (bright core with two jets) at far right.",
         pops=[(11, "X-ray", "purple pill 'X-ray telescope'"),
               (11, "quasar.", "quasar flares, white tag 'quasar'")]),
    dict(start=(12, "They"), kind="space", function="the test: effort",
         shows="Close-up of the telescope's eyes, staring hard; a day counter rolls up.",
         pops=[(12, "18", "rolling counter 1 -> 18 'DAYS'")]),
    dict(start=(12, "the"), kind="reaction", function="the test: record",
         shows="The telescope, tired but proud, still staring at the quasar; the day counter "
               "stays at 18 in the corner; sparkles.",
         pops=[(12, "longest", "red pill 'LONGEST EVER' with overshoot")]),
    dict(start=(13, "And"), kind="night", function="the clue",
         shows="A beam of quasar light crosses a thin gas thread toward a small Earth; under it, "
               "a rainbow spectrum bar.",
         pops=[(13, "oxygen", "oxygen atom with a face pops on the gas thread"),
               (13, "fingerprint", "one dark line appears in the spectrum bar, white tag 'oxygen'")]),
    dict(start=(14, "Twice,"), kind="night", function="the clue, again",
         shows="Camera pans along the beam to a second gas thread further on.",
         pops=[(14, "Twice,", "second oxygen atom pops on the second thread"),
               (14, "places", "second dark line appears in the spectrum; green pill '2 places'")]),
    dict(start=(15, "Then"), kind="night", function="but wait: second witness",
         shows="A radio dish with a face under a night sky; a balance scale appears beside it.",
         pops=[(15, "2020,", "orange rectangle '2020'"),
               (15, "weighed", "scale tips down")]),
    dict(start=(16, "Flashes"), kind="space", function="how it weighs",
         shows="Flashes leave distant galaxies and race to the dish; each passes through the "
               "gas threads and its wave stretches out longer.",
         pops=[(16, "fast", "white tag 'fast radio bursts'; first flash fires"),
               (16, "weigh", "each flash lands on a tiny scale that tips")]),
    dict(start=(17, "Just"), kind="reaction", function="payoff",
         shows="Six flashes arrive one by one; the jar fills to the top; sunburst rays behind it.",
         pops=[(17, "6", "six flash icons tick in, counter '6 bursts'"),
               (17, "all", "running counter rolls 60% -> 100%, jar full"),
               (17, "matter.", "1-3 frame white flash, sunburst rays, sparkles")]),
    dict(start=(18, "It"), kind="space", function="loop to title",
         shows="Back to the title picture: the hero atom, now whole and smiling; camera pulls "
               "back to reveal the glowing threads between the galaxies.",
         pops=[(18, "hiding", "camera pull-back starts; threads glow")]),
]


def words(s):
    return s.replace("|", " ").split()


def norm(w):
    return re.sub(r"[^a-z0-9'-]", "", w.lower())


def main():
    errors = []
    all_show, all_say, line_start, chunks = [], [], [], []
    for i, (show, say) in enumerate(LINES, 1):
        say = say or show
        ws, wy = words(show), words(say)
        if len(ws) != len(wy):
            errors.append(f"line {i}: show {len(ws)} words, say {len(wy)} words")
        sc, yc = show.split("|"), say.split("|")
        if len(sc) != len(yc):
            errors.append(f"line {i}: chunk count differs")
        for c_show, c_say in zip(sc, yc):
            n = len(c_show.split())
            if not 2 <= n <= 4:
                errors.append(f"line {i}: chunk '{c_show.strip()}' has {n} words")
            chunks.append(dict(line=i, show=c_show.strip(), say=c_say.strip(),
                               first_word=len(all_show) + len(" ".join(chunks and [] or []).split()),
                               n=n))
        line_start.append(len(all_show))
        all_show += ws
        all_say += wy

    # chunk first-word indices (recompute cleanly)
    idx = 0
    for c in chunks:
        c["first_word"] = idx
        idx += c["n"]
    assert idx == len(all_show)

    total = len(all_show)
    if not 170 <= total <= 215:
        errors.append(f"total words {total} not in 170-215")

    # occurrence cues: word#k for the k-th time the same word is said
    seen, cues = {}, []
    for w in all_show:
        k = norm(w)
        seen[k] = seen.get(k, 0) + 1
        cues.append(k if seen[k] == 1 else f"{k}#{seen[k]}")

    def find(line, word, occ=1):
        lo = line_start[line - 1]
        hi = line_start[line] if line < len(LINES) else total
        hits = [j for j in range(lo, hi) if all_show[j] == word]
        if len(hits) < occ:
            errors.append(f"line {line}: word '{word}' (occ {occ}) not found")
            return None
        return hits[occ - 1]

    scenes = []
    for n, s in enumerate(SCENES, 1):
        st = s["start"]
        start = find(*st)
        pops = []
        for p in s["pops"]:
            if len(p) == 4:
                line, word, occ, what = p
            else:
                (line, word, what), occ = p, 1
            j = find(line, word, occ)
            if j is not None:
                pops.append(dict(word_index=j, cue=cues[j], word=all_show[j], what=what))
        scenes.append(dict(id=n, start_word=start, start_cue=cues[start] if start is not None else None,
                           kind=s["kind"], gradient=KINDS[s["kind"]], function=s["function"],
                           shows=s["shows"], pops=pops))

    # cuts in order, pops inside their scene
    for a, b in zip(scenes, scenes[1:]):
        if not a["start_word"] < b["start_word"]:
            errors.append(f"scene {b['id']} does not start after scene {a['id']}")
    for k, s in enumerate(scenes):
        end = scenes[k + 1]["start_word"] if k + 1 < len(scenes) else total
        for p in s["pops"]:
            if not s["start_word"] <= p["word_index"] < end:
                errors.append(f"scene {s['id']}: pop '{p['cue']}' falls outside the scene")

    if not 18 <= len(scenes) <= 23:
        errors.append(f"{len(scenes)} scenes, want 18-23")

    hinge = find(4, "So")
    hinge_t = hinge * SEC_PER_WORD
    if hinge_t > 12:
        errors.append(f"hinge at ~{hinge_t:.1f} s, want <= 12 s")

    est = total * SEC_PER_WORD
    durations = []
    for k, s in enumerate(scenes):
        end = scenes[k + 1]["start_word"] if k + 1 < len(scenes) else total
        durations.append(round((end - s["start_word"]) * SEC_PER_WORD + (1.0 if k + 1 == len(scenes) else 0), 1))

    out = dict(
        slug="missing_matter",
        title=dict(text="Half of all normal matter went missing.", key_word="Half",
                   lines=["HALF of all normal", "matter went missing"]),
        shape="puzzle",
        hook_and_retention=[
            "0.0 s: bold claim on screen from frame 1 (title = line 1, not captioned while shown)",
            "~2.4 s: stakes made personal ('the stuff you're made of')",
            "~5.8 s: impossible fact (Big Bang math vs. half not there)",
            f"~{hinge_t:.1f} s: hinge question 'So where did it go?' (open loop)",
            "running counter top left climbs 10% -> 18% -> 60% -> 100%: a progress bar the viewer waits to see filled",
            "three failed ideas with rising numbers, then 'hot gas' guess, then two tests (2018 X-ray, 2020 radio)",
            "payoff at ~59 s: counter hits 100%, white flash, sunburst",
            "last line flips the title ('It never went missing') and returns to the first picture to loop",
        ],
        words_total=total,
        est_seconds_speech=round(est, 1),
        est_seconds_file=round(est + 1.0, 1),
        wpm_plan=WPM,
        lines=[dict(id=i, show=show, say=(say or show)) for i, (show, say) in enumerate(LINES, 1)],
        words=[dict(i=j, show=all_show[j], say=all_say[j], cue=cues[j]) for j in range(total)],
        chunks=[dict(id=n, line=c["line"], show=c["show"], say=c["say"], first_word=c["first_word"],
                     n_words=c["n"]) for n, c in enumerate(chunks, 1)],
        scenes=[dict(s, est_seconds=d) for s, d in zip(scenes, durations)],
        crop_7x8=dict(top_y=343, height=1234, note="hero, labels, counter and title stay in y 343-1577"),
        safe=dict(caption_y="78%", faces_numbers_feet_above="74%", counter_xy=[70, 380]),
    )

    if errors:
        print("ERRORS:")
        for e in errors:
            print(" -", e)
        sys.exit(1)

    with open("script.json", "w") as f:
        json.dump(out, f, indent=2, ensure_ascii=False)
    print(f"ok: {total} words, ~{est:.1f} s speech (+1 s tail), {len(chunks)} chunks, "
          f"{len(scenes)} scenes, hinge ~{hinge_t:.1f} s")
    for s, d in zip(scenes, durations):
        print(f"  {s['id']:>2} w{s['start_word']:<4} ~{s['start_word']*SEC_PER_WORD:5.1f}s  {d:>4}s  "
              f"{s['kind']:<8} {s['function']}")


if __name__ == "__main__":
    main()
