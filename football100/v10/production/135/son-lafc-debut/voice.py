#!/usr/bin/env python3
"""Render original UK English narration and timed words with local Kokoro."""
from pathlib import Path
import re
import runpy
import sys

from kokoro import KPipeline

ROOT = Path(__file__).resolve().parent


class Speech(KPipeline):
    def __call__(self, text, *args, **kwargs):
        names = {'LAFC': 'ɛl eɪ ɛf siː', 'LA': 'ɛl eɪ', 'Ordaz': 'ɔːɹˈdɑːs', 'Denis': 'dɛˈni', 'Bouanga': 'buˈɑːŋɡə', 'VAR': 'viː eɪ ɑːɹ'}
        for name, sounds in names.items():
            text = re.sub(rf'\b{name}\b', f'[{name}](/{sounds}/)', text)
        return super().__call__(text, *args, **kwargs)


engine = runpy.run_path(str(ROOT.parents[1] / '178/voice.py'))['main']
engine.__globals__.update(ROOT=ROOT, KPipeline=Speech)
engine(float(sys.argv[1]) if len(sys.argv) > 1 else 1.08)
(ROOT/'178-voice.wav').replace(ROOT/'135-voice.wav')
(ROOT/'178-voice-timing.json').replace(ROOT/'135-voice-timing.json')
