---
description: The whole channel workflow, script to rendered Short, with a human checkpoint at each hand-off
---
Run these in order. STOP and wait for the user at every CHECKPOINT. Load the `youtube-shorts` skill first; it holds the details for each stage.

1. `/setup` (only if the project is not installed yet). 
2. `/new-script`. CHECKPOINT: the user picks one script and pastes it into ElevenLabs, then sends back the mp3 and a speed (or confirms the default).
3. `/voiceover` (speed, align, words.ts).
4. `/build-film` (cast, sets, shots, detail gate). 
5. `/check-film` (every-frame checker to "OK", then stills). 
6. `/mix-sound`.
7. CHECKPOINT: ask "Publish this NEW film to the renderer page so you can render it?" Only on a yes: `/render`.
8. The user renders on their phone and sends the video with notes. Then `/review-render` and `/fix-from-render`. Repeat until the user is satisfied.
9. `/package-upload`.

At every report: list what was done, exactly which checks ran and which did not, the detail checklist (done / not done), and any known remaining issue. Never call a film clean from sampled frames.
