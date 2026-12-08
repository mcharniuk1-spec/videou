#!/usr/bin/env python3
"""Use the established cached Kokoro voice pipeline for episode 177."""
from pathlib import Path
import runpy

here=Path(__file__).resolve().parent
engine=runpy.run_path(str(here.parent/"106"/"voice.py"))
main=engine["main"]
main.__globals__["HERE"]=here
main.__globals__["OUT"]=here/"export"
main()
(here/"export"/"106.srt").replace(here/"export"/"177.srt")
