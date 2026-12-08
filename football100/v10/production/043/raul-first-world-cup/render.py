"""Render the four first-party Mexico cameras, captions, and a small comic accent."""

from bisect import bisect_right
import json
from pathlib import Path
import runpy
import subprocess as sp

import numpy as np
from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
PRODUCTION = HERE.parents[1]
REFERENCE = runpy.run_path(str(PRODUCTION / '178' / 'render.py'))
DRAW, OPEN = REFERENCE['line'], REFERENCE['opened']
W, H, FPS = 1080, 1920, 24
WHITE, GOLD, GREEN = REFERENCE['WHITE'], (255, 207, 97), (83, 242, 170)
LANCZOS = Image.Resampling.LANCZOS
MASTER = HERE / '043-raul-first-world-cup.mp4'
SOURCES = {
    'interview': ('raul-interview.mp4', 'GUgANaEz7s0'),
    'stadium': ('opener-stadium.mp4', 'f7oh5qEaNH4'),
    'fans': ('goal-fan-fest.mp4', 'SZYSO7uC9gg'),
    'dressing_room': ('opener-dressing-room.mp4', 'Q-4rvLwFirI'),
}
ART_FIRST, ART_END = 345, 370
ART_BOX = (60, 1277, 720, 1550)


def source_path(key):
    return HERE / 'media' / SOURCES[key][0]


def native_picture(key, source_in, count):
    cmd = ['ffmpeg', '-v', 'error', '-threads', '4', '-ss', str(source_in), '-i', str(source_path(key)), '-an',
           '-vf', f'fps={FPS},scale={W}:{H}:flags=lanczos', '-frames:v', str(count),
           '-threads', '1', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-']
    stride = W * H * 3
    with sp.Popen(cmd, stdout=sp.PIPE) as archive:
        for _ in range(count):
            raw = archive.stdout.read(stride)
            if len(raw) != stride:
                raise RuntimeError(f'{key} ended at {source_in:g}')
            yield Image.frombytes('RGB', (W, H), raw)
        assert archive.wait() == 0


def extract_still(key, timestamp, output):
    path = HERE / 'media' / output
    sp.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(timestamp), '-i', str(source_path(key)),
            '-frames:v', '1', '-q:v', '2', str(path)], check=True)
    return OPEN(path)


