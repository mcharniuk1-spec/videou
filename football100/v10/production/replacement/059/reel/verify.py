#!/usr/bin/env python3
"""Check all archived picture rectangles, caption coverage, codecs and thumbnails."""

from collections import Counter
from hashlib import sha1,sha256
import json,re,subprocess
from pathlib import Path

from PIL import Image,ImageDraw

ROOT=Path(__file__).resolve().parent
MASTER=ROOT/'059-reel.mp4'
SOURCE=ROOT.parent/'media/whitehouse-cwc.webm'


def millis(stamp):
    h,m,s,ms=map(int,re.split('[:,]',stamp))
    return (h*3600+m*60+s)*1000+ms


def compare(shot):
    rate,src=shot['rate'],shot['source_in']
    f=f'[0:v]setpts=(PTS-STARTPTS)/{rate},fps=24,scale=1080:608:flags=lanczos,format=yuv420p[s];[1:v]crop=1080:608:0:400,format=yuv420p[a];[s][a]ssim'
    n=shot['end']-shot['first']
    run=subprocess.run(['ffmpeg','-hide_banner','-nostats','-ss',str(src),'-i',str(SOURCE),'-ss',str(shot['first']/24),'-i',str(MASTER),
                        '-filter_complex',f,'-frames:v',str(n),'-an','-f','null','-'],
                        capture_output=True,text=True,check=True)
    ssim=float(re.findall(r'All:([.0-9]+)',run.stderr)[-1])
    assert ssim>.965,(shot,ssim)
    return dict(first=shot['first'],end=shot['end'],source_in=src,source_out=shot['source_out'],rate=rate,full_picture_ssim=ssim)


def verified_frames(shots):
    w,h=240,426
    indexes=[(s['first']+s['end'])//2 for s in shots]
    expr='+'.join(f'eq(n,{i})' for i in indexes)
    raw=subprocess.check_output(['ffmpeg','-hide_banner','-loglevel','error','-i',str(MASTER),'-vf',f"select='{expr}',scale={w}:{h}",
                                 '-fps_mode','passthrough','-frames:v',str(len(indexes)),'-pix_fmt','rgb24','-an','-f','rawvideo','-'])
    size=w*h*3
    assert len(raw)==size*len(indexes)
    sheet=Image.new('RGB',(w*5,(h+24)*3),(8,12,22))
    draw=ImageDraw.Draw(sheet)
    for i,(frame,shot) in enumerate(zip(indexes,shots)):
        x,y=(i%5)*w,(i//5)*(h+24)
        sheet.paste(Image.frombytes('RGB',(w,h),raw[i*size:(i+1)*size]),(x,y))
        draw.text((x+7,y+h+5),f'{frame/24:.2f} s  {shot["scene"]}',fill=(245,244,238))
    sheet.save(ROOT/'qa/encoded-contact.jpg',quality=92)


def main():
    source_hash='baefb0a7775b081ad26ce2888a111f22acd4820b'
    assert sha1(SOURCE.read_bytes()).hexdigest()==source_hash
    old=ROOT.parent/'059-upload.mp4'
    assert sha256(old.read_bytes()).hexdigest()=='4ec7eff40dba31083f26bea9b8e9832d4993a333549c5edbc5ed84ff6f086854'
    data=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(MASTER)]))
    v,a=data['streams']
    assert (v['codec_name'],v['width'],v['height'],v['r_frame_rate'],v['pix_fmt'])==('h264',1080,1920,'24/1','yuv420p')
    assert (a['codec_name'],a['sample_rate'],a['channels'])==('aac','44100',2)
    length=float(v['duration'])
    assert 28<=length<=36 and abs(length-float(a['duration']))<.03
    e=json.loads((ROOT/'059-reel-edl.json').read_text())
    shots=e['shots']
    assert len(shots)==15 and shots[0]['first']==0 and shots[0]['source_in']==26.42
    assert shots[-1]['end']==int(v['nb_frames']) and all(l['end']==r['first'] for l,r in zip(shots,shots[1:]))
    count=Counter()
    windows=[]
    for shot in shots:
        n=shot['end']-shot['first']
        count[shot['scene']]+=n
        assert n>0
        if 'source_in' in shot:
            a,b=shot['source_in'],shot['source_out']
            assert 0<=a<b<34 and (b<=20.21 or a>=21.62)
            windows.append(compare(shot))
    total=int(v['nb_frames'])
    mixed=sum(shot['end']-shot['first'] for shot in shots if shot['art'])
    assert len(windows)==len(shots) and count['archive']==total-mixed
    assert mixed/total<=.10 and count['archive']/total>=.90
    srt=(ROOT/'059.srt').read_text().strip().split('\n\n')
    timeline=json.loads((ROOT/'059-caption-timing.json').read_text())
    voice=json.loads((ROOT/'059-voice-timing.json').read_text())
    words=[]
    last=0
    assert len(srt)==len(timeline)
    for i,(row,cue) in enumerate(zip(srt,timeline),1):
        idx,times,phrase=row.splitlines()
        start,end=map(millis,times.split(' --> '))
        assert idx==str(i) and last<=start<end<=length*1000
        assert phrase==cue['text']==phrase.upper() and len(phrase.split())<=3
        assert start==round(cue['start']*1000) and end==round(cue['end']*1000)
        last=end
        words.extend(phrase.split())
    expected=' '.join(w['word'].upper() for b in voice['beats'] for w in b['words']).split()
    assert words==expected and 'TWENTY-TWO.' in words and 'THIRTY.' in words
    for name,size in [('poster.jpg',(1080,1920)),('poster-4k.jpg',(2160,3840))]:
        with Image.open(ROOT/name) as art:
            assert art.size==size
            art.load()
    title=(ROOT/'metadata.txt').read_text().splitlines()[1]
    assert title.upper()==title and len(title)<=100
    raw=MASTER.read_bytes()
    assert 0<raw.find(b'moov')<raw.find(b'mdat')
    report=dict(duration_s=length, frame_count=int(v['nb_frames']), cuts=len(shots), frame_counts=dict(count),
                real_motion_visible_s=round(total/24,6), real_only_s=round(count['archive']/24,6),
                real_only_pct=round(100*count['archive']/total,4), generated_overlap_frames=mixed,
                generated_overlap_pct=round(100*mixed/total,4), thumbnail_s=10/24, source_clips=windows, captions=len(srt),
                audio_hz=44100, source_sha1=source_hash, master_sha256=sha256(raw).hexdigest())
    (ROOT/'qa/verification.json').write_text(json.dumps(report,indent=2)+'\n')
    verified_frames(shots)
    subprocess.run(['ffmpeg','-hide_banner','-v','error','-y','-ss','0.416667','-i',str(MASTER),'-frames:v','1',str(ROOT/'qa/thumbnail-frame.jpg')],check=True)
    print(json.dumps({k:v for k,v in report.items() if k!='source_clips'},indent=2))


if __name__=='__main__':
    main()
