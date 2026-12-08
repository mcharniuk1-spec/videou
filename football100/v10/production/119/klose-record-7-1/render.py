"""Assemble Klose's record around genuinely recorded same-event reactions."""

import json
from math import ceil, pi, sin
from pathlib import Path
import runpy
import subprocess
import wave

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
PRODUCTION = HERE.parents[1]
EXPORT, MEDIA, ART = (HERE / part for part in ('export', 'media', 'art'))
FPS, W, H, RATE = 24, 1080, 1920, 44100
CITY, DAY = 'i6XXEs-097k', 'H2g_0ImU3X0'
REEL = runpy.run_path(str(PRODUCTION/'103/romero-two-saves/render.py'))
STYLE, EDITOR, TITLE = (REEL[name] for name in ('STYLE','EDITOR','TITLE'))
REEL['live_images'].__globals__['MEDIA'] = MEDIA
CREAM, ICE, PINK = '#fff8ed', '#8cf6f3', '#ff73c9'
COVER_FRAMES = 10
MASTER = EXPORT/'119-klose-record-7-1.mp4'

# First output frame, camera, source start, and the unscaled camera rectangle.
CUTS = [
 (10,CITY,126.42,(300,0,1088,720)), (35,CITY,14.4,(166,0,956,720)),
 (63,DAY,6.35,(275,0,945,610)), (91,CITY,58.4,(36,0,822,720)),
 (117,CITY,85.52,(85,0,875,720)), (143,CITY,25.9,(420,0,1208,720)),
 (174,DAY,46.6,(146,0,906,692)), (199,CITY,61.0,(56,0,846,720)),
 (227,CITY,136.72,(487,0,1277,720)), (257,CITY,93.15,(373,0,1161,720)),
 (286,CITY,86.99,(164,0,836,613)), (314,CITY,129.91,(346,0,1136,720)),
 (344,DAY,108.92,(490,0,1260,704)), (371,CITY,17.38,(123,0,913,720)),
 (398,CITY,31.0,(300,0,1090,720)), (429,CITY,133.72,(160,0,948,720)),
 (459,CITY,47.78,(83,0,871,720)), (487,CITY,145.81,(179,0,967,720)),
 (519,CITY,153.24,(179,0,967,720)), (553,CITY,98.31,None),
 (579,DAY,106.24,None), (613,DAY,113.80,(373,0,1165,720)),
 (647,DAY,118.19,(445,0,1233,720)), (672,DAY,49.34,(264,0,1016,680)),
 (703,DAY,123.0,(385,0,1173,720)), (734,DAY,8.29,(353,0,979,570)),
]
GROUPS = [
 [('RONALDO’S WORLD CUP',3),('RECORD FELL.',2),('IN BRAZIL.',2)],
 [('IN THE 2014 SEMI-FINAL,',5),('BRAZIL WERE ALREADY',3),('ONE DOWN.',2),('THE KEEPER SAVED',3),
  ('MIROSLAV KLOSE’S FIRST SHOT.',4),('HE PUT AWAY',3),('THE REBOUND.',2)],
 [('TWO NIL.',2),('WORLD CUP GOAL',3),('16.',1),('RONALDO NAZÁRIO',2),('HAD 15.',2)],
 [('BY THE HALF-HOUR MARK',4),('IT WAS FIVE NIL.',4),('IT ENDED SEVEN ONE.',4),('THIS WAS THE REACTION',4),
  ('IN BUENOS AIRES.',3)],
 [('THAT RECORD LASTED',3),('12 YEARS.',2),('MESSI AND MBAPPÉ',3),('BOTH PASSED IT',3),('AT THE',2),('2026 WORLD CUP.',4)],
]
EMPHASIS = {'RECORD FELL.','IN BRAZIL.','FIRST SHOT.','THE REBOUND.','TWO NIL.','16.','HAD 15.',
            'IT WAS FIVE NIL.','IT ENDED SEVEN ONE.','12 YEARS.','MESSI AND MBAPPÉ','2026 WORLD CUP.'}


