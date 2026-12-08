#!/usr/bin/env python3
"""Build episode 117 from Real Madrid’s original club cameras."""

from bisect import bisect_right
from functools import lru_cache
import json
from pathlib import Path
import runpy
import subprocess as sp
import tempfile

from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parent
PRODUCTION = ROOT.parents[1]
BASE = runpy.run_path(str(PRODUCTION / '178/render.py'))
EDITOR = runpy.run_path(str(PRODUCTION / '151/wwc2023-carmona/render.py'))
line, stamp = (BASE[k] for k in ('line', 'stamp'))
open_image = EDITOR['open_image']
backdrop = BASE['backdrop']
BRAND = PRODUCTION.parents[1] / 'brand/portrait/aboutfootball_corner_badge.png'
MEDIA, ART = ROOT / 'media', ROOT / 'art'
SOURCES = {'training':MEDIA/'LPDjS8fs9H0.mp4', 'unveiling':MEDIA/'9xt17i6APTY.mp4',
           'interview':MEDIA/'BBWIPL66Fpc.mp4'}
QUOTE_AUDIO=MEDIA/'9xt17i6APTY-audio.m4a'
QUOTE_SOURCE_START,QUOTE_SOURCE_END,QUOTE_FRAMES=58.34,60.055,48
QUOTE_CAPTIONS=[(2,14,"TODAY,","TODAY"),(14,30,"I'M ONE","I’M ONE"),(30,43,"OF YOU.","OF YOU")]
PHOTO_START,PHOTO_END=551,567
FILTER = 'fps=24,scale=1080:608:flags=lanczos'
STORY = json.loads((ROOT / 'story.json').read_text())
W, H, FPS, TOTAL = 1080, 1920, 24, 750
ART_START, ART_END = 499, 536
OVERLAYS = [('cover',0,14),('comic accent',ART_START,ART_END),('photo',PHOTO_START,PHOTO_END)]
WHITE, GOLD = (252,249,242), (217,246,112)
P = Image.Resampling.LANCZOS
WIDE_WINDOW = (0,400,W,608)
SOURCE_MARK = (950,15,1066,133)
MARK_POSITION = (950,4)



def cuts():
    windows = [
        (0,32,'unveiling',127.04,'Courtois carries a ball onto the Bernabéu pitch at his unveiling'),
        (32,51,'unveiling',128.46,'The new goalkeeper waves to the fans on the pitch'),
        (51,81,'interview',39.82,'Courtois speaks on the day of his move to Real Madrid'),
        (81,114,'unveiling',86.63,'Dark tunnel as the new player approaches the pitch'),
        (114,143,'unveiling',12.46,'Courtois and Florentino Pérez by the trophy display'),
        (143,176,'unveiling',80.45,'Courtois waits in his dark goalkeeping kit'),
        (176,210,'unveiling',84.50,'Close-up of the goalkeeper gloves and ball in the tunnel'),
        (210,242,'interview',55.63,'A close angle on Courtois during his introduction interview'),
        (242,276,'unveiling',14.62,'Courtois and Pérez hold up the club shirt in the trophy room'),
        (276,311,'unveiling',5.81,'Courtois sits for the official signing'),
        (311,348,'unveiling',8.52,'Both sign the contract in front of the club-owned camera'),
        (348,380,'unveiling',17.83,'A close up of the shirt presented by Pérez and Courtois'),
        (380,414,'interview',164.72,'Courtois discusses what it takes to win trophies'),
        (414,445,'training',24.13,'The Madrid goalkeepers start the 2020 session at Valdebebas'),
        (445,472,'training',40.98,'The camera frames a goalkeeper in front of the net'),
        (472,499,'training',76.22,'The goalkeeper moves quickly through the marked drill'),
        (499,536,'training',92.45,'Native pitch-level footage of a goalkeeper diving in practice'),
        (536,560,'training',104.62,'Wide low camera on the club’s goalkeeper drill'),
        (560,592,'unveiling',149.48,'Courtois waves with the ball in front of Bernabéu fans'),
        (592,623,'unveiling',100.10,'The new Madrid goalkeeper emerges from the stadium tunnel'),
        (623,652,'interview',270.24,'Courtois speaks close to the camera in the trophy room'),
        (652,685,'unveiling',140.43,'Courtois signals to the home crowd in full goalkeeping gear'),
        (685,716,'unveiling',171.22,'Courtois walks towards the goal at his unveiling'),
        (716,TOTAL,'unveiling',129.32,'Close sunlit face of Courtois after greeting the Bernabéu'),
    ]
    close_views = {
        0: ((286,12,840,577),232),
        32: ((274,0,810,557),220),
        51: ((71,0,557,478),230),
        81: ((300,28,917,595),240),
        114: ((360,0,954,594),246),
        143: ((259,0,795,587),224),
        176: ((262,13,824,603),244),
        210: ((64,0,543,480),232),
        242: ((261,8,891,599),239),
        276: ((274,0,953,608),244),
        311: ((163,0,911,598),246),
        348: ((242,10,887,597),244),
        380: ((86,2,572,483),232),
        414: ((310,0,891,599),235),
        445: ((171,19,883,608),252),
        472: ((294,0,955,602),243),
        499: ((287,0,949,608),233),
        560: ((263,0,913,607),244),
        592: ((287,0,880,580),219),
        623: ((55,0,561,488),220),
        652: ((285,0,907,583),224),
        685: ((178,0,900,599),253),
        716: ((260,0,811,580),220),
    }
    result=[]
    for first,end,owner,start,scene in windows:
        shot=dict(first=first,end=end,camera=owner,source_in=start,
                  source_out=round(start+(end-first)/FPS,6),scene=scene)
        if first in close_views:
            crop,top=close_views[first]
            x0,y0,x1,y1=crop
            height=4*round(W*(y1-y0)/(x1-x0)/4)
            shot.update(native_crop=crop, picture_window=(0,top,W,height),
                        original_mark_box=SOURCE_MARK, original_mark_position=MARK_POSITION)
        else:
            shot.update(native_crop=(0,0,W,608),picture_window=WIDE_WINDOW)
        result.append(shot)
    return result


