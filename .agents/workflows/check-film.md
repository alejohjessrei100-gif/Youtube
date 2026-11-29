---
description: Every-frame checker to OK, then stills of every scene and risky beat
---
1. Create `tools/qa/<film>_check.ts` from `tools/qa/station_check.ts` (swap imports, sets, facing checks). Run:
`npx esbuild tools/qa/<film>_check.ts --bundle --platform=node --log-level=error --outfile=/tmp/c.js && node /tmp/c.js`
2. Fix root causes (not symptoms) until `OK: no issues` (INFO lines allowed). Every run must cover: lens inside/grazing boxes, lens near heads, actors inside furniture, jumps/turns/pose pops per frame, arm angles, hand-to-prop reach, prop continuity, and the 9x15 ray-grid FRAME CHECK (blocked lens, foreground fills frame, hidden focus, cropped/off-side faces).
3. Stills: `npm run -s web:build && cp public/audio/<film>-mix.mp3 web/dist/audio/`; serve `web/dist` on port 8765; `COMP=<Id> node tools/t/websheet.js <dir> 0.5 <frames...>`; `python3 -I tools/qa/sheets.py <dir> <dir>/sheets 8 4`. Look at half resolution (540x960), every scene plus every risky beat (entrances, handoffs, whips, fly-throughs, the payoff). Fix, re-run the checker, re-render only changed frames, look again.
4. Report which checks ran, what was fixed, what remains, and that phone-GPU output is not verified.
