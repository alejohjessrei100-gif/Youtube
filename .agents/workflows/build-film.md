---
description: Build a film as data: cast, sets, shots, registration, and pass the detail gate
---
Read skill sections 4-6. Copy the structure of the newest film (`src/station/` or `src/flashes/`) into `src/<film>/`:
1. `cast.ts`: original characters in the locked look (squircle heads, wide clavicles, sharp elbows, straight arms at rest, hands).
2. `world.tsx`: 2-4 places. Every solid that can meet the lens or a body is also listed in `*_BOXES` for the checker. Rules: >= 2 cm between parallel surfaces; walls with real door openings; ceilings/walls of DAYLIGHT interiors `cast={false}` so the sun reaches the floor; use the toon kit materials (`M`, `toonMaterial`, `toonMapMaterial`), never a raw `THREE.MeshToonMaterial`; glows are opaque toon shapes (or `LightCone`), never transparent planes.
3. `shots.ts`: scenes as DATA on the word times (`T = { ... W("word") }`): one continuous keyed lens per scene, eased moves landing on spoken nouns, no 180-degree swings between far-apart targets (route them through a wide), faces toward the lens when they speak, hands solved with `reach()` and every committed hand within reach.
4. `<Film>Film.tsx`: renders the scene set, actors, props, captions (`Captions`/`makeChunks`), the audio `audio/<film>-mix.mp3`.
5. Register in `web/main.tsx` (id, SEO `title`, label, component, frames) and `src/Root.tsx`. `npx tsc --noEmit -p .` must pass.
6. DETAIL GATE (skill section 6): ground cover, textured surfaces, 15+ props, readable signs, background landmarks, a strong key with cast shadows, life (animals/passers-by/particles), weather/air, a detailed key object, costumed characters, textured 2D inserts, every added object in the checker's boxes. Report it ticked, per set.
