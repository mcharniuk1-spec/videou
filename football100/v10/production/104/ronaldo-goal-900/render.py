"""Render Ronaldo's 900th goal story with the real pre-match voice and stadium context."""

import json
from math import ceil, pi
from pathlib import Path
import runpy
import subprocess as sp
import wave

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageOps


HERE=Path(__file__).resolve().parent
PRODUCTION=HERE.parents[1]
EXPORT, MEDIA, ART=(HERE/part for part in ('export','media','art'))
MASTER=EXPORT/'104-ronaldo-goal-900.mp4'
FPS, W, H, RATE=24,1080,1920,44100
PRESS, LUZ='_ydQ7fvj5us','luz-true-moments'
PALE, GOLD, RED='#fffae8','#ffd779','#ff624e'
COMMON=runpy.run_path(str(PRODUCTION/'103/romero-two-saves/render.py'))
STYLE, EDITOR, TITLE, live_images=(COMMON[name] for name in ('STYLE','EDITOR','TITLE','live_images'))
live_images.__globals__['MEDIA']=MEDIA
COVER, QUOTE, QUOTE_LENGTH, QUOTE_IN=10,209,55,45.22
CUTS=[
    (10,PRESS,2.4,(502,10,992,566)), (36,LUZ,.36,(77,46,977,703)), (64,PRESS,5.15,(468,8,965,659)),
    (94,PRESS,8.43,(370,12,1000,716)), (122,LUZ,2.1,(294,111,1184,704)), (150,PRESS,11.0,(514,14,1000,668)),
    (177,PRESS,15.35,(408,12,1035,715)), (QUOTE,PRESS,QUOTE_IN,(442,4,963,566)),
    (235,PRESS,QUOTE_IN+26/24,(511,7,928,565)), (264,LUZ,3.8,(26,95,856,712)),
    (288,PRESS,18.55,(376,7,998,712)), (315,LUZ,5.15,(410,106,1273,715)), (340,PRESS,21.05,(439,8,986,692)),
    (368,PRESS,23.5,(484,5,985,678)), (394,LUZ,6.6,(62,94,948,702)), (422,PRESS,26.45,(388,11,1018,707)),
    (449,PRESS,31.25,(498,11,975,674)), (475,LUZ,8.22,(290,101,1186,710)), (505,PRESS,35.65,(445,8,1020,716)),
    (532,PRESS,38.2,(486,7,977,670)), (556,LUZ,10.05,(359,85,1256,712)), (582,PRESS,42.15,(438,9,995,716)),
    (606,PRESS,48.32,(542,4,995,568)), (635,LUZ,11.85,(79,64,938,700)), (659,PRESS,16.9,(412,10,973,707)),
]
GROUPS=[
    [('5 GAMES.',2),('NO GOALS.',2),('RONALDO’S EUROS',2),('ENDED ON PENALTIES.',3)],
    [('BEFORE THE CROATIA GAME,',4),('HE TOOK',2),('A QUESTION ABOUT IT.',4)],
    [('3 DAYS LATER.',3),('NUNO MENDES',2),('CROSSED FROM THE LEFT.',4),('ONE TOUCH,',2),('AND RONALDO',2),('WENT DOWN',2),('ON HIS KNEES.',3)],
    [('GOAL 900.',3),('AT AGE 39.',3),('PORTUGAL BEAT CROATIA',3),('2–1.',2)],
    [('WHICH RONALDO GOAL',3),('WOULD YOU PUT',3),('ABOVE THIS ONE?',3)],
]
EMPHASIS={'5 GAMES.','NO GOALS.','ENDED ON PENALTIES.','FOR ME, IT WASN’T A FAILURE.','3 DAYS LATER.','NUNO MENDES',
          'ONE TOUCH,','ON HIS KNEES.','GOAL 900.','AT AGE 39.','2–1.','ABOVE THIS ONE?'}


