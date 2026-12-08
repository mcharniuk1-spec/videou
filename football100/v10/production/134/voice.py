#!/usr/bin/env python3
"""Use the project's cached British Kokoro voice and preserve the original caption spellings."""
from pathlib import Path
import runpy

here=Path(__file__).resolve().parent
engine=runpy.run_path(str(here.parent/"106"/"voice.py"))
main=engine["main"]
raw=main.__globals__["synthesize"]

def pronounce(pipeline, words, speed):
    spoken=words.replace("Yuanshen","[Yuanshen](/juːɛn ʃɛn/)").replace(
        "Wang Dalei","[Wang Dalei](/wɑːŋ dɑː leɪ/)")
    return raw(pipeline,spoken,speed)

main.__globals__.update({"HERE":here,"OUT":here/"export","synthesize":pronounce})
main()
(here/"export"/"106.srt").replace(here/"export"/"134.srt")
