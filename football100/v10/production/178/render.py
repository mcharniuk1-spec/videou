#!/usr/bin/env python3
"""Build the 2015 Carli Lloyd short with large authentic imagery and single-word captions."""

from bisect import bisect_right
from functools import lru_cache
import json
from pathlib import Path
import subprocess as sp
import tempfile
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent
MEDIA, ART = ROOT/'media', ROOT/'art'
BRAND = ROOT.parents[2]/'brand'/'portrait'/'aboutfootball_corner_badge.png'
SOURCE = MEDIA/'obama-whitehouse-uswnt.mp4'
W,H,FPS = 1080,1920,24
PW,PH,PY = 1080,608,398
HOLD = 14
QUOTE_START, QUOTE_END, QUOTE_SOURCE = 22.50,32.875,459.12
SURFACE = (7,11,15)
WHITE,GOLD = (252,250,242),(253,221,115)
P = Image.Resampling.LANCZOS
ITALIC = '/System/Library/Fonts/Supplemental/Arial Bold Italic.ttf'
NORMAL = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'
ART_SHOTS = {'corner','freekick','halfway'}


@lru_cache(maxsize=160)
def font(size, italic=True):
    return ImageFont.truetype(ITALIC if italic else NORMAL, size)


@lru_cache(maxsize=28)
def opened(path):
    with Image.open(path) as im:
        return ImageOps.exif_transpose(im).convert('RGBA')


def line(draw, x, y, text, size, colour=WHITE, max_width=972, stroke=0, anchor='mm', italic=True):
    while draw.textlength(text,font=font(size,italic))>max_width:
        size -= 2
    draw.text((x,y),text,font=font(size,italic),anchor=anchor,fill=colour,stroke_width=stroke,stroke_fill=(3,5,8))


def poster(scale):
    frame=ImageOps.fit(opened(ART/'east-room-plate.png'),(W*scale,H*scale),method=P)
    hero=ImageOps.fit(opened(MEDIA/'lloyd-action-2015.jpg'),(960*scale,735*scale),method=P,centering=(.41,.4))
    frame.paste(hero,(60*scale,460*scale))
    date=opened(MEDIA/'whitehouse-jersey.jpg').resize((960*scale,540*scale),P)
    frame.paste(date,(60*scale,1302*scale))
    badge=opened(BRAND).resize((280*scale,75*scale),P)
    frame.alpha_composite(badge,(64*scale,100*scale))
    draw=ImageDraw.Draw(frame)
    line(draw,64*scale,256*scale,'CARLI LLOYD',125*scale,max_width=947*scale,anchor='lm',stroke=6*scale)
    line(draw,64*scale,382*scale,'3 BY 16′',132*scale,GOLD,max_width=947*scale,anchor='lm',stroke=6*scale)
    line(draw,79*scale,1158*scale,'5 JUL 2015  /  WORLD CUP FINAL',25*scale,max_width=880*scale,anchor='lm',stroke=3*scale,italic=False)
    line(draw,79*scale,1251*scale,'THEN OBAMA JOKED ABOUT HER “NEW JOB”.',53*scale,max_width=925*scale,anchor='lm',stroke=5*scale)
    line(draw,79*scale,1798*scale,'27 OCT 2015  /  WHITE HOUSE',24*scale,max_width=880*scale,anchor='lm',stroke=3*scale,italic=False)
    return frame.convert('RGB')


