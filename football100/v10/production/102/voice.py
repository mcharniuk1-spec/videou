#!/usr/bin/env python3
"""Use the project's cached British Kokoro voice and preserve the caption spellings."""
from pathlib import Path
import runpy

here=Path(__file__).resolve().parent
engine=runpy.run_path(str(here.parent/"106"/"voice.py"))
main=engine["main"]
main.__globals__.update({"HERE":here,"OUT":here/"export"})
main()
(here/"export"/"106.srt").replace(here/"export"/"102.srt")
