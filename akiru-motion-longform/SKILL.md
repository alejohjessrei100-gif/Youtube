---
name: "akiru-motion-longform"
description: Make "How long would [prehistoric animal] survive in today's world?" explainer videos of any length, from a 1-minute test to a 15-20 minute multi-animal tournament or single-animal "game" video (1080p, animated stickers, survival clock, real-shape region maps, calendars, gauges, Survival Record clipboard, stamps, popups, props, googly-eyed cutouts, quiet synthesized SFX) from the user's script, ElevenLabs voiceover and AI-generated images. Also writes the script and the full image-prompt pack (one copy-paste prompt per image to generate). Use whenever the user shares a script, topic, voiceover mp3 or images for a survival / "dropped into today's world" / prehistoric-animal explainer, asks for image prompts or "what images do I need", says "make the Dunkleosteus-style video", "do the survival video", "same as the test video", or just sends files for it.
---

# Survival explainer video

> **Read `references/channel_rules_v5.md` first.** It is mandatory for every long-form video and overrides anything below that conflicts: 13–18 min multi-creature gauntlet, second-person narration, the 6-beat chapter, only one survivor, no comment slide in the first 60 s, and modern-collision thumbnails.

Turns a script + voiceover + supplied/generated still images into a finished survival explainer using the existing Python renderer: photo backgrounds, creature cutouts with cartoon googly eyes, a flat 2D sticker layer (labels, calendar tear-offs, stopwatch, map card with pin, rotating globe, bite gauge, scoreboard, speech bubbles, ruler, fishing net) and a top-right "YOU · ANIMAL" survival clock that counts up in simulated minutes (and turns red only if the animal dies). Keep the existing engine and its supported features; improve the creative direction, shot planning, asset prompts, timing, composition and sound design. Do not replace the renderer or introduce an external animation service unless the user explicitly asks.

## Visual direction: three looks, one engine
The engine, sticker layer, clock and sound are identical for all looks. Only the source images and the way shots are composed differ. Five reference videos were studied for v4 (`references/reference_video_findings.md`): they match MIX, so MIX is the default.

- **MIX (default since v4, matches the reference videos).** A photoreal (or high-end CGI) creature cutout with googly eyes, composited into real-photo / photoreal scenes, alternating every few seconds with flat cream or tinted vector pages (props, maps, charts, the record table). Real photos and stock footage frames carry the "modern world" (ocean surface, ferry, town, road, lab, museum); the user supplies them, so ask for credit text. Fewer polished-CGI sunny shots than BRIGHT, more variety of scene TYPE.

- **BRIGHT (from v3; use when the user asks for the Era Swap / colourful CGI look).** Use the user's Era Swap thumbnail reference as a style guide, not as an exact copy (`references/era_swap_inspired_style_guide.md`). Colorful, polished 3D/CGI-looking prehistoric animals with natural surface detail, readable expressions (the renderer's eye overlays may provide this), bright blue skies/oceans, saturated environments, strong scale cues and playful high-stakes situations. It should feel like a lively animal documentary with occasional comedy, not a plain slideshow or a dark generic monster trailer.
- **CLASSIC (from v2).** The look approved from the Dunkleosteus test video: photorealistic, scientifically accurate reconstructions and real-photo backgrounds. Use it when the user says "same as the test video", "Dunkleosteus-style", "classic" or "photoreal", or when they supply images in that style. When CLASSIC is chosen, reproduce it faithfully and do not restyle.
- If the user supplies images already (any look), match the supplied look; do not ask for regeneration just to change style. For the image-prompt pack, use `STYLE_BRIGHT` or `STYLE_CLASSIC` from `references/image_prompts.md` (MIX uses `STYLE_CLASSIC` for creatures, plus the real-photo list in the same file; ask one short question only if the look is genuinely unclear).

Keep the established Python renderer, green-screen cutout compositing, survival clock, maps, calendars, gauges, labels, scoreboards and sound system. Improve how they are used: fewer generic floating stickers, more purposeful visual storytelling, better scene variety, stronger compositions and more frequent changes in shot scale. Do not claim unsupported renderer features.

