#!/usr/bin/env python3
"""Cut the Palmer final as a concise documentary reel using the established 059 sources."""

from bisect import bisect_right
from functools import lru_cache
import json
from pathlib import Path
import runpy
import subprocess as sp
import tempfile

from PIL import Image, ImageDraw, ImageOps

ROOT=Path(__file__).resolve().parent
MEDIA,ART=ROOT.parent/'media',ROOT.parent/'art'
SOURCE=MEDIA/'whitehouse-cwc.webm'
BASE=runpy.run_path(str(ROOT.parents[2]/'178'/'render.py'))
line,stamp,backdrop=(BASE[x] for x in ('line','stamp','backdrop'))
BRAND=ROOT.parents[4]/'brand'/'portrait'/'aboutfootball_corner_badge.png'
W,H,FPS=1080,1920,24
PW,PH,PY=1080,608,400
GOLD,WHITE=(253,221,115),(252,250,242)
P=Image.Resampling.LANCZOS
DURATION=29.125


@lru_cache(maxsize=24)
def opened(path):
    with Image.open(path) as im:
        return ImageOps.exif_transpose(im).convert('RGBA')


def poster(scale):
    # The image backgrounds and both focal people are from the same match.
    room=ImageOps.fit(opened(ART/'metlife-plate.png'),(W*scale,H*scale),method=P)
    cover=Image.alpha_composite(room,Image.new('RGBA',room.size,(6,12,30,146)))
    match=opened(MEDIA/'palmer-13jul2025.png')
    hero=match.crop((1460,290,2900,1840)).resize((542*scale,582*scale),P)
    cover.paste(hero,(60*scale,530*scale))
    full=opened(MEDIA/'reece-lift-13jul2025.png')
    cover.paste(full.resize((960*scale,540*scale),P),(60*scale,1259*scale))
    joao=opened(MEDIA/'joao-pedro-13jul2025.jpg')
    cover.paste(joao.resize((178*scale,218*scale),P),(832*scale,897*scale))
    cover.alpha_composite(opened(BRAND).resize((275*scale,74*scale),P),(62*scale,92*scale))
    draw=ImageDraw.Draw(cover)
    line(draw,62*scale,276*scale,'COLE PALMER',128*scale,WHITE,970*scale,6*scale,'lm')
    line(draw,61*scale,409*scale,'TWO IN EIGHT',133*scale,GOLD,970*scale,7*scale,'lm')
    line(draw,618*scale,624*scale,'22′  30′',84*scale,GOLD,406*scale,6*scale,'lm')
    line(draw,618*scale,737*scale,'CHELSEA 3–0 PSG',39*scale,WHITE,402*scale,3*scale,'lm',False)
    line(draw,618*scale,798*scale,'CLUB WORLD CUP FINAL',23*scale,WHITE,400*scale,2*scale,'lm',False)
    line(draw,618*scale,923*scale,'JOÃO PEDRO',31*scale,WHITE,198*scale,3*scale,'lm')
    line(draw,617*scale,980*scale,'43′',65*scale,GOLD,198*scale,4*scale,'lm')
    line(draw,62*scale,1179*scale,'THEN TRUMP STAYED FOR THE LIFT',49*scale,WHITE,958*scale,4*scale,'lm')
    line(draw,62*scale,1840*scale,'METLIFE STADIUM  /  13 JUL 2025',25*scale,WHITE,960*scale,2*scale,'lm',False)
    return cover.convert('RGB')


def cut_timeline():
    shots=[]
    def add(scene,a,b,*,src=None,rate=1,art='',fixed='',headline=''):
        first,end=round(a*FPS),round(b*FPS)
        item=dict(scene=scene,first=first,end=end,art=art,fixed=fixed,headline=headline)
        if src is not None:
            item.update(source_in=src,source_out=round(src+(end-first)*rate/FPS,6),rate=rate)
        shots.append(item)
    add('archive',0,1.04,src=26.42,fixed='TWO IN EIGHT')
    add('archive',1.04,3.01,src=14.00,rate=.93)
    add('archive',3.01,4.59,src=.42)
    add('archive',4.59,5.42,src=19.32)
    add('first',5.42,6.65,src=15.92,art='first')
    add('archive',6.65,7.65,src=12.02)
    add('second',7.65,9.12,src=23.01,art='second')
    add('archive',9.12,10.80,src=21.67)
    add('archive',10.80,12.25,src=17.45)
    add('archive',12.25,14.55,src=3.57)
    add('archive',14.55,17.45,src=24.43,rate=.65)
    add('archive',17.45,19.80,src=26.38,rate=.43,headline='THE GOLDEN BALL.')
    add('archive',19.80,22.47,src=30.01,rate=.88)
    add('archive',22.47,25.75,src=27.54,rate=.73)
    add('archive',25.75,DURATION,src=32.45,rate=.44,headline='REECE JAMES LIFTS IT.')
    assert all(a['end']==b['first'] for a,b in zip(shots,shots[1:]))
    return shots


def pulses(voice):
    joins={
        ('IN','EIGHT'),('WORLD','FINAL'),('LEFT','FOOT'),('FAR','CORNER'),
        ('SAME','FOOT'),('SAME','CORNER'),('JOÃO','PEDRO'),('HALF-TIME',),
        ('GOLDEN','BALL'),('REECE','JAMES'),('RED','TIE'),('DONALD','TRUMP'),('RIGHT','THERE')
    }
    groups=[]
    for beat in voice['beats']:
        words=beat['words']
        i=0
        while i<len(words):
            pair=words[i:i+2]
            texts=tuple(w['word'].upper().strip('.,!?') for w in pair)
            group=pair if len(pair)==2 and texts in joins else words[i:i+1]
            groups.append(dict(start=group[0]['start'],end=group[-1]['end'],
                               text=' '.join(x['word'].upper() for x in group)))
            i+=len(group)
    return groups