def flags(draw, scale, at):
    ax,ay=at
    for left,colors in ((ax+22,('#121116','#de1929','#facd3e')),):
        for n,color in enumerate(colors):
            draw.rectangle((left*scale,(ay+18*n)*scale,(left+88)*scale,(ay+18*(n+1))*scale),fill=color)
    x,y=ax-110,ay
    draw.rectangle((x*scale,y*scale,(x+88)*scale,(y+54)*scale),fill='#118243')
    draw.polygon((((x+44)*scale,(y+8)*scale),((x+78)*scale,(y+27)*scale),((x+44)*scale,(y+46)*scale),
                  ((x+10)*scale,(y+27)*scale)),fill='#ffdc36')
    draw.ellipse(((x+29)*scale,(y+12)*scale,(x+59)*scale,(y+42)*scale),fill='#193a91')
    draw.line(((x+33)*scale,(y+22)*scale,(x+56)*scale,(y+32)*scale),fill='#fdf9f0',width=3*scale)


def photo(name, box, size):
    with Image.open(MEDIA/name) as image:
        crop=tuple(round(v*(image.height if i%2 else image.width)) for i,v in enumerate(box))
        native=image.crop(crop).convert('RGB')
    return ImageOps.fit(native,size,Image.Resampling.LANCZOS)


def poster(scale):
    canvas=Image.new('RGB',(W*scale,H*scale),'#101024')
    draw=ImageDraw.Draw(canvas)
    for i in range(-9,27):
        x=i*94
        draw.line((x*scale,0,(x+492)*scale,H*scale),fill='#30224f',width=4*scale)
    for i in range(7):
        y=1050+80*i
        draw.arc((-340*scale,(y-460)*scale,1460*scale,(y+523)*scale),0,180,fill='#673561',width=4*scale)
    flags(draw,scale,(540,58))
    TITLE(draw,'WORLD CUP SEMI-FINAL · 2014',540*scale,165*scale,58*scale,CREAM,994*scale)
    assets=[('match-10.jpg',(.58,.14,.95,.94),38,230,648,888,ICE),
            ('ronaldo-2005.jpg',(.05,.06,.95,.90),711,412,329,444,PINK)]
    for name,crop,x,y,w,h,tint in assets:
        draw.rectangle((x*scale,y*scale,(x+w)*scale,(y+h)*scale),fill=tint)
        panel=photo(name,crop,((w-10)*scale,(h-10)*scale))
        canvas.paste(panel,((x+5)*scale,(y+5)*scale))
    TITLE(draw,'MIROSLAV KLOSE',365*scale,1066*scale,68*scale,CREAM,626*scale)
    TITLE(draw,'RONALDO NAZÁRIO',872*scale,816*scale,49*scale,CREAM,316*scale)
    TITLE(draw,'2005',870*scale,905*scale,38*scale,CREAM,317*scale)
    TITLE(draw,'15 → 16',540*scale,1265*scale,219*scale,ICE,995*scale)
    TITLE(draw,'A RECORD FELL.',540*scale,1435*scale,121*scale,PINK,995*scale)
    TITLE(draw,'THEN CAME 7–1.',540*scale,1574*scale,111*scale,CREAM,989*scale)
    EDITOR['paint_mark'](canvas,330*scale,376*scale,1735*scale)
    return canvas


