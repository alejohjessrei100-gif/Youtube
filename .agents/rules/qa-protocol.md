# QA protocol (non-negotiable)

A video is finished only when the RENDERED output has been inspected, corrected and re-verified. Quality first, efficiency second (but work efficiently).

**Passes:** 1 produce → 2 inspect the whole render → 3 targeted fixes (find the ROOT CAUSE first, change only what is broken) → 4 re-render the affected sections and re-inspect (check nothing regressed) → 5 repeat until clean.

**Inspect the entire timeline, not samples**
- Automated checks over EVERY frame: actors vs walls, doorways and floors; props attached to hands; captions inside the Shorts safe zone; frame-to-frame flicker or pop detection (pixel-diff spikes).
- Visual inspection: contact sheets of the full film at >= 6 fps; full frame rate (30 fps) around risky moments (entrances and exits, character/object interactions, fast moves, expression changes, camera transitions, scene cuts, crowded frames, the first and last frames of every action).

**Mandatory lessons from earlier glitches**
- Review contact sheets at no less than half resolution (540x960 per frame). Quarter-size sheets hide pops, shimmer and bad hands. Crop faces, hands and props at full resolution.
- Automated checks only catch what they test. Every film's checker must also cover: hand-to-prop distance every frame; limb and joint angles within limits (no hyper-bent or flipped limbs); head and face facing the lens when the character speaks; every prop's position continuity (no teleport or pop); the shadow camera covering the visible area.
- Do the frame-diff scan at full frame rate over the whole film. Review every spike at 30 fps.
- A phone GPU renders differently from a headless desktop browser: keep >= 2 cm between parallel surfaces (no coplanar faces); safe shadow bias/normalBias and `recv={false}` on large grazing-lit surfaces; tight camera near/far planes. Always disclose that phone-GPU output was not verified when it wasn't.
- Never put a solid wall across a doorway. Door frames are separate pieces around a real opening.
- When reporting, list exactly which checks ran and which did not. Never say "clean" from sampled frames.

**Defects to hunt:** distorted bodies, wrong/missing/extra limbs, broken faces; clipping through walls, floors, objects, other characters; floating or popping objects, unnatural physics; flicker, unstable shadows/lighting, backgrounds changing between frames; unintended camera cuts or jumps, a lens blocked by a head or wall; position/continuity errors; captions covering key visuals or cut off by the YouTube UI; stutter and unnatural motion.

**Final checklist before delivery:** no visible glitches; consistent character design; faces and bodies animate correctly; natural object interaction; stable backgrounds, lights and shadows; smooth intentional camera; no clipping or unintended cuts; captions readable and inside the safe zone; audio in sync; the whole video reviewed; the final render checked AFTER the last fix.

**Honesty:** never call a video glitch-free without inspecting the rendered output. State exactly what was and was not verified, and disclose any known remaining issue. If a fix did not work, say so; do not re-aim cameras to hide a geometry or timing fault.