def split_atlas():
    atlas = OPEN(HERE / 'art' / 'football-atlas.png')
    x, y = atlas.size
    regions = ((0, 0, x//2, y//2), (x//2, 0, x, y//2), (0, y//2, x//2, y), (x//2, y//2, x, y))
    props=[]
    for key, rect in zip(('ball-rest', 'ball-cross', 'ball-spin', 'ball-drop'), regions):
        prop = atlas.crop(rect)
        assert prop.getchannel('A').getextrema()[0] == 0
        prop = prop.crop(prop.getbbox())
        prop.save(HERE / 'art' / f'{key}.png')
        props.append(prop)
    return props


def art_frame(index, props):
    q = (index-ART_FIRST)/(ART_END-ART_FIRST-1)
    out = Image.new('RGBA', (W, H))
    sprite = ImageOps.contain(props[min(3, int(q*4))], (160, 160), LANCZOS)
    out.alpha_composite(sprite, (97+round(404*q), 1385-round(102*np.sin(np.pi*q))))
    assert out.getbbox() is not None
    out.save(HERE / 'frames' / f'far-post-{index-ART_FIRST:03d}.png', compress_level=1)
    return out


def poster(props):
    size=2
    face=extract_still('interview', 17.733, 'raul-cover-exact.jpg')
    crowd=extract_still('stadium', 46.25, 'stadium-cover-exact.jpg')
    canvas=ImageOps.fit(crowd, (W*size,H*size), LANCZOS, centering=(.5,.66))
    shade=Image.new('RGBA',(1,1920)); shade.putdata([(5,36,29,round(m)) for m in
        np.interp(np.arange(1920),[0,450,990,1580,1919],[247,230,155,90,116])]); canvas.alpha_composite(shade.resize(canvas.size))
    brand=OPEN(REFERENCE['BRAND']).resize((284*size,76*size),LANCZOS)
    canvas.alpha_composite(brand,(57*size,91*size))
    close=ImageOps.fit(face.crop((180,170,1020,1310)),(954*size,1190*size),LANCZOS,centering=(.50,.25))
    pos=(63*size,448*size)
    draw=ImageDraw.Draw(canvas)
    draw.rectangle((pos[0]-5*size,pos[1]-5*size,pos[0]+close.width+5*size,pos[1]+close.height+5*size),fill=(54,186,130))
    canvas.alpha_composite(close,pos)
    fade=Image.new('RGBA',(1,320)); fade.putdata([(4,30,24,round(a)) for a in np.linspace(0,200,320)])
    canvas.alpha_composite(fade.resize((954*size,320*size)),(63*size,1318*size))
    icon=ImageOps.contain(props[1],(200*size,200*size),LANCZOS)
    canvas.alpha_composite(icon,(755*size,1530*size))
    draw=ImageDraw.Draw(canvas)
    DRAW(draw,56*size,237*size,'FIRST WORLD CUP GOAL.',95*size,WHITE,970*size,7*size,anchor='lm')
    DRAW(draw,52*size,383*size,'FOR DAD.',179*size,GOLD,962*size,8*size,anchor='lm')
    DRAW(draw,89*size,1490*size,'RAÚL JIMÉNEZ',110*size,WHITE,900*size,7*size,anchor='lm')
    DRAW(draw,94*size,1591*size,'AGE 35  •  67TH MINUTE',48*size,GREEN,670*size,4*size,anchor='lm',italic=False)
    DRAW(draw,88*size,1720*size,'MEXICO 2–0 SOUTH AFRICA',50*size,WHITE,850*size,4*size,anchor='lm',italic=False)
    canvas=canvas.convert('RGB')
    canvas.save(HERE / 'poster-4k.jpg', quality=95, subsampling=0)
    canvas.resize((W,H),LANCZOS).save(HERE / 'poster.jpg', quality=94, subsampling=0)


def stamp(sec):
    minute,ms = divmod(round(sec*1000),60000)
    second,ms = divmod(ms,1000)
    return f'00:{minute:02}:{second:02},{ms:03}'


def captions(timing):
    cues=timing['cues']
    fixed=[]
    for i,cue in enumerate(cues):
        ceiling=cues[i+1]['start'] if i+1<len(cues) else timing['total_frames']/FPS
        fixed.append({**cue,'end':min(ceiling,max(cue['end'],cue['start']+.21))})
    srt='\n\n'.join(f"{i}\n{stamp(r['start'])} --> {stamp(r['end'])}\n{r['text']}" for i,r in enumerate(fixed,1))+'\n'
    (HERE/'043-en-GB.srt').write_text(srt)
    return fixed


def create_cuts(total):
    shots = (
        (36, 'interview', 36.0, 'Pre-match close Raúl begins speaking'),
        (68, 'stadium', .35, 'Opening-day crowd raises its arms inside the ground'),
        (94, 'interview', 18.28, 'Wide recording of Raúl pre-match with an authentic Mexico jacket crest'),
        (109, 'dressing_room', 5.67, 'Raúl’s number nine in the opening-day dressing room'),
        (167, 'interview', 15.44, 'Pre-match Raúl responds on team camera'),
        (202, 'stadium', 3.55, 'Stadium motion under the roof, 11 June'),
        (251, 'stadium', 43.00, 'Wide unbroken scan of the packed opening-day stands'),
        (265, 'interview', 54.10, 'Raúl describes the prospect of a first World Cup goal before kick-off'),
        (280, 'dressing_room', 14.54, 'Alvarado’s number 25 inside the dressing room'),
        (295, 'interview', 55.26, 'Raúl speaks in close-up in the original interview'),
        (328, 'dressing_room', 1.08, 'Moving sweep across actual Mexico shirt backs and name plates'),
        (372, 'stadium', 50.55, 'Opening-day atmosphere with far-post comic ball accent'),
        (421, 'fans', .15, 'Mexico Fan Fest reacts to the 67th-minute goal'),
        (464, 'fans', 11.03, 'Angled first-party Fan Fest reaction'),
        (521, 'fans', 24.62, 'Fans hug and cheer after the goal'),
        (568, 'interview', 37.58, 'Raúl speaking about his father before the game'),
        (611, 'interview', 40.12, 'Close of Raúl continuing about his father'),
        (645, 'stadium', 46.55, 'Opening-day stadium roof and supporters'),
        (total, 'interview', 33.29, 'Clean thumbnail on a moving, first-party Raúl close-up'),
    )
    out=[]
    first=0
    for end,key,origin,description in shots:
        assert first < end
        out.append(dict(start_frame=first,end_frame=end,source_key=key,source_id=SOURCES[key][1],
                        source_start_seconds=origin,source_end_seconds=round(origin+(end-first)/FPS,7),content=description))
        first=end
    return out


def main():
    props=split_atlas()
    poster(props)
    timing=json.loads((HERE/'voice-timing.json').read_text())
    total=timing['total_frames']
    cuts=create_cuts(total)
    assert 28*FPS <= total <= 36*FPS and (ART_END-ART_FIRST)/total <= .10
    cues=captions(timing)
    starts=[c['start'] for c in cues]
    silent=HERE/'media'/'picture-silent.mp4'
    cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{W}x{H}',
         '-framerate',str(FPS),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p',
         '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',str(silent)]
    with sp.Popen(cmd,stdin=sp.PIPE) as output:
        for cut in cuts:
            first,end=cut['start_frame'],cut['end_frame']
            for i,frame in enumerate(native_picture(cut['source_key'],cut['source_start_seconds'],end-first),first):
                if ART_FIRST <= i < ART_END:
                    cel=art_frame(i,props)
                    frame.paste(cel,(0,0),cel)
                draw=ImageDraw.Draw(frame)
                if 374 <= i < 403:
                    DRAW(draw,52,213,'FAN FEST',40,WHITE,902,4,anchor='lm',italic=False)
                t=i/FPS
                cue_index=bisect_right(starts,t)-1
                if cue_index >= 0 and t < cues[cue_index]['end']:
                    token=cues[cue_index]['text']
                    emphasis=token in {'THREE WORLD CUPS.','ZERO GOALS.','THEN, AT 35,','80,000 FANS.','67TH MINUTE.','2–0'}
                    DRAW(draw,522,1145,token,147 if emphasis else 122,GOLD if emphasis else WHITE,950,11)
                output.stdin.write(frame.tobytes())
        output.stdin.close()
        assert output.wait()==0
    mix=runpy.run_path(str(HERE/'mix.py'))['main']
    mix(total/FPS,timing['beats'][4]['start'],timing['beats'][3]['start'])
    sp.run(['ffmpeg','-v','error','-y','-i',str(silent),'-i',str(HERE/'media'/'mix.wav'),
            '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-ar','44100','-ac','2',
            '-t',str(total/FPS),'-movflags','+faststart',str(MASTER)],check=True)
    ledger=dict(fps=FPS,total_frames=total,source_rectangle=[0,0,W,H],camera_windows=cuts,
                clean_thumbnail_time=(total-12)/FPS, documentary_context={'start_frame':374,'end_frame':403,'text':'FAN FEST'},
                art_overlay={'start_frame':ART_FIRST,'end_frame':ART_END,'box':ART_BOX,'description':'Original comic ball path as the narrated cross is explained.'})
    (HERE/'edl.json').write_text(json.dumps(ledger,indent=2)+'\n')
    print(f'{MASTER.name} · {total} frames · thumbnail {(total-12)/FPS:.3f}s',flush=True)


if __name__ == '__main__':
    main()
