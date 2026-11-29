# Standing preferences for this channel

- Project: vertical 3D toon YouTube Shorts (1080x1920, 30 fps, 35-65 s) built in code with Remotion + React Three Fiber + the `src/inkbeat` toon kit. One folder per film under `src/<film>/` (words.ts, cast.ts, world.tsx, shots.ts, <Film>Film.tsx), registered in `web/main.tsx` and `src/Root.tsx`.
- Ask the user before publishing a NEW film to the phone renderer page. Committing and pushing code is fine on the branch the user names.
- After the user sends feedback on a rendered film: fix the root cause, rebuild, republish the renderer page, and wait for the next render. Do NOT run local recheck renders to "verify" a fix unless the user asks.
- Every film registered on the renderer page gets its YouTube SEO title in `web/main.tsx` (`title:`); the rendered file is saved under that title.
- Voiceover: use the user's requested speed (default `<VOICE_SPEED>`; ask once). Speed it up only; never trim pauses.
- SFX must be audible; music sits well under the voice (stem RMS: voice -24..-27 dB, fx -31..-33, bed -37..-45, music -50..-52; master -14 LUFS).
- Scripts: default to the "crime that isn't" shape (a mystery that looks sinister, investigated, then an innocent human twist). The facts/psychology path underperformed. The escalation-build template ("How a [setup] becomes a [build]") is Path C. Every script gets a rating out of 10 with reasons, a YouTube title, and its camera beats. Scripts are original fiction.
- Scripts are written FOR the camera rules: few locations (2-4 scenes; cut only for a change of place, time or purpose), one continuous moving camera per scene, and the story itself contains at least: one object handoff (a thrown/rolling/sliding object the lens follows, then hands to whoever reacts), one entrance the lens widens for, one walk or run the lens follows, and held reactions. List these beats under every script.
- COMPLETE DETAIL IS REQUIRED on every film, tests and samples included: no set goes to stills until the detail checklist (skill section 6) is done. Reusing an old set bare is a defect. Report the checklist (done / not done) with every build.
- Characters keep the locked look: squircle heads, wide clavicles, sharp elbows, straight arms at rest, hands.
- Be efficient with usage: let scripts check; look at images only where they matter; no speculative re-renders.
