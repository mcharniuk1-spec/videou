#!/usr/bin/env python3
"""Produce the timed UK English narration using the programme's local engine."""

from pathlib import Path
import re
import runpy
import sys

from kokoro import KPipeline

ROOT = Path(__file__).resolve().parent


class Speech(KPipeline):
    def __call__(self, text, *args, **kwargs):
        pronunciations = {'Cristiano': 'kɹɪstiˈɑːnəʊ', 'Ronaldo': 'ɹəˈnældəʊ', 'Campinas': 'kæmˈpiːnəs',
                          'Manaus': 'məˈnaʊs', 'Nani': 'ˈnæni', 'Silvestre': 'sɪlˈvɛstəɹ', 'Varela': 'vəˈɹɛlə'}
        for word, phones in pronunciations.items():
            text = re.sub(rf'\b{re.escape(word)}\b', f'[{word}](/{phones}/)', text)
        return super().__call__(text, *args, **kwargs)


engine=runpy.run_path(str(ROOT.parents[1] / '178/voice.py'))['main']
engine.__globals__.update(ROOT=ROOT, KPipeline=Speech)
engine(float(sys.argv[1]) if len(sys.argv)>1 else 1.05)
(ROOT/'178-voice.wav').replace(ROOT/'176-voice.wav')
(ROOT/'178-voice-timing.json').replace(ROOT/'176-voice-timing.json')
