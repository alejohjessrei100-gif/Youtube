"""v2 after the retention audit: every jump is a threat (BUT) the dinosaurs answer (THEREFORE); repeated
'here's the twist' openers cut; scale + rules merged into the hook; the bird payoff moved up so the video ends on the answer."""
WPS = 653 / 224.4

B = []
def b(i, name, vo, vis, hud=''):
    B.append((i, name, ' '.join(vo.split()), vis, hud))

b('O1', 'Hook: bold claim + visual contradiction',
  "Sixty-six million years ago, a rock bigger than Mount Everest slammed into Mexico and ended the dinosaurs. This time, it misses.",
  "space page: asteroid streaks at Earth (riser) → whips PAST it on 'misses' (whoosh, shake, music drops out for 0.5 s)", "hidden")
b('O2', 'Rules + stakes',
  "Same Earth. Same climate. One change. We fast-forward sixty-six million years and see who's still standing.",
  "3 rule cards slam in on each phrase → fast-forward streaks", "HUD slides in: YEAR 66,000,000 BC · DRIFT 0%")
b('O3', 'Open loop + prediction prompt',
  "One thing on today's Earth goes missing in this timeline, and it's not what you'd guess. Comment now: do humans exist here? Yes or no.",
  "BIG 'HUMANS?' with flashing YES / NO → comment bubble 'MY GUESS: __' with blinking cursor", "")
b('O4', 'Micro-payoff #1 (bad-luck spot)',
  "Because the cruel part is where it hit. Rock packed with sulfur and oil, which turned into soot and blacked out the sun. Some scientists estimate that almost anywhere else, the dinosaurs might have pulled through.",
  "globe zooms to the Chicxulub pin, red patch 'WORST SPOT' → soot clouds spread → globe flips mostly green 'SURVIVABLE?'", "")

b('J1a', 'Jump 1: alive (BUT)',
  "So the dinosaurs get the morning after. T. rex, Triceratops, duck-bills, all alive. Under their feet, mammals, still the size of rats after a hundred million years.",
  "sunburst 'JUMP 1' → bg_cretaceous, trex_side walks through → tilt down to rat-sized mammal with googly eyes", "JUMP 1 · +1 DAY")
b('J1b', 'Threat (THEREFORE)',
  "But they aren't untouchable. In India, lava fields the size of a country have been pouring gas into the sky for thousands of years, and some dinosaur groups may already be in decline. So missing the asteroid doesn't save them. It just gives them a fighting chance.",
  "regionmap India, volcano icons erupt one by one → diversity line wobbling, '?' 'STILL DEBATED' → line levels off", "DRIFT 0→5%")
b('J1c', 'Deadpan + verdict',
  "A small mammal pokes its head out of a burrow. It sees a Triceratops. It goes back in. Day one. Dinosaurs: still in charge.",
  "burrow close-up, mammal pops up, slow pan up a Triceratops leg, mammal drops (boing) → stamp + Timeline Record row 1", "")

b('J2', 'Jump 2: fever (BUT / THEREFORE), kept short: low stakes',
  "Ten million years later, the planet runs a fever. Carbon floods the air, and in our timeline palm trees grew near the Arctic. No asteroid caused this, so it hits both timelines. But dinosaurs had already lived through hotter. Their problem isn't surviving the heat. It's staying cool. A sauropod stands in a river for six hours. Nobody asks.",
  "sunburst red 'JUMP 2' → globe turns orange, palm + croc pop at the pole → Cretaceous temp peak beats it ('BEEN HOTTER') → sauropod knee-deep, watch 0→6 H", "JUMP 2 · 56,000,000 BC · DRIFT 5→20%")
b('MID', 'Midpoint reset + new open loop',
  "Score so far: asteroid dodged, volcanoes survived, fever shrugged off. Dinosaurs, three for three. Mammals, still tiny. But the next threat isn't fire or heat. It's a plant.",
  "3 recap cards flip with ticks → Timeline Record (2 rows) → hard cut to a single blade of grass, centered, silence", "HUD pulses")

b('J3a', 'Jump 3: the threat',
  "Grass. Twenty million years ago it takes over the planet, and grass is basically sandpaper. It's loaded with tiny grains of silica that wear teeth down to nothing.",
  "sunburst green 'JUMP 3' → forest wipes to plains → macro tooth grinding down, sandpaper texture", "JUMP 3 · 20,000,000 BC")
b('J3b', 'Answer (THEREFORE)',
  "In our timeline, horses and cows won the grasslands because they evolved grinding teeth. But duck-billed dinosaurs already had them. Hundreds of teeth packed into one grinding surface, replaced for life. And grass wasn't even new to them. It's been found in fossilized dinosaur dung.",
  "horse molar card → hadrosaur jaw blueprint, counter 0→300+ teeth → 'FOSSIL DUNG' card with a grass blade circled", "DRIFT 20→55%")
b('J3c', 'Deadpan + verdict',
  "A herd of duck-bills walks onto the plains. They do not look worried. Grasslands: possibly better at it than horses.",
  "hadrosaur herd walks on, calm googly eyes, one chewing → stamp + Timeline Record row 3", "")

b('J4a', 'Jump 4: the threat',
  "Two million years ago, the ice ages. This is the one that should finish them. Kilometers of ice, months of darkness, almost no food.",
  "sunburst blue 'JUMP 4' → ice cap grows over North America → food meter drains", "JUMP 4 · 2,000,000 BC")
