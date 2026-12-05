# Channel rules v5: long-form pipeline (CTR + retention fix)

Adopted 2026-12-05 after auditing our first 3 long-form uploads (4–98 views each) against the leading channel in the niche.
These rules OVERRIDE anything older in SKILL.md, PROMPT_1_SCRIPT_CHAT.md and earlier references when they conflict.

## 1. Format and runtime
- Runtime 13:00–18:00. At our voice pace (~2.9 words/s ≈ 175 wpm) that is **2,300–3,100 spoken words**. Never write a 3–5 minute long-form script again.
- Default format: **multi-creature survival gauntlet**, "How Long Would [6–8 creatures in one category] Survive in Today's World?".
- Not allowed as long-form: single-creature repeats, powerscaling ("how many X to kill Y"), saturated generic what-ifs ("what if the asteroid missed").
- Video-wide open loop: say in the first 30 s that **only ONE creature survives** to the end, and track a live **Record to Beat** across every run.
- **Halfway Scoreboard** (15–20 s) after Run 3 or 4.

## 2. Script and retention
- **Second person from 0:00** ("You wake up..."). No encyclopedia openings ("This is Spinosaurus, a 15-meter...").
- First 30 s: cold open inside Run 1's most vivid modern-world moment (a police drone, a highway, a fishing boat). Then state the gauntlet and the "only one survives" rule, and go straight into Run 1.
- **No "COMMENT NOW" slide or pause in the first 60 s.** The comment prompt goes only in the last 10 s, or in the description.
- Every creature chapter runs **2:00–2:45**, in 6 beats:
  1. **Dig-site drop.** Wake up where its fossils were really found, with one real fossil or discovery anecdote.
  2. **Modern playbook.** Name a real modern animal living there and copy its strategy: "So that's the plan: be a [modern animal]."
  3. **False hope.** The strategy works for days, weeks or months; it threatens or passes the current record.
  4. **Hyper-specific modern twist.** A real, researched modern obstacle: real laws, power grids, invasive species, shipping lanes, zoo or museum incidents. Verify it with a web search before using it.
  5. **Deadpan clock stop.** One dry line: "[Creature]: [time]. Beaten by [absurd specific thing]."
  6. **Zero-dead-air bridge.** One sentence teasing the next creature's irony, then cut.
- **Banned phrases:** "on paper", "easy calories", "blue desert", "X is a snack, Y is a war", "starving and exhausted, it collapses", and similar AI clichés. Write short, dry, concrete and funny.
- **Honesty:**
  - Say plainly when paleontology is uncertain ("nobody knows X, so this part is our guess").
  - The description gets a real **Sources** section.
  - **No spoilers in the description:** no survival times and no winner.

## 3. Titles and thumbnails
- **Title:** under 60 characters, mobile-safe, curiosity-driven ("How Long Would [category] Survive in Today's World?"). Never put survival times in the title.
- **Thumbnail:**
  - Always an absurd **modern-world collision**: the creature against a recognizable modern object or animal (police car, pigeon, yacht, power line, grocery store, fishing boat). Never a prehistoric-only scene.
  - **2–3 words max, one text zone.**
  - The text adds a reaction or question the title doesn't contain. Never restate the title.
  - Write our own phrases; never reuse another channel's actual thumbnail wording.
  - Export 1280×720 JPG under 2 MB. Our exports already are, about 0.4 MB.
  - If YouTube only shows `sddefault` (640×480), check two things: that the 1080p MP4 was uploaded, and that the custom thumbnail was set in Studio.

## 4. akiru-motion-longform assembly
- **Survival clock HUD:**
  - Use the existing default top-right `YOU · [CREATURE]` clock. In `hud`, leave `mode` unset.
  - One HUD segment per run.
  - It ticks during false hope, then freezes and turns red (`red_at`) on the punchline.
- **Record to Beat:** a leaderboard update after every run, using the `table` item, plus a full Halfway Scoreboard card.
- **Pacing:** cut or animate every 3–5 s. Use real-photo modern locations, a `regionmap` pin on the exact fossil dig site for every run, and googly-eyed cutouts.
- **v5 visuals (mandatory):**
  - No flat cream or beige slides: every text card floats over an active background, a dark map or a sensor POV.
  - A sensor POV (drone, trailcam, dashcam, sonar or phone) appears within the first 15 s.
  - Use a 2.5 s `darkmap` transition (pin drop + dashed route + GPS) before every run.
  - Put a contact shadow under grounded cutouts, despill all keyed cutouts, and keep the ambient tint around 13%.
  - Put a `you` circle on wide shots, and use tilted `tag` cards for RUN n, era/year and rival names.
  - The thumbnail uses the same googly-eyed cutout as the video, at exactly 1280x720 and under 2 MB.
- **Images:** a 15-minute video needs roughly 6–8 creatures × (3–4 poses + 4–6 backgrounds), so plan about 80–110 images per episode.

## 5. Channel level (the owner decides)
- The current channel has about 147 trivia Shorts. Long-form prehistory uploads get first shown to that Shorts audience, which doesn't click them.
- **Best:** a new long-form-only channel with zero Shorts and a sharp bio that states the premise.
- **If staying:**
  - Add a bio.
  - Stop mixing trivia Shorts with long-form.
  - On long-form uploads, untick "Publish to subscriptions feed and notify subscribers".
- **Name:** "Era Shift" sits very close to "Era Swap", the leading channel in this niche. That risks looking like a copycat. A more distinct name is safer, especially for a new channel.