### Visual identity rules (BRIGHT look; CLASSIC keeps the same composition, continuity and graphics rules but photoreal imagery)
- Creature style: polished realistic 3D / high-end digital illustration, believable anatomy and texture, expressive but not babyish. Avoid flat clip-art, low-detail stock cutouts and inconsistent art styles.
- Environments: vivid, sunny and specific to the location; use rich blue water/sky, readable depth, foreground/midground/background and contextual details. Keep the creature placement area clear enough for compositing.
- Composition: one dominant subject per shot; alternate wide establishing shots, medium interaction shots and close-ups. Keep faces and important anatomy unobstructed. Use scale references (whales, boats, humans, modern animals) when useful.
- Humor: use surprising but plausible situations and short visual punchlines; do not turn every shot into a meme. Keep scientific narration credible.
- Graphics: bold, short, high-contrast labels; yellow/white/red accents; thick dark outline where supported; arrows and check/X graphics only when they clarify the story. Avoid clutter and long paragraphs on screen.
- Thumbnail language: oversized expressive creature, clear modern-world context, one short curiosity phrase, strong black outline, white/yellow text and a single red arrow when useful. Do not reproduce another creator's exact thumbnail layout or wording.
- Continuity: keep each animal's anatomy, colors, scale and facing direction consistent across poses. Match background lighting and camera angle to the cutout.
- Never use a plain background just to fill time. If a background repeats, change the crop/zoom/pan, creature pose, interaction or graphic beat so the shot feels intentionally new.

**Video length is whatever the script/voiceover is.** Nothing assumes 74 s (that was only the first test). The engine reads the duration from the mp3; you scale the number of scenes and stickers to the script (see `references/script_template.md`). One-animal chapters run 60-120 s; longer scripts are several chapters, each with its own clock (`hud` list in the plan).

## Video formats (pick from the user's brief; all use the same engine)
- **Tournament (default for 8+ min).** 4-7 animals, about 2.5-3.5 min each, own clock per animal (`hud` list), a number intro, a running Survival Record (`table`, one more row after each chapter, `empty` rows ahead, final ranking at the end).
- **Single-animal game (10-15 min).** One big animal followed through a real place: `regionmap` as the "game map" with a `YOU` pin, rating `stars`, `popup` alerts as threats, a `table` log, `form` for the species card, comparison animals as short side chapters.
- **Short test (45-120 s).** One chapter as in the Dunkleosteus plan.
- **Cold open (all long formats).** Start on the creature close-up with the clock already running; within ~45 s: the number on a globe (`globe` + `big`), a `card` line-up with `slots` ("?" for each animal), the animal beside a `prop` person/car or a `scale` page, and the start `regionmap`. No slow title card.
- **Chapter rhythm.** Map + year drop-in -> scale vs the modern world -> clock labels -> THE PLAN (`think`) -> rival/threat -> twist (`stamp` THE CATCH) -> verdict (`regionmap` with `stamp_text` "BEATEN BY X") -> `table` row.

## Two phases

### Phase A: script + image pack (the user has a script or a topic, but not the images)
1. If there is no script, write one with `references/script_template.md` (narration-only version to paste into ElevenLabs + a cue sheet). Fact-check warning on every number.
2. **Write the SHOT LIST first** (one line per 1.5-3 s beat, see the DENSITY RULE), then **produce the image pack right away** from it with `references/image_prompts.md`: walk the shot list, list every image they must generate, and give each one a filename, its use, and a full copy-paste prompt (style + green-background spec inside each prompt). Cutouts first, then backgrounds, then special images, and for MIX a separate "photos/footage to source" list (see `references/image_prompts.md`, section Real photos). Do not skip this even if they only asked for the script: they cannot make the video without the images.
3. Tell them what to send back: the images (named as listed), the voiceover mp3, and the script text. Stop and wait.

