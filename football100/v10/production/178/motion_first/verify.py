#!/usr/bin/env python3
"""Verify motion-led frame allocation, image marks, original quotes and retained master."""

import hashlib
import json
from pathlib import Path
import re
import runpy
import subprocess

import numpy as np
from PIL import Image

HERE=Path(__file__).resolve().parent
PARENT=HERE.parent
MASTER=HERE/'178-carli-lloyd-motion-first.mp4'
SOURCE=PARENT/'media'/'obama-whitehouse-uswnt.mp4'
PREVIOUS=PARENT/'178-upload.mp4'
REFERENCE=runpy.run_path(str(HERE.parents[1]/'173'/'verify.py'))
FRAMES=REFERENCE['frames']
STAMP=REFERENCE['milliseconds']
RATE=44100
PAN='pan=mono|c0=0.5*c0+0.5*c1'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sound(path,start,duration):
    data=subprocess.check_output(['ffmpeg','-v','error','-ss',str(start),'-i',str(path),'-t',str(duration),'-vn',
                                  '-af',PAN,'-ar',str(RATE),'-f','f32le','-'])
    return np.frombuffer(data,dtype=np.float32)


def validate_cues(edl):
    expected=json.loads((HERE/'timing.json').read_text())
    approved=[t['word'].upper() for b in expected['beats'] for t in b['words']]
    result=[]
    cues=(HERE/'178-en-GB.srt').read_text().strip().split('\n\n')
    last=0
    for n,cue in enumerate(cues,1):
        i,t,v=cue.splitlines()
        left,right=[STAMP(x) for x in t.split(' --> ')]
        assert int(i)==n and last<=left<right and right<=edl['frames']/24*1000
        assert v==v.upper()
        last=right
        result.append(v)
    assert ' '.join(result)==' '.join(approved)
    assert {'Carli’s','two-pointer.'}.issubset({t['word'] for b in expected['beats'] for t in b['words']})
    return len(cues)


def range_check(shot,n):
    a,b=shot['first'],shot['end']
    x,y,w,h=shot['source_rectangle']
    origin=FRAMES(SOURCE,['-ss',str(shot['source_in'])],f'fps=24,scale={w}:{h}:flags=lanczos,format=rgb24,scale=108:61',n)
    result=FRAMES(MASTER,[],f'select=between(n\\,{a}\\,{b-1}),crop={w}:{h}:{x}:{y},scale=108:61',n)
    delta=np.abs(origin.astype(np.int16)-result.astype(np.int16))
    kept=delta[:,np.r_[0:25,44:61]]
    mark=delta[:,:12,87:108]
    podium=delta[:,51:61,37:71]
    per_frame=kept.mean(axis=(1,2,3))
    mark_ratio=float(np.corrcoef(origin[:,:12,87:108].ravel(),result[:,:12,87:108].ravel())[0,1])
    assert kept.mean()<5 and mark.mean()<9 and mark_ratio>.98 and podium.mean()<6 and per_frame.max()<10, (a, shot['source_in'], kept.mean(),mark.mean(),mark_ratio,podium.mean(),per_frame.max(),int(np.argmax(per_frame)))
    return {'frames':[a,b-1], 'source_start':shot['source_in'],'mean_region_delta':round(float(kept.mean()),3),
            'mean_logo_delta':round(float(mark.mean()),3),'logo_region_correlation':round(mark_ratio,4),'mean_podium_delta':round(float(podium.mean()),3)}


