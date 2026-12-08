#!/usr/bin/env python3
"""Produce UK English narration and word timing with the local programme voice."""
from pathlib import Path
import re
import runpy
import sys
from kokoro import KPipeline

ROOT=Path(__file__).resolve().parent

class Speech(KPipeline):
    def __call__(self,text,*args,**kwargs):
        pronunciation={'Myles': 'maɪlz', 'Lewis-Skelly': 'ˈluːɪs skɛli', 'Islington': 'ˈɪzlɪŋtən'}
        for word,phones in pronunciation.items():
            text=re.sub(rf'\b{re.escape(word)}\b',f'[{word}](/{phones}/)',text)
        return super().__call__(text,*args,**kwargs)

engine=runpy.run_path(str(ROOT.parents[1]/'178/voice.py'))['main']
engine.__globals__.update(ROOT=ROOT,KPipeline=Speech)
engine(float(sys.argv[1]) if len(sys.argv)>1 else 1.06)
(ROOT/'178-voice.wav').replace(ROOT/'124-voice.wav')
(ROOT/'178-voice-timing.json').replace(ROOT/'124-voice-timing.json')
