---
description: Fix a film from the user's render notes, root cause first, then republish
---
For each note (in the user's priority order):
1. Grab the exact frames the user named from their mp4 and LOOK at them (`ffmpeg -ss <t> -i video.mp4 -frames:v 1 ...`).
2. Find the root cause: geometry (a wall across a door, coplanar or overlapping slabs, a prop inside a body), timing (a move too fast, a look target switching), or camera (a swing between far targets, a head near the lens). Re-aiming the camera does not fix a geometry fault.
3. Change only what is broken. Do not touch captions, dialogue, timing or scene structure unless the note says so.
4. `npx tsc --noEmit -p .`, then the film's every-frame checker (cheap, no renders).
5. Rebuild and republish the renderer page (`/render` Route 1) immediately. Do NOT run local recheck renders; the user renders on their phone and sends the next video.
6. Commit and push. Reply with: what the root cause was for each note, what changed, what you could not confirm (be explicit), and that nothing was visually re-verified on a render.
