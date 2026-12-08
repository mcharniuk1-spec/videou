#!/usr/bin/env python3
"""Build episode 180 from Real Madrid’s original club cameras."""

from bisect import bisect_right
from functools import lru_cache
import json
from pathlib import Path
import runpy
import subprocess as sp
import tempfile

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
PRODUCTION = ROOT.parents[1]
BASE = runpy.run_path(str(PRODUCTION / '178/render.py'))
EDITOR = runpy.run_path(str(PRODUCTION / '151/wwc2023-carmona/render.py'))
line, stamp = (BASE[k] for k in ('line', 'stamp'))
open_image = EDITOR['open_image']
backdrop = BASE['backdrop']
BRAND = PRODUCTION.parents[1] / 'brand/portrait/aboutfootball_corner_badge.png'
MEDIA, ART = ROOT / 'media', ROOT / 'art'
SOURCES = {'training':MEDIA/'3BYzYp5g3Y0.mp4', 'dressing':MEDIA/'-YAORUfS9-k.mp4',
           'munich':MEDIA/'EnFgoA4MfQs.mp4'}
FILTER = 'fps=24,scale=1080:608:flags=lanczos'
STORY = json.loads((ROOT / 'story.json').read_text())
W, H, FPS, TOTAL = 1080, 1920, 24, 702
ART_START, ART_END = 455, 492
OVERLAYS = [('cover', 0, 14), ('comic accent', ART_START, ART_END)]
WHITE, GOLD, RED = (252, 249, 242), (255, 221, 110), (247, 91, 87)
P = Image.Resampling.LANCZOS
WIDE_WINDOW = (0,400,W,608)
SOURCE_MARK = (950,15,1066,133)
MARK_POSITION = (950,4)



