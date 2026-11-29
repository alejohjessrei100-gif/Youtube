---
description: Cue the sound from the film's events and master the mix
---
1. `tools/t/<film>_events.ts` (copy `tools/t/station_events.ts`) prints word times, scene cuts, footfalls and prop moments: `npx esbuild tools/t/<film>_events.ts --bundle --platform=node --log-level=error --outfile=/tmp/e.js && node /tmp/e.js > out/<film>/events.json`. Re-run after any timing change.
2. `tools/audio_<film>.py` (copy `tools/audio_station.py`): voice, beds per place, SFX on cues (steps, whooshes on big moves, thuds, doors, clicks), a sparse score that ducks under the voice. Target stem RMS: voice -24..-27 dB, fx -31..-33, bed -37..-45, music -50..-52. SFX must be audible.
3. `python3 tools/audio_<film>.py && bash tools/master.sh out/<film>/premaster.wav public/audio/<film>-mix.mp3` (-14 LUFS, -1 dBTP).
4. Report the stem levels and the master loudness.