def camera(shot):
    return sp.Popen(['ffmpeg','-hide_banner','-v','error','-threads','3','-ss',str(shot['source_in']),
                     '-i',str(SOURCES[shot['camera']]),'-vf',FILTER,'-map','0:v:0','-an','-frames:v',
                     str(shot['end']-shot['first']),'-pix_fmt','rgb24','-f','rawvideo','-'], stdout=sp.PIPE)


@lru_cache(maxsize=1)
def figures():
    atlas=open_image(ART/'football-atlas.png').convert('RGBA')
    boxes=((0,.02,.664,.481),(.701,0,.866,.553),(.025,.573,.181,.813),(.2,.569,.427,.84),
           (.051,.84,.414,.999),(.489,.549,.999,.999))
    transfer=[max(0,min(255,round((x-46)*255/204))) for x in range(256)]
    result=[]
    for box in boxes:
        piece=atlas.crop(tuple(round(x*s) for x,s in zip(box,atlas.size*2)))
        alpha=piece.getchannel('A').point(transfer)
        piece.putalpha(alpha)
        result.append(piece.crop(alpha.getbbox()))
    return result


def poster(scale):
    image=Image.new('RGB',(W*scale,H*scale),(12,17,34))
    draw=ImageDraw.Draw(image)

    def px(*v):
        return tuple(x*scale for x in v)

    for y in range(0,H,8):
        q=y/H
        draw.rectangle(px(0,y,W,y+8),fill=(round(7+7*q),round(17+15*q),round(33+25*q)))
    tunnel=figures()[5].resize(px(1080,528),P)
    image.paste(tunnel,px(0,1223),tunnel)
    first=open_image(ROOT/'qa/courtois-2018-portrait.jpg').convert('RGB')
    city=open_image(MEDIA/'archimadrid-lmillan-2022-19.jpg').convert('RGB')
    cells=((first.crop((350,60,1470,1060)),30,585,.53),(city.crop((2940,0,5940,3550)),624,428,.34))
    for frame,x,w,center in cells:
        photo=ImageOps.fit(frame,px(w,682),method=P,centering=(center,.30))
        image.paste(photo,px(x,481))
        draw.rectangle(px(x-2,479,x+w+2,1165),outline=GOLD,width=2*scale)
    mark=first.crop((1689,22,1901,235)).resize(px(93,93),P)
    image.paste(mark,px(516,485))
    badge=open_image(BRAND).convert('RGBA'); badge.thumbnail(px(247,66),P)
    image.paste(badge,px(51,78),badge)
    line(draw,53*scale,249*scale,'THEY BEAT HIM.',132*scale,WHITE,970*scale,9*scale,'lm')
    line(draw,54*scale,387*scale,'THEN THEY SIGNED HIM.',102*scale,GOLD,981*scale,8*scale,'lm')
    line(draw,47*scale,1128*scale,'COURTOIS · MADRID 2018',38*scale,WHITE,549*scale,5*scale,'lm',False)
    line(draw,632*scale,1128*scale,'HOMECOMING · 2022',35*scale,WHITE,405*scale,5*scale,'lm',False)
    gloves=figures()[3].copy(); gloves.thumbnail(px(285,270),P)
    image.paste(gloves,px(742,1314),gloves)
    line(draw,92*scale,1376*scale,'9',244*scale,GOLD,412*scale,12*scale,'lm')
    line(draw,264*scale,1407*scale,'SAVES',115*scale,WHITE,428*scale,10*scale,'lm')
    line(draw,93*scale,1587*scale,'MADRID 1–0 LIVERPOOL',65*scale,WHITE,889*scale,7*scale,'lm')
    line(draw,540*scale,1793*scale,'2022 CHAMPIONS LEAGUE FINAL',77*scale,GOLD,963*scale,8*scale)
    return image


