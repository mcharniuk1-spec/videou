#!/usr/bin/env python3
"""Run the established short-narration renderer in this reel's folder."""

from pathlib import Path
import runpy

here=Path(__file__).resolve().parent
engine=runpy.run_path(str(here.parents[2]/'178'/'voice.py'))
speak=engine['main']
speak.__globals__['ROOT']=here
speak(1.02)
voice=here/'178-voice.wav'
timing=here/'178-voice-timing.json'
voice.replace(here/'059-voice.wav')
timing.replace(here/'059-voice-timing.json')
