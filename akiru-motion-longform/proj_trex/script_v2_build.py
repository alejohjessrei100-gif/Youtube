"""Generates script_v2.md: the T. rex vs lions script rebuilt on the 7-beat brief, with a scene breakdown,
estimated timing per beat (from the Lane voiceover's measured pace) and drag flags (> 20 s without a turn)."""
WPS = 653 / 224.4          # words per second of the current TTS voice (measured)

# (id, beat name, voiceover, visuals, HUD state)
B = []
def b(i, name, vo, vis, hud=''):
    B.append((i, name, ' '.join(vo.split()), vis, hud))

# ---------------------------------------------------------------- COLD OPEN
b('O1', 'Cold open: trail cam (in media res)',
  "Trail camera. Serengeti, five forty-two a.m. Something walks up to the waterhole that should not exist. Twelve meters long. Longer than a city bus. Nine tons. And it is thirsty.",
  "bg_waterhole + trex_side walking in; trail-cam overlay (grain, green tint, timestamp '05:42 · CAM 3') → hard cut to clean colour on 'nine tons' with scale ruler vs a bus prop",
  "hidden")
b('O2', 'Rules in one breath',
  "The rules: one T. rex, one open plain, and lions, sent in waves until it goes down. Same T. rex every run, fully healed.",
  "cream page: 3 rule cards pop (T. REX ×1 · OPEN PLAIN · WAVES UNTIL IT FALLS); 'healed' = green heart icon",
  "HUD slides in empty: RUN — · LIONS LEFT — · T. REX HP 100%")
b('O3', 'Open loop + prediction prompt (lands ~0:25)',
  "Most people guess around ten. The real answer isn't close. Lock your number in the comments before run one starts. We'll check it at the end.",
  "BIG '10?' crossed out with red X → comment bubble 'MY GUESS: __' with blinking cursor; small 'pinned at the end' tag",
  "")
b('S1', 'Relatable scale + 1 weird fact',
  "Quick scale check. It takes forty-five male lions to match one T. rex on a scale. Its bite hits harder than a pickup truck parked on your hand, through teeth the size of bananas. And the tiny arms? Each one could probably curl about two hundred kilos. Nobody knows what for.",
  "counter 1→45 lion icons filling a scale pan vs T. rex silhouette → pickup prop dropping onto a hand icon (shake) → banana vs tooth photo card → arm close-up with '200 KG?' + qmark icon",
  "")

# ---------------------------------------------------------------- RUN 1
b('R1-1', 'Teaser',
  "Run one sends in the most confident animal in Africa.",
  "sunburst page, silhouette of a mane only (no name yet)", "RUN 1 slides in")
b('R1-2', 'Scale + weird fact',
  "One male lion. About the weight of two fridges. Sleeps up to twenty hours a day, and has never once been told no.",
  "lion_male walks in, 2 fridge props on a scale; sleeping 'Zzz' bubble + '20 H/DAY' label", "RUN 1 · LIONS LEFT 1 · 00:00")
b('R1-3', 'Arena',
  "Eight in the morning, open grass, no cover. Lions hunt by creeping close behind something. Here, there is nothing to creep behind.",
  "bg_savanna_day wide; dashed stalking path that stops in the open; 'NO COVER' label with x", "")
b('R1-4', 'Modern analog: the game plan',
  "The plan: be a leopard. Size it up, wait for a mistake, and never take a fight you can't afford.",
  "card: 'GAME PLAN: LEOPARD' with 3 ticks; regionmap pin on the Serengeti", "")
b('R1-5', 'Deadpan slice of life',
  "A safari jeep pulls up. Four tourists. Nobody is filming. Everybody is very quiet.",
  "flat horizon scene: jeep prop + 4 person props, phones lowered; one 'shh' bubble", "")
