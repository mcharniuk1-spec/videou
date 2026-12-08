"""Check every original camera panel, the exact quote, and release artifacts."""

import json
from pathlib import Path
import runpy
import subprocess

import numpy as np
from PIL import Image


HERE = Path(__file__).resolve().parent
PRODUCTION = HERE.parents[1]
EXPORT = HERE / 'export'
MASTER = EXPORT / '130-ronaldo-gold-key.mp4'


def sound_samples(path, start, duration):
    return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-ss',str(start),'-i',str(path),'-t',str(duration),
        '-vn','-ac','1','-ar','16000','-f','f32le','-']),dtype=np.float32)


def main():
    shared = runpy.run_path(str(PRODUCTION/'170/messi-hong-kong/verify.py'))
    small_frames, time = shared['small_frames'], shared['timestamp']
    entries = json.loads((HERE/'130-edl.json').read_text())
    total = entries['frames']
    cuts = entries['cuts']
    assert cuts[0]['first']==entries['cover'][1] and cuts[-1]['end']==total
    assert all(a['end']==b['first'] for a,b in zip(cuts,cuts[1:]))
    cameras = {}
    errors = []
    changed = 0
    for cut in cuts:
        start,end = cut['first'],cut['end']
        camera = cut['camera']
        x,y,w,h = cut['area']
        view = (x,y,w,h)
        if view not in cameras:
            cameras[view] = small_frames(MASTER, f'crop={w}:{h}:{x}:{y}')
        assert len(cameras[view])==total
        source = small_frames(HERE/'media'/camera,cut['filter'],('-ss',str(cut['source'])),('-frames:v',str(end-start)))
        assert len(source)==end-start
        errors.extend(np.abs(source-cameras[view][start:end]).mean(axis=(1,2)).tolist())
        changed += int((np.abs(np.diff(source,axis=0)).mean(axis=(1,2))>.10).sum())
    assert len(errors)==total-entries['cover'][1] and max(errors)<6 and changed>=.90*total, (max(errors),changed,total)
    for name in {cut['camera'] for cut in cuts}:
        intervals = sorted((cut['source'],cut['source_out']) for cut in cuts if cut['camera']==name)
        assert all(end<=start+1e-6 for (_,end),(start,_) in zip(intervals,intervals[1:])),(name,intervals)
    g0,g1 = entries['generated']
    p0,p1 = entries['photo_inset']
    report = runpy.run_path(str(PRODUCTION/'check_motion_coverage.py'))['inspect'](MASTER,
        [(entries['cover'][1],g0),(g1,p0),(p1,total)],[(g0,g1)])
    assert 10*(entries['cover'][1]+g1-g0+p1-p0)<=total
    poster_names = ['poster-1080x1920.jpg','poster-2160x3840.jpg']
    for name,size in zip(poster_names,((1080,1920),(2160,3840)),strict=True):
        with Image.open(EXPORT/name) as poster:
            assert poster.size==size and poster.format=='JPEG'
            poster.verify()
    seq = json.loads((HERE/'media/illustration-frames/placement.json').read_text())['placement']
    assert [row['frame'] for row in seq]==list(range(g0,g1))
    for row in seq:
        with Image.open(HERE/'media/illustration-frames'/row['file']) as image:
            assert image.mode=='RGBA' and image.getchannel('A').getbbox()
    srt = MASTER.with_suffix('.srt').read_text().strip().split('\n\n')
    prior_end = 0
    for index,cue in enumerate(srt,1):
        line,span,caption = cue.splitlines()
        first,end = map(time,span.split(' --> '))
        assert int(line)==index and prior_end<=first<end<=total*1000/24 and caption==caption.upper()
        prior_end = end
    assert len(srt)==23
    quote = entries['quote']
    length = quote['output'][1]-quote['output'][0]
    local = sound_samples(MASTER,quote['output'][0],length)
    raw = sound_samples(HERE/'media/white-house-dinner.mp4',quote['original'][0],length)
    correlation = max(float(np.corrcoef(local[1200:58000],raw[1200+n:58000+n])[0,1]) for n in range(-96,97,2))
    assert correlation>.79,correlation
    audio = json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','a:0','-show_entries',
        'stream=codec_name,channels,sample_rate','-of','json',str(MASTER)]))['streams']
    assert audio==[{'codec_name':'aac','sample_rate':'44100','channels':2}]
    subprocess.run(['ffmpeg','-xerror','-v','error','-i',str(MASTER),'-map','0:v:0','-map','0:a:0','-f','null','-'],check=True)
    (EXPORT/'motion-coverage.json').write_text(json.dumps(report,indent=2)+'\n')
    evidence = {'source_shots':len(cuts),'pixels_total_frames_compared':len(errors),'within_shot_changes':changed,
        'peak_mean_luma_error':round(max(errors),4),'mean_luma_error':round(float(np.mean(errors)),4),
        'quote_waveform_correlation':round(correlation,4),'caps_cues':len(srt),**report}
    (HERE/'qa/verification.json').write_text(json.dumps(evidence,indent=2)+'\n')
    print(json.dumps({k:v for k,v in evidence.items() if not k.endswith('_ranges')},indent=2))


if __name__ == '__main__':
    main()
