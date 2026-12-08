#!/usr/bin/env python3
"""Synthesize British narration for 040 with explicit player-name pronunciations."""

import json
from pathlib import Path
import re

from kokoro import KPipeline
import numpy as np
import soundfile


HERE = Path(__file__).resolve().parent
RATE = 24000
GAP = round(0.24 * RATE)
PRONUNCIATION = {
    'Camp Nou': 'kæmp nɔw',
    'Joan García': 'ʒuˈɑn ɡɑːˈsiːə',
    'Johan Manzambi': 'ˈjoːɑn mɑnˈzɑmbi',
    'Fermín': 'fɛɾˈmiːn',
    'Raphinha': 'ɹəˈfiːɲə',
    'João Cancelo': 'ʒuˈɐ̃w kɐ̃ˈsɛlu',
}


def spoken(text):
    for grapheme, phonemes in PRONUNCIATION.items():
        text = re.sub(rf'\b{re.escape(grapheme)}\b', f'[{grapheme}](/{phonemes}/)', text)
    return text.replace('dot UK', 'dot U K')


def main():
    beats = json.loads((HERE / 'render-plan.json').read_text())['beats']
    pipeline = KPipeline(lang_code='b', device='cpu', repo_id='hexgrad/Kokoro-82M')
    parts, timings = [], []
    offset = 0
    for number, beat in enumerate(beats, 1):
        chunks = pipeline(spoken(beat['narration']), voice='bm_george', speed=0.98)
        samples = np.concatenate([result.audio.numpy() for result in chunks])
        active = np.flatnonzero(np.abs(samples) > 0.002)
        if not len(active):
            raise ValueError(f'No voice detected for beat {number}')
        early, late = max(0, int(active[0]) - 240), min(len(samples), int(active[-1]) + 1200)
        trimmed = samples[early:late]
        timings.append({'beat': number, 'start': round(offset / RATE, 5), 'end': round((offset + len(trimmed)) / RATE, 5)})
        parts.append(trimmed)
        offset += len(trimmed)
        if number < len(beats):
            parts.append(np.zeros(GAP, dtype=np.float32))
            offset += GAP
    audio = np.concatenate(parts)
    soundfile.write(HERE / 'voice-dry.wav', audio, RATE)
    data = {'sample_rate': RATE, 'seconds': len(audio) / RATE, 'beats': timings}
    (HERE / 'voice-beat-timing.json').write_text(json.dumps(data, indent=2) + '\n')
    print(f'Narration: {data["seconds"]:.3f}s', flush=True)


if __name__ == '__main__':
    main()
