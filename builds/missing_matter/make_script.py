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
    ("Half of all | normal stuff | went missing.", None),
    ("It's what you, | your dog | and every star | are made of.", None),
    ("The Big Bang | made a known amount.", None),
    ("But when we looked, | half was gone.", None),
    ("So where | did it go?", None),
    ("First, scientists counted | every star | and the gas | between them.", None),
    ("That's only about | 1 out of 10.", "That's only about | one out of ten."),
    ("Add the gas | around galaxies, | and inside giant | galaxy groups.", None),
    ("Still less than | 2 out of 10.", "Still less than | two out of ten."),
    ("Every other trick | got to about | 6 out of 10.", "Every other trick | got to about | six out of ten."),
    ("The rest | had to be hiding | somewhere we couldn't see.", None),
    ("The best guess: | super hot gas, | spread thin | between galaxies.", None),
    ("So a team | aimed an X-ray telescope | at a bright light, | far away.", None),
    ("They stared | for 18 days, | a new record.", "They stared | for eighteen days, | a new record."),
    ("Its light passed | through the hot gas | on its way | to us.", None),
    ("Oxygen in the gas | left a mark | in the light, | like a fingerprint.", None),
    ("And it showed up | not once, | but twice.", None),
    ("Then in 2020, | scientists weighed the gas | a whole new way.",
     "Then in twenty-twenty, | scientists weighed the gas | a whole new way."),
    ("They used quick | radio flashes | from far away.", None),
    ("The more gas | a flash passes through, | the more it gets | spread out.", None),
    ("Just 6 flashes | found all | of the missing stuff.", "Just six flashes | found all | of the missing stuff."),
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