def prepare_cels(cues):
    with Image.open(ART/'klose-neo-synthwave-atlas.png') as image:
        sheet=image.copy().convert('RGBA')
    assets={}
    for name,points in {
        'shot':[(0,100),(429,107),(434,395),(435,610),(570,800),(570,990),(0,990)],
        'celebration':[(724,0),(1125,0),(1125,427),(1060,500),(1040,986),(618,986),(612,423),(425,437),(430,219)],
        'keeper':[(1134,15),(1535,15),(1535,405),(1135,407)],
        'ball':[(1133,436),(1424,436),(1424,720),(1133,720)],
        'trail':[(1030,721),(1510,721),(1510,940),(1024,961)],
    }.items():
        mask=Image.new('L',sheet.size)
        ImageDraw.Draw(mask).polygon(points,fill=255)
        content=sheet.copy()
        alpha=ImageChops.multiply(content.getchannel('A'),mask)
        content.putalpha(alpha)
        sprite=content.crop(alpha.point(lambda value:255 if value>38 else 0).getbbox())
        sprite.save(ART/f'{name}-cutout.png'); assets[name]=sprite
    placements={}
    ranges=[]
    target=ART/'cel-sequence';target.mkdir(exist_ok=True)
    timings=[('keeper','THE KEEPER SAVED',14),('shot','THE REBOUND.',16),('celebration','16.',16)]
    for name,phrase,duration in timings:
        start=round(24*next(a for a,_,line in cues if line==phrase)); ranges.append([start,start+duration])
        for n in range(start,start+duration):
            fraction=(n-start)/(duration-1)
            cel=assets[name].copy();cel.thumbnail((355,321),Image.Resampling.LANCZOS)
            opacity=min(1.,(n-start+1)/3,(start+duration-n)/3)
            cel.putalpha(cel.getchannel('A').point(lambda k:round(k*opacity)))
            filename=f'{n:04}.png';cel.save(target/filename)
            placements[n]=(name,filename,619+round(80*fraction),1456-round(45*sin(fraction*pi)),cel)
    (target/'placement.json').write_text(json.dumps({'fps':24,'frames':[dict(frame=k,asset=a,file=f,x=x,y=y)
                                                      for k,(a,f,x,y,_) in sorted(placements.items())]},indent=2)+'\n')
    return placements,ranges


def film(cues,total):
    front=poster(1);front.save(EXPORT/'poster-1080x1920.jpg',quality=96,subsampling=0)
    poster(2).save(EXPORT/'poster-2160x3840.jpg',quality=94,subsampling=0)
    art,ranges=prepare_cels(cues)
    dark=Image.new('RGB',(W,H),'#211635')
    still=photo('match-11.jpg',(.23,.14,.86,.90),(482,291))
    photo_start=ranges[-1][0]
    command=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','24','-i','-',
      '-an','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p',str(HERE/'picture.mp4')]
    edl=[]
    with subprocess.Popen(command,stdin=subprocess.PIPE) as encoder:
        for _ in range(COVER_FRAMES):encoder.stdin.write(front.tobytes())
        for (start,cam,source_in,crop),end in zip(CUTS,[step[0] for step in CUTS[1:]]+[total],strict=True):
            if crop:
                x0,y0,x1,y1=crop; camera_height=round(W*(y1-y0)/(x1-x0));camera_height-=camera_height%2
                top=336
            else:
                camera_height=608;top=572
            area=[0,top,W,camera_height]
            for i,source in zip(range(start,end),REEL['live_images'](cam,source_in,end-start),strict=True):
                background=Image.blend(STYLE['soft_background'](source),dark,.56)
                valid=source.crop(crop) if crop else source
                background.paste(valid.resize((W,camera_height),Image.Resampling.BICUBIC),(0,top))
                if crop and (crop[2]<1175 or crop[0]>1063):
                    mark=source.crop((1072,87,1165,188)).resize((94,102),Image.Resampling.BILINEAR)
                    background.paste(mark,(962,53))
                draw=ImageDraw.Draw(background)
                label='BUENOS AIRES · 8 JULY' if cam==CITY else 'SÃO PAULO · 9 JULY'
                if i<98 or cam==DAY or 485<=i<579:
                    TITLE(draw,label,511,154,54,CREAM,887)
                for a,b,tag in ((140,192,'0–1'),(280,305,'0–2'),(324,365,'16'),(369,399,'15'),
                                (440,468,'0–5'),(477,526,'1–7'),(575,612,'12 YEARS')):
                    if a<=i<b:
                        if tag in {'0–5','1–7'}: flags(draw,1,(540,64))
                        TITLE(draw,tag,540,236,107,ICE,911)
                        break
                if photo_start<=i<photo_start+11:
                    draw.rectangle((52,1454,543,1754),fill=ICE)
                    background.paste(still,(57,1458))
                    TITLE(draw,'BELO HORIZONTE · 8 JULY',295,1762,39,CREAM,490)
                line=next((v for a,b,v in cues if a<=i/FPS<b),None)
                if line:
                    TITLE(draw,line,540,1355,112 if line in EMPHASIS else 104,ICE if line in EMPHASIS else CREAM,975)
                if i in art:
                    _,_,x,y,cel=art[i];background.paste(cel,(x,y),cel)
                if i>=741: EDITOR['paint_mark'](background,301,391,1736)
                encoder.stdin.write(background.tobytes())
            edl.append(dict(first=start,end=end,camera=cam,source_in=source_in,source_out=round(source_in+(end-start)/FPS,6),crop=crop,area=area))
        encoder.stdin.close();assert encoder.wait()==0
    record=dict(fps=24,frames=total,cuts=edl,cover=[[0,COVER_FRAMES]],generated=ranges,
                authentic_stills=[[photo_start,photo_start+11]])
    (HERE/'119-edl.json').write_text(json.dumps(record,indent=2)+'\n')