def cuts():
    windows = [
        (0,32,'dressing',4.61,'Ronaldo looks straight into the club camera after the game'),
        (32,57,'dressing',.86,'Ronaldo walks through the tunnel doors with the match ball'),
        (57,82,'dressing',7.31,'Ronaldo turns to enter the dressing room'),
        (82,115,'munich',92.10,'Players walk past the crowd outside the team hotel in Munich'),
        (115,147,'munich',78.94,'Native camera follows the squad as they arrive at the hotel'),
        (147,174,'munich',63.28,'Team members come down the stairs during the first-leg trip'),
        (174,202,'munich',27.16,'Player carrying a suitcase on the club’s outbound trip'),
        (202,232,'munich',.6,'Ronaldo approaches the team bus in sunglasses'),
        (232,254,'munich',47.16,'A Madrid player walks past the club camera at the terminal'),
        (254,289,'munich',73.55,'Airport luggage and the Madrid team coaches in Munich'),
        (289,323,'munich',98.23,'Fans and camera crews outside the team hotel'),
        (323,350,'training',19.03,'Ronaldo sets off at the return-leg preparation session'),
        (350,378,'training',24.45,'Low ground-level view of Ronaldo in motion at training'),
        (378,410,'training',27.28,'The team practises in front of goal at Valdebebas'),
        (410,441,'dressing',11.92,'Ronaldo greets a colleague in the dressing room'),
        (441,471,'training',17.12,'Marcelo, in a green bib, moves in front of the camera'),
        (471,501,'dressing',14.97,'Ronaldo moves between teammates and kit lockers'),
        (501,530,'dressing',22.96,'Ronaldo reaches the next group with staff and players'),
        (530,556,'dressing',26.35,'Ronaldo embraces a teammate in front of the lockers'),
        (556,585,'dressing',37.18,'Ronaldo turns with a grin during the celebrations'),
        (585,616,'dressing',39.02,'Ronaldo hugs a member of staff'),
        (616,648,'dressing',64.96,'Ronaldo embraces another teammate nearby'),
        (648,675,'dressing',6.03,'Ronaldo smiles and walks past the camera'),
        (675,TOTAL,'dressing',2.92,'Ronaldo looks ahead carrying the match ball after the final whistle'),
    ]
    close_views = {
        0: ((336,0,822,570),230),
        32: ((277,0,820,608),232),
        57: ((453,0,937,608),204),
        82: ((260,0,828,608),248),
        115: ((273,30,851,583),248),
        147: ((310,0,957,600),240),
        174: ((303,0,839,580),248),
        202: ((294,0,832,590),224),
        232: ((480,0,946,600),222),
        323: ((575,0,974,570),174),
        350: ((292,0,899,518),263),
        410: ((290,0,833,608),246),
        441: ((215,32,866,607),223),
        471: ((320,0,875,608),241),
        501: ((339,0,913,595),224),
        530: ((310,0,941,603),242),
        556: ((296,0,872,602),228),
        585: ((240,0,815,608),238),
        616: ((322,0,931,608),246),
        648: ((178,0,820,605),232),
        675: ((257,0,889,605),232),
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
    boxes=((.08,0,.389,.639),(.58,0,.997,.639),(.008,.66,.184,.977),(.205,.66,.368,.977),
           (.374,.802,.48,.974),(.504,.64,1,.999))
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
        draw.rectangle(px(0,y,W,y+8),fill=(round(7+7*q),round(17+15*q),round(38+28*q)))
    tunnel=figures()[5].resize(px(1080,528),P)
    image.paste(tunnel,px(0,1230),tunnel)
    for name,crop,x,w in [('ronaldo-portrait',(610,32,1470,1010),32,570),
                          ('marcelo-portrait',(931,0,1766,1044),610,440)]:
        frame=open_image(ROOT/'qa'/f'{name}.jpg').convert('RGB')
        raw=frame.crop(crop)
        adjusted=raw.crop(((raw.width-round(w*raw.height/650))//2,0,
                           (raw.width+round(w*raw.height/650))//2,raw.height))
        image.paste(adjusted.resize(px(w,650),P),px(x,478))
        logo=frame.crop((1689,22,1901,235)).resize(px(94,94),P)
        image.paste(logo,px(x+w-97,481))
        draw.rectangle(px(x-2,476,x+w+2,1129),outline=GOLD,width=2*scale)
    badge=open_image(BRAND).convert('RGBA'); badge.thumbnail(px(247,66),P)
    image.paste(badge,px(51,78),badge)
    line(draw,53*scale,247*scale,'RONALDO HIT',135*scale,WHITE,970*scale,9*scale,'lm')
    line(draw,54*scale,388*scale,'100 TWICE?',152*scale,GOLD,981*scale,8*scale,'lm')
    line(draw,47*scale,1093*scale,'RONALDO · 18 APR',41*scale,WHITE,525*scale,5*scale,'lm',False)
    line(draw,618*scale,1093*scale,'MARCELO · 11 APR',40*scale,WHITE,424*scale,5*scale,'lm',False)
    for j,(date,text) in enumerate((('12 APRIL','UEFA CLUB GOALS'),('18 APRIL','UCL PROPER'))):
        x=285+508*j
        card=figures()[2+j].copy(); card.thumbnail(px(393,365),P)
        image.paste(card,px(x-card.width//2//scale,1264),card)
        line(draw,x*scale,1232*scale,date,68*scale,WHITE,440*scale,6*scale)
        line(draw,x*scale,1421*scale,'100',140*scale,WHITE,405*scale,10*scale)
        line(draw,x*scale,1713*scale,text,56*scale,GOLD,465*scale,5*scale)
    line(draw,540*scale,1817*scale,'6 DAYS APART',89*scale,WHITE,940*scale,7*scale)
    return image


def styled_caption(voice):
    words=[w for beat in voice['beats'] for w in beat['words']]
    joins=('RONALDO SCORED','HIS HUNDREDTH GOAL','IN SIX DAYS','HE SCORED TWICE','IN MUNICH','THE SECOND',
           'MADE HIM','THE FIRST PLAYER','WITH A HUNDRED','UEFA CLUB GOALS','THAT INCLUDED','AND THE',
           'SUPER CUP','SIX DAYS LATER','BAYERN TOOK MADRID','TO EXTRA TIME','IN THE',
           'HUNDRED AND TENTH MINUTE','GAVE RONALDO','A TAP-IN','TO COMPLETE','HIS HAT-TRICK',
           'THIS TIME','A HUNDRED','IN THE','CHAMPIONS LEAGUE PROPER','SAME OPPONENT','DIFFERENT HUNDRED')
    aliases={'HIS HUNDREDTH GOAL':'HIS 100TH GOAL','IN SIX DAYS':'IN 6 DAYS','WITH A HUNDRED':'100',
             'SIX DAYS LATER':'6 DAYS LATER','HUNDRED AND TENTH MINUTE':'110′',
             'A HUNDRED':'100','DIFFERENT HUNDRED':'DIFFERENT 100'}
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
        line(draw,540,184,'RONALDO HIT',140,WHITE,958,9)
        line(draw,540,320,'100 TWICE?',163,GOLD,953,8)
        line(draw,540,1498,'IN 6 DAYS.',134,WHITE,945,9)
    if 14<=i<48 or 410<=i<441:
        line(draw,540,182,'18 APR 2017  /  DRESSING ROOM',39,WHITE,900,5,italic=False)
    if 82<=i<150:
        line(draw,540,182,'11 APR 2017  /  MUNICH TRIP',39,WHITE,902,5,italic=False)
    if 161<=i<233:
        line(draw,540,208,'12 APR  /  BAYERN 1–2 REAL MADRID',39,WHITE,930,5,italic=False)
    if 225<=i<270:
        line(draw,540,1102,'100 UEFA CLUB GOALS',98,GOLD,942,10)
    if 270<=i<324:
        line(draw,540,1266,'QUALIFYING + SUPER CUP',59,WHITE,931,7)
    if 326<=i<392 or 441<=i<470:
        line(draw,540,146,'16 APR  /  RETURN-LEG TRAINING',39,WHITE,948,5,italic=False)
    if 471<=i<508:
        line(draw,540,165,'18 APR  /  REAL MADRID 4–2 BAYERN',39,WHITE,947,5,italic=False)
    if 565<=i<615:
        line(draw,540,1102,'100 UCL PROPER',117,GOLD,946,11)
        line(draw,540,1210,'GROUP STAGE TO FINAL',49,WHITE,931,7,italic=False)
    if ART_START<=i<ART_END:
        q=(i-ART_START)/(ART_END-ART_START-1)
        ronaldo,marcelo,_,_,ball,_=figures()
        p=marcelo.copy(); p.thumbnail((267,303),P)
        hero=ronaldo.copy(); hero.thumbnail((275,319),P)
        prop=ball.copy(); prop.thumbnail((73,73),P)
        canvas.paste(p,(85+round(21*q),1373),p)
        canvas.paste(hero,(710-round(11*q),1375),hero)
        bx=290+round(422*q); by=1638-round(85*4*q*(1-q))
        for trail in range(3):
            dy=trail*13
            draw.line((bx-10-trail*17,by+30+dy,bx-54-trail*20,by+26+dy),fill=GOLD,width=6-trail)
        canvas.paste(prop,(bx,by),prop)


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
    emphasis = {'HIS 100TH GOAL','IN 6 DAYS','IN MUNICH','100','UEFA CLUB GOALS','6 DAYS LATER',
                '110′','MARCELO','HIS HAT-TRICK','CHAMPIONS LEAGUE PROPER','DIFFERENT 100'}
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
                    if n>=14 and cue>=0 and not (225<=n<270 or 565<=n<615):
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
    for source,sec,name in [('dressing','4.80','ronaldo-portrait'),('munich','42.64','marcelo-portrait')]:
        sp.run(['ffmpeg','-hide_banner','-v','error','-y','-ss',sec,'-i',str(SOURCES[source]),
                '-frames:v','1',str(ROOT/'qa'/f'{name}.jpg')],check=True)
    for scale,name in [(1,'poster-1080x1920.jpg'),(2,'poster-2160x3840.jpg')]:
        poster(scale).save(ROOT/name,quality=95)
    for name,piece in zip(('ronaldo','marcelo','counter-first','counter-second','ball','tunnel'),figures()):
        piece.save(ART/f'{name}.png')
    save_comic_frames()
    shots=cuts()
    timing=json.loads((ROOT/'180-voice-timing.json').read_text())
    subs=styled_caption(timing)
    entries=[f'{i}\n{stamp(a/FPS)} --> {stamp(min(b,subs[i][0] if i<len(subs) else b)/FPS)}\n{txt}\n'
             for i,(a,b,txt,_) in enumerate(subs,1)]
    (ROOT/'180.srt').write_text('\n'.join(entries),encoding='utf-8')
    edit=dict(fps=FPS,frames=TOTAL,normalised_source_size=[W,608],shots=shots,
              active_overlays=[dict(layer=kind,first=a,end=b) for kind,a,b in OVERLAYS])
    (ROOT/'180-edl.json').write_text(json.dumps(edit,ensure_ascii=False,indent=2)+'\n')
    bed=runpy.run_path(str(ROOT/'sound.py'))['mix'](TOTAL/FPS)
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        silent=Path(temp)/'picture.mp4'
        render_silent(silent,shots,subs)
        filters=('[1:a]pan=stereo|c0=c0|c1=c0,volume=1.16[v];[2:a]volume=1.22[b];'
                 '[v][b]amix=inputs=2:duration=longest:normalize=0,'
                 'loudnorm=I=-14:TP=-1.5:LRA=7,aresample=44100[a]')
        sp.run(['ffmpeg','-hide_banner','-v','error','-y','-i',str(silent),'-i',str(ROOT/'180-voice.wav'),
                '-i',str(bed),'-filter_complex',filters,'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac',
                '-b:a','192k','-ac','2','-ar','44100','-t',f'{TOTAL/FPS:.8f}','-movflags','+faststart',
                '-metadata',f'title={STORY["title"]}',str(ROOT/'180-ronaldo-two-hundreds.mp4')],check=True)


if __name__=='__main__':
    main()
