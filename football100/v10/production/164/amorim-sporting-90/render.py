#!/usr/bin/env python3
"""Cut three attributed Lusa camera sources and one short original animated accent."""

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
open_image, render_silent = (EDITOR[k] for k in ('open_image', 'render_silent'))
BRAND = PRODUCTION.parents[1] / 'brand/portrait/aboutfootball_corner_badge.png'
MEDIA, ART = ROOT / 'media', ROOT / 'art'
STORY = json.loads((ROOT / 'story.json').read_text())
SOURCES = {f'lusa-{part}': f'lusa-{part}.mp4' for part in ('april', 'december', 'champions')}
TITLE = STORY['title']
W, H, FPS, TOTAL = 1080, 1920, 24, 736
QUOTE = STORY['archive_quote']
NARRATION_DELAY = 44
ART_START, ART_END = 411, 443
OVERLAYS = [('cover', 0, 14), ('comic accent', ART_START, ART_END)]
WHITE, GOLD = (245, 255, 247), (222, 251, 121)
GREEN, MINT = (22, 107, 68), (167, 229, 176)
P = Image.Resampling.LANCZOS
STILLS = [
    ('april', 19.15, 'amorim-2023-04-23'),
    ('december', 50.88, 'amorim-2023-12-03'),
    ('champions', 46.60, 'lisbon-2024-05-20'),
]


def cuts():
    windows = [
        (0, 41, 'april', QUOTE['start_second'], 'Original failure admission, with synced Portuguese sound'),
        (41, 94, 'april', 13.00, 'Same press conference, Amorim lifts his face and addresses the room'),
        (94, 149, 'april', 7.30, 'Amorim discusses the responsibility after the Juventus elimination'),
        (149, 196, 'april', 24.00, 'Amorim looks into the room during his April candid assessment'),
        (196, 245, 'april', 32.70, 'April archive, Amorim looks down and back to the press'),
        (245, 280, 'december', 8.90, 'December press appearance, dark club top and broader desk'),
        (280, 326, 'december', 13.85, 'Amorim gestures while discussing preparation for the big games'),
        (326, 363, 'december', 56.75, 'Actual more-steel answer at the December press conference'),
        (363, 406, 'champions', 31.70, 'City hall and the supporters during the May 2024 title reception'),
        (406, 455, 'december', 20.60, 'Amorim turns as the original comic tactics cels briefly animate below'),
        (455, 493, 'champions', 49.65, 'Sporting supporters raise green-and-white scarves in Lisbon'),
        (493, 533, 'champions', 22.00, 'The club delegation applauds at the genuine city hall reception'),
        (533, 583, 'champions', 35.80, 'Original balcony angle with real Sporting players looking out'),
        (583, 627, 'champions', 44.12, 'Club delegation and the captain move along the balcony'),
        (627, 670, 'champions', 52.30, 'Green flags and phones rise among spectators at the title reception'),
        (670, 702, 'champions', 46.10, 'The actual league trophy appears beside the club delegation on the balcony'),
        (702, TOTAL, 'champions', 55.65, 'A genuine crowd response closes the documentary cut')
    ]
    return [
        dict(first=a, end=b, camera='lusa-' + camera, source_in=s, source_out=round(s+(b-a)/FPS, 6), scene=scene)
        for a,b,camera,s,scene in windows
    ]


def camera(shot):
    return sp.Popen([
        'ffmpeg', '-hide_banner', '-v', 'error', '-threads', '3', '-ss', str(shot['source_in']),
        '-i', str(MEDIA / SOURCES[shot['camera']]), '-vf', 'fps=24,scale=1080:608:flags=lanczos',
        '-map', '0:v:0', '-an', '-frames:v', str(shot['end']-shot['first']), '-pix_fmt', 'rgb24',
        '-f', 'rawvideo', '-'
    ], stdout=sp.PIPE)


@lru_cache(maxsize=1)
def figures():
    atlas = open_image(ART / 'amorim-atlas.png').convert('RGBA')
    assert atlas.size == (2172, 724)
    rows = []
    for left,right in ((0,531),(531,1184),(1184,2172)):
        piece = atlas.crop((left,0,right,724))
        alpha = piece.getchannel('A').point(lambda a: round(max(0,(a-45)/210)*255))
        piece.putalpha(alpha)
        rows.append(piece.crop(alpha.getbbox()))
    return tuple(rows)


def source_stills():
    for source,t,name in STILLS:
        sp.run([
            'ffmpeg', '-hide_banner', '-v', 'error', '-y', '-ss', str(t), '-i', str(MEDIA / SOURCES['lusa-'+source]),
            '-frames:v', '1', '-q:v', '2', str(MEDIA / (name+'.jpg'))
        ], check=True)


