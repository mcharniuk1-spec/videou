"""Transcribe the recorded event locally with words and precise source in/out timing."""

import json
from pathlib import Path
import sys
import subprocess
import numpy as np

from faster_whisper import WhisperModel

HERE = Path(__file__).resolve().parent
model = WhisperModel('small', local_files_only=True, device='cpu', compute_type='int8', cpu_threads=4)
for raw in sys.argv[1:]:
    p = HERE / 'media' / raw
    raw_audio = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(p), '-vn', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], check=True, capture_output=True).stdout
    samples = np.frombuffer(raw_audio, dtype=np.float32).copy()
    segments, _ = model.transcribe(samples, word_timestamps=True, language='en', beam_size=3,
                                   condition_on_previous_text=False, vad_filter=True)
    results = []
    for seg in segments:
        row = dict(first=seg.start, end=seg.end, text=seg.text.strip(),
                   words=[dict(w=w.word, s=w.start, e=w.end) for w in seg.words])
        results.append(row)
        print(raw, f'{seg.start:.2f}–{seg.end:.2f}', row['text'], flush=True)
    (HERE / 'qa' / (p.stem + '-asr.json')).write_text(json.dumps(results, indent=2) + '\n')
