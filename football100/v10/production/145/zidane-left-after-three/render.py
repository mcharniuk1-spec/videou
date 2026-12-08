#!/usr/bin/env python3
"""Build episode 145 from Real Madrid’s original club cameras."""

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
SOURCES = {'training':MEDIA/'umVCWCt2_oc.mp4', 'farewell':MEDIA/'IiHpvwkvNxM.mp4',
           'welcome':MEDIA/'dLdW5SOkao4.mp4'}
FILTER = 'fps=24,scale=1080:608:flags=lanczos'
STORY = json.loads((ROOT / 'story.json').read_text())
W, H, FPS, TOTAL = 1080, 1920, 24, 678
ART_START, ART_END = 244, 281
OVERLAYS = [('cover', 0, 14), ('comic accent', ART_START, ART_END)]
WHITE, GOLD, RED = (252, 249, 242), (255, 221, 110), (247, 91, 87)
P = Image.Resampling.LANCZOS
WIDE_WINDOW = (0,400,W,608)
SOURCE_MARK = (950,15,1066,133)
MARK_POSITION = (950,4)



def cuts():
    windows = [
        (0,38,'farewell',1.80,'Zidane waves in native stage sequence from the farewell tribute'),
        (38,67,'training',32.60,'Zidane overlooks the preparation drills at Valdebebas'),
        (67,92,'training',94.76,'A player turns towards the training camera'),
        (92,126,'farewell',54.08,'The tribute shows Zidane passing through the stage-light haze'),
        (126,157,'training',14.58,'The squad moves together at the training ground'),
        (157,187,'training',160.52,'Photographers and players beside the Valdebebas training goal'),
        (187,217,'training',44.59,'Tight angle on a small-sided drill'),
        (217,246,'training',143.92,'Marcelo strides along the Valdebebas touchline'),
        (246,281,'training',182.55,'Cristiano Ronaldo calls to the players after a drill'),
        (281,314,'training',73.79,'Close goalkeeper diving drill on the training pitch'),
        (314,346,'farewell',3.43,'Zidane raises his hand at a Madrid event in the farewell archive'),
        (346,379,'training',85.73,'Training camera behind the drill with a coach watching'),
        (379,414,'welcome',37.26,'The official January 2016 presentation party'),
        (414,445,'welcome',35.65,'Zidane and Pérez during the January 2016 appointment'),
        (445,479,'training',34.02,'Native training camera pans across the coaching group'),
        (479,513,'training',63.02,'The coach gestures as the players move on the pitch'),
        (513,545,'farewell',55.58,'Zidane’s silhouette walks away in the official club tribute'),
        (545,575,'farewell',57.09,'Club tribute camera tilts through the blue stage light'),
        (575,607,'welcome',3.48,'Official March 2019 welcome montage uses a portrait detail'),
        (607,638,'welcome',7.46,'Close detail from the club welcome montage portrait'),
        (638,TOTAL,'welcome',.14,'Close-up of Zidane in the club’s studio portrait'),
    ]
    close_views = {
        0: ((306,0,792,576),248),
        38: ((113,0,573,555),244),
        92: ((363,0,795,529),244),
        187: ((168,55,854,601),280),
        217: ((145,0,686,604),224),
        246: ((428,8,939,560),260),
        314: ((313,0,840,600),224),
        414: ((245,65,880,516),276),
        445: ((72,15,557,600),240),
        513: ((476,9,942,582),248),
        575: ((376,65,864,554),248),
        607: ((483,56,925,520),260),
        638: ((500,61,949,518),232),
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
    atlas=open_image(ART/'zidane-atlas.png').convert('RGBA')
    boxes=((.102,0,.369,.66),(.67,0,.844,.66),(.01,.666,.161,1),
           (.161,.666,.306,1),(.307,.666,.453,1),(.476,.668,1,1))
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
        draw.rectangle(px(0,y,W,y+8),fill=(round(14+13*q),round(21+15*q),round(41+28*q)))
    for u in range(-400,1300,81):
        draw.line((px(u,220),px(u+665,1780)),fill=(36,55,94),width=2*scale)
    tunnel=figures()[5].resize(px(1080,455),P)
    image.paste(tunnel,px(0,1270),tunnel)
    photo=open_image(ROOT/'qa/portrait-two.jpg').convert('RGB').resize(px(1020,574),P)
    image.paste(photo,px(30,475))
    draw.rectangle(px(28,473,1052,1051),outline=GOLD,width=2*scale)
    badge=open_image(BRAND).convert('RGBA'); badge.thumbnail(px(247,66),P)
    image.paste(badge,px(51,78),badge)
    line(draw,53*scale,254*scale,'ZIDANE WON',142*scale,WHITE,970*scale,9*scale,'lm')
    line(draw,54*scale,391*scale,'THREE STRAIGHT',123*scale,GOLD,981*scale,8*scale,'lm')
    line(draw,67*scale,1014*scale,'ZIDANE & PÉREZ · JAN 2016',40*scale,WHITE,893*scale,5*scale,'lm',False)
    line(draw,539*scale,1200*scale,'5 DAYS LATER',154*scale,GOLD,943*scale,10*scale)
    draw.rounded_rectangle(px(315,1240,765,1732),radius=40*scale,fill=(10,15,37))
    for j,cup in enumerate(figures()[2:5]):
        prop=cup.copy(); prop.thumbnail(px(172,257),P)
        image.paste(prop,px(313+145*j,1305 if j==1 else 1359),prop)
    line(draw,540*scale,1754*scale,'HE QUIT.',146*scale,WHITE,920*scale,10*scale)
    return image


def styled_caption(voice):
    words=[w for beat in voice['beats'] for w in beat['words']]
    joins=('CHAMPIONS LEAGUES','IN A ROW','FIVE DAYS','HE QUIT','REAL MADRID','HAD BEATEN',
           'THREE ONE','IN KYIV','NO COACH','HAD EVER WON','THREE EUROPEAN CUPS','BACK TO',
           'THEN ZIDANE','TOLD MADRID','THEY NEEDED','ANOTHER VOICE','THE DECISION','CAUGHT PRESIDENT',
           'FLORENTINO PÉREZ','BY SURPRISE','PUT OUT','A FAREWELL','NINE MONTHS',
           'THE SAME CLUB','ASKED HIM','BACK')
    aliases={'FIVE DAYS':'5 DAYS','THREE ONE':'3–1','THREE EUROPEAN CUPS':'3 EUROPEAN CUPS',
             'NINE MONTHS':'9 MONTHS'}
    groups=[tuple(x.split()) for x in joins]
    result=[]
    i=0
    while i<len(words):
        n=next((len(t) for t in groups if t==tuple(x['word'].strip('.,!?:').upper()
                                                    for x in words[i:i+len(t)])),1)
        segment=words[i:i+n]
        a,b=round(segment[0]['start']*FPS),round(segment[-1]['end']*FPS)
        spoken=' '.join(x['word'].upper() for x in segment)
        shown=spoken.strip('.,!?:')
        result.append((a,max(a+1,b),spoken,aliases.get(shown,shown)))
        i+=n
    return result


def overlays(canvas,i):
    draw=ImageDraw.Draw(canvas)
    if i<14:
        line(draw,540,184,'ZIDANE WON',143,WHITE,958,9)
        line(draw,540,320,'THREE STRAIGHT',117,GOLD,953,8)
        line(draw,540,1450,'5 DAYS LATER',149,GOLD,949,10)
        line(draw,540,1585,'HE QUIT.',114,WHITE,935,8)
    if 38<=i<67 or 126<=i<217:
        line(draw,540,178,'BEFORE THE KYIV FINAL',35,WHITE,891,4,italic=False)
    if 379<=i<445:
        line(draw,540,178,'JANUARY 2016  /  FIRST APPOINTMENT',35,WHITE,891,4,italic=False)
    if 513<=i<575:
        line(draw,540,178,'MADRID’S TRIBUTE  /  31 MAY 2018',38,WHITE,891,4,italic=False)
    if 575<=i<638:
        line(draw,540,178,'MADRID’S WELCOME  /  MARCH 2019',38,WHITE,891,4,italic=False)
    if ART_START<=i<ART_END:
        frame=i-ART_START
        q=frame/(ART_END-ART_START-1)
        hero,_,*props=figures()
        for j,cup in enumerate(props[:3]):
            if frame>=j*4:
                prop=cup.copy(); prop.thumbnail((149,197),P)
                lift=max(0,23-abs(frame-j*4-5)*4)
                canvas.paste(prop,(101+155*j,1510-lift),prop)
        actor=hero.copy(); actor.thumbnail((240,340),P)
        canvas.paste(actor,(619+round(81*q),1373+round(3*(1-q))),actor)
        for j in range(3):
            y=1617+18*j
            draw.line((651-18*j,y,611-27*j,y+10),fill=GOLD,width=4)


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
    emphasis = {'CHAMPIONS LEAGUES','5 DAYS','HE QUIT','3–1','3 EUROPEAN CUPS',
                'ANOTHER VOICE','FLORENTINO PÉREZ','BY SURPRISE','9 MONTHS','BACK'}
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
                    if n>=14 and cue>=0:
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
    sp.run(['ffmpeg','-hide_banner','-v','error','-y','-ss','36.1','-i',str(SOURCES['welcome']),
            '-frames:v','1',str(ROOT/'qa/portrait-two.jpg')],check=True)
    for scale,name in [(1,'poster-1080x1920.jpg'),(2,'poster-2160x3840.jpg')]:
        poster(scale).save(ROOT/name,quality=95)
    for name,piece in zip(('zidane','perez','cup-first','cup-second','cup-third','tunnel'),figures()):
        piece.save(ART/f'{name}.png')
    save_comic_frames()
    shots=cuts()
    timing=json.loads((ROOT/'145-voice-timing.json').read_text())
    subs=styled_caption(timing)
    entries=[f'{i}\n{stamp(a/FPS)} --> {stamp(min(b,subs[i][0] if i<len(subs) else b)/FPS)}\n{txt}\n'
             for i,(a,b,txt,_) in enumerate(subs,1)]
    (ROOT/'145.srt').write_text('\n'.join(entries),encoding='utf-8')
    edit=dict(fps=FPS,frames=TOTAL,normalised_source_size=[W,608],shots=shots,
              active_overlays=[dict(layer=kind,first=a,end=b) for kind,a,b in OVERLAYS])
    (ROOT/'145-edl.json').write_text(json.dumps(edit,ensure_ascii=False,indent=2)+'\n')
    bed=runpy.run_path(str(ROOT/'sound.py'))['mix'](TOTAL/FPS)
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        silent=Path(temp)/'picture.mp4'
        render_silent(silent,shots,subs)
        filters=('[1:a]pan=stereo|c0=c0|c1=c0,volume=1.16[v];[2:a]volume=1.22[b];'
                 '[v][b]amix=inputs=2:duration=longest:normalize=0,'
                 'loudnorm=I=-14:TP=-1.5:LRA=7,aresample=44100[a]')
        sp.run(['ffmpeg','-hide_banner','-v','error','-y','-i',str(silent),'-i',str(ROOT/'145-voice.wav'),
                '-i',str(bed),'-filter_complex',filters,'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac',
                '-b:a','192k','-ac','2','-ar','44100','-t',f'{TOTAL/FPS:.8f}','-movflags','+faststart',
                '-metadata',f'title={STORY["title"]}',str(ROOT/'145-zidane-left-after-three.mp4')],check=True)


if __name__=='__main__':
    main()