def poster(scale):
    canvas = Image.new('RGB',(W*scale,H*scale),(11,27,22))
    draw = ImageDraw.Draw(canvas)

    def px(box):
        return tuple(v*scale for v in box)

    for y in range(0,H,8):
        q=y/H
        draw.rectangle(px((0,y,W,y+8)),fill=(round(10+4*q),round(33+18*q),round(22+7*q)))
    for a in range(-400,1300,91):
        draw.line((px((a,0)),px((a+680,1919))),fill=(30,72,49),width=2*scale)
    _,board,stadium=(a.copy() for a in figures())
    stadium.thumbnail(px((1040,597)),P)
    canvas.paste(stadium,px((39,1208)),stadium)
    board.thumbnail(px((195,232)),P)
    canvas.paste(board,px((820,1489)),board)
    # This primary framed portrait and both insets retain the complete original corners.
    for name,x,y,w,h,edge in (
        ('amorim-2023-04-23',42,475,996,560,WHITE),
        ('amorim-2023-12-03',42,1054,526,296,GOLD),
        ('lisbon-2024-05-20',584,1095,454,255,WHITE)
    ):
        photo = open_image(MEDIA / f'{name}.jpg').convert('RGB')
        canvas.paste(photo.resize(px((w,h)),P),px((x,y)))
        draw.rectangle(px((x-1,y-1,x+w+1,y+h+1)),outline=edge,width=3*scale)
    badge=open_image(BRAND).convert('RGBA')
    badge.thumbnail(px((252,63)),P)
    canvas.paste(badge,px((51,64)),badge)
    line(draw,49*scale,212*scale,"WE'RE FAILING.",124*scale,WHITE,970*scale,8*scale,'lm')
    line(draw,44*scale,375*scale,'THEN: 90 POINTS',136*scale,GOLD,997*scale,8*scale,'lm')
    line(draw,52*scale,1510*scale,'AMORIM',150*scale,WHITE,760*scale,8*scale,'lm')
    line(draw,58*scale,1651*scale,'17 HOME WINS',99*scale,GOLD,939*scale,6*scale,'lm')
    line(draw,61*scale,1768*scale,'SPORTING CP · 2023/24',43*scale,WHITE,926*scale,3*scale,'lm',False)
    return canvas


def styled_caption(voice):
    tokens = [w.copy() for beat in voice['beats'] for w in beat['words']]
    for i,word in reversed(list(enumerate(tokens))):
        if word['word'].startswith("'"):
            tokens[i-1]['word'] += word['word']
            tokens[i-1]['end'] = word['end']
            tokens.pop(i)
    phrases = (
        "THAT'S RÚBEN AMORIM","IN APRIL","TWENTY TWENTY-THREE","HAD KNOCKED","OUT OF EUROPE","AND HIS SIDE",
        "WOULD FINISH","HE STAYED","BY DECEMBER","HE SAID","THEY HAD","MORE STEEL","IN THE","BIG GAMES",
        "THEN CAME","THE NUMBERS","HOME GAMES","THAT GAVE THEM","A PERFECT","HOME RECORD","THEY FINISHED",
        "WITH NINETY POINTS","A CLUB RECORD","AT THE TIME","A YEAR","AFTER THAT ADMISSION","AMORIM'S SPORTING",
    )
    aliases = {
        "THAT'S RÚBEN AMORIM":"RÚBEN AMORIM","IN APRIL":"APRIL","TWENTY TWENTY-THREE":"2023",
        "OUT OF EUROPE":"EUROPE","SEVENTEEN":"17","WITH NINETY POINTS":"90 POINTS","A CLUB RECORD":"CLUB RECORD",
    }
    groups = [tuple(x.split()) for x in phrases]
    result = [(0, 18, "WE'RE FAILING", "WE'RE FAILING"), (18, 41, 'BADLY.', 'BADLY.')]
    i = 0
    while i < len(tokens):
        n = next((len(p) for p in groups if p == tuple(
            x['word'].strip('.,!?:').upper() for x in tokens[i:i+len(p)]
        )), 1)
        words = tokens[i:i+n]
        a = round(words[0]['start']*FPS) + NARRATION_DELAY
        b = round(words[-1]['end']*FPS) + NARRATION_DELAY
        spoken = ' '.join(x['word'].upper() for x in words)
        shown = spoken.strip('.,!:')
        result.append((a,max(a+1,b),spoken,aliases.get(shown,shown)))
        i += n
    return result