b('J4b', 'Answer (THEREFORE)',
  "But dinosaurs had done winter before. They nested inside the Arctic, in Alaska. The giants still struggle, the way mammoths eventually did. Small, feathered, warm-blooded ones don't. We know, because some are doing it right now. Eleven thousand species of them. We call them birds.",
  "Alaska pin + nest under a dark sky → sauropod greys out 'STRUGGLES' → feathered dino morphs into a crow with googly eyes (ding) → counter 0→11,000", "DRIFT 55→80%")
b('J4c', 'Deadpan + verdict',
  "A feathered tyrannosaur walks through a blizzard. It looks annoyed. It is not cold. Ice ages: feathers win.",
  "feathered tyrannosaur, snow piling on its head, squinting → stamp + Timeline Record row 4", "")

b('J5a', 'Jump 5: today (red herring)',
  "Today. In 1982, a scientist imagined dinosaurs evolving into green lizard-people. He called it the dinosauroid. Most experts now say: probably not.",
  "calendar '2026' → dinosauroid card (illustration, credited) → red 'PROBABLY NOT'", "JUMP 5 · 2026")
b('J5b', 'Payoff (core loop closed)',
  "What you'd actually see is dinosaurs in every size, and mammals still small. Because apes came from mammals that only got room to grow once the dinosaurs were gone. No asteroid, no room. No room, no apes. No apes, no you. Check your comment. In this timeline, the dinosaurs didn't disappear. You did.",
  "modern-forest bg, small mammal peeking → family tree mammal → primate → ape → human, branch fades at APE → comment bubble 'YES' with red X → human icon greys out (music hit, then silence)", "DRIFT 100% (red) → HUD out")
b('BRIDGE', 'Hard-cut bridge (no outro)',
  "Next: the mammoths never die out. And they are not happy about cities.",
  "hard cut: woolly mammoth in a city street, googly eyes, 'NEXT: MAMMOTHS'", "")

# ---------------------------------------------------------------- write markdown
t = 0.0
rows, flags = [], []
mm = lambda s: f'{int(s // 60)}:{int(s % 60):02d}'
for i, name, vo, vis, hud in B:
    words = len(vo.split()); dur = words / WPS
    t0 = t; t += dur
    flag = ''
    if dur > 20:
        flag = '⚠️ >20 s'
        flags.append(f'- **{i} {name}** ({dur:.0f} s at {mm(t0)}): keep the 3+ visual changes listed so it never sits still.')
    rows.append((i, name, mm(t0), dur, words, vo, vis, hud, flag))

NEW = ['sauropod (side, walking)', 'hadrosaur herd (3–4 duck-billed dinosaurs)', 'feathered tyrannosaur in snow',
       'small Cretaceous mammal (rat-sized, front view)', 'woolly mammoth (side)', 'crow / pigeon (for the bird morph)', 'Triceratops (side)']
out = ['# Extinction Undo #1: What If the Asteroid Missed? (v2, retention pass)', '',
       f'Estimated length **{mm(t)}** at the current voice pace ({WPS:.2f} words/s), {sum(r[4] for r in rows)} words. '
       'Third-person, deadpan, short sentences. Runs are time jumps; the HUD shows YEAR, TIMELINE DRIFT and a Timeline Record (REAL vs NEW).', '',
       '## Drag check', '']
out += flags if flags else ['- No beat runs past 20 s.']
out += ['- Every other beat is under 20 s and opens on a new visual.', '',
        '## Facts to verify before recording',
        '- "Most of the surface might have been survivable" (2017 study on impact location and sulfur/soot); phrase as "some scientists estimate".',
        '- Grass in fossil dinosaur dung (India, published 2005); hadrosaur tooth batteries (hundreds of teeth).',
        '- Arctic dinosaur nesting in Alaska (2024 Prince Creek study); "about 11,000 bird species" (counts range 10,000–11,000).',
        '- Dinosauroid: Dale Russell, 1982.', '',
        '## New cutouts needed (green screen, same googly-eye style)', '']
out += [f'- {n}' for n in NEW]
out += ['', 'Reused: bg_cretaceous, trex_side, space/cream/sunburst pages, regionmap. New backgrounds: snowy plain, open grassland, modern forest, city street.', '',
        '## Voiceover (paste into your TTS)', '', '```', ' '.join(r[5] for r in rows), '```', '', '## Scene breakdown', '',
        '| # | Beat | Starts | Length | Visuals | HUD |', '|---|---|---|---|---|---|']
for i, name, st, dur, words, vo, vis, hud, flag in rows:
    out.append(f'| {i} | {name}{" " + flag if flag else ""} | {st} | {dur:.0f} s | {vis} | {hud} |')
out += ['', '## Script by beat', '']
for i, name, st, dur, words, vo, vis, hud, flag in rows:
    out += [f'**{i} · {name}** ({st}, ~{dur:.0f} s)', f'> {vo}', '']
open('script_v2.md', 'w').write('\n'.join(out))
print(f'total {mm(t)}  beats {len(rows)}  >20s: {len(flags)}')
for r in rows: print(f'{r[0]:7s} {r[2]:>5s} {r[3]:5.1f}s')
