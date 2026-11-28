"""Lists, per shot, each action its line names and the frame where it visibly completes.
Writes qa/actions.md and qa/action_frames.txt (for a check sheet)."""
import json
s = json.load(open("script.json")); w = json.load(open("words.json"))
SC = s["scenes"]
f0 = lambda i: w[SC[i - 1]["start_word"]]["frame"]
f1 = lambda i: f0(i + 1) - 1 if i < len(SC) else 1977
p = lambda i, k: w[SC[i - 1]["pops"][k]["word_index"]]["frame"]
A = [
 (1, "Line 1: half of the hero atom is missing, its missing half drifts away as dots", 1),
 (2, "'your dog': dog pops in beside the person", p(2, 0) + 9),
 (2, "'every star': star with a face pops in", p(2, 1) + 9),
 (3, "'The Big Bang made a known amount': burst pours dots, jar fills to the brim", p(3, 1) + 8),
 (4, "'half was gone': top half of the dots vanish from the jar", p(4, 0) + 14),
 (5, "'So where did it go?': speech bubble pops", p(5, 0) + 8),
 (6, "'counted every star': magnifier passes stars, ticks appear on them", p(6, 0) + 20),
 (6, "'and the gas between them': gas clouds light up", p(6, 1) + 14),
 (7, "'about 1 out of 10': jar fills to the first mark, counter shows 1 out of 10", p(7, 0) + 10),
 (8, "'Add the gas around galaxies': glow grows around the galaxy", p(8, 0) + 16),
 (8, "'giant galaxy groups': camera reaches the group, its gas glows", p(8, 1) + 14),
 (9, "'less than 2 out of 10': level stops below mark 2, counter <2", p(9, 0) + 8),
 (10, "'Every other trick ... 6 out of 10': telescopes beam dots in, level reaches 6, counter 6", p(10, 1) + 6),
 (11, "'hiding somewhere we couldn't see': magnifier checks an empty gap, '?'", p(11, 0) + 9),
 (12, "'super hot gas, spread thin between galaxies': threads glow between the galaxy dots", p(12, 1) + 14),
 (13, "'aimed an X-ray telescope': telescope turns to point at the light", f0(13) + 48),
 (13, "'at a bright light, far away': the light flares", p(13, 1) + 8),
 (14, "'They stared for 18 days': staring eyes, day counter rolls to 18", p(14, 0) + 29),
 (14, "'a new record': NEW RECORD! pops", p(14, 1) + 9),
 (15, "'Its light passed through the hot gas': beam crosses the gas thread", p(15, 0) + 4),
 (15, "'on its way to us': beam reaches Earth, Earth grins", p(15, 1) + 2),
 (16, "'Oxygen in the gas': oxygen atom pops onto the gas thread", p(16, 0) + 9),
 (16, "'left a mark in the light': dark line appears in the rainbow bar", p(16, 1) + 8),
 (16, "'like a fingerprint': the line curls into a fingerprint swirl", p(16, 2) + 22),
 (17, "'not once, but twice': second oxygen atom and second dark line appear, x2", p(17, 1) + 9),
 (18, "'Then in 2020': dish wakes up, 2020 label", p(18, 0) + 8),
 (19, "'scientists weighed the gas': gas puff drops on the pan and the scale tips", p(19, 0) + 22),
 (20, "'quick radio flashes from far away': flashes race from galaxies to the dish", p(20, 0) + 16),
 (21, "'the more gas a flash passes through, the more it gets spread out': right blip spreads, left stays short", p(21, 1) + 18),
 (22, "'Just 6 flashes': six flash icons tick in", p(22, 0) + 27),
 (22, "'found all of the missing stuff': jar fills to the top, counter 10 out of 10", p(22, 1) + 14),
 (22, "white flash on 'stuff'", p(22, 2)),
 (23, "'It was hiding between the galaxies': atom whole, threads glow around it", p(23, 0) + 18),
]
lines = ["# Actions: what each line names and the frame where it completes", "",
         "| Shot | Action named in the line | Frame | Time (s) | In shot? | Checked |", "|---|---|---|---|---|---|"]
frames = []
for sc, txt, fr in A:
    ok = f0(sc) <= fr <= f1(sc)
    lines.append(f"| {sc} | {txt} | {fr} | {(fr-1)/30:.2f} | {'yes' if ok else 'NO'} | |")
    frames.append(fr)
open("qa/actions.md", "w").write("\n".join(lines) + "\n")
open("qa/action_frames.txt", "w").write(",".join(map(str, frames)))
print("\n".join(lines))
