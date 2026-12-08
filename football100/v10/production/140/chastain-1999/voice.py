#!/usr/bin/env python3
"""Render this short's UK narration with the project's offline KPipeline."""
from pathlib import Path
import runpy

root = Path(__file__).resolve().parent
engine = runpy.run_path(str(root.parents[1] / '178' / 'voice.py'))
speak = engine['main']
speak.__globals__['ROOT'] = root
speak(1.03)
(root / '178-voice.wav').replace(root / '140-voice.wav')
(root / '178-voice-timing.json').replace(root / '140-voice-timing.json')