# Scenes: start = (line no., word in that line [, occurrence]); pops = (line, word [, occ], what pops).
SCENES = [
    dict(start=(1, "Half"), kind="space", function="title card / hook",
         shows="Hero atom with a face in the middle; its right half is missing (a clean flat cut, the "
               "missing half drawn as faint glowing dots drifting away). Shocked face. Title over it "
               "18-35% down on sunburst rays. Slow push in.",
         pops=[]),
    dict(start=(2, "It's"), kind="room", function="stakes: it's you",
         shows="The 'you' person waves; tiny glowing atoms twinkle on them.",
         pops=[(2, "dog", "a happy dog pops in beside them, atoms twinkle on it too"),
               (2, "star", "a smiling star with a face pops in above, atoms twinkle on it")]),
    dict(start=(3, "The"), kind="reaction", function="impossible fact, part 1",
         shows="A Big Bang burst at top left pours glowing dots into a tall glass jar.",
         pops=[(3, "Bang", "orange rectangle 'Big Bang' / white 'made this much'"),
               (3, "amount.", "jar fills to the brim")]),
    dict(start=(4, "But"), kind="chart", function="impossible fact, part 2",
         shows="The jar, full; the 'you' person peers in with a magnifier.",
         pops=[(4, "half", "half the dots vanish from the jar; red pill 'HALF GONE'")]),
    dict(start=(5, "So"), kind="night", function="hinge question",
         shows="The 'you' person, shocked, stares at the half-empty jar. Fast push in.",
         pops=[(5, "So", "speech bubble 'So where did it go?'")]),
    dict(start=(6, "First,"), kind="space", function="idea that fails 1",
         shows="Star field; a magnifier sweeps across; each star it passes gets a tick; gas clouds "
               "between the stars light up.",
         pops=[(6, "counted", "ticks start appearing on stars"),
               (6, "gas", "gas clouds between stars glow")]),
    dict(start=(7, "That's"), kind="chart", function="idea that fails 1: result",
         shows="The jar, empty; dots from the stars drop in.",
         pops=[(7, "1", "jar level rises to the first of 10 marks; running counter top left "
                        "'1 out of 10' / 'FOUND'")]),
    dict(start=(8, "Add"), kind="space", function="idea that fails 2",
         shows="A spiral galaxy; a soft glow of gas grows around it; camera pans to a big group "
               "of galaxies wrapped in glowing gas.",
         pops=[(8, "gas", "glow grows around the galaxy"),
               (8, "groups.", "the group's gas glow appears")]),
    dict(start=(9, "Still"), kind="chart", function="idea that fails 2: result",
         shows="The jar; a few more dots drop in and stop below the second mark.",
         pops=[(9, "2", "counter rolls to 'under 2 out of 10'")]),
    dict(start=(10, "Every"), kind="room", function="idea that fails 3",
         shows="A row of different telescopes with faces fire beams that pour dots into the jar.",
         pops=[(10, "trick", "telescopes light up one by one"),
               (10, "6", "counter rolls to '6 out of 10'; jar stops at the 6th mark")]),
    dict(start=(11, "The"), kind="space", function="the gap",
         shows="Dark map of glowing dots (galaxies) with big dark gaps; the magnifier checks an empty gap.",
         pops=[(11, "hiding", "white tag '?' bounces inside the empty magnifier")]),
    dict(start=(12, "The"), kind="night", function="what scientists think",
         shows="Same map, camera pushes in; faint thin threads of gas appear between the galaxy dots.",
         pops=[(12, "hot", "white tag 'super hot gas'; threads start to glow"),
               (12, "between", "threads glow fully between the galaxies")]),
    dict(start=(13, "So"), kind="space", function="the test",
         shows="An X-ray telescope in space with big round eyes turns to point at a bright light "
               "(a glowing core with two jets) at the far right.",
         pops=[(13, "X-ray", "purple pill 'X-ray telescope'"),
               (13, "bright", "the faraway light flares")]),
    dict(start=(14, "They"), kind="reaction", function="the test: effort",
         shows="Close-up of the telescope's eyes, staring hard; sparkles.",
         pops=[(14, "18", "rolling counter 1 -> 18 'DAYS'"),
               (14, "record.", "red pill 'NEW RECORD!' with overshoot")]),
    dict(start=(15, "Its"), kind="night", function="the clue: the path",
         shows="A beam of light leaves the faraway light, crosses a thin gas thread and heads for "
               "a small Earth with a face.",
         pops=[(15, "passed", "beam reaches the gas thread and goes through"),
               (15, "us.", "beam reaches Earth; Earth smiles")]),
    dict(start=(16, "Oxygen"), kind="night", function="the clue: the mark",
         shows="Under the beam, a rainbow bar of the light's colours.",
         pops=[(16, "Oxygen", "an oxygen atom with a face pops onto the gas thread"),
               (16, "mark", "one dark line appears in the rainbow bar; camera zooms in on it"),
               (16, "fingerprint.", "the line curls into a fingerprint swirl; white tag 'oxygen was here!'")]),
    dict(start=(17, "And"), kind="night", function="the clue, again",
         shows="Camera pans along the beam to a second gas thread further on.",
         pops=[(17, "once,", "first dark line flashes"),
               (17, "twice.", "second oxygen atom pops on; second dark line appears; green pill 'x2'")]),
    dict(start=(18, "Then"), kind="night", function="but wait: second test",
         shows="A radio dish with a face wakes up under the night sky; stars twinkle.",
         pops=[(18, "2020,", "orange rectangle '2020'")]),
    dict(start=(18, "weighed"), kind="room", function="but wait: weighing",
         shows="A big balance scale; a puff of the hot gas drops onto one pan.",
         pops=[(18, "weighed", "gas puff lands, scale tips down with a bounce"),
               (18, "new", "green pill 'NEW WAY!'")]),
    dict(start=(19, "They"), kind="space", function="the new tool",
         shows="Faraway galaxies; quick flashes leave them and race toward the dish.",
         pops=[(19, "radio", "first flash streaks in; white tag 'radio flashes'")]),
    dict(start=(20, "The"), kind="space", function="how it works",
         shows="Split screen, thin white divider. Left: a flash crosses a little gas and stays a "
               "short blip. Right: a flash crosses lots of gas.",
         pops=[(20, "flash", "both flashes set off"),
               (20, "spread", "right flash stretches out long; left stays short")]),
    dict(start=(21, "Just"), kind="reaction", function="payoff",
         shows="Six flashes arrive one by one; the jar fills to the top; sunburst rays behind it.",
         pops=[(21, "6", "six flash icons tick in"),
               (21, "all", "counter rolls '6 out of 10' -> '10 out of 10'; jar full"),
               (21, "stuff.", "1-3 frame white flash, sunburst rays, sparkles")]),
    dict(start=(22, "It"), kind="space", function="loop to title",
         shows="Back to the title picture: the hero atom, now whole and smiling; camera pulls back "
               "to show the glowing threads between the galaxies.",
         pops=[(22, "hiding", "pull-back starts; threads glow")]),
]