def flags(draw,x,y,scale):
    for dx,colour in [(0,'#2d6c3e'),(50,'#c7363a')]:
        draw.rectangle(((x+dx)*scale,y*scale,(x+dx+50)*scale,(y+59)*scale),fill=colour)
    draw.ellipse(((x+34)*scale,(y+14)*scale,(x+67)*scale,(y+46)*scale),outline='#efca58',width=3*scale)
    draw.rounded_rectangle(((x+45)*scale,(y+21)*scale,(x+57)*scale,(y+39)*scale),radius=3*scale,fill=PALE)
    for i,colour in enumerate(('#d9383d','#f7f5eb','#2d4d8c')):
        draw.rectangle(((x+136)*scale,(y+i*20)*scale,(x+235)*scale,(y+i*20+20)*scale),fill=colour)
    for row in range(5):
        for col in range(5):
            sx,sy=x+170+col*6,y+16+row*6
            draw.rectangle((sx*scale,sy*scale,(sx+6)*scale,(sy+6)*scale),fill=['#e4373f','#fff8e6'][(row+col)%2])


def make_poster(sheet,scale):
    backdrop=ImageOps.fit(sheet.crop((4,4,469,1020)).convert('RGB'),(W*scale,H*scale),Image.Resampling.LANCZOS)
    result=Image.blend(backdrop,Image.new('RGB',backdrop.size,'#221b1d'),.35)
    draw=ImageDraw.Draw(result)
    draw.rectangle((0,0,W*scale,199*scale),fill='#241c23')
    flags(draw,422,21,scale)
    TITLE(draw,'PORTUGAL V CROATIA · 5 SEP 2024',540*scale,142*scale,62*scale,PALE,976*scale)
    pose=[('ronaldo-press-2sep.jpg',(576,34,1367,920),34,237,626,890,GOLD,'CRISTIANO RONALDO','2 SEP 2024'),
          ('nuno-239.jpg',(223,87,775,1025),678,385,365,605,RED,'NUNO MENDES','MAR 2026')]
    for file,crop,x,y,w,h,tint,name,date in pose:
        with Image.open(MEDIA/file) as original:
            photo=ImageOps.fit(original.crop(crop).convert('RGB'),((w-10)*scale,(h-71)*scale),Image.Resampling.LANCZOS)
        draw.rectangle((x*scale,y*scale,(x+w)*scale,(y+h)*scale),fill=tint)
        result.paste(photo,((x+5)*scale,(y+5)*scale))
        draw.rectangle(((x+5)*scale,(y+h-66)*scale,(x+w-5)*scale,(y+h-5)*scale),fill='#261d23')
        TITLE(draw,name,(x+w/2)*scale,(y+h-47)*scale,49*scale,PALE,(w-28)*scale)
        TITLE(draw,date,(x+w/2)*scale,(y+h-20)*scale,27*scale,tint,(w-28)*scale)
    TITLE(draw,'ZERO AT THE EUROS.',540*scale,1254*scale,95*scale,PALE,986*scale)
    TITLE(draw,'GOAL 900.',540*scale,1486*scale,204*scale,GOLD,989*scale)
    EDITOR['paint_mark'](result,334*scale,374*scale,1735*scale)
    return result


def art_frames(sheet,cues):
    sequences=ART/'cel-sequence'; sequences.mkdir(exist_ok=True)
    shapes={
      'ronaldo':[(482,270),(539,199),(551,145),(568,78),(606,39),(664,40),(689,73),(678,157),(740,178),(832,239),
                 (913,332),(919,399),(885,413),(851,369),(765,340),(780,417),(845,469),(908,490),(951,530),(900,604),
                 (866,639),(866,584),(805,562),(734,541),(715,645),(742,746),(795,889),(786,936),(702,938),(701,890),
                 (661,839),(620,760),(597,694),(560,620),(547,540),(567,435),(531,383),(496,370),(478,330)],
      'mendes':[(1036,179),(1111,187),(1190,193),(1247,164),(1244,103),(1281,67),(1333,72),(1365,119),(1361,186),
                (1430,271),(1428,357),(1494,494),(1527,568),(1518,614),(1482,609),(1454,552),(1418,484),(1378,409),
                (1337,489),(1338,576),(1366,668),(1383,768),(1395,848),(1399,912),(1365,928),(1323,901),(1313,828),
                (1270,745),(1244,680),(1224,645),(1182,707),(1110,829),(1056,862),(1031,841),(1052,767),(1081,724),
                (1118,633),(1125,556),(1088,568),(1058,540),(1069,501),(1120,470),(1150,480),(1149,409),(1178,320),
                (1166,252),(1114,235),(1066,230),(1031,207)],
      'ball':[(1421,850),(1451,820),(1494,817),(1520,839),(1531,879),(1518,910),(1488,930),(1444,929),(1419,903),(1411,879)],
    }
    sprites={}
    for name,points in shapes.items():
        alpha=Image.new('L',sheet.size);ImageDraw.Draw(alpha).polygon(points,fill=255)
        visible=sheet.copy();visible.putalpha(ImageChops.multiply(alpha,visible.getchannel('A')))
        sprites[name]=visible.crop(alpha.getbbox());sprites[name].save(ART/f'{name}-cutout.png')
    effects,intervals={},[]
    for person,word,count in [('mendes','CROSSED FROM THE LEFT.',19),('ronaldo','ONE TOUCH,',22)]:
        start=round(FPS*next(a for a,_,line in cues if line==word));intervals.append([start,start+count])
        for i in range(count):
            small=sprites[person].copy();small.thumbnail((320,340),Image.Resampling.LANCZOS)
            cel=Image.new('RGBA',(448,370));cel.alpha_composite(small,(8+round(i*1.65),19))
            ball=sprites['ball'].resize((67,67),Image.Resampling.LANCZOS)
            cel.alpha_composite(ball,(279+round(i*3.1),242-round(i*2.7)))
            opacity=min(1.,(i+1)/3,(count-i)/3)
            cel.putalpha(cel.getchannel('A').point(lambda alpha:round(opacity*alpha)))
            name=f'{start+i:04}.png';cel.save(sequences/name);effects[start+i]=(cel,name)
    (sequences/'placement.json').write_text(json.dumps({'fps':FPS,'frames':[
       {'frame':n,'file':path,'x':555,'y':1444} for n,(_,path) in effects.items()]},indent=2)+'\n')
    return effects,intervals