b('R1-6', 'Twist (real science)',
  "And here's what nobody expects. The lion doesn't attack. For a predator, an injury can mean starving, because a lion that can't hunt can't eat. Lions are risk managers. One lion looks at nine tons, does the math, and leaves.",
  "lion and T. rex face off (googly eyes: lion 'sus') → think bubble with spinner 'RISK CHECK' → popup 'INJURY = NO HUNTING' → lion_male_f walks off screen; tourists exhale",
  "timer stops 00:41 · HP 100%")
b('R1-7', 'Verdict + scoreboard',
  "One lion. Zero bites. Beaten by common sense.",
  "stamp 'BEATEN BY COMMON SENSE' + Battle Record row 1", "")

# ---------------------------------------------------------------- RUN 2
b('R2-1', 'Teaser',
  "Run two adds teamwork. And a problem nobody planned for.",
  "sunburst, 5 silhouettes", "RUN 2")
b('R2-2', 'Scale + weird fact',
  "Five lions, a full hunting pride, mostly lionesses, who do most of the hunting. Even working together, most lion hunts fail. Roughly three out of four.",
  "lion_pride runs in; pie chart '3 OF 4 HUNTS FAIL'", "LIONS LEFT 5")
b('R2-3', 'Arena',
  "Same plain. This time they fan out in a crescent, the way they'd surround a buffalo.",
  "bg_savanna_aerial: 5 dots fan into a crescent around the T. REX ring", "")
b('R2-4', 'Modern analog',
  "Because that's the plan: treat it like a Cape buffalo. Buffalo kill lions every year. A pride brings one down by dragging the back legs, pulling it over, and clamping the throat or muzzle until it suffocates.",
  "buffalo cutout (NEW) on bg_waterhole; 3-step strip: LEGS → PULL DOWN → THROAT CLAMP", "")
b('R2-5', 'Deadpan',
  "In the jeep, one tourist quietly rolls up the window. It does not help.",
  "jeep close-up, window prop slides up; label 'IT DOES NOT HELP'", "")
b('R2-6', 'Twist',
  "That whole playbook has one requirement: reach the airway. A T. rex holds its head around four meters up. Higher than a basketball hoop, on a neck as thick as a tree trunk. The lions land bites on the legs. Then three of them get too close to the front end.",
  "blueprint scale: T. rex head height vs basketball hoop prop + lion reach line → ring on neck 'CAN'T REACH' → rex_bite punch-in, 3 shakes, lion icons grey out one by one",
  "LIONS LEFT 5→2 · HP 100→88%")
b('R2-7', 'Verdict',
  "Five lions. Three lost. Beaten by a neck they couldn't reach.",
  "stamp + Battle Record row 2", "")

# ---------------------------------------------------------------- RUN 3
b('R3-1', 'Teaser',
  "Run three has a new strategy: don't win the fight. Win the clock.",
  "sunburst; stopwatch icon", "RUN 3")
b('R3-2', 'Scale + weird fact',
  "Ten lions, almost two tons of cat. Weird detail: for their size, lions have surprisingly small hearts. They're built for one explosive sprint, not a long day at the office.",
  "10 lion icons → heart icon shrinking next to a lion silhouette, label 'SMALL HEART'", "LIONS LEFT 10")
b('R3-3', 'Arena',
  "Midday. Thirty-five degrees. No shade.",
  "bg_savanna_dust, heat shimmer, sun icon, counter 0→35°C", "")
b('R3-4', 'Modern analog',
  "The plan: be wolves on a bison. Wolves don't try for one big kill. They test, harass and wear the animal down, sometimes for hours.",
  "photo card 'WOLVES vs BISON' (licensed photo or illustration, credit) + clock icon '2+ HOURS'", "")
b('R3-5', 'Deadpan',
  "A vulture lands on a dead tree nearby. It's not here for the lions. It's here for whoever loses.",
  "vulture cutout (NEW) on a branch, googly eyes glancing left/right", "")
