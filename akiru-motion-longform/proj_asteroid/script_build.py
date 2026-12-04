"""Generates script.md for Extinction Undo #1, "What If the Asteroid Missed?": the 7-beat Era Swap structure
applied to time jumps instead of fight rounds. Timing is estimated from the current TTS voice's pace."""
WPS = 653 / 224.4          # words per second of the voice used on the T. rex video (measured)

B = []
def b(i, name, vo, vis, hud=''):
    B.append((i, name, ' '.join(vo.split()), vis, hud))

# ---------------------------------------------------------------- COLD OPEN
b('O1', 'Cold open (in media res)',
  "Sixty-six million years ago. A rock ten kilometers wide is about to hit Mexico. In this timeline, it doesn't. It misses Earth entirely and keeps going.",
  "space page: asteroid streaking toward Earth, slow push → it whips past the planet (whoosh, shake) → small label 'MISSED'",
  "hidden")
b('O2', 'Rules in one breath',
  "The rules: same Earth, same continents, same climate swings. The only thing that changes is that one rock. Then we jump forward in time and see who's still here.",
  "cream page: 3 rule cards pop (SAME EARTH · SAME CLIMATE · NO ASTEROID) → clock icon spins",
  "HUD slides in: YEAR 66,000,000 BC · TIMELINE DRIFT 0% · DINOSAURS ✓")
b('O3', 'Open loop + prediction prompt (lands ~0:25)',
  "By the end, one thing on today's Earth is missing, and it's not what you'd guess. Lock your answer in the comments: in this timeline, do humans exist? Yes or no.",
  "BIG 'HUMANS?' with flashing YES / NO → comment bubble 'MY GUESS: __' with blinking cursor",
  "")
b('S1', 'Relatable scale',
  "Quick scale check. The asteroid was taller than Mount Everest, and it hit at around twenty kilometers per second.",
  "asteroid next to Everest silhouette → counter 0→20 km/s",
  "")
b('S2', '1 weird fact (the bad-luck spot)',
  "Here's the weird part. Some scientists estimate that if it had landed almost anywhere else, the dinosaurs might have survived anyway. It hit one of the worst spots on Earth, rock full of sulfur and oil that turned into soot and blocked the sun.",
  "globe with Chicxulub pin; most of the globe tints green 'SURVIVABLE?' → zoom into a small red patch 'WORST SPOT' → black soot clouds",
  "")

# ---------------------------------------------------------------- JUMP 1
b('J1-1', 'Teaser',
  "Jump one: the morning after the asteroid that never came.",
  "sunburst page, sunrise icon", "JUMP 1 · YEAR 66,000,000 BC (+1 day)")
b('J1-2', 'Scale + weird fact',
  "T. rex, Triceratops, duck-billed hadrosaurs. Nine thousand kilos of T. rex, still around. And under their feet, mammals. They had already existed for over a hundred million years. Most were the size of a rat.",
  "bg_cretaceous: trex_side walks through → camera tilts down to a rat-sized mammal cutout with googly eyes; label '100+ MILLION YEARS SMALL'",
  "")
b('J1-3', 'Arena',
  "North America is split in two by a shallow sea. It's warm, forested, and dinosaurs run everything.",
  "regionmap: North America with the Western Interior Seaway in blue → 'DINOSAURS IN CHARGE' stamp",
  "")
b('J1-4', 'Modern analog',
  "Think of it like a city where the big companies never fail. The small startups, the mammals, never get the space to grow.",
  "card: 2 office-building icons (DINOS INC.) vs a tiny garage (MAMMALS LLC)",
  "")
b('J1-5', 'Deadpan slice of life',
  "A small mammal pokes its head out of a burrow. It sees a Triceratops. It goes back into the burrow.",
  "burrow close-up: mammal pops up, googly eyes look up, slow pan up a Triceratops leg → mammal drops back down (boing)",
  "")
b('J1-6', 'Twist (real science)',
  "Here's the catch nobody mentions. The dinosaurs weren't immortal before the asteroid. Some scientists think a few groups were already shrinking in number, and giant volcanoes in India were pumping out gas for hundreds of thousands of years. So the asteroid missing doesn't mean nothing changes. It means they get a fighting chance.",
  "graph: dinosaur diversity line wobbling, '?' label 'STILL DEBATED' → regionmap India with volcano icons erupting → line levels out 'A FIGHTING CHANCE'",
  "DRIFT 0→5%")
