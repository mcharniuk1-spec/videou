#!/usr/bin/env python3
"""Check the identified official video exemplar and extract the two exact-event stills."""
import hashlib
import json
from pathlib import Path
import subprocess

MEDIA=Path(__file__).resolve().parent/"media"
VIDEO=MEDIA/"whitehouse-ball-1796.mp4"
STILLS={"messi-ball.jpg":35.1,"ball-received.jpg":43.0}

probe=json.loads(subprocess.check_output([
    "ffprobe","-v","error","-select_streams","v:0","-show_entries",
    "stream=width,height:format=duration","-of","json",str(VIDEO),
]))
assert probe["streams"]==[{"width":1280,"height":720}] and float(probe["format"]["duration"])>=124.5
for name,at in STILLS.items():
    subprocess.run(["ffmpeg","-v","error","-y","-ss",str(at),"-i",str(VIDEO),
                    "-frames:v","1","-q:v","2",str(MEDIA/name)],check=True)
proof={}
for filename in (VIDEO.name,*STILLS):
    with (MEDIA/filename).open("rb") as stream:
        proof[filename]=hashlib.file_digest(stream,"sha256").hexdigest()
(MEDIA/"used-sha256.json").write_text(json.dumps(proof,indent=2)+"\n")
