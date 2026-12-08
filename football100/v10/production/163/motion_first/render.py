#!/usr/bin/env python3
"""Cut authentic Paris moving picture under the verified 2018 Mbappé story."""

from bisect import bisect_right
from functools import lru_cache
import json
from pathlib import Path
import runpy
import shutil
import subprocess as sp
import tempfile

from PIL import Image,ImageDraw,ImageOps

ROOT=Path(__file__).resolve().parent
PARENT=ROOT.parent
BASE=runpy.run_path(str(ROOT.parents[1]/'178'/'render.py'))
PRIOR=runpy.run_path(str(PARENT/'render.py'))
line,backdrop=(BASE[x] for x in ('line','backdrop'))
caption_words=PRIOR['caption_words']
SOURCE=PARENT/'media/ouda-paris-2018.mp4'
PRIOR_MASTER=PARENT/'export/163-mbappe-paris.mp4'
W,H,FPS=1080,1920,24
PW,PH,PY=1080,608,400
TOTAL=741
ACTIVE=(('hero',0,14),('comic',362,392),('bus',590,611))
P=Image.Resampling.LANCZOS
WHITE,GOLD=(253,250,244),(255,210,86)


@lru_cache(maxsize=10)
def image(path):
    with Image.open(path) as file:
        return ImageOps.exif_transpose(file).convert('RGBA')


def cuts():
    intervals=[
        (0,45,9.40),(45,96,2.26),(96,149,24.00),(149,204,37.10),(204,259,46.90),
        (259,313,57.60),(313,368,76.50),(368,425,80.20),(425,481,91.70),(481,558,121.90),
        (558,622,132.00),(622,684,145.90),(684,TOTAL,182.00),
    ]
    return [dict(first=a,end=b,source_in=start,source_out=round(start+(b-a)/FPS,6))
            for a,b,start in intervals]


def camera(shot):
    n=shot['end']-shot['first']
    return sp.Popen(['ffmpeg','-hide_banner','-v','error','-threads','3','-ss',str(shot['source_in']),'-i',str(SOURCE),
                     '-map','0:v:0','-an','-vf',f'fps={FPS},scale={PW}:{PH}:flags=lanczos','-frames:v',str(n),
                     '-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)


def overlays(frame,n):
    if n<14:
        face=image(PARENT/'media/mbappe-trophy.jpg')
        portrait=ImageOps.fit(face,(431,351),method=P,centering=(.5,.18))
        frame.paste(portrait,(48,30),portrait)
        d=ImageDraw.Draw(frame)
        line(d,513,153,'MBAPPÉ AT',91,WHITE,502,9,'lm')
        line(d,514,266,'19',153,GOLD,482,12,'lm')
        line(d,49,371,'MOSCOW FINAL PHOTO  /  15 JUL 2018',17,WHITE,437,2,'lm',False)
        return
    if 362<=n<392:
        cel=image(ROOT/'art/pele-mbappe-comparison.png')
        prog=(n-362)/29
        zoom=507+round(60*min(1,prog*2.7))
        cell=cel.resize((zoom,round(zoom*cel.height/cel.width)),P)
        frame.paste(cell,((W-cell.width)//2,1230+round(26*prog)),cell)
        dial_y=1230+round(26*prog)+round(cell.height*.66)
        d=ImageDraw.Draw(frame)
        line(d,536,dial_y-13,'60',66,(25,18,11),105,0)
        line(d,536,dial_y+34,'YEARS',22,(25,18,11),111,0,italic=False)
    if 590<=n<611:
        photo=image(PARENT/'media/paris-team-bus.jpg')
        width=620
        resized=photo.resize((width,round(width*photo.height/photo.width)),P)
        frame.paste(resized,((W-width)//2,1185),resized)
        d=ImageDraw.Draw(frame)
        line(d,540,1212+resized.height,'TEAM BUS PHOTO  /  16 JUL 2018',27,WHITE,684,3,italic=False)


def render(outfile,shots,caption):
    cmd=['ffmpeg','-hide_banner','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}',
         '-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p',
         '-threads','4',str(outfile)]
    starts=[c[0] for c in caption]
    with sp.Popen(cmd,stdin=sp.PIPE) as writer:
        for i,shot in enumerate(shots,1):
            bg=None
            a,b=shot['first'],shot['end']
            with camera(shot) as reader:
                for n in range(a,b):
                    raw=reader.stdout.read(PW*PH*3)
                    assert len(raw)==PW*PH*3,shot
                    pane=Image.frombytes('RGB',(PW,PH),raw)
                    if bg is None:
                        bg=backdrop(pane)
                    frame=bg.copy()
                    frame.paste(pane,(0,PY))
                    overlays(frame,n)
                    if 14<=n<57:
                        line(ImageDraw.Draw(frame),47,322,'PARIS CELEBRATIONS',28,WHITE,500,3,'lm',False)
                    if n>=14:
                        found=bisect_right(starts,n)-1
                        if found>=0:
                            start,end,text=caption[found]
                            if start<=n<max(start+3,end+2):
                                text={'65TH':'65′'}.get(text,text)
                                highlight=text in {'19','65′','PELÉ','4–2','20'}
                                line(ImageDraw.Draw(frame),540,1097,text,157 if highlight else 145,
                                     GOLD if highlight else WHITE,974,14)
                    writer.stdin.write(frame.tobytes())
                reader.stdout.close()
                assert reader.wait()==0
            print(f'{i:02}/{len(shots)} {a}–{b}',flush=True)
        writer.stdin.close()
        assert writer.wait()==0


def main():
    all_shots=cuts()
    for path in ('poster-1080x1920.jpg','poster-2160x3840.jpg','163.srt'):
        shutil.copyfile(PARENT/'export'/path,ROOT/path)
    caption=caption_words(json.loads((PARENT/'voice-words.json').read_text()))
    (ROOT/'163-edl.json').write_text(json.dumps(dict(fps=FPS,frames=TOTAL,shots=all_shots,
        active_overlays=[dict(layer=kind,first=a,end=b) for kind,a,b in ACTIVE]),ensure_ascii=False,indent=2)+'\n')
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        silent=Path(temp)/'picture.mp4'
        render(silent,all_shots,caption)
        sp.run(['ffmpeg','-hide_banner','-v','error','-y','-i',str(silent),'-i',str(PRIOR_MASTER),
                '-map','0:v:0','-map','1:a:0','-c','copy','-movflags','+faststart',
                '-metadata','title=MBAPPÉ WAS 19. THEN PARIS ERUPTED.',str(ROOT/'163-motion-first.mp4')],check=True)


if __name__=='__main__':
    main()