def main():
    edl=json.loads((HERE/'edl.json').read_text())
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(MASTER)]))
    picture,audio=info['streams']
    assert (picture['width'],picture['height'],picture['codec_name'],picture['pix_fmt'],picture['r_frame_rate'],
            picture['avg_frame_rate'])==(1080,1920,'h264','yuv420p','24/1','24/1')
    assert int(picture['nb_frames'])==edl['frames']
    assert (audio['codec_name'],audio['channels'],audio['sample_rate'])==('aac',2,'44100')
    assert 28<=float(info['format']['duration'])<=36
    assert digest(SOURCE)=='52526d7a91917e224fd3c51b2543d27587f4e0655c64169c977733e4355b6bba'
    assert digest(PREVIOUS)=='ddc186e0a19f6404bd8ff02c8a4860b43136b73a70e0b1d764eb3f69b43d09a2'
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(MASTER),'-f','null','-'],check=True)
    counts={'authentic_motion_clean':0,'motion_with_generated_overlay':0,'generated_only':0,'still_only':0}
    cursor=0
    checked=[]
    trims=[]
    for shot in edl['shots']:
        a,b=shot['first'],shot['end']
        assert cursor==a<b
        n=b-a
        cursor=b
        k=shot['type']
        if k in ('halfway','aside_ball'):
            name={'halfway':'halfway','aside_ball':'ball-overlay'}[k]
            cells=sorted((HERE/'frames'/name).glob('*.png'))
            assert len(cells)==n and len({digest(cel) for cel in cells})==n
            for cel in cells:
                image=Image.open(cel)
                assert image.size==(1080,1920)
                if name=='ball-overlay':
                    assert image.getchannel('A').getbbox()[1]>=1210
            counts['generated_only' if k=='halfway' else 'motion_with_generated_overlay']+=n
        elif k=='score_photo':
            counts['still_only']+=n
        else:
            counts['authentic_motion_clean']+=n
        if shot['source_in'] is not None:
            checked.append(range_check(shot,n))
            trims.append((shot['source_in'],shot['source_out']))
    assert cursor==sum(counts.values())==edl['frames']
    ranges=sorted(trims)
    assert all(x[1]<=y[0]+1e-8 for x,y in zip(ranges,ranges[1:]))
    assert counts['authentic_motion_clean']>=.9*cursor and counts['generated_only']+counts['motion_with_generated_overlay']<=.1*cursor
    assert edl['shots'][0]['source_in'] is not None
    opening=subprocess.check_output(['ffmpeg','-v','error','-i',str(MASTER),'-vf','scale=108:192','-frames:v','24',
                                     '-an','-f','framemd5','-']).decode()
    hashes=[s.rsplit(', ',1)[-1] for s in opening.splitlines() if not s.startswith('#')]
    assert len(set(hashes))>18
    quotes={}
    for name in ('aside','payoff'):
        q=edl[name]
        start,length=q['first']/24,(q['end']-q['first'])/24
        original=sound(SOURCE,q['source_in'],length)
        encoded=sound(MASTER,start,length)
        n=min(len(original),len(encoded))
        corr=float(np.corrcoef(original[:n],encoded[:n])[0,1])
        control=sound(MASTER,max(0,start-11),length)
        n=min(len(control),len(original))
        different=float(np.corrcoef(original[:n],control[:n])[0,1])
        assert corr>.9 and abs(different)<.1,(name,corr,different)
        assert abs(sound(HERE/'separate-score.wav',start+.02,length-.04)).max()==0
        quotes[name]={'correlation':corr,'control':different,'score_peak':0}
    levels=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',str(MASTER),'-vn','-af','ebur128=peak=true',
                           '-f','null','-'],check=True,text=True,capture_output=True).stderr
    integrated=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',levels)[-1])
    peak=float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS',levels)[-1])
    assert -15.5<=integrated<=-12.5 and peak<=-1
    assert Image.open(HERE/'poster.jpg').size==(1080,1920) and Image.open(HERE/'poster-4k.jpg').size==(2160,3840)
    data={'sha256':digest(MASTER),'previous_sha256':digest(PREVIOUS),'duration_s':edl['frames']/24,
          'frame_counts':counts,'captions':validate_cues(edl),'quote_checks':quotes,
          'source_geometry':checked,'loudness':integrated,'true_peak':peak}
    (HERE/'qa'/'verification.json').write_text(json.dumps(data,indent=2)+'\n')
    print({k:v for k,v in data.items() if k!='source_geometry'})


if __name__=='__main__':
    main()
