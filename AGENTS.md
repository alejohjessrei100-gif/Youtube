# AGENTS.md: 3D toon YouTube Shorts studio

This repository makes vertical 3D toon YouTube Shorts in code (Remotion 4 + React Three Fiber + three.js, kit in `src/inkbeat/`).
The whole workflow (script, ElevenLabs voiceover, build, checks, stills, sound, render, review, upload package) is in
`.agents/skills/youtube-shorts/SKILL.md`. Always-on rules are in `.agents/rules/`. Slash-command workflows are in
`.agents/workflows/`: `/full-pipeline` runs everything with human checkpoints; `/setup`, `/new-script`, `/voiceover`,
`/build-film`, `/check-film`, `/mix-sound`, `/render`, `/review-render`, `/fix-from-render`, `/package-upload` run one stage.

Start with `/full-pipeline` (or `/new-script` for a new film). Non-negotiables: a film is finished only after its RENDERED output has been inspected;
never call it clean from sampled frames; ask before publishing a new film; keys never go in chat or files; root cause before fix.