def styled_caption(voice):
    words=[w for beat in voice['beats'] for w in beat['words']]
    joins=('REAL MADRID','THIBAUT COURTOIS','CHAMPIONS LEAGUE FINAL','FOUR YEARS LATER','THEY HANDED HIM',
           'THE GLOVES',"HE'D PLAYED FOR",'THAT NIGHT','IN LISBON','IN TWENTY EIGHTEEN','HE CAME BACK',
           'TO THE CITY','FROM CHELSEA','THEN CAME','THE TWENTY TWENTY-TWO','LIVERPOOL PUT','NINE SHOTS',
           'ON TARGET','COURTOIS SAVED','EVERY SINGLE ONE','MADRID WON','ONE NIL','IN NOVEMBER',
           'TWENTY TWENTY-SIX','EXTENDED HIS DEAL','THROUGH JUNE','TWENTY TWENTY-EIGHT')
    aliases={'FOUR YEARS LATER':'4 YEARS LATER','IN TWENTY EIGHTEEN':'IN 2018','THE TWENTY TWENTY-TWO':'2022',
             'NINE SHOTS':'9 SHOTS','ONE NIL':'1–0','TWENTY TWENTY-SIX':'2026','TWENTY TWENTY-EIGHT':'2028'}
    groups=[tuple(x.split()) for x in joins]
    result=list(QUOTE_CAPTIONS)
    i=0
    while i<len(words):
        n=next((len(t) for t in groups if t==tuple(x['word'].strip('.,!?:').upper()
                                                    for x in words[i:i+len(t)])),1)
        segment=words[i:i+n]
        a,b=(round(v*FPS)+QUOTE_FRAMES for v in (segment[0]['start'],segment[-1]['end']))
        spoken=' '.join(x['word'].upper() for x in segment)
        shown=spoken.strip('.,!?:')
        result.append((a,max(a+1,b),spoken,aliases.get(shown,shown)))
        i+=n
    return result


@lru_cache(maxsize=1)
def team_card():
    im=open_image(MEDIA/'archimadrid-lmillan-2022-50.jpg').convert('RGB')
    return ImageOps.contain(im,(642,428),P)