b('R3-6', 'Twist',
  "Except endurance is exactly what lions don't have. Most lion chases are over in under a minute; then they need to rest. Ten minutes into a fight against something that never has to chase, the lions are the ones panting. The wear-it-down plan works. On the lions.",
  "lion stamina bar draining fast vs T. rex bar barely moving → panting lions (wob slow, 'sweat' drops) → watch 05:00 → icons grey out",
  "timer 00:00→05:00 · LIONS LEFT 10→4 · HP 100→70%")
b('R3-7', 'Verdict',
  "Ten lions. Six lost. Beaten by their own lungs.",
  "stamp + Battle Record row 3", "")

# ---------------------------------------------------------------- MIDPOINT RESET
b('MID', 'Midpoint reset (~50%)',
  "So far: one lion walked away. Five couldn't reach the neck. Ten ran out of breath. The T. rex hasn't even had to run. Run four is where that changes.",
  "fast 3-card recap flipping (mane / neck ring / lungs) → Battle Record with 3 rows → hard cut to dark sky", "HUD pulses")

# ---------------------------------------------------------------- RUN 4
b('R4-1', 'Teaser',
  "Run four is the first time the T. rex can't see all of them at once.",
  "sunburst; T. rex eye close-up looking left, right", "RUN 4")
b('R4-2', 'Scale + weird fact',
  "Twenty lions. About three and a half tons, still not half a T. rex. A lion's roar carries up to eight kilometers. Twenty of them is a lot of roaring.",
  "scale page: 20 icons vs T. rex silhouette (bar at 40%) → sound-wave rings expanding over regionmap", "LIONS LEFT 20")
b('R4-3', 'Arena',
  "Dusk, when lions are most active. This time they rotate, so fresh lions keep the pressure on.",
  "bg_savanna_sunset; dashed loop arrows showing rotation", "")
b('R4-4', 'Modern analog',
  "The plan: be African wild dogs. Wild dogs have one of the highest kill rates of any large predator, because they never let their prey rest.",
  "photo card 'AFRICAN WILD DOGS' + stars 5/5 'RELENTLESS'", "")
b('R4-5', 'Deadpan',
  "The guide checks his watch. Then the fuel gauge. Then his watch again.",
  "jeep scene: watch icon → gauge prop on E → watch icon", "")
b('R4-6', 'Twist',
  "And it works. The legs take dozens of wounds. After ten minutes the T. rex stumbles. But bleeding out is a numbers game. If a T. rex had blood like a big mammal or bird, that's something like six hundred liters. Twenty lions are emptying a swimming pool with teaspoons. It gets back up.",
  "rex_wounded stumbles (shake, thud) → counter 0→600 L with 3 bathtub icons filling → teaspoon prop vs pool → rex_roar back up (music swell)",
  "timer →10:00 · HP 70→18% · LIONS LEFT 20→9")
b('R4-7', 'Verdict',
  "Twenty lions. Eleven lost. Beaten by six hundred liters.",
  "stamp + Battle Record row 4", "")

# ---------------------------------------------------------------- RUN 5
b('R5-1', 'Teaser',
  "Run five uses the biggest number anyone has actually filmed.",
  "sunburst red; camera icon", "RUN 5")
b('R5-2', 'Scale + weird fact (real-world proof)',
  "Thirty lions. In Savuti, Botswana, prides around this size have been filmed hunting elephants at night. Mostly young ones. That's the real-world ceiling.",
  "regionmap Botswana pin → bg_botswana_elephants (credit 'Illustration') → label 'MOSTLY YOUNG ELEPHANTS'", "LIONS LEFT 30")
b('R5-3', 'Arena',
  "Open ground. No escape. All thirty at once.",
  "bg_savanna_aerial: 30 dots close a full ring", "")
b('R5-4', 'Modern analog',
  "The plan: do what Savuti does. Surround it, hit every side, and never stand in front of the face.",
  "aerial ring + red 'DANGER CONE' wedge in front of the T. rex", "")
b('R5-5', 'Deadpan',
  "The vulture has been joined by eleven friends. The tree is getting crowded.",
  "same vulture shot, now 12 vultures (scatter/duplicates), one falls off", "")
