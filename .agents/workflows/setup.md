---
description: One-time project setup on a new machine (Node, ffmpeg, Python, Chromium, smoke test)
---
1. Ask the user: `<REPO>` (owner/name) and branch to work on; `<VOICE>` (ElevenLabs voice + model); `<VOICE_SPEED>` (e.g. 1.25x); where they host the phone renderer page (`<PHONE_PAGE_URL>`, must be HTTPS; see `/render`); 2-3 of their best titles (`<CHANNEL_TITLES>`). Never guess these.
2. Clone `<REPO>`, check out the branch. Run `npm ci` (Node 20+). `npx tsc --noEmit -p .` must pass.
3. System tools: `ffmpeg` 6.x; Python 3 with `pip install numpy scipy pillow pocketsphinx`; Chromium for stills: `npx playwright install chromium` (once, on this machine).
4. Optional research tooling (only for reference videos the user provides): `python3 -m venv .venv-asr && .venv-asr/bin/pip install faster-whisper opencv-python-headless Pillow`.
5. Keys go in environment variables (never in chat or files): `SKETCHFAB_TOKEN` (optional, for CC-licensed models). Poly Haven needs no key.
6. Smoke test: `npm run -s web:build`; serve it `(cd web/dist && python3 -m http.server 8765)`; then `COMP=<AnyCompId> node tools/t/websheet.js out/smoke 0.5 300` must write a JPEG. Report any failure with the exact error.