def extract_layers():
    atlas=opened(ART/'cels-atlas.png')
    folder=ART/'cels'
    folder.mkdir(exist_ok=True)
    rects={'celebration':(0,0,510,495),'lloyd-run':(510,0,1016,472),'lloyd-strike':(1016,0,1536,484),
           'rapinoe':(0,495,505,1024),'kaihori':(520,483,1020,1024),'ball':(1030,535,1536,1015)}
    transfer=[max(0,min(255,round((x-42)*255/204))) for x in range(256)]
    for key, rect in rects.items():
        cel=atlas.crop(rect)
        cel.putalpha(cel.getchannel('A').point(transfer))
        bounds=cel.getchannel('A').getbbox()
        assert bounds,key
        cel.crop(bounds).save(folder/f'{key}.png')
    art=opened(ART/'goal-panels.png')
    w,h=art.size
    panel_dir=ART/'panels'
    panel_dir.mkdir(exist_ok=True)
    for col,name in enumerate(('corner','freekick','halfway')):
        offset=253 if col==0 else 8
        # Crop the first panel to Lloyd receiving the ball. The generated opposing player at the flag is outside this view.
        art.crop((col*w//3+offset,8,(col+1)*w//3-8,h-8)).convert('RGB').save(panel_dir/f'{name}.jpg',quality=96)


def story_timeline(voice):
    shots=[]
    def shot(kind,a,b,*,source=None,date='',photo='',caption=''):
        a,b=round(a*FPS),round(b*FPS)
        assert a<b
        seq=dict(kind=kind,first=a,end=b,date=date,photo=photo,fixed_text=caption)
        if source is not None:
            seq.update(source_start=source,source_end=round(source+(b-a)/FPS,6))
        shots.append(seq)
    beat=[r['start'] for r in voice['beats']]
    shot('opening',0,HOLD/FPS,photo='lloyd-action-2015.jpg')
    shot('archive',HOLD/FPS,3.167,source=449.62,date='WHITE HOUSE  /  27 OCT 2015')
    shot('photo',3.167,beat[1],photo='lloyd-vancouver-2015.jpg',date='WORLD CUP FINAL  /  5 JUL 2015')
    shot('corner',beat[1],6.42,caption='3′')
    shot('freekick',6.42,7.53,caption='5′')
    shot('photo',7.53,9.60,photo='lloyd-action-2015.jpg')
    shot('photo',9.60,10.71,photo='lloyd-vancouver-2015.jpg')
    shot('halfway',10.71,beat[3],caption='16′')
    shot('photo',beat[3],16.54,photo='uswnt-cup-2015.jpg',caption='5–2')
    shot('archive',16.54,beat[4],source=666.45,date='WHITE HOUSE  /  27 OCT 2015')
    shot('archive',beat[4],QUOTE_START,source=445.90)
    shot('quote',QUOTE_START,QUOTE_END,source=QUOTE_SOURCE)
    assert all(a['end']==b['first'] for a,b in zip(shots, shots[1:]))
    return shots


def captions(voice):
    cues=[w for beat in voice['beats'] for w in beat['words']]
    rows=json.loads((ROOT/'qa/whitehouse-asr.json').read_text())
    for row in rows:
        for a,b,word in row['words']:
            if QUOTE_SOURCE <= a < QUOTE_SOURCE+QUOTE_END-QUOTE_START:
                cues.append(dict(start=a-QUOTE_SOURCE+QUOTE_START,end=min(QUOTE_END,b-QUOTE_SOURCE+QUOTE_START),
                                 word=word.strip().replace("Carly's", "Carli's")))
    assert sum(QUOTE_START<=w['start'] for w in cues)==29
    return cues


def stamp(sec):
    minute,ms=divmod(round(sec*1000),60000)
    s,ms=divmod(ms,1000)
    return f'00:{minute:02}:{s:02},{ms:03}'


def caption_at(canvas,sec,cues,starts,shot):
    draw=ImageDraw.Draw(canvas)
    i=bisect_right(starts,sec)-1
    if i>=0 and sec<=cues[i]['end']+.06:
        shown=cues[i]['word'].upper().strip('.,!?')
        shown={'THREE':'3','SIXTEEN':'16'}.get(shown,shown)
        if shot['fixed_text'] and shown in {'3','FIVE','TWO','16'}:
            return
        line(draw,540,1072,shown,153,WHITE,970,stroke=14)


def backdrop(source):
    miniature=ImageOps.fit(source.convert('RGB'),(135,240),method=P,centering=(.51,.42))
    miniature=miniature.filter(ImageFilter.GaussianBlur(12))
    return Image.blend(miniature.resize((W,H),Image.Resampling.BICUBIC),Image.new('RGB',(W,H),SURFACE),.39)


def archive_reader(start,count):
    return sp.Popen(['ffmpeg','-hide_banner','-loglevel','error','-ss',str(start),'-i',str(SOURCE),'-map','0:v:0','-an',
                     '-vf',f'fps={FPS},scale={PW}:{PH}:flags=lanczos','-frames:v',str(count),'-pix_fmt','rgb24',
                     '-f','rawvideo','-'],stdout=sp.PIPE)


@lru_cache(maxsize=40)
def cel_at(key,height):
    src=opened(ART/'cels'/f'{key}.png')
    return src.resize((round(height*src.width/src.height),height),P)


def place(canvas,key,x,y,height):
    spr=cel_at(key,height)
    canvas.paste(spr,(round(x-spr.width/2),round(y-spr.height/2)),spr)


def art_motion(kind,q):
    src=opened(ART/'panels'/f'{kind}.jpg')
    scale=.94-q*.14
    iw,ih=src.size
    cw,ch=round(iw*scale),round(ih*scale)
    x=round((iw-cw)*(.43+.12*q)); y=round((ih-ch)*.59)
    shot=src.crop((x,y,x+cw,y+ch)).resize((W,940),P).convert('RGB')
    frame=backdrop(src)
    frame.paste(shot,(0,307))
    draw=ImageDraw.Draw(frame)
    line(draw,50,1754,'MATCH ILLUSTRATION',22,anchor='lm',stroke=2,italic=False)
    if kind=='halfway':
        path=[(645,1172),(700,1014),(753,904),(808,837),(867,813),(915,828),(967,876),(989,924)]
        n=max(1,round(q*(len(path)-1)))
        draw.line(path[:n+1],fill=GOLD,width=5,joint='curve')
        if q<.38:
            place(frame,'lloyd-strike',260,1503,342+round(84*q))
        elif q>.65:
            place(frame,'kaihori',840,1495,277+round(76*q))
        idx=min(len(path)-2,int(q*(len(path)-1)))
        f=q*(len(path)-1)-idx
        p1,p2=path[idx:idx+2]
        place(frame,'ball',p1[0]+(p2[0]-p1[0])*f,p1[1]+(p2[1]-p1[1])*f,43)
    else:
        key='rapinoe' if kind=='corner' else 'lloyd-run'
        place(frame,key,310+125*q,1498-42*q,304+round(62*q))
    return frame


def photo_view(name,kind,q):
    image=opened(MEDIA/name).convert('RGB')
    if kind=='opening':
        kind='lloyd'
        q=0
    focus={
        'lloyd-action-2015.jpg':(.47,.35),
        'lloyd-vancouver-2015.jpg':(.47,.56),
        'uswnt-cup-2015.jpg':(.56,.46),
    }[name]
    zoom=1 if kind=='lloyd' else (.96-.08*q)
    iw,ih=image.size
    cwidth,cheight=int(iw*zoom),int(ih*zoom)
    left,top=round((iw-cwidth)*focus[0]),round((ih-cheight)*focus[1])
    image=image.crop((left,top,left+cwidth,top+cheight))
    return ImageOps.fit(image,(W,H),method=P,centering=focus)


def encode(shots,cues,file):
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}',
            '-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',
            '-threads','4',str(file)]
    starts=[w['start'] for w in cues]
    contact=Image.new('RGB',(270*4,480*3),SURFACE)
    with sp.Popen(cmd,stdin=sp.PIPE) as writer:
        for i,shot in enumerate(shots):
            kind,a,b=[shot[k] for k in ('kind','first','end')]
            source=archive_reader(shot['source_start'],b-a) if 'source_start' in shot else None
            prev=None
            if kind in ART_SHOTS:
                folder=ROOT/'frames'/kind
                folder.mkdir(exist_ok=True)
                for path in folder.glob('*.png'):
                    if path.stem.isdigit() and int(path.stem)>=b-a:
                        path.unlink()
            try:
                for n in range(a,b):
                    frac=(n-a)/max(1,b-a-1)
                    if source:
                        raw=source.stdout.read(PW*PH*3)
                        assert len(raw)==PW*PH*3,shot
                        pane=Image.frombytes('RGB',(PW,PH),raw)
                        if prev is None:
                            prev=backdrop(pane)
                        canvas=prev.copy()
                        canvas.paste(pane,(0,PY))
                    elif kind in ART_SHOTS:
                        canvas=art_motion(kind,frac)
                        canvas.resize((540,960),Image.Resampling.BOX).save(folder/f'{n-a:04}.png',compress_level=2)
                    else:
                        canvas=photo_view(shot['photo'],kind,frac)
                    draw=ImageDraw.Draw(canvas)
                    if shot['date'] and n-a < 37:
                        line(draw,53,278,shot['date'],27,anchor='lm',stroke=3,italic=False)
                    if kind=='opening':
                        line(draw,540,901,'CARLI LLOYD',127,stroke=14)
                        line(draw,540,1033,'3 BY 16′',144,GOLD,stroke=14)
                    else:
                        if shot['fixed_text']:
                            line(draw,540,836,shot['fixed_text'],171,GOLD,stroke=14)
                        caption_at(canvas,n/FPS,cues,starts,shot)
                    writer.stdin.write(canvas.tobytes())
                    if n==(a+b)//2:
                        contact.paste(canvas.resize((270,480),P),((i%4)*270,(i//4)*480))
            finally:
                if source:
                    source.stdout.close()
                    assert source.wait()==0
            print(i+1,kind,flush=True)
        writer.stdin.close()
        assert writer.wait()==0
    contact.save(ROOT/'qa/final-contact.jpg',quality=92)


def music_and_cues(shots):
    sr=44_100
    duration=QUOTE_END
    shape=np.zeros((round(sr*duration),2),dtype=np.float32)
    rng=np.random.default_rng(178)
    cues=[]
    def sample(time):
        return np.arange(round(sr*time))/sr
    def add(when,raw,pan=0):
        index=round(when*sr)
        n=min(len(raw),len(shape)-index)
        if n>0:
            shape[index:index+n] += raw[:n,None]*np.array([1-max(0,pan),1+min(0,pan)])
    for step in range(38):
        pos=step*60/108
        t=sample(.46)
        f=440*2**(((36,36,43,41,38,38,45,41)[step%8]-69)/12)
        ramp=1-np.exp(-84*t)
        pulse=(np.sin(2*np.pi*f*t)+.18*np.sin(4*np.pi*f*t))*ramp*np.exp(-7*t)
        add(pos,.044*pulse)
        noise=rng.normal(0,1,len(t))
        add(pos+.26,.0049*np.diff(noise,prepend=0)*np.exp(-46*t),.27*(-1)**step)
        hihat=(np.sin(2*np.pi*4*f*t)+.32*np.sin(2*np.pi*6*f*t))*ramp*np.exp(-11*t)
        add(pos+.32,.012*hihat,.35*(-1)**step)
    for shot in shots:
        if shot['kind'] not in ART_SHOTS:
            continue
        at=shot['first']/FPS+.24
        t=sample(.27)
        noise=rng.normal(0,1,len(t))
        hit=.074*(np.sin(2*np.pi*114*t)+.22*noise)*np.exp(-25*t)
        add(at,hit)
        cues.append(dict(second=round(at,3),effect='boot strike'))
    end_fade=round(21.3*sr)
    fade=round(.55*sr)
    shape[end_fade:end_fade+fade] *= np.linspace(1,0,fade)[:,None]
    shape[end_fade+fade:]=0
    out=ROOT/'178-score-and-foley.wav'
    with wave.open(str(out),'wb') as audio:
        audio.setparams((2,2,sr,0,'NONE','not compressed'))
        audio.writeframes(np.int16(np.clip(shape,-.99,.99)*32767).tobytes())
    (ROOT/'178-sound-cues.json').write_text(json.dumps(cues,indent=2)+'\n')
    return out



def write_srt(voice,cues):
    sections=[beat['words'] for beat in voice['beats']]
    sections.append([word for word in cues if word['start']>=QUOTE_START])
    groups=[section[i:i+2] for section in sections for i in range(0,len(section),2)]
    writing=[]
    for i, group in enumerate(groups,1):
        start,end=group[0]['start'],group[-1]['end']
        writing.append(f"{i}\n{stamp(start)} --> {stamp(end)}\n{' '.join(x['word'].upper() for x in group)}\n\n")
    (ROOT/'178.srt').write_text(''.join(writing))


def main():
    extract_layers()
    poster(1).save(ROOT/'poster.jpg',quality=94,subsampling=0)
    poster(2).save(ROOT/'poster-4k.jpg',quality=95,subsampling=0)
    voice=json.loads((ROOT/'178-voice-timing.json').read_text())
    shots=story_timeline(voice)
    cues=captions(voice)
    (ROOT/'178-edit-timeline.json').write_text(json.dumps(dict(fps=FPS,duration=QUOTE_END,quote_offset=QUOTE_START,
                                                          quote_source=QUOTE_SOURCE,shots=shots),indent=2,ensure_ascii=False)+'\n')
    (ROOT/'178.timing.json').write_text(json.dumps(cues,indent=2,ensure_ascii=False)+'\n')
    write_srt(voice,cues)
    bed=music_and_cues(shots)
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        silent=Path(temp)/'picture.mp4'
        quote=Path(temp)/'quote.wav'
        encode(shots,cues,silent)
        sp.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-ss',str(QUOTE_SOURCE),'-i',str(SOURCE),'-vn',
                '-t',str(QUOTE_END-QUOTE_START),'-ac','2','-ar','44100',str(quote)],check=True)
        sr=44_100
        ns=round(QUOTE_END*sr)
        filters=('[1:a]pan=stereo|c0=c0|c1=c0[speech];'
                 '[3:a]highpass=f=82,afade=in:d=0.03,afade=out:st=10.07:d=0.3,volume=1.15,adelay=22500:all=1[quote];'
                 '[speech][2:a][quote]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=8,'
                 f'aresample={sr},apad=whole_len={ns},atrim=end_sample={ns},asetpts=N/SR/TB[a]')
        sp.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(silent),'-i',str(ROOT/'178-voice.wav'),'-i',str(bed),
                '-i',str(quote),'-filter_complex',filters,'-map','0:v:0','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k',
                '-movflags','+faststart',str(ROOT/'178-upload.mp4')],check=True)


if __name__=='__main__':
    main()