def syllables(w):
    w = re.sub(r"[^a-z]", "", w.lower())
    if not w:
        return 0
    groups = re.findall(r"[aeiouy]+", w)
    n = len(groups)
    if w.endswith("e") and not w.endswith(("le", "ee")) and n > 1:
        n -= 1
    return max(n, 1)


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

    hinge = find(5, "So")
    hinge_t = hinge * SEC_PER_WORD
    if hinge_t > 12:
        errors.append(f"hinge at ~{hinge_t:.1f} s, want <= 12 s")

    payoff = next(s["start_word"] for s in scenes if s["function"] == "payoff")
    payoff_t = payoff * SEC_PER_WORD
    text = " ".join(all_show)
    sentences = [x for x in re.split(r"[.?!]+", text) if x.strip()]
    sy = [syllables(w) for w in all_show]
    wps, spw = total / len(sentences), sum(sy) / total
    fk = 0.39 * wps + 11.8 * spw - 15.59
    longest = sorted({norm(w) for w, n in zip(all_show, sy) if n >= 3})

    est = total * SEC_PER_WORD
    durations = []
    for k, s in enumerate(scenes):
        end = scenes[k + 1]["start_word"] if k + 1 < len(scenes) else total
        durations.append(round((end - s["start_word"]) * SEC_PER_WORD + (1.0 if k + 1 == len(scenes) else 0), 1))

    out = dict(
        slug="missing_matter",
        title=dict(text="Half of all normal stuff went missing.", key_word="Half",
                   lines=["HALF of all normal", "stuff went missing"]),
        shape="puzzle",
        hook_and_retention=[
            "0.0 s: bold claim on screen from frame 1 (title = line 1, not captioned while shown)",
            "~2.4 s: made personal and fun ('you, your dog and every star')",
            "~6 s: impossible fact ('the Big Bang made a known amount ... half was gone')",
            f"~{hinge_t:.1f} s: hinge question 'So where did it go?' (open loop)",
            "running counter top left climbs '1 out of 10' -> 'under 2' -> '6' -> '10 out of 10'",
            "three failed tries, the best guess, then two tests (X-ray telescope, radio flashes)",
            f"payoff at ~{payoff_t:.1f} s: counter hits 10 out of 10, white flash, sunburst",
            "last line flips the title ('It never went missing') and returns to the first picture to loop",
        ],
        reading=dict(flesch_kincaid_grade=round(fk, 1), words_per_sentence=round(wps, 1),
                     syllables_per_word=round(spw, 2), longest_words=longest),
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
    print(f"reading grade (Flesch-Kincaid) {fk:.1f}; 3+ syllable words: {longest}")
    print(f"ok: {total} words, ~{est:.1f} s speech (+1 s tail), {len(chunks)} chunks, "
          f"{len(scenes)} scenes, hinge ~{hinge_t:.1f} s")
    for s, d in zip(scenes, durations):
        print(f"  {s['id']:>2} w{s['start_word']:<4} ~{s['start_word']*SEC_PER_WORD:5.1f}s  {d:>4}s  "
              f"{s['kind']:<8} {s['function']}")


if __name__ == "__main__":
    main()
