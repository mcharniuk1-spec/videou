"""Build the three-finishes story around original Real Madrid cameras."""

import json
from math import ceil, pi, sin
from pathlib import Path
import runpy
import subprocess
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
PRODUCTION = HERE.parents[1]
EXPORT, MEDIA = HERE/'export', HERE/'media'
FPS, W, H, RATE = 24, 1080, 1920, 44100
JUNE = 'llegada-rodrygo-june-2019.mp4'
NOV = 'real-madrid-galatasaray-diary.mp4'
CT = runpy.run_path(str(PRODUCTION/'163/render.py'))
EDITOR = runpy.run_path(str(PRODUCTION/'171/martinez-123/render.py'))
TITLE = CT['title']
CREAM, GOLD = '#fff8ed', '#ffcf51'
DEFAULT_CROP = 'crop=1920:890:0:66'
STRIP_CROP = 'crop=1632:756:144:108'
SELFIE_CROP = 'crop=590:528:664:280'
STRIP_SHOTS = {65,450,479,532,561,617}
SELFIE_SHOTS = {10,589}
CAMERA_AREA = [0,500,1080,500]
COVER_FRAMES = 10

# Destination frame, original camera, source time, and visible context.
EDITS = [
 (10,NOV,4.2,'Rodrygo’s original match-day diary greeting'),
 (38,JUNE,67.48,'Rodrygo holds up the club shirt in June'),
 (65,NOV,183.65,'Rodrygo in the November post-match interview'),
 (89,JUNE,117.95,'Throws a presentation ball into the crowd'),
 (114,NOV,14.4,'Crowd waves original Bernabéu flags'),
 (141,NOV,141.65,'Match ball on the Champions League pedestal'),
 (166,NOV,86.86,'Real Madrid prepare to warm up on the same night'),
 (192,NOV,111.18,'Own field-level camera follows warm-ups'),
 (217,NOV,119.24,'Players run through the warm-up'),
 (243,NOV,124.88,'Team moves through a close warm-up shot'),
 (266,NOV,150.8,'Home crowd before kick-off'),
 (293,JUNE,134.58,'Rodrygo taps the ball during his presentation'),
 (320,NOV,154.0,'Flags and scarves in the Bernabéu'),
 (345,NOV,84.75,'Wide club camera on the warm-ups'),
 (371,NOV,107.58,'Different warm-up camera angle'),
 (398,NOV,92.53,'Madrid squad moves across the wide pitch'),
 (423,NOV,12.08,'Fans at close range at the stadium'),
 (450,NOV,175.23,'Fans remain behind the club’s post-match camera'),
 (479,NOV,177.22,'Benzema answers the club camera after the game'),
 (507,NOV,128.73,'Benzema runs past the pitchside warm-up camera'),
 (532,NOV,185.54,'Rodrygo speaks after his hat-trick'),
 (561,NOV,180.95,'Home fans wave the club’s flags'),
 (589,NOV,6.53,'Rodrygo’s own match-day diary close'),
 (617,JUNE,109.75,'Rodrygo walks out from the Bernabéu tunnel during the June presentation'),
]
GROUPS = [
 [('LEFT FOOT.',2),('HEADER.',1),('RIGHT FOOT.',2),('RODRYGO WAS 18.',3)],
 [('FOUR MINUTES IN',3),('AGAINST GALATASARAY,',2),('MARCELO CROSSED.',2),('RODRYGO CUT INSIDE',3),
  ('TWO DEFENDERS',2),('AND FINISHED',2),('WITH HIS LEFT.',3)],
 [('THREE MINUTES LATER,',3),('ANOTHER MARCELO CROSS.',3),('THIS TIME,',2),('HE HEADED IT IN.',4)],
 [('HE HAD TO WAIT',4),('UNTIL STOPPAGE TIME',3),('FOR HIS THIRD.',3),('BENZEMA PLAYED HIM IN.',4),('RIGHT FOOT.',2),('SIX NIL.',2)],
]


def poster(scale):
    canvas=Image.new('RGB',(W*scale,H*scale),'#222441')
    draw=ImageDraw.Draw(canvas)
    draw.polygon(((0,0),(W*scale,0),(W*scale,1280*scale),(0,1595*scale)),fill='#4c213d')
    for x in range(-490,1220,37):
        draw.line((x*scale,0,(x+710)*scale,1920*scale),fill='#6f4260' if x%2 else '#292652',width=2*scale)
    tiles=[('rodrygo.jpg',(903,0,1833,783),40,260,1000,832),('marcelo.jpg',(200,62,1150,646),40,1112,490,300),
           ('benzema.jpg',(440,52,1390,637),550,1112,490,300)]
    for path,box,x,y,w,h in tiles:
        draw.rectangle((x*scale,y*scale,(x+w)*scale,(y+h)*scale),fill=GOLD)
        with Image.open(MEDIA/path) as source:
            img=source.crop(box) if box else source
            panel=ImageOps.fit(img.convert('RGB'),((w-10)*scale,(h-10)*scale),Image.Resampling.LANCZOS)
            canvas.paste(panel,((x+5)*scale,(y+5)*scale))
    TITLE(draw,'MADRID 6–0 GALATASARAY',540*scale,121*scale,66*scale,CREAM,996*scale)
    TITLE(draw,'6 NOVEMBER 2019',540*scale,186*scale,44*scale,GOLD,990*scale)
    TITLE(draw,'RODRYGO · MADRID 2019',540*scale,1035*scale,61*scale,CREAM,962*scale)
    TITLE(draw,'MARCELO',284*scale,1374*scale,56*scale,CREAM,450*scale)
    TITLE(draw,'BENZEMA',793*scale,1374*scale,56*scale,CREAM,450*scale)
    TITLE(draw,'LEFT. HEAD. RIGHT.',540*scale,1519*scale,116*scale,GOLD,983*scale)
    TITLE(draw,'A PERFECT HAT-TRICK AT 18',540*scale,1645*scale,79*scale,CREAM,986*scale)
    EDITOR['paint_mark'](canvas,307*scale,386*scale,1768*scale)
    return canvas