b('J1-7', 'Verdict + record',
  "Day one. Dinosaurs: still in charge. Mammals: still hiding.",
  "stamp 'STILL IN CHARGE' + Timeline Record row 1 (REAL: extinction · NEW: business as usual)",
  "")

# ---------------------------------------------------------------- JUMP 2
b('J2-1', 'Teaser',
  "Jump two: ten million years later, Earth catches a fever.",
  "sunburst red, thermometer icon", "JUMP 2 · YEAR 56,000,000 BC")
b('J2-2', 'Scale + weird fact',
  "Fifty-six million years ago, carbon floods the atmosphere and the planet heats up fast. In our real timeline, there were palm trees and crocodile relatives near the Arctic.",
  "counter +5→+8 °C → globe turns orange → palm tree + crocodile props pop up near the North Pole",
  "")
b('J2-3', 'Arena',
  "The asteroid didn't cause this. Geology did. So it happens in both timelines.",
  "split screen: REAL vs NEW timeline, the same orange globe on both sides, '=' sign",
  "")
b('J2-4', 'Modern analog',
  "Big dinosaurs handle heat the way elephants do. Huge bodies stay warm, so the hard part is losing heat, not keeping it.",
  "elephant ear icon flapping → T. rex silhouette with heat arrows coming off it",
  "")
b('J2-5', 'Deadpan',
  "A sauropod stands in a river for six hours. Nobody asks why.",
  "sauropod cutout (NEW) up to its knees in water, watch icon 0→6 H, a fish swims past",
  "")
b('J2-6', 'Twist',
  "But dinosaurs had already lived through hotter. The middle Cretaceous was one of the warmest stretches in the last few hundred million years. Heat isn't what ends dinosaurs. So the fever passes, and they're still here.",
  "temperature chart: Cretaceous peak above the 56-million-year spike → 'BEEN HOTTER' label → globe cools back to green",
  "DRIFT 5→20%")
b('J2-7', 'Verdict',
  "Fifty-six million BC. A global fever. Dinosaurs: fine.",
  "stamp 'FINE' + Timeline Record row 2", "")

# ---------------------------------------------------------------- MIDPOINT
b('MID', 'Midpoint reset (~50%)',
  "So far: the asteroid missed, the dinosaurs kept their jobs, and a global heat wave didn't move them. Mammals are still small. Now the planet starts to cool, and something new starts growing everywhere.",
  "3 recap cards flip (asteroid whoosh / burrow / thermometer) → Timeline Record with 2 rows → hard cut to a cold blue sky",
  "HUD pulses")

# ---------------------------------------------------------------- JUMP 3
b('J3-1', 'Teaser',
  "Jump three: the planet's biggest makeover is a plant.",
  "sunburst green, grass icon", "JUMP 3 · YEAR 20,000,000 BC")
b('J3-2', 'Scale + weird fact',
  "Grass. Around twenty million years ago, grasslands spread across the continents. Weird fact: grass already existed with the dinosaurs. Scientists found it in fossilized dinosaur dung in India.",
  "bg forest → wipe to open grassland → photo card 'FOSSIL DUNG' with a grass blade highlighted; label 'DINOS ATE GRASS'",
  "")
b('J3-3', 'Arena',
  "Forests shrink. Open plains take over. Grass is tough. It wears teeth down.",
  "aerial map: green forest patches shrinking, yellow plains growing; tooth icon wearing down",
  "")
b('J3-4', 'Modern analog',
  "In our timeline, horses, antelope and cows won the grasslands, with teeth built for grinding.",
  "horse, antelope, cow icons lined up with tooth close-up 'GRINDERS'",
  "")
b('J3-5', 'Deadpan',
  "A herd of duck-billed dinosaurs reaches the plains. They do not look worried.",
  "hadrosaur herd cutout (NEW) walks onto the grassland, googly eyes calm, one chewing",
  "")
b('J3-6', 'Twist',
  "Here's the twist. Duck-billed dinosaurs might have been some of the best grass-grinders ever. Their jaws held hundreds of teeth packed together into one grinding surface, constantly replaced. Horses had to evolve that. Hadrosaurs already had it.",
  "blueprint jaw diagram: hadrosaur tooth battery, counter 0→300+ teeth → side by side with a horse molar → stamp 'ALREADY HAD IT'",
  "DRIFT 20→55%")