b('R5-6', 'Twist (deciding factor)',
  "Here's what decides it. Not strength. Turning. One biomechanics study estimated a T. rex needed one to two seconds just to turn forty-five degrees. Nine tons spread over twelve meters doesn't spin. Everything it can kill is in front of its face, and with thirty lions, most of them are behind it. It goes down on its side, and the lions finally reach the throat. It takes nearly twenty minutes.",
  "top-down: T. rex silhouette with slow rotating arrow + timer '1-2 SEC / 45°' → danger cone vs lions behind (ring) → rex_wounded falls (big shake) → watch → 20:00",
  "timer →20:00 · HP→0 (red) · LIONS LEFT 30→16")
b('R5-7', 'Verdict',
  "Thirty lions. Fourteen lost. Beaten by its own turning circle.",
  "stamp 'T. REX DOWN' + Battle Record row 5 (green)", "")

# ---------------------------------------------------------------- PAYOFF + BRIDGE
b('END', 'Answer + prediction payoff',
  "So, how many lions does it take? Around twenty-five to thirty, and you'd lose about half of them. Now check your comment. Most people guess too low, because the number that matters isn't how hard a lion bites. It's how many directions a T. rex can face at once. One.",
  "full Battle Record → BIG '25-30' → comment bubble 'MY GUESS: 10' with red X → T. rex top-down with a single arrow '1 DIRECTION'", "HUD slides out")
b('BRIDGE', '5-second cliffhanger bridge',
  "Next time: wolves. Smaller than lions, but built for the one thing that failed here: never stopping.",
  "hard cut: bg_savanna_night, wolf silhouette eyes glow, 'NEXT: WOLVES' + subscribe tag; NO fade to black", "")

# ---------------------------------------------------------------- write markdown
t = 0.0
rows, flags = [], []
for i, name, vo, vis, hud in B:
    words = len(vo.split()); dur = words / WPS
    t0 = t; t += dur
    mm = lambda s: f'{int(s // 60)}:{int(s % 60):02d}'
    flag = ''
    if dur > 20:
        flag = '⚠️ >20 s: needs 3+ visual changes inside (listed)'
        flags.append(f'- **{i} {name}** ({dur:.0f} s at {mm(t0)}): over 20 s by design (twist beat). Keep the 3+ visual changes listed so it never sits still.')
    rows.append((i, name, mm(t0), dur, words, vo, vis, hud, flag))

out = ['# T. rex vs Lions: v2 script (Era Swap engine + our upgrades)', '',
       f'Estimated length **{int(t // 60)}:{int(t % 60):02d}** at the current voice pace ({WPS:.2f} words/s), '
       f'{sum(r[4] for r in rows)} words. Third-person, deadpan, short sentences.', '',
       '## Drag check', '']
out += flags if flags else ['- No beat runs past 20 s.']
out += ['- Every other beat is under 20 s and opens with a new visual (hard cut or page change).', '',
        '## Voiceover (paste into your TTS)', '', '```']
out += [' '.join(r[5] for r in rows), '```', '', '## Scene breakdown', '',
        '| # | Beat | Starts | Length | Visuals | HUD |', '|---|---|---|---|---|---|']
for i, name, st, dur, words, vo, vis, hud, flag in rows:
    out.append(f'| {i} | {name}{" " + flag if flag else ""} | {st} | {dur:.0f} s | {vis} | {hud} |')
out += ['', '## Script by beat', '']
for i, name, st, dur, words, vo, vis, hud, flag in rows:
    out += [f'**{i} · {name}** ({st}, ~{dur:.0f} s)', f'> {vo}', '']
open('script_v2.md', 'w').write('\n'.join(out))
print(f'total {int(t // 60)}:{int(t % 60):02d}  beats {len(rows)}  >20s: {len(flags)}')
for r in rows: print(f'{r[0]:7s} {r[2]:>5s} {r[3]:5.1f}s')
