#!/usr/bin/env python3
"""Check the exact original camera and record the authorised source fingerprints."""
import hashlib
import json
from pathlib import Path
import subprocess

MEDIA=Path(__file__).resolve().parent/"media"
VIDEO=MEDIA/"soudi-original.mp4"
source=json.loads((MEDIA/"source.json").read_text())
assert source["id"]=="7X4LwqNkq20" and "by Soudi" in source["description"]
assert source["license"]=="Creative Commons Attribution license (reuse allowed)"
with VIDEO.open("rb") as stream:
    assert hashlib.file_digest(stream,"sha256").hexdigest()==source["sha256"]
probe=json.loads(subprocess.check_output([
    "ffprobe","-v","error","-select_streams","v:0","-show_entries",
    "stream=width,height:format=duration","-of","json",str(VIDEO),
]))
assert probe["streams"]==[{"width":720,"height":1280}]
assert 68.5 <= float(probe["format"]["duration"]) <= 69.1
subprocess.run(["ffmpeg","-v","error","-y","-ss","59.15","-i",str(VIDEO),
                "-frames:v","1","-q:v","2",str(MEDIA/"soto-grado-match.jpg")],check=True)
proof={}
for filename in (VIDEO.name,"soto-grado-match.jpg","bellingham-ghana.jpg"):
    with (MEDIA/filename).open("rb") as stream:
        proof[filename]=hashlib.file_digest(stream,"sha256").hexdigest()
(MEDIA/"used-sha256.json").write_text(json.dumps(proof,indent=2)+"\n")
