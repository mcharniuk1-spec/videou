"""Audit canonical V9 video 070 against the authoritative frame plan."""
import hashlib
import json
from pathlib import Path
from PIL import Image, ImageDraw

SRC = Path(__file__).parent
ART = SRC.parents[1] / '070'
PROJECT = SRC.parents[3]
plan = json.loads((PROJECT / 'v9/plan.json').read_text())['070']
shots = [shot for scene in plan['scenes'] for shot in scene['shots']]
canvas = Image.new('RGB',(1400,4*378),'#192036')
labels = ImageDraw.Draw(canvas)
seen = set()
for k,shot in enumerate(shots):
    folder = ART/shot['id']
    frames = sorted(folder.iterdir())
    assert [f.name for f in frames] == [f'f{i:04d}.png' for i in range(1,shot['frames']+1)],folder
    for frame in frames:
        payload = frame.read_bytes()
        digest = hashlib.sha256(payload).digest()
        assert digest not in seen, frame
        seen.add(digest)
        with Image.open(frame) as im:
            assert im.mode=='RGB' and im.format=='PNG' and im.size==(1080,1920), frame
            im.verify()
    with Image.open(frames[len(frames)//2]) as im:
        im.thumbnail((215,346))
        x,y=k%6*232,k//6*378
        canvas.paste(im,(x,y))
    labels.text((x+10,y+350),shot['id'],fill='white')
canvas.save(SRC/'contact.png')
print(f'{len(shots)} shots, {len(seen)} exact unique valid RGB PNGs')