def picture(cues,frames):
    with Image.open(ART/'ronaldo-goal-900-comic-atlas.png') as source:
        sheet=source.convert('RGBA')
    poster=make_poster(sheet,1);poster.save(EXPORT/'poster-1080x1920.jpg',quality=96,subsampling=0)
    make_poster(sheet,2).save(EXPORT/'poster-2160x3840.jpg',quality=95,subsampling=0)
    art,ranges=art_frames(sheet,cues)
    captions={i:text for a,b,text in cues for i in range(ceil(a*FPS),ceil(b*FPS))}
    keyphrases={'NO GOALS.':'0', 'FOR ME, IT WASN’T A FAILURE.':'2 SEP 2024', 'GOAL 900.':'900', 'AT AGE 39.':'39', '2–1.':'2–1'}
    dark=Image.new('RGB',(W,H),'#291e20');audit=[]
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','24','-i','-',
         '-an','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p',str(HERE/'picture.mp4')]
    with sp.Popen(cmd,stdin=sp.PIPE) as encoder:
        for _ in range(COVER): encoder.stdin.write(poster.tobytes())
        for (start,cam,source_at,crop),end in zip(CUTS,[cut[0] for cut in CUTS[1:]]+[frames],strict=True):
            ratio=(crop[2]-crop[0])/(crop[3]-crop[1]); w=min(W,round(ratio*1074))//2*2
            h=round(w/ratio)//2*2;x=(W-w)//2;y=285
            for i,source in zip(range(start,end),live_images(cam,source_at,end-start),strict=True):
                active=source.crop(crop)
                image=Image.blend(STYLE['soft_background'](active),dark,.69)
                image.paste(active.resize((w,h),Image.Resampling.BICUBIC),(x,y))
                draw=ImageDraw.Draw(image)
                if cam==LUZ:
                    TITLE(draw,'ESTÁDIO DA LUZ · 2025',540,145,54,PALE,953)
                if i in captions:
                    text=captions[i];marker=keyphrases.get(text)
                    if marker:
                        if marker=='2–1': flags(draw,422,90,1)
                        TITLE(draw,marker,540,216,104 if marker!='2 SEP 2024' else 56,GOLD,960)
                    TITLE(draw,text,540,1380,105 if text in EMPHASIS else 98,GOLD if text in EMPHASIS else PALE,978)
                if i in art:
                    cel,_=art[i];image.paste(cel,(555,1444),cel)
                if i>=frames-40:EDITOR['paint_mark'](image,307,379,1730)
                encoder.stdin.write(image.tobytes())
            audit.append(dict(first=start,end=end,camera=cam,source_in=round(source_at,9),source_out=round(source_at+(end-start)/FPS,9),crop=crop,area=[x,y,w,h]))
        encoder.stdin.close();assert encoder.wait()==0
    edit=dict(fps=FPS,frames=frames,cuts=audit,cover=[[0,COVER]],generated=ranges,
              original_quote=dict(first=QUOTE,end=QUOTE+QUOTE_LENGTH,source=PRESS,source_in=QUOTE_IN))
    (HERE/'104-edl.json').write_text(json.dumps(edit,indent=2)+'\n')


