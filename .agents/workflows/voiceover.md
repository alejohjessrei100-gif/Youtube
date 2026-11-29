---
description: Turn the user's ElevenLabs mp3 into a sped-up voice track and word timings
---
Inputs: the mp3, the film name `<film>`, the speed (ask once; reuse `<VOICE_SPEED>` otherwise and say so).
1. Identify which script it is with a short faster-whisper/pocketsphinx decode (cheaper than asking). Save the exact text to `tools/script_<film>.txt`.
2. Speed it up only (never trim pauses):
```bash
cp <upload.mp3> public/audio/<film>-raw.mp3
ffmpeg -v error -y -i <upload.mp3> -filter:a atempo=<SPEED> -ac 1 -ar 48000 public/audio/<film>-voice.wav
mkdir -p out/<film> && cp public/audio/<film>-voice.wav out/<film>/vo.wav
```
3. Align: `python3 tools/align_vo.py public/audio/<film>-voice.wav tools/script_<film>.txt /tmp/w.json`. Unknown words: add to `SPOKEN` (numbers, hyphenated words) or `EXTRA` (phonemes) in `tools/align_vo.py`. Check: no gap > 0.6 s, no word > 1 s.
4. Write `src/<film>/words.ts` exporting `WORDS` (`[word, start, end][]`, rounded to 0.01), `FPS = 30`, `SECONDS` (last word end + 0.4-1.4), `DURATION`. Use `src/station/words.ts` as the pattern.
5. When looking words up in shots, remember `W(word, nth)` ignores punctuation: count every occurrence.