b('J3-7', 'Verdict',
  "Twenty million BC. Grasslands. Dinosaurs, possibly better at it than horses.",
  "stamp 'BETTER THAN HORSES?' + Timeline Record row 3", "")

# ---------------------------------------------------------------- JUMP 4
b('J4-1', 'Teaser',
  "Jump four: the ice ages. The real test.",
  "sunburst blue, snowflake icon", "JUMP 4 · YEAR 2,000,000 BC")
b('J4-2', 'Scale + weird fact',
  "Ice sheets kilometers thick cover the north. But dinosaurs had already done winter. In Alaska, they nested inside the Arctic, with months of darkness.",
  "globe ice cap grows down over North America → regionmap Alaska pin → nest + eggs prop under a dark sky, moon icon",
  "")
b('J4-3', 'Arena',
  "Long winters, short summers, little food.",
  "bg snowy plain (NEW), snow particles, food meter dropping",
  "")
b('J4-4', 'Modern analog',
  "Ice age survival means one of two strategies: be big and furry like a mammoth, or be small and feathered like a bird.",
  "two cards: mammoth (BIG + FUR) vs bird (SMALL + FEATHERS)",
  "")
b('J4-5', 'Deadpan',
  "A feathered tyrannosaur walks through a snowstorm. It looks annoyed. It is not cold.",
  "feathered tyrannosaur cutout (NEW) in snow, googly eyes squinting, snow piling on its head",
  "")
b('J4-6', 'Twist',
  "This is where it gets real. Many small dinosaurs had feathers, and some big tyrannosaurs may have too. Giant ones likely struggle, the way mammoths eventually did. But small, feathered, warm-blooded dinosaurs would do fine in the cold. We know, because some of them already did. They're called birds.",
  "big sauropod silhouette greys out 'STRUGGLES' → small feathered dinos stay green → morph: feathered dino → crow cutout with googly eyes (ding)",
  "DRIFT 55→80%")
b('J4-7', 'Verdict',
  "Two million BC. Ice ages. The giants shrink. The feathered survive.",
  "stamp 'FEATHERS WIN' + Timeline Record row 4", "")

# ---------------------------------------------------------------- JUMP 5 / PAYOFF
b('J5-1', 'Teaser',
  "Jump five: today.",
  "sunburst, calendar icon '2026'", "JUMP 5 · YEAR 2026")
b('J5-2', 'Scale + weird fact',
  "In 1982, a paleontologist imagined what a smart dinosaur might look like if it kept evolving. He called it the dinosauroid. It looked like a green lizard-person. Most scientists today think that's unlikely.",
  "photo-style card 'DINOSAUROID (1982)' (illustration, credited) → label 'UNLIKELY' with a red question mark",
  "")
b('J5-3', 'Arena',
  "So what does Earth look like? Probably dinosaurs in every size, feathered ones everywhere, and mammals mostly small, the way they were for over a hundred million years.",
  "bg_cretaceous recoloured to a modern-looking forest; small mammal again, peeking",
  "")
b('J5-4', 'Real-science payoff',
  "And here's the part people miss. Primates, apes, us, all came from mammals that only got their chance because the dinosaurs were gone. No asteroid, likely no space for apes. No apes, no humans.",
  "family tree: small mammal → primate → ape → human; the branch fades out at 'APE' → human icon greys out",
  "DRIFT 80→100% (red)")
b('END', 'Answer + prediction payoff',
  "So check your comment. In the timeline where the asteroid missed, the dinosaurs didn't disappear. You did. And the funny part? Dinosaurs never really went extinct in ours either. Eleven thousand species of them are flying around outside right now.",
  "comment bubble 'HUMANS? YES' with red X → full Timeline Record → bird flock over a city (googly eyes on a pigeon) → counter 0→11,000 'LIVING DINOSAURS'",
  "HUD slides out")
b('BRIDGE', '5-second cliffhanger bridge',
  "Next time: the mammoths never die out. And they are not happy about cities.",
  "hard cut: woolly mammoth cutout (NEW) in a city street, googly eyes, 'NEXT: MAMMOTHS' + subscribe tag",
  "")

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
out = ['# Extinction Undo #1: What If the Asteroid Missed?', '',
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
open('script.md', 'w').write('\n'.join(out))
print(f'total {mm(t)}  beats {len(rows)}  >20s: {len(flags)}')
for r in rows: print(f'{r[0]:7s} {r[2]:>5s} {r[3]:5.1f}s')
