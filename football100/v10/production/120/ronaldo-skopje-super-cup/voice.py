#!/usr/bin/env python3
"""Render exact UK speech and align the spoken story to the displayed words."""

from pathlib import Path
import re
import runpy

from kokoro import KPipeline

ROOT = Path(__file__).resolve().parent
PRONUNCIATION = {'Skopje': 'ˈskɒpjə', 'José': 'ʒuˈzɛ', 'Mourinho': 'mʊɹˈiːnjuː', 'Casemiro': 'kæzəˈmɪəɹəʊ', 'Isco': 'ˈɪskəʊ', 'Lukaku': 'luːˈkɑːkuː'}


class Speech(KPipeline):
    def __call__(self, text, *args, **kwargs):
        for word, phones in PRONUNCIATION.items():
            text = re.sub(rf'\b{re.escape(word)}\b', f'[{word}](/{phones}/)', text)
        return super().__call__(text, *args, **kwargs)


engine = runpy.run_path(str(ROOT.parents[1] / '178/voice.py'))['main']
engine.__globals__.update(ROOT=ROOT, KPipeline=Speech)
engine(1.09)
(ROOT / '178-voice.wav').replace(ROOT / '120-voice.wav')
(ROOT / '178-voice-timing.json').replace(ROOT / '120-voice-timing.json')