def overlays(canvas,i):
    draw=ImageDraw.Draw(canvas)
    if i<14:
        line(draw,540,184,'THEY BEAT HIM.',146,WHITE,957,9)
        line(draw,540,320,'THEN THEY SIGNED HIM.',124,GOLD,954,8)
    if 14<=i<51 or 263<=i<348:
        line(draw,540,169,'COURTOIS  /  MADRID UNVEILING  /  2018',39,WHITE,925,5,italic=False)
    if 109<=i<142:
        line(draw,540,169,'2018 MADRID UNVEILING',39,WHITE,901,5,italic=False)
    if 222<=i<244:
        line(draw,540,169,'2014  /  ATLÉTICO',39,WHITE,921,5,italic=False)
    if 414<=i<551:
        line(draw,540,169,'MADRID TRAINING  /  2020',42,WHITE,900,5,italic=False)
    if 445<=i<488:
        line(draw,540,1098,'9 ON TARGET',142,GOLD,931,12)
        line(draw,540,1210,'LIVERPOOL  /  2022 FINAL',52,WHITE,930,6,italic=False)
    if ART_START<=i<ART_END:
        q=(i-ART_START)/(ART_END-ART_START-1)
        dive,_,ball,*_=figures()
        actor=dive.copy(); actor.thumbnail((390,189),P)
        prop=ball.copy(); prop.thumbnail((78,78),P)
        dx=114+round(173*min(1,q*2.7)); dy=1482-round(69*4*q*(1-q))
        canvas.paste(actor,(dx,dy),actor)
        bounce=min(1.,q/.50)
        bx=766-round(106*bounce)+round(151*max(0,q-.5)*2)
        by=1457+round(36*bounce)-round(128*max(0,q-.5)*2)
        for k in range(3):
            dy=k*12
            draw.line((bx+76+k*18,by+32+dy,bx+105+k*21,by+41+dy),fill=GOLD,width=6-k)
        canvas.paste(prop,(bx,by),prop)
    if PHOTO_START<=i<PHOTO_END:
        shot=team_card(); canvas.paste(shot,(219,1250))
        draw.rectangle((216,1247,864,1681),outline=GOLD,width=3)
        line(draw,540,1721,'TEAM HOMECOMING  /  29 MAY 2022',40,WHITE,843,6,italic=False)
    if 662<=i<713:
        line(draw,540,1210,'RENEWED 20 NOV 2026',54,WHITE,900,5,italic=False)


def save_comic_frames():
    frame_dir=ART/'frames'
    frame_dir.mkdir(exist_ok=True)
    viewport=(0,1300,W,1770)
    for i in range(ART_START,ART_END):
        c=Image.new('RGBA',(W,H))
        overlays(c,i)
        c.crop(viewport).save(frame_dir/f'{i:04d}.png',optimize=True)
    cue=dict(first=ART_START,end=ART_END,fps=FPS,output_box=viewport,alpha='RGBA')
    (frame_dir/'timing.json').write_text(json.dumps(cue,indent=2)+'\n')


def comic_caption(draw,x,y,value,size,col,width,outline):
    emphasis = {'4 YEARS LATER','THE GLOVES','ATLÉTICO','FROM CHELSEA','2022','COURTOIS SAVED',
                'EVERY SINGLE ONE','1–0','2026','2028'}
    return line(draw,x,1102,value,156 if value in emphasis else size,GOLD if value in emphasis else WHITE,width,outline)


def current_layout(bg,source,shot):
    canvas=bg.copy()
    x,y,width,height=shot['picture_window']
    img=source.crop(shot['native_crop'])
    if img.size!=(width,height):
        img=img.resize((width,height),P)
    canvas.paste(img,(x,y))
    if 'original_mark_box' in shot:
        logo=source.crop(shot['original_mark_box'])
        canvas.paste(logo,shot['original_mark_position'])
    return canvas


def render_silent(output,shots,captions):
    command=['ffmpeg','-hide_banner','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24',
             '-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','18',
             '-pix_fmt','yuv420p','-threads','4',str(output)]
    starts=[a for a,*_ in captions]
    with sp.Popen(command,stdin=sp.PIPE) as writer:
        for i,shot in enumerate(shots,1):
            bg=None
            with camera(shot) as reader:
                for n in range(shot['first'],shot['end']):
                    raw=reader.stdout.read(W*608*3)
                    assert len(raw)==W*608*3,shot
                    view=Image.frombytes('RGB',(W,608),raw)
                    if bg is None:
                        bg=backdrop(view)
                    frame=current_layout(bg,view,shot)
                    overlays(frame,n)
                    cue=bisect_right(starts,n)-1
                    if n>=14 and cue>=0 and not 445<=n<488:
                        a,b,_,word=captions[cue]
                        if a<=n<max(a+3,b+2):
                            comic_caption(ImageDraw.Draw(frame),540,1102,word,140,WHITE,970,14)
                    writer.stdin.write(frame.tobytes())
                reader.stdout.close()
                assert reader.wait()==0
            print(f'{i:02}/{len(shots)} {shot["first"]}–{shot["end"]}',flush=True)
        writer.stdin.close()
        assert writer.wait()==0