def photos():
    for source,time,name in ((JUNE,68.2,'rodrygo'),('marcelo-benzema-december.mp4',48.2,'marcelo'),
                             ('marcelo-benzema-december.mp4',18.3,'benzema')):
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(time),'-i',str(MEDIA/source),'-frames:v','1',
                        '-q:v','2',str(MEDIA/f'{name}.jpg')],check=True)


def art(cues):
    folder=MEDIA/'illustration-frames';folder.mkdir(exist_ok=True)
    with Image.open(MEDIA/'three-finishes-atlas.png') as image:
        sheet=image.convert('RGBA')
    w,h=sheet.size
    regions={'left':(0,0,round(w*.338),h),'header':(round(w*.342),0,round(w*.643),h),
             'right':(round(w*.646),0,w,round(h*.852)), 'ball':(round(w*.836),round(h*.849),round(w*.927),h)}
    sprites={}
    for name,box in regions.items():
        sprite=sheet.crop(box)
        sprite=sprite.crop(sprite.getchannel('A').getbbox())
        if name=='left':
            sprite=ImageOps.mirror(sprite)
        sprite.save(MEDIA/f'{name}-cutout.png')
        sprites[name]=sprite
    placements={}
    for pose, phrase in (('left','WITH HIS LEFT.'),('header','HE HEADED IT IN.'),('right','RIGHT FOOT.')):
        start=round(FPS*next(a for a,_,line in reversed(cues) if line==phrase))
        for n in range(start,start+15):
            fraction=(n-start)/15
            image=sprites[pose].copy()
            image.thumbnail((380,335),Image.Resampling.LANCZOS)
            gain=min(1.,(n-start+1)/3,(start+15-n)/4)
            image.putalpha(image.getchannel('A').point(lambda alpha:round(alpha*gain)))
            file=f'{n:04}.png'; image.save(folder/file)
            x=(W-image.width)//2+round(43*(fraction-.5));y=1337-round(36*sin(pi*fraction))
            placements[n]=(pose,file,x,y,image)
    (folder/'placement.json').write_text(json.dumps({'fps':24,'placement':[dict(frame=k,pose=pose,file=file,x=x,y=y)
        for k,(pose,file,x,y,_) in placements.items()]},indent=2)+'\n')
    return placements