### Phase B: build the video (files received)
1. **Inventory.** `ls /mnt/user-data/uploads`. View every image. Classify: creature cutout (flat green background), background, skull/replica, era painting. Copy into a project folder (e.g. `/home/claude/proj/`) with clear names. Note which way each creature faces.
2. **Script.** The audio cannot be transcribed here, so the script text is required. If missing, ask for it in one short message.
3. **Eyes.** For each cutout run `python scripts/eyes_grid.py creature.jpg grid.png`, view the grid, read the eye position in cutout pixels. Pupil direction points where the animal faces.
4. **Timing.** `python scripts/pauses.py voiceover.mp3 -30 0.15` (0.15 s also catches commas). Map the script clause by clause onto the speech segments: list the clauses, count words per clause, match in order, check words-per-second is plausible (2.5-4.5). Verify the mapping from both ends of the audio; one mismatched clause shifts every later sticker. Do not assume the title line is spoken. State in the final message that timing comes from pauses, not from reading the words.
5. **Plan.** Copy `examples/dunkleosteus_plan.json` into the project folder and rewrite it for the script (fields in `references/plan_format.md`). Cover the whole duration with background segments. Use only assets the user supplied; maps (`regionmap`), calendars, props, stamps, tables, nets etc. are drawn by the engine (v4 items: `references/plan_format.md`, last section; `examples/v4_demo_plan.json`). Aim at 16-26 full-frame changes per minute and mix scene types (see the quality gate). Beat structure below.
6. **Validate.** `python scripts/check_plan.py plan.json`. Fix every ERROR; judge each WARN (clock-area overlaps, overlapping stickers, stickers popping within 0.45 s, long stretches with no sticker, bg gaps).
7. **Review frames.** `python scripts/contact_sheet.py plan.json` renders a frame after each sticker/scene change and tiles them (timestamps burned in). View the sheets; fix labels over faces, clipped cutouts, wrong-line timing.
8. **Render** detached (a normal tool call can be killed; rendering takes roughly 3-5 s per second of video on one CPU):
   ```
   setsid nohup python scripts/render.py plan.json all /mnt/user-data/outputs/NAME.mp4 > render.log 2>&1 < /dev/null &
   ```
   Poll `tail -1 render.log` with `sleep` (keep each call under ~150 s). **Keep polling in the same turn until `done` appears: do not end your reply while the render runs.** A detached render has died after the reply ended; do not rely on it surviving. If you must stop, tell the user the render is unfinished and that `resume` continues from the finished chunks. It renders in 20 s chunks; if the process dies, re-run with `... plan.json resume` then `... plan.json mux OUT.mp4` (after also running `audio` if mix.wav is missing). `done` in the log means the video is ready; `all` also muxes.
9. **Deliver.** Pull 2-3 frames from the final mp4, check audio peak with `ffmpeg -af volumedetect`, `present_files` the mp4. Final message: what's in it, that timing is pause-based, anything approximated (stylized map, simple net, facts to verify). Offer to move any sticker by timestamp.

## Beat structure for a one-animal chapter (adapt, scale, repeat per animal)
1. Hook: title text over the skull/replica, name label, ruler "WHOLE FISH ~N m", "N MILLION YEARS AGO"; then "TODAY'S OCEAN" and the creature drops in.
2. Drop-in: map card with pin at the start place, DAY 1 calendar, 2-3 condition labels at the clause pauses.
3. Hour one: stopwatch "1 HOUR", strength moment (front cutout + gauge, labels on the weapon words).
4. The catch: big "THE CATCH" headline, rival crossing fast with speed streaks and FASTER, check/X labels (BUILT TO AMBUSH ✓ / NOT TO CHASE ✗).
5. Day N: calendar, callout label (ARMOR), rival flees (flipped cutout), scoreboard with ding.
6. Verdict: stopwatch "HOW LONG?", LONGER!, red-X labels for ruled-out dangers.
7. Decisive threat. If the evidence supports a death: darker background, calendar, bubble, the killer (net sweep, or another cutout), clock turns red (`red_at`). If it does not, do not force a death: the clock stays green (`red_at` very large) and the final threats are shown as labels/uncertainties.
8. Result card: dark background, "TOTAL SURVIVAL TIME" + stamped "N DAYS" for a death; for an uncertain verdict use a stamp such as "YEARS" or "UNKNOWN" plus one honest qualifier (e.g. "BUT ALONE"). Never invent an exact lifespan or death date.
9. Outro: era painting slow push-in, fade to black.

