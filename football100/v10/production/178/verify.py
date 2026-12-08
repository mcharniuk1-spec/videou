#!/usr/bin/env python3
"""Verify the edit, public-domain source integrity and short-format contract."""

from collections import Counter
from hashlib import sha1,sha256
import json,re,subprocess
from pathlib import Path

import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parent
MASTER=ROOT/'178-upload.mp4'
SOURCE=ROOT/'media/obama-whitehouse-uswnt.mp4'


def ffmpeg(*args):
    return subprocess.check_output(['ffmpeg','-hide_banner','-v','error',*args])


def millis(stamp):
    h,m,s,ms=map(int,re.split('[:,]',stamp))
    return (h*3600+m*60+s)*1000+ms


def compare(shot):
    start=shot['first']/24
    count=shot['end']-shot['first']
    src=shot['source_start']
    filters='[0:v]fps=24,scale=1080:608:flags=lanczos,format=yuv420p[s];[1:v]crop=1080:608:0:398,format=yuv420p[a];[s][a]ssim'
    run=subprocess.run(['ffmpeg','-hide_banner','-nostats','-ss',str(src),'-i',str(SOURCE),'-ss',str(start),'-i',str(MASTER),
                        '-filter_complex',filters,'-frames:v',str(count),'-an','-f','null','-'],
                       capture_output=True,text=True,check=True)
    ssim=float(re.findall(r'All:([.0-9]+)',run.stderr)[-1])
    assert ssim>.965,(shot,ssim)
    return dict(clip=shot['kind'],source_in=src,source_out=shot['source_end'],frame_count=count,whole_picture_ssim=ssim)


def main():
    source_hash='52526d7a91917e224fd3c51b2543d27587f4e0655c64169c977733e4355b6bba'
    assert sha256(SOURCE.read_bytes()).hexdigest()==source_hash
    originals={'lloyd-action-2015.jpg':'19f6a99984d9f9139ba812308a37d7414e3d99e3','lloyd-vancouver-2015.jpg':'c0ac52df25477f90d8a94368b25a4f7d0b59d50c','uswnt-cup-2015.jpg':'73d605f995ea0ad7c3bc411131daf13e936b6780'}
    for name,digest in originals.items():
        assert sha1((ROOT/'media'/name).read_bytes()).hexdigest()==digest
    data=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(MASTER)]))
    v,a=data['streams']
    assert (v['codec_name'],v['width'],v['height'],v['r_frame_rate'],v['pix_fmt'])==('h264',1080,1920,'24/1','yuv420p')
    assert (a['codec_name'],a['sample_rate'],a['channels'])==('aac','44100',2)
    length=float(v['duration'])
    assert 29<=length<=34 and abs(length-float(a['duration']))<.03
    edl=json.loads((ROOT/'178-edit-timeline.json').read_text())
    shots=edl['shots']
    assert shots[0]['first']==0 and shots[0]['end']==14 and shots[-1]['end']==int(v['nb_frames'])
    assert all(x['end']==y['first'] for x,y in zip(shots,shots[1:]))
    first=ffmpeg('-i',str(MASTER),'-vf','scale=108:192:flags=area','-frames:v','16','-pix_fmt','rgb24','-an','-f','rawvideo','-')
    x=np.frombuffer(first,dtype=np.uint8).reshape((16,192,108,3)).astype(np.float32)
    mae=np.abs(x-x[0]).mean(axis=(1,2,3))
    assert mae[:14].max()<1.0 and mae[14]>12
    kinds=Counter()
    windows=[]
    for shot in shots:
        count=shot['end']-shot['first']; key=shot['kind']; kinds[key]+=count
        if key in {'archive','quote'}:
            windows.append(compare(shot))
        elif key in {'corner','freekick','halfway'}:
            files=sorted((ROOT/'frames'/key).glob('*.png'))
            assert [z.stem for z in files]==[f'{i:04d}' for i in range(count)]
            assert len({sha256(z.read_bytes()).hexdigest() for z in files})==count
            for z in files:
                with Image.open(z) as im:
                    assert im.size==(540,960)
                    im.load()
    sound=np.frombuffer(ffmpeg('-ss','459.12','-i',str(SOURCE),'-vn','-t','10.375','-ac','1','-ar','8000','-f','f32le','-'),dtype='<f4')
    cut=np.frombuffer(ffmpeg('-ss','22.5','-i',str(MASTER),'-vn','-t','10.375','-ac','1','-ar','8000','-f','f32le','-'),dtype='<f4')
    n=min(len(sound),len(cut))
    matches=[np.corrcoef(sound[96:n-96],cut[96+i:n-96+i])[0,1] for i in range(-48,49)]
    assert max(matches)>.82,max(matches)
    srt=(ROOT/'178.srt').read_text().strip().split('\n\n')
    words=[]
    last=0
    for i, block in enumerate(srt,1):
        num,ts,phrase=block.splitlines()
        start,end=[millis(y) for y in ts.split(' --> ')]
        assert num==str(i) and last<=start<end<=length*1000,(i,start,end)
        assert phrase==phrase.upper() and len(phrase.split())<=3
        last=end
        words.extend(phrase.split())
    expected=' '.join(row['word'].upper() for row in json.loads((ROOT/'178.timing.json').read_text())).split()
    assert words==expected
    for name, size in (('poster.jpg',(1080,1920)),('poster-4k.jpg',(2160,3840))):
        with Image.open(ROOT/name) as art:
            assert art.size==size
            art.load()
    for path in (ROOT/'art/cels').glob('*.png'):
        with Image.open(path) as art:
            assert art.mode=='RGBA' and art.getchannel('A').getextrema()==(0,255)
    assert len(list((ROOT/'art/cels').glob('*.png')))==6
    title=(ROOT/'metadata.txt').read_text().splitlines()[1]
    assert title.upper()==title and len(title)<=100
    raw=MASTER.read_bytes()
    assert 0<raw.find(b'moov')<raw.find(b'mdat')
    assert kinds['archive']+kinds['quote']>int(v['nb_frames'])/2
    coverage=dict(duration_s=length, frame_count=int(v['nb_frames']), cuts=len(shots), opening_fixed_frames=14,
                  cover_frame_s=10/24,picture_frames=dict(kinds),exact_event_motion_s=round((kinds['archive']+kinds['quote'])/24,6),
                  archive_shots=windows,quote_audio_correlation=round(float(max(matches)),6),subtitle_cues=len(srt),
                  subtitle_words=len(words),source_sha256=source_hash,master_sha256=sha256(raw).hexdigest())
    (ROOT/'qa/verification.json').write_text(json.dumps(coverage,indent=2)+'\n')
    print(json.dumps(coverage,indent=2))


if __name__=='__main__':
    main()