def sound(cues,frames):
    quote_at=QUOTE/FPS;quote_duration=QUOTE_LENGTH/FPS;total=frames/FPS
    pulse=np.arange(round(.57*RATE))/RATE;bed=np.zeros((round(total*RATE),2),np.float32);rng=np.random.default_rng(900)
    for n,at in enumerate(np.arange(.20,total,.458)):
        start=round(at*RATE);length=min(len(pulse),len(bed)-start)
        bass=(61.74,46.25,69.3,55)[(n//6)%4]
        wavelet=np.sin(2*pi*bass*pulse)*np.exp(-7*pulse)+.6*np.sin(2*pi*(45*pulse+1.1*(1-np.exp(-12*pulse))))*np.exp(-15*pulse)
        bed[start:start+length]+=((.05*wavelet+.007*rng.normal(size=len(pulse))*np.exp(-44*pulse))[:length,None])*np.array((.91,1.))
    for start,_,text in cues:
        if text in {'NO GOALS.','CROSSED FROM THE LEFT.','ONE TOUCH,','GOAL 900.','2–1.'}:
            n=round(start*RATE);length=min(len(pulse),len(bed)-n)
            effect=.045*(np.sin(2*pi*(70*pulse+2.01*(1-np.exp(-19*pulse))))+.28*rng.normal(size=len(pulse)))*np.exp(-22*pulse)
            bed[n:n+length]+=effect[:length,None]
    bed[round(quote_at*RATE):round((quote_at+quote_duration)*RATE)]*=.23
    fade=round(.25*RATE);bed[-fade:]*=np.linspace(1.,0.,fade)[:,None]
    score=HERE/'104-score.wav'
    with wave.open(str(score),'wb') as audio:
        audio.setparams((2,2,RATE,0,'NONE','not compressed'));audio.writeframes((32767*np.clip(bed,-1,1)).astype('<i2').tobytes())
    spoken=(f'[1:a]asplit[v1][v2];[v1]atrim=end={quote_at},asetpts=PTS-STARTPTS[before];'
            f'[v2]atrim=start={quote_at},asetpts=PTS-STARTPTS[after];'
            f'[2:a]atrim=start={QUOTE_IN}:duration={quote_duration},asetpts=PTS-STARTPTS,aresample=44100,'
            'aformat=channel_layouts=mono,highpass=f=115,volume=2.1[original];'
            '[before][original][after]concat=n=3:v=0:a=1,pan=stereo|c0=c0|c1=c0[voice];'
            '[voice][3:a]amix=inputs=2:normalize=0,loudnorm=I=-14.4:TP=-2.6:LRA=7,aresample=44100[a]')
    title=json.loads((HERE/'story.json').read_text())['title']
    sp.run(['ffmpeg','-v','error','-y','-i',str(HERE/'picture.mp4'),'-i',str(HERE/'104-voice.wav'),'-i',str(MEDIA/f'{PRESS}.mp4'),'-i',str(score),
        '-filter_complex',spoken,'-map','0:v:0','-map','[a]','-c:v','copy','-c:a','aac','-b:a','256k','-ar',str(RATE),
        '-t',str(total),'-movflags','+faststart','-metadata',f'title={title}',str(MASTER)],check=True)


def main():
    timing=json.loads((HERE/'104-voice-timing.json').read_text());EDITOR['captions'].__globals__['PHRASES']=GROUPS
    split=QUOTE/FPS;duration=QUOTE_LENGTH/FPS
    cues=[(a,b,text) if b<=split else (a+duration,b+duration,text) for a,b,text in EDITOR['captions'](timing)]
    cues.append((split+.07,split+duration-.07,'FOR ME, IT WASN’T A FAILURE.'));cues.sort()
    frames=max(CUTS[-1][0]+24,ceil((timing['duration']+duration+1.7)*FPS))
    MASTER.with_suffix('.srt').write_text(''.join(f'{i}\n{EDITOR["timecode"](a)} --> {EDITOR["timecode"](b)}\n{line}\n\n'
                                                for i,(a,b,line) in enumerate(cues,1)))
    picture(cues,frames);sound(cues,frames)


if __name__=='__main__':
    main()
