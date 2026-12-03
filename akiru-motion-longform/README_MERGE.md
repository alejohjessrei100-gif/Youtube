# akiru-motion-longform: v2 + v3 merged

Base: v3 workflow (superset of v2). Scripts, assets and examples are byte-identical in v2 and v3, so the engine is unchanged.

## What came from where
- v2: engine feature list (globe, pages, card, photo, think, dash, hud list), CLASSIC photoreal look (Dunkleosteus), "survival clock turns red on death", result card "N DAYS", example plans.
- v3: BRIGHT look + Era Swap style guide, quality gate (editor review before rendering), beat/density refinements (120-200 beats from ~60-90 assets), richer image-prompt rules, script template rewrite (no forced death, honest uncertainty).

## Conflicts and how they were resolved
1. Look: v2 "reproduce the approved look, do not restyle" vs v3 "bright expressive CGI". Resolved as two selectable looks. BRIGHT is the default for new videos; CLASSIC when the user asks for the test-video/photoreal look or supplies images in that style.
2. Prompt STYLE line: both kept as STYLE_BRIGHT and STYLE_CLASSIC.
3. Ending: v2 always had a death + "N DAYS"; v3 forbids forcing one. Resolved: death only if the evidence supports it, otherwise a green clock and an honest uncertain result card.
4. Density: v2 "60-90+ images" vs v3 "120-200 beats from 60-90 assets": v3 wording kept, v2 figure noted.

## Not changed
- scripts/*.py, assets/land.json, examples/*: identical in v2 and v3.
- v3 rule 8 (use only documented renderer features) kept as is.

## Bug fixes (after the merge)
- render.py: a frame outside every `bg` segment (a gap, or the last frames when the backgrounds end slightly before the audio) showed background #0 again; it now holds the last segment that has started. `bg` segments are also sorted by start time so crossfades always blend with the previous segment in time, and a zero-length segment no longer divides by zero.
- render.py: track keys with 4 values (no rotation) crashed with "not enough values to unpack"; rotation is now optional (padded with 0).
- render.py: a gauge `ramp` with equal start/end crashed (division by zero).
- extras.py: a page with `"fade": 0`, a dash with `"draw": 0` and a shake with duration 0 crashed (division by zero).
- extras.py: the arrow at the end of a `dash` ignored the dash `color` (always yellow); it now matches the line.
- check_plan.py: reports a `bg` segment with t1 <= t0 as an ERROR.
- SKILL.md: Phase A order was contradictory (image pack "right away" vs shot list "before prompts"); now shot list first, then the pack.


## Field-report fixes (second pass)
- New `scripts/split_video.py` (keyframe + quiet-gap aware, `-ss`/`-t`); SKILL.md no longer recommends `-f segment` at x.5.
- SKILL.md: keep polling in the same turn until the render says `done`; resume instructions kept.
- check_plan.py: reports empty stretches (no creature, page or large graphic; WARN > 4 s, ERROR > 15 s) and creatures starting fully off-screen at a hard cut.
- New track options `swim` (body wave) and `feather` (soft edges), documented; the motion rules in SKILL.md now list exactly the supported vocabulary.
- Scoreboard names auto-shrink; engine limits documented in SKILL.md.


## v4 (after studying five reference videos)
- New `scripts/extras2.py` (loaded by extras.py): `regionmap`, `stamp`, `table`, `popup`, `form`, `badge`, `ticket`, `stars`, `counter`, `scatter`, `icon`, `prop`, `ring`, `credit`; page modes `cream`, `wood`, `blueprint`, `sunburst`, `sky`, `blur`; page kind `horizon`. Documented at the end of `references/plan_format.md`; `examples/v4_demo_plan.json` shows each once.
- `render.py`: 1 line to dispatch the new kinds. `extras.py`: loads extras2, adds the new page modes, white page titles on dark modes. Everything else is unchanged and v2/v3 plans render as before.
- `check_plan.py`: validates the new kinds, prints full-frame changes per minute against the reference range (16-26/min) and warns on holds over 12 s.
- `SKILL.md`: MIX look added and made default (BRIGHT/CLASSIC kept), video formats (tournament, single-animal game, cold open), pacing targets, hold rule relaxed for animating explainer pages, scene-type variety rule, engine limits for the new kinds, small credit captions allowed.
- `references/reference_video_findings.md` (new): measured pacing and scene types. `script_template.md`: long-format section. `image_prompts.md`: real photos/footage list.
- Not done: narration/script analysis (no speech-to-text here; send transcripts), state/province borders on maps (no data), a centred "name + clock" capsule seen in one reference.
