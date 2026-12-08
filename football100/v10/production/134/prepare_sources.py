#!/usr/bin/env python3
"""Verify the licensed original and extract the two exact-event stills."""
import hashlib
import json
from pathlib import Path
import subprocess

MEDIA=Path(__file__).resolve().parent/"media"
VIDEO=MEDIA/"chinanews-shanghai.webm"
STILLS={"yamal-event.jpg":25.2,"wang-event.jpg":94.18}
with VIDEO.open("rb") as stream:
    assert hashlib.file_digest(stream,"sha1").hexdigest()=="10d30e63dba2da414c21962d5c5db014c83cb0fb"

probe=json.loads(subprocess.check_output([
    "ffprobe","-v","error","-select_streams","v:0","-show_entries",
    "stream=width,height:format=duration","-of","json",str(VIDEO),
]))
assert probe["streams"]==[{"width":1920,"height":1080}] and float(probe["format"]["duration"])>=162
for name,at in STILLS.items():
    subprocess.run(["ffmpeg","-v","error","-y","-ss",str(at),"-i",str(VIDEO),
                    "-frames:v","1","-q:v","2",str(MEDIA/name)],check=True)
proof={}
for filename in (VIDEO.name,*STILLS,"wang-archive.jpg"):
    with (MEDIA/filename).open("rb") as stream:
        proof[filename]=hashlib.file_digest(stream,"sha256").hexdigest()
(MEDIA/"used-sha256.json").write_text(json.dumps(proof,indent=2)+"\n")
