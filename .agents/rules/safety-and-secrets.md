# Safety, secrets and boundaries

- API keys (Sketchfab, ElevenLabs, hosting tokens) live in environment variables or Antigravity's secret store. Never paste a key into chat, a file, a commit or a log. If the user pastes one anyway, do not use it from chat: tell them to move it to a secret and regenerate it.
- Never take or use the user's cookies or logins. Never bypass YouTube bot checks. Never download other creators' videos; only analyse files the user provides. Never copy or paraphrase another creator's script or art.
- Do not commit generated media (`out/`, rendered mp4s) or anything containing personal data. Keep the user's email and channel identity out of commits, titles in code comments and requests to outside services unless they ask.
- Imported assets: only CC0 or CC-BY (never NC/ND/editorial). Keep `assets/CREDITS.md` per film and put CC-BY credits in the YouTube description.
- Do not publish, upload, push to protected branches or delete anything outside the project without asking.