def display_caption(canvas,shot,cues,starts,when):
    draw=ImageDraw.Draw(canvas)
    if shot['fixed']:
        line(draw,540,1097,shot['fixed'],143,WHITE,980,15)
        return
    i=bisect_right(starts,when)-1
    if i<0 or when>cues[i]['end']+.11:
        return
    text=cues[i]['text'].strip('.,!?')
    metrics={'TWENTY-TWO':'22′','THIRTY':'30′','EIGHT':'8','THREE':'3','NIL':'0'}
    if 15.18<=when<=15.65:
        text='3–0'
    if 16.83<=when<=17.22:
        text='3–0'
    rendered=metrics.get(text,text)
    accent=rendered in metrics.values() or rendered=='3–0' or rendered=='RED TIE'
    line(draw,540,1097,rendered,172 if accent else 148,GOLD if accent else WHITE,970,15)


def archive_reader(shot):
    n=shot['end']-shot['first']
    src=str(shot['source_in'])
    chain=f"setpts=(PTS-STARTPTS)/{shot['rate']},fps={FPS},scale={PW}:{PH}:flags=lanczos"
    return sp.Popen(['ffmpeg','-hide_banner','-v','error','-threads','3','-ss',src,'-i',str(SOURCE),'-map','0:v:0','-an',
                     '-vf',chain,'-frames:v',str(n),'-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)


@lru_cache(maxsize=2)
def art_plate(key):
    pane=opened(ART/'panels'/f'{key}.jpg').convert('RGB')
    return pane


def art_motion(frame,key,phase):
    pane=art_plate(key)
    f=.985-.115*phase
    w,h=pane.size
    cropw,croph=round(w*f),round(h*f)
    x=round((w-cropw)*(.45+.13*phase))
    y=round((h-croph)*.71)
    frame.paste(pane.crop((x,y,x+cropw,y+croph)).resize((496,496),P),(292,1165))
    line(ImageDraw.Draw(frame),292,1691,'ILLUSTRATION',21,WHITE,470,2,'lm',False)


def encode(shots,cues,file):
    encoder=['ffmpeg','-hide_banner','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}',
             '-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',
             '-threads','4',str(file)]
    starts=[c['start'] for c in cues]
    contact=Image.new('RGB',(240*5,426*3),(6,12,22))
    with sp.Popen(encoder,stdin=sp.PIPE) as writer:
        for index,shot in enumerate(shots):
            scene,a,b=[shot[k] for k in ('scene','first','end')]
            read=archive_reader(shot) if 'source_in' in shot else None
            background=None
            try:
                for n in range(a,b):
                    if read:
                        raw=read.stdout.read(PW*PH*3)
                        assert len(raw)==PW*PH*3,shot
                        pane=Image.frombytes('RGB',(PW,PH),raw)
                        if background is None:
                            background=backdrop(pane)
                        frame=background.copy()
                        frame.paste(pane,(0,PY))
                        if shot['art']:
                            art_motion(frame,shot['art'],(n-a)/max(1,b-a-1))
                    display_caption(frame,shot,cues,starts,n/FPS)
                    writer.stdin.write(frame.tobytes())
                    if n==(a+b)//2:
                        contact.paste(frame.resize((240,426),P),((index%5)*240,(index//5)*426))
            finally:
                if read:
                    read.stdout.close()
                    assert read.wait()==0
            print(f'{index+1:02}/{len(shots)} {scene}',flush=True)
        writer.stdin.close()
        assert writer.wait()==0
    contact.save(ROOT/'qa/final-contact.jpg',quality=92)


def main():
    poster(1).save(ROOT/'poster.jpg',quality=94,subsampling=0)
    poster(2).save(ROOT/'poster-4k.jpg',quality=95,subsampling=0)
    voice=json.loads((ROOT/'059-voice-timing.json').read_text())
    assert voice['duration']<DURATION
    shots=cut_timeline()
    cues=pulses(voice)
    (ROOT/'059-reel-edl.json').write_text(json.dumps(dict(fps=FPS,duration=DURATION,shots=shots),indent=2,ensure_ascii=False)+'\n')
    (ROOT/'059-caption-timing.json').write_text(json.dumps(cues,indent=2,ensure_ascii=False)+'\n')
    (ROOT/'059.srt').write_text(''.join(f"{i}\n{stamp(c['start'])} --> {stamp(c['end'])}\n{c['text']}\n\n" for i,c in enumerate(cues,1)))
    existing=runpy.run_path(str(ROOT.parent/'sound.py'))
    music=existing['render_mix_layers']
    music.__globals__['ROOT']=ROOT
    bed=music([dict(s,start_frame=s['first'],end_frame=s['end']) for s in shots],FPS,DURATION)
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        silent=Path(temp)/'picture.mp4'
        encode(shots,cues,silent)
        ns=round(44_100*DURATION)
        filters=('[1:a]pan=stereo|c0=c0|c1=c0[speech];[speech][2:a]amix=inputs=2:normalize=0,'
                 'loudnorm=I=-14:TP=-1.5:LRA=8,'
                 f'aresample=44100,apad=whole_len={ns},atrim=end_sample={ns},asetpts=N/SR/TB[a]')
        sp.run(['ffmpeg','-hide_banner','-v','error','-y','-i',str(silent),'-i',str(ROOT/'059-voice.wav'),'-i',str(bed),
                '-filter_complex',filters,'-map','0:v:0','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k',
                '-movflags','+faststart',str(ROOT/'059-reel.mp4')],check=True)


if __name__=='__main__':
    main()