@lru_cache(maxsize=1)
def brand():
    badge = open_image(BRAND).convert('RGBA')
    badge.thumbnail((214,52),P)
    return badge


def overlays(canvas,i):
    draw=ImageDraw.Draw(canvas)
    if i < 14:
        line(draw,540,121,"WE'RE FAILING",137,WHITE,980,11)
        line(draw,540,269,'RÚBEN AMORIM',87,GOLD,971,8)
        canvas.paste(brand(),(52,1265),brand())
    if ART_START <= i < ART_END:
        q = (i-ART_START)/(ART_END-ART_START-1)
        hero,board,_ = (cel.copy() for cel in figures())
        hero.thumbnail((276,354),P)
        board.thumbnail((300,325),P)
        hx, hy = 276+round(17*q), 1432-round(49*q)
        bx, by = 542+round(58*q), 1446-round(52*q)
        canvas.paste(hero,(hx,hy),hero)
        canvas.paste(board,(bx,by),board)
        for j in range(1+min(4,round(4*q))):
            x = bx+54+j*47
            y = by+132-j*9
            draw.line(((x,y),(x+8,y+8),(x+24,y-10)),fill=GOLD,width=6)


def comic_caption(draw,x,y,value,size,col,width,outline):
    emph = {"WE'RE FAILING","BADLY.","RÚBEN AMORIM","2023","FOURTH","17","90 POINTS","CHAMPIONS","HE STAYED"}
    return line(draw,x,1107,value,153 if value in emph else size,GOLD if value in emph else WHITE,width,outline)


def main():
    source_stills()
    for factor,name in [(1,'poster-1080x1920.jpg'),(2,'poster-2160x3840.jpg')]:
        poster(factor).save(ROOT/name,quality=95)
    for name,piece in zip(('amorim-coach','tactics-board','alvalade-stand'),figures()):
        piece.save(ART/f'{name}.png')
    shots = cuts()
    timing = json.loads((ROOT/'164-voice-timing.json').read_text())
    subs = styled_caption(timing)
    entries = [
        f'{i}\n{stamp(a/FPS)} --> {stamp(min(b,subs[i][0] if i<len(subs) else b)/FPS)}\n{txt}\n'
        for i,(a,b,txt,_) in enumerate(subs,1)
    ]
    (ROOT/'164.srt').write_text('\n'.join(entries),encoding='utf-8')
    edit = dict(
        fps=FPS, frames=TOTAL, full_archive_window=[0,400,W,608], shots=shots,
        original_audio=dict(source=QUOTE['source'],source_in=QUOTE['start_second'],frames=QUOTE['frames']),
        active_overlays=[dict(layer=kind,first=a,end=b) for kind,a,b in OVERLAYS]
    )
    (ROOT/'164-edl.json').write_text(json.dumps(edit,ensure_ascii=False,indent=2)+'\n')
    sound = runpy.run_path(str(ROOT/'sound.py'))['mix']
    new_bed = sound(TOTAL/FPS)
    render_silent.__globals__.update(camera=camera,overlays=overlays,WHITE=WHITE,GOLD=GOLD,line=comic_caption)
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        silent = Path(temp)/'picture.mp4'
        render_silent(silent,shots,subs)
        length = TOTAL/FPS
        archive = MEDIA / SOURCES[QUOTE['source']]
        dur = QUOTE['frames']/FPS
        filters = (
            f'[1:a]pan=stereo|c0=c0|c1=c0,volume=1.16,adelay={round(NARRATION_DELAY*1000/FPS)}:all=1[v];'
            f'[2:a]volume=.53,afade=t=in:st=1.7:d=0.47[b];'
            f"[3:a]atrim=start={QUOTE['start_second']}:duration={dur:.8f},asetpts=PTS-STARTPTS,"
            f'highpass=f=91,acompressor=threshold=-23dB:ratio=2.3:makeup=2,afade=t=out:st={dur-.04:.6f}:d=0.04[q];'
            '[v][b][q]amix=inputs=3:duration=longest:normalize=0,'
            'loudnorm=I=-14:TP=-1.5:LRA=7,aresample=44100[a]'
        )
        sp.run([
            'ffmpeg','-hide_banner','-v','error','-y','-i',str(silent),'-i',str(ROOT/'164-voice.wav'),
            '-i',str(new_bed),'-i',str(archive),'-filter_complex',filters,
            '-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-ac','2','-ar','44100',
            '-t',f'{length:.8f}','-movflags','+faststart','-metadata',f'title={TITLE}',
            str(ROOT/'164-amorim-sporting-90-points.mp4')
        ],check=True)


if __name__ == '__main__':
    main()