Longer videos: one chapter per animal (own `hud` clock, own start place, own killer), a short intro that explains the rule, and a closing ranking/scoreboard. Vary locations and killers so screens do not repeat.

## Rules learned the hard way
- No whoosh SFX (too loud), no subtitles/narration captions (a tiny `credit` for photo/illustration sources is fine and expected); SFX are real Mixkit samples from `sfx/` (see `sfx/SFX_GUIDE.md`; soft pops, bubbles, thuds, dings, stamps), with the synthesized sounds as fallback.
- Keep the top-right clock area free. Keep stickers off the creature's face.
- Time a sticker to the word it illustrates (SELF-SHARPENING when the voice says it), not to the start of the sentence. Ending cues land on their clause; result-card stickers must be gone before the next background starts.
- A creature facing left that moves right looks wrong: add a `flip_of` cutout.
- Painted-background labels need zoom 1.0 / 1.0 so they stay on their targets.
- Clock time is simulated minutes; pace it to the story.
- Cutouts must be on a flat green background. If keying fails ("does not look like flat green") ask for a regenerated image on solid green.
- Bash here is `sh` (dash): no `{a,b}` brace expansion in mkdir. One CPU, ~3 GB RAM: one render at a time.
- Facts in scripts you write come from memory: always tell the user to fact-check sizes, ages and bite claims.

## DENSITY RULE (this is what separates a boring video from a good one)
- Target **16-26 full-frame changes per minute** (new background, page or hard cut), median shot 2-3.3 s, at most ~30% of shots over 4 s (measured on the five reference videos). Stickers on top do not count as a change. `check_plan.py` prints the rate.
- A new visual beat every 1.5-3 s. For a 6-8 min video, plan roughly 120-200 beats but reuse a controlled library of about 60-90 unique generated assets where appropriate. Never leave an unchanged composition on screen for more than ~4 s, EXCEPT an explainer page that animates inside (table filling, map route drawing, counter, bars, scale): those may hold 6-12 s (the references do). (v2 asked for 60-90+ images; v3 refines this to 120-200 beats built from about 60-90 unique assets.)
- The creature must appear to ACT, never just drift. The motion vocabulary the engine supports is: blink/look-around (automatic), `emote`, pose lists (`c` list), path keys, `wob` bob/tilt, **`swim`** (body wave, use it on every swimming/walking-wobble animal instead of a rigid slide), `feather`, shakes and hard cuts (`xf:0`). Use only these (they are all documented in `references/plan_format.md`); anything else needs a new pose image. When the available poses cannot show the narrated action, request another cutout pose rather than faking it with a long static hold.
- Fewer, bigger texts. Prefer pictures: globe + pins/arcs, polaroid `photo`, trading `card`, `scale` and `bars` pages, `think` bubble, `dash` trails.
- Image types to request: side, front, three-quarter and close-up poses; action poses for bites/turns/fleeing; colorful location-specific environments; prey/predator cutouts on green; evidence photos; maps; scale comparisons. Request new backgrounds when location, depth, time of day or story beat materially changes—not mechanically every few seconds.
- Phase A builds the SHOT LIST (one line per 1.5-3 s beat) before the prompts are written (Phase A step 2). Each beat must specify narration cue, shot size, subject/action, background, camera move, graphic (if needed), and sound cue.
- Deliver a 720p preview if the 1080p exceeds 30 MiB; split the 1080p with `python scripts/split_video.py out.mp4 N`. Never use `-c copy -f segment` at fixed times: copy cuts only land on keyframes, which are NOT at x.5 (they can sit a second late or mid-sentence). The script lists the real keyframes with ffprobe, keeps those inside a quiet gap, and cuts with `-ss`/`-t`. Check the printed cut times against the voiceover pauses before delivering.
- All v2 engine features (blink eyes, globe, pages, card, photo, think, dash, bg styles, shakes, pose switching) are documented at the end of `references/plan_format.md`. The engine DOES draw a rotating globe (assets/land.json); do not ask the user for globe images.

