"""Check cut pre-roll against a separately decoded sample with exact upload cut time."""
import json
from pathlib import Path
import subprocess
import numpy as np

RATE = 4000

def pcm(path, start, duration):
    raw = subprocess.check_output(['ffmpeg','-v','error','-ss',str(start),'-i',path,'-t',str(duration),'-vn','-ar',str(RATE),'-ac','1','-f','f32le','-'])
    return np.frombuffer(raw, dtype=np.float32)

result=[]
for time in (2,7,12,16):
    ref=pcm('media/zack-timing-reference.mkv',time,1.10)
    lead=pcm('media/zack-transfer.mkv',147,43)
    similarity=np.correlate(lead,ref,'valid')
    energy=np.convolve(lead**2,np.ones(len(ref)),mode='valid')**.5
    normal=similarity/(energy*np.linalg.norm(ref)+1e-10)
    maximum=int(np.argmax(normal))
    position=147+maximum/RATE
    result.append(dict(short_source_time=position,precise_source_time=4698+time,source_offset_seconds=4698+time-position,normalized_correlation=float(normal[maximum])))
assert min(item['normalized_correlation'] for item in result)>.92
assert max(item['source_offset_seconds'] for item in result)-min(item['source_offset_seconds'] for item in result)<.04
Path('qa/source-timing.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