def sounds(cues, frames):
    length=round(frames/FPS*RATE)
    t=np.arange(round(.74*RATE))/RATE
    bed=np.zeros((length,2),np.float32)
    rng=np.random.default_rng(119)
    for i,sec in enumerate(np.arange(.20,frames/FPS,.468)):
        start=round(sec*RATE); n=min(len(t),length-start)
        pitch=(55.0,65.41,49.0,58.27)[(i//6)%4]
        wavelet=(np.sin(2*pi*pitch*t)+.18*np.sin(4*pi*pitch*t)+.1*np.sin(8*pi*pitch*t))*np.exp(-7*t)*(1-np.exp(-82*t))
        click=rng.normal(size=len(t))*np.exp(-61*t)
        bed[start:start+n]+=((.042*wavelet+.006*click)[:n,None])*np.array((.87,1.))
    for a,_,line in cues:
        if line not in {'THE REBOUND.','16.','HAD 15.','IT WAS FIVE NIL.','IT ENDED SEVEN ONE.','12 YEARS.'}:continue
        start=round(a*RATE);n=min(len(t),length-start)
        bump=.041*(np.sin(2*pi*(88*t+.73*(1-np.exp(-22*t))))+.3*rng.normal(size=len(t)))*np.exp(-20*t)
        bed[start:start+n]+=bump[:n,None]
    fade=round(.25*RATE);bed[-fade:]*=np.linspace(1.,0.,fade)[:,None]
    audiofile=HERE/'119-score.wav'
    with wave.open(str(audiofile),'wb') as audio:
        audio.setparams((2,2,RATE,0,'NONE','not compressed'));audio.writeframes((32767*np.clip(bed,-1,1)).astype('<i2').tobytes())
    story=json.loads((HERE/'story.json').read_text())
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(HERE/'picture.mp4'),'-i',str(HERE/'119-voice.wav'),'-i',str(audiofile),
      '-filter_complex','[1:a]pan=stereo|c0=c0|c1=c0[v];[v][2:a]amix=inputs=2:normalize=0,loudnorm=I=-14.4:TP=-2.8:LRA=7,aresample=44100[a]',
      '-map','0:v:0','-map','[a]','-c:v','copy','-c:a','aac','-b:a','256k','-ar',str(RATE),'-t',str(frames/FPS),
      '-movflags','+faststart','-metadata',f'title={story["title"]}',str(MASTER)],check=True)


def main():
    timing=json.loads((HERE/'119-voice-timing.json').read_text())
    EDITOR['captions'].__globals__['PHRASES']=GROUPS
    cues=EDITOR['captions'](timing)
    frames=max(CUTS[-1][0]+24,ceil((timing['duration']+1.6)*FPS))
    captions=''.join(f'{i}\n{EDITOR["timecode"](a)} --> {EDITOR["timecode"](b)}\n{line}\n\n'
                     for i,(a,b,line) in enumerate(cues,1))
    MASTER.with_suffix('.srt').write_text(captions)
    film(cues,frames);sounds(cues,frames)


if __name__=='__main__':
    main()