## Engine limits to plan around
- `regionmap` draws coarse world land shapes (countries, coasts, islands). It has NO state/province borders and no rivers: use `zones`, or a map image supplied as a `photo`. Satellite/river views must be images the user supplies.
- `scatter` draws at most 420 icons; `table` stays readable up to ~8 rows per card (split longer lists); `popup`/`form` text is short lines only.
- The `stamp` key on an item means "overshoot pop"; the map's stamp text is `stamp_text`.
- Scoreboard names auto-shrink but stay readable only up to ~16 characters (left) / ~12 (right); abbreviate longer names.
- A cropped close-up cutout shows a hard cut line where the crop ends: give that track `"feather": 40` (px of soft edge) or crop at a natural silhouette.
- A creature that starts fully off-screen right at a hard cut (`xf:0`) leaves empty frames until it enters: start its first key partly on-screen or delay the cut. `check_plan.py` warns about this.
- `check_plan.py` also reports stretches with no creature, page or large graphic (WARN > 4 s, ERROR > 15 s). Run it and the contact sheets before every render; do not skip them.

## Files
- `scripts/extras.py` + `assets/land.json`: v2 features loaded by render.py (keep them together)
- `scripts/extras2.py`: v4 features (regionmap, stamp, table, popup, form, badge, ticket, stars, counter, scatter, icon, prop, ring, credit; page modes cream/wood/blueprint/sunburst/sky/blur, page kind horizon). Loaded by extras.py; keep all three scripts together.
- `scripts/render.py`: the engine (`frames`, `audio`, `render`, `resume`, `mux`, `all`).
- `scripts/pauses.py`: speech/pause timestamps from the voiceover.
- `scripts/eyes_grid.py`: gridded cutout preview to read eye positions.
- `scripts/check_plan.py`: validates a plan before rendering.
- `scripts/contact_sheet.py`: auto contact sheets for reviewing a plan.
- `scripts/split_video.py`: split a finished video at quiet gaps on real keyframes.
- `references/plan_format.md`: every plan.json field.
- `references/script_template.md`: script structure and pacing for any length.
- `references/image_prompts.md`: how to derive the image list and write each prompt (both STYLE variants).
- `references/era_swap_inspired_style_guide.md`: shot grammar, composition and thumbnail rules for the BRIGHT look.
- `examples/dunkleosteus_plan.json`: the approved 74 s CLASSIC test video's plan (asset filenames are placeholders for the project folder).
- `examples/feature_demo_plan.json`: syntax for every v2 feature (globe, pages, card, photo, think, dash, hud list).
- `examples/v4_demo_plan.json`: every v4 item kind and page mode once.
- `references/reference_video_findings.md`: measured pacing and scene-type findings from the five reference videos.


## Creative workflow quality gate
Before rendering, review the plan as an editor, not only as a validator:
1. Every narration clause has a matching visible subject/action or a deliberate explanatory graphic.
2. Alternate wide / medium / close framing; do not repeat the same centered cutout composition for several consecutive beats.
3. Every 10-20 seconds include a memorable visual event: encounter, reveal, comparison, reaction, scale demonstration, near-miss or verdict.
4. Use graphics to explain a fact or punch a joke; remove decorative stickers that do not add information.
5. Keep the clock clear, text short and readable on a phone, and creature faces unobstructed.
6. Check visual continuity, lighting, scale, direction of travel and anatomy across adjacent shots.
7. Watch the contact sheet at thumbnail size. If it looks like a sequence of identical cutouts over changing backgrounds, redesign the shot list before rendering.
8. Scene-type variety: within every 30 s use at least 3 of these types: creature-in-scene, real photo/footage, flat vector page (with `prop`s), map card, infographic (bars/scale/counter/table), evidence card (photo/form/popup). Never more than 2 consecutive shots of the same type.
9. Do not invent new JSON keys or renderer effects. Use only features documented in `references/plan_format.md` and implemented in the current scripts.