def main():
    sp.run(['ffmpeg','-hide_banner','-v','error','-y','-ss','128.20','-i',str(SOURCES['unveiling']),
            '-frames:v','1',str(ROOT/'qa/courtois-2018-portrait.jpg')],check=True)
    for scale,name in [(1,'poster-1080x1920.jpg'),(2,'poster-2160x3840.jpg')]:
        poster(scale).save(ROOT/name,quality=95)
    for name,piece in zip(('courtois-dive','courtois-gloves','ball','gloves','tally','tunnel'),figures()):
        piece.save(ART/f'{name}.png')
    save_comic_frames()
    shots=cuts()
    timing=json.loads((ROOT/'117-voice-timing.json').read_text())
    subs=styled_caption(timing)
    entries=[f'{i}\n{stamp(a/FPS)} --> {stamp(min(b,subs[i][0] if i<len(subs) else b)/FPS)}\n{txt}\n'
             for i,(a,b,txt,_) in enumerate(subs,1)]
    (ROOT/'117.srt').write_text('\n'.join(entries),encoding='utf-8')
    edit=dict(fps=FPS,frames=TOTAL,normalised_source_size=[W,608],shots=shots,
              active_overlays=[dict(layer=kind,first=a,end=b) for kind,a,b in OVERLAYS],
              spoken_archive=dict(camera='unveiling',source_in=QUOTE_SOURCE_START,source_out=QUOTE_SOURCE_END,
                                 spoken='Hoy soy uno de los vuestros.',translation="Today, I'm one of you."))
    (ROOT/'117-edl.json').write_text(json.dumps(edit,ensure_ascii=False,indent=2)+'\n')
    bed=runpy.run_path(str(ROOT/'sound.py'))['mix'](TOTAL/FPS)
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        silent=Path(temp)/'picture.mp4'
        render_silent(silent,shots,subs)
        quote_length=QUOTE_SOURCE_END-QUOTE_SOURCE_START
        filters=(f'[3:a]atrim=start={QUOTE_SOURCE_START}:end={QUOTE_SOURCE_END},asetpts=PTS-STARTPTS,'
                 'pan=mono|c0=0.5*c0+0.5*c1,highpass=f=110,lowpass=f=5500,afftdn=nf=-42,'
                 f'afade=t=in:st=0:d=0.03,afade=t=out:st={quote_length-.055:.3f}:d=0.05,'
                 f'aresample=44100,volume=1.6,apad=whole_dur={QUOTE_FRAMES/FPS}[q];'
                 '[1:a]aresample=44100,volume=1.16[v];[q][v]concat=n=2:v=0:a=1[a1];'
                 '[a1]pan=stereo|c0=c0|c1=c0[vv];[2:a]afade=t=in:st=1.76:d=0.39,volume=1.20[b];'
                 '[vv][b]amix=inputs=2:duration=longest:normalize=0,'
                 'loudnorm=I=-14:TP=-1.5:LRA=7,aresample=44100[a]')
        sp.run(['ffmpeg','-hide_banner','-v','error','-y','-i',str(silent),'-i',str(ROOT/'117-voice.wav'),
                '-i',str(bed),'-i',str(QUOTE_AUDIO),'-filter_complex',filters,'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac',
                '-b:a','192k','-ac','2','-ar','44100','-t',f'{TOTAL/FPS:.8f}','-movflags','+faststart',
                '-metadata',f'title={STORY["title"]}',str(ROOT/'117-courtois-madrid-gloves.mp4')],check=True)


if __name__=='__main__':
    main()
