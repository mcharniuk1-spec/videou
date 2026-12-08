"""Read every decoded picture timestamp and match the actual voice excerpt in the mixed master."""

import json
from pathlib import Path
import subprocess
import numpy as np

root = Path(__file__).resolve().parent
movie = root / 'export/107-mbeumo-united.mp4'
plan = json.loads((root / '107-mbeumo-united-edl.json').read_text())
quote, = plan['original_audio']
r = subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','frame=best_effort_timestamp_time','-of','json',str(movie)])
timestamps = [float(item['best_effort_timestamp_time']) for item in json.loads(r)['frames']]
assert len(timestamps)==plan['frames']
assert max(abs(i/24-pts) for i,pts in enumerate(timestamps)) < .000001

def pcm(path,start,length):
    raw=subprocess.check_output(['ffmpeg','-v','error','-ss',str(start),'-i',str(path),'-t',str(length),'-vn','-ar','4000','-ac','1','-f','f32le','-'])
    return np.frombuffer(raw,dtype=np.float32)

def align(reference, sample):
    similarity=np.correlate(sample,reference,'valid')
    rms=np.convolve(sample**2,np.ones(len(reference)),mode='valid')**.5
    corr=similarity/(rms*np.linalg.norm(reference)+1e-10)
    i=int(np.argmax(corr))
    return round(i/4000-.05,6),float(corr[i])

scores=[]
for delay in (.18,1.12,2.50):
    start=quote['first']/24+delay
    ref=pcm(root/'media'/quote['camera'],quote['source_in']+delay,.44)
    stem=pcm(root/'export/voice.wav',start,.44)
    mix=pcm(movie,start-.05,.56)
    offset,raw_score=align(ref,mix)
    voice_offset,stem_score=align(stem,mix)
    scores.append(dict(inside_quote_seconds=delay,relative_audio_seconds=offset,normalized_raw_camera_correlation=raw_score,
                       voice_stem_offset_seconds=voice_offset,normalized_voice_stem_correlation=stem_score))
assert min(sample['normalized_raw_camera_correlation'] for sample in scores)>.45, scores
assert min(sample['normalized_voice_stem_correlation'] for sample in scores)>.82, scores
assert max(abs(sample['relative_audio_seconds']) for sample in scores)<.041667
assert max(abs(sample['voice_stem_offset_seconds']) for sample in scores)<.041667
proof=dict(pts_count=len(timestamps), first_pts=timestamps[0],last_pts=timestamps[-1],native_audio_comparison=scores)
(root/'qa/delivery-timing.json').write_text(json.dumps(proof,indent=2)+'\n')
print(json.dumps(proof,indent=2))
