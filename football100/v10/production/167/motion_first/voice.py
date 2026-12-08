#!/usr/bin/env python3
"""Render this cut's narration with the project's offline UK voice."""
from pathlib import Path
import runpy

root = Path(__file__).resolve().parent
engine = runpy.run_path(str(root.parents[1] / '178' / 'voice.py'))
speak = engine['main']
speak.__globals__['ROOT'] = root
speak(0.99)
(root / '178-voice.wav').replace(root / '167-voice.wav')
(root / '178-voice-timing.json').replace(root / '167-voice-timing.json')