def camera(source,start,count,filters,height):
    native=subprocess.Popen(['ffmpeg','-v','error','-ss',str(start),'-i',str(MEDIA/source),'-an','-vf',
        filters,'-frames:v',str(count),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    stride=W*height*3
    for _ in range(count):
        blob=native.stdout.read(stride)
        if len(blob)!=stride:
            raise ValueError(f'Native camera ends at {start}: {source}')
        yield Image.frombytes('RGB',(W,height),blob)
    native.stdout.close(); assert native.wait()==0


def picture(cues,total):
    photos()
    opening=poster(1); opening.save(EXPORT/'poster-1080x1920.jpg',quality=96,subsampling=0)
    poster(2).save(EXPORT/'poster-2160x3840.jpg',quality=95,subsampling=0)
    placement=art(cues)
    dark=Image.new('RGB',(W,H),'#1c1c38')
    encoder=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','24','-i','-',
      '-c:v','libx264','-preset','veryfast','-crf','17','-threads','5','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709',
      '-color_trc','bt709',str(HERE/'picture.mp4')],stdin=subprocess.PIPE)
    raw=opening.tobytes()
    for _ in range(COVER_FRAMES):
        encoder.stdin.write(raw)
    proof=[]
    for (first,source,start,context),end in zip(EDITS,[row[0] for row in EDITS[1:]]+[total],strict=True):
        is_selfie=first in SELFIE_SHOTS
        crop=SELFIE_CROP if is_selfie else STRIP_CROP if first in STRIP_SHOTS else DEFAULT_CROP
        area=[0,295,W,966] if is_selfie else CAMERA_AREA
        _,video_top,_,height=area
        filters=f'fps=24,{crop},scale=1080:{height}:flags=lanczos'
        for n,actual in zip(range(first,end),camera(source,start,end-first,filters,height),strict=True):
            output=Image.blend(CT['soft_background'](actual),dark,.38)
            output.paste(actual,(0,video_top))
            draw=ImageDraw.Draw(output)
            if source==JUNE:
                TITLE(draw,'MADRID PRESENTATION · JUN 2019',540,video_top-55,46,CREAM,980)
            elif n<165 or n>=479:
                TITLE(draw,'MATCHDAY · 6 NOV 2019',540,video_top-55,47,CREAM,980)
            metric=next((line for a,b,line in ((116,244,'4′'),(305,419,'7′'),(525,584,'90+2′'),(587,total,'6–0'))
                         if a<=n<b),None)
            if metric:
                TITLE(draw,metric,540,129 if is_selfie else 236,146 if is_selfie else 163,GOLD,910)
            title=next((line for a,b,line in cues if a<=n/FPS<b),None)
            if title:
                emph=title in {'LEFT FOOT.','HEADER.','RIGHT FOOT.','RODRYGO WAS 18.','WITH HIS LEFT.','HE HEADED IT IN.','SIX NIL.'}
                TITLE(draw,title,540,1360 if is_selfie else 1198,122 if emph else 104,GOLD if emph else CREAM,948)
            if n in placement:
                _,_,x,y,sprite=placement[n]
                output.paste(sprite,(x,y),sprite)
            if n>=603:
                EDITOR['paint_mark'](output,299,390,1730)
            encoder.stdin.write(output.tobytes())
        proof.append(dict(first=first,end=end,camera=source,source_in=start,source_out=round(start+(end-first)/FPS,6),context=context,filter=filters,area=area))
    encoder.stdin.close();assert encoder.wait()==0
    ranges=[]
    for frame in sorted(placement):
        if not ranges or frame!=ranges[-1][1]:
            ranges.append([frame,frame+1])
        else:
            ranges[-1][1]+=1
    (HERE/'126-edl.json').write_text(json.dumps(dict(fps=24,frames=total,camera_area=CAMERA_AREA,
        cuts=proof,cover=[0,COVER_FRAMES],generated=ranges),indent=2)+'\n')


def sound(cues,total):
    seconds=total/FPS
    bed=np.zeros((round(RATE*seconds),2),np.float32)
    rng=np.random.default_rng(126)
    t=np.arange(round(.60*RATE))/RATE
    for i,at in enumerate(np.arange(.20,seconds,.43)):
        first=round(at*RATE); count=min(len(t),len(bed)-first)
        pitch=(52,61.74,46.25,69.3)[(i//6)%4]
        pulse=.037*(np.sin(2*pi*pitch*t)+.18*np.sin(8*pi*pitch*t))*np.exp(-7*t)*(1-np.exp(-84*t))
        snare=.008*rng.normal(size=len(t))*np.exp(-62*t)
        bed[first:first+count]+=((pulse+snare)[:count,None])*np.array((.87,1.))
    for at,_,line in cues:
        if line not in {'LEFT FOOT.','HEADER.','RIGHT FOOT.','WITH HIS LEFT.','HE HEADED IT IN.','SIX NIL.'}:
            continue
        start=round(at*RATE); count=min(len(t),len(bed)-start)
        note=.043*(np.sin(2*pi*(88*t+.66*(1-np.exp(-26*t))))+.50*rng.normal(size=len(t)))*np.exp(-25*t)
        bed[start:start+count]+=note[:count,None]
    fade=round(.25*RATE);bed[-fade:]*=np.linspace(1.,0.,fade)[:,None]
    file=HERE/'126-score.wav'
    with wave.open(str(file),'wb') as audio:
        audio.setparams((2,2,RATE,0,'NONE','not compressed'))
        audio.writeframes((32767*np.clip(bed,-1,1)).astype('<i2').tobytes())
    story=json.loads((HERE/'story.json').read_text())
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(HERE/'picture.mp4'),'-i',str(HERE/'126-voice.wav'),'-i',str(file),
      '-filter_complex','[1:a]pan=stereo|c0=c0|c1=c0[v];[v][2:a]amix=inputs=2:normalize=0,loudnorm=I=-14.4:TP=-1.7:LRA=7,aresample=44100[a]',
      '-map','0:v:0','-map','[a]','-c:v','copy','-c:a','aac','-b:a','256k','-ar',str(RATE),'-t',str(seconds),'-movflags','+faststart',
      '-metadata',f'title={story["title"]}',str(EXPORT/'126-rodrygo-perfect-hat-trick.mp4')],check=True)


def main():
    timings=json.loads((HERE/'126-voice-timing.json').read_text())
    EDITOR['captions'].__globals__['PHRASES']=GROUPS
    cues=EDITOR['captions'](timings)
    total=ceil((timings['duration']+1.6)*FPS)
    assert total>EDITS[-1][0]
    (EXPORT/'126-rodrygo-perfect-hat-trick.srt').write_text(''.join(f'{index}\n{EDITOR["timecode"](a)} --> {EDITOR["timecode"](b)}\n{line}\n\n'
        for index,(a,b,line) in enumerate(cues,1)))
    picture(cues,total);sound(cues,total)


if __name__=='__main__':
    main()
