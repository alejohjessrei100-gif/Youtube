import json
from faster_whisper import WhisperModel
m = WhisperModel('base.en', device='cpu', compute_type='int8')
import subprocess, numpy as np
raw = subprocess.run(['ffmpeg','-loglevel','error','-i','voiceover.mp3','-f','f32le','-ac','1','-ar','16000','-'], capture_output=True).stdout
audio = np.frombuffer(raw, np.float32)
segs, _ = m.transcribe(audio, word_timestamps=True, beam_size=5)
out = [[round(w.start, 2), round(w.end, 2), w.word.strip()] for s in segs for w in s.words]
json.dump(out, open('words.json', 'w'))
print(len(out), out[-1])
