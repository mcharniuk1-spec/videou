#!/usr/bin/env python3
"""Generate and align the 029 British narration without mutating V9 sources."""
import json
from pathlib import Path
import re
import subprocess

from faster_whisper import WhisperModel
from kokoro import KPipeline
import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
OUT = HERE / 'export'
SAMPLE_RATE = 44100
VOICE_SPEED = 0.91
GAP = .27


def normalized(word):
    return re.sub(r'[^a-z0-9]', '', word.casefold())


def filtered_mono(path, rate, af=None):
    args = ['ffmpeg', '-v', 'error', '-i', str(path)]
    if af:
        args += ['-af', af]
    result = subprocess.run(args + ['-f', 'f32le', '-ac', '1', '-ar', str(rate), '-'], check=True, capture_output=True)
    return np.frombuffer(result.stdout, dtype=np.float32)


def main():
    data = json.loads((HERE / 'story.json').read_text())
    beats = data['beats']
    voice = KPipeline(lang_code='b', repo_id='hexgrad/Kokoro-82M')
    pcm = []
    intervals = []
    start = 0
    for beat in beats:
        sentence = beat['vo'].replace('Sučić', 'Sooch-itch')
        audio = [part.audio.numpy() for part in voice(sentence, voice='bm_george', speed=VOICE_SPEED)]
        raw = OUT / f'voice-{beat["id"]:02d}-raw.wav'
        sf.write(raw, np.concatenate(audio), 24000)
        trimmed = filtered_mono(raw, SAMPLE_RATE, 'silenceremove=start_periods=1:start_threshold=-48dB,areverse,silenceremove=start_periods=1:start_threshold=-48dB,areverse,acompressor=threshold=-18dB:ratio=2.5')
        end = start + len(trimmed) / SAMPLE_RATE
        intervals.append({'id': beat['id'], 'start': round(start, 3), 'end': round(end, 3)})
        print(beat['id'], round(start, 3), round(end, 3), flush=True)
        pcm.extend([trimmed, np.zeros(round(GAP*SAMPLE_RATE), np.float32)])
        start = end + GAP
    path = OUT / 'narration.wav'
    sf.write(path, np.concatenate(pcm), SAMPLE_RATE)
    asr = WhisperModel('small', local_files_only=True, device='cpu', compute_type='int8', cpu_threads=4)
    segments, _ = asr.transcribe(filtered_mono(path, 16000).copy(), language='en', word_timestamps=True, beam_size=5, condition_on_previous_text=False)
    transcript = [{'text': w.word.strip(), 'start': w.start, 'end': w.end} for s in segments for w in s.words or [] if normalized(w.word)]
    result = {'duration': round(start, 3), 'beats': intervals, 'raw_words': transcript, 'voice': f'Kokoro bm_george at {VOICE_SPEED:.2f}'}
    (OUT / 'narration.json').write_text(json.dumps(result, indent=2, ensure_ascii=False)+'\n')
    print('Duration:', result['duration'], 'seconds; ASR:', ' '.join(x['text'] for x in transcript), flush=True)


if __name__ == '__main__':
    main()
