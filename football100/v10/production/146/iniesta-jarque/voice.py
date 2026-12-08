#!/usr/bin/env python3
"""Make the narration and word times with the existing offline UK-English engine."""

from pathlib import Path
import runpy

root = Path(__file__).resolve().parent
engine = runpy.run_path(str(root.parents[1] / '178' / 'voice.py'))['main']
engine.__globals__['ROOT'] = root
engine(1.02)
(root / '178-voice.wav').replace(root / '146-voice.wav')
(root / '178-voice-timing.json').replace(root / '146-voice-timing.json')
