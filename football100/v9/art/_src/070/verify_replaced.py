"""Use the project's unmodified frame scoring functions for a staged fix."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import runpy
import threading
from PIL import Image

SRC=Path(__file__).parent
overlay=SRC/'qa-root'
OUT=overlay/'v9'/'art'/'070'
OUT.mkdir(parents=True,exist_ok=True)
code=runpy.run_path(str(SRC.parents[3]/'v9/check_art.py'))
check=code['check']
state=threading.local()
fixes=('s2k1','s2k2','s2k3','s3k1','s5k1','s6k3')
data={s['id']:s['frames'] for scene in code['P']['070']['scenes'] for s in scene['shots']}
def audit_load(p):
    raw=Path(p).read_bytes()
    state.hashes.append(sha256(raw).digest())
    with Image.open(BytesIO(raw)) as im:
        assert im.format=='PNG'
        im.verify()
    image=Image.open(BytesIO(raw))
    image.load()
    return image
check.__globals__.update({'H':str(overlay),'load':audit_load})
for sid in fixes:
    path=OUT/sid
    if not path.exists():
        path.symlink_to(SRC/sid/'review-frames',target_is_directory=True)
def run(sid):
    state.hashes=[]
    _,issues=check(('070',sid,data[sid]))
    return sid,issues,state.hashes
with ThreadPoolExecutor(5) as pool:
    result=list(pool.map(run,fixes))
all_hashes=set()
for sid,issues,hs in result:
    print(sid,issues,len(hs),flush=True)
    assert not issues and len(hs)==data[sid] and len(set(hs))==len(hs),sid
    assert not all_hashes.intersection(hs),sid
    all_hashes.update(hs)
print(f'{len(result)} replacement shots pass and {len(all_hashes)} distinct PNG hashes verified')
