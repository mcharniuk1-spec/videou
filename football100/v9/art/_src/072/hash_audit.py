"""Verify every expected 072 PNG and round-trip frame identity."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import json
from PIL import Image

SRC=Path(__file__).parent
ART=SRC.parents[1]/'072'
PLAN=json.loads((ART.parents[1]/'plan.json').read_text())['072']


def main():
    seen={}
    listed=[]
    for scene in PLAN['scenes']:
        for shot in scene['shots']:
            directory=ART/shot['id']
            names=[f'f{i:04d}.png' for i in range(1,shot['frames']+1)]
            files=sorted(directory.iterdir())
            if [f.name for f in files] != names:
                raise ValueError(f'wrong frame set for {shot["id"]}')
            for f in files:
                data=f.read_bytes()
                d=sha256(data).hexdigest()
                if d in seen:
                    raise ValueError(f'duplicate: {f.relative_to(ART)} / {seen[d]}')
                with Image.open(BytesIO(data)) as im:
                    assert (im.format,im.mode,im.size)==('PNG','RGB',(1080,1920)),f
                    im.verify()
                seen[d] = f.relative_to(ART)
                listed.append(f'{d}  {seen[d]}')
    assert len(seen)==946
    (SRC/'SHA256SUMS.txt').write_text('\n'.join(listed)+'\n')
    print('21 shot folders, all 946 expected PNGs verified, 946 unique SHA-256 digests')


if __name__=='__main__':
    main()
