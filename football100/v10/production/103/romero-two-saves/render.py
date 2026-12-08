"""Edit the 2014 shoot-out from Télam’s first-hand arena and fan cameras."""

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
EXPORT, MEDIA, ART = (HERE / name for name in ('export', 'media', 'art'))
FPS, W, H, RATE = 24, 1080, 1920, 44100
ARENA, CITY, HALL = 'e2sE9lV6ujI', 'FYjsbwey3f4', 'mU7VsY6XMXk'
STYLE = runpy.run_path(str(PRODUCTION / '163/render.py'))
EDITOR = runpy.run_path(str(PRODUCTION / '171/martinez-123/render.py'))
TITLE = STYLE['title']
CREAM, ICE, GOLD = '#fff9ee', '#9cdefd', '#ffd551'
COVER_FRAMES = 12
SPRITE_SECTIONS = {'mascherano': (1044, 0, 1536, 659), 'first-save': (0, 595, 535, 1018),
                   'second-save': (500, 60, 1024, 968), 'gloves': (1171, 684, 1536, 1000),
                   'ball': (891, 701, 1164, 1000), 'romero': (23, 0, 482, 558)}

# First output frame, first-hand camera, source time, and left crop in native pixels.
# A missing crop retains the full 16:9 camera window.
CUTS = [
 (12, ARENA, 147.25, 506), (37, ARENA, 81.15, 300), (60, ARENA, 45.18, 445),
 (87, ARENA, 22.00, None), (111, ARENA, 7.30, 48), (144, ARENA, 38.25, 500),
 (173, ARENA, 62.22, None), (195, CITY, 7.10, 178), (214, ARENA, 68.10, 390),
 (243, ARENA, 53.03, None), (266, ARENA, 74.90, 486), (293, CITY, 19.2, 230),
 (315, ARENA, 72.16, 402), (337, ARENA, 78.29, 490), (364, ARENA, 28.18, 494),
 (386, ARENA, 54.16, 512), (414, CITY, 17.25, 221), (447, ARENA, 76.11, 465),
 (479, ARENA, 57.50, None), (506, ARENA, 84.29, None), (601, ARENA, 90.75, 469),
 (625, HALL, 21.01, 249), (651, CITY, 110.75, 265), (681, CITY, 135.2, 334),
 (710, CITY, 170.85, 268), (739, CITY, 149.87, 264),
]
GROUPS = [
 [('24 YEARS.', 2), ('TWO SAVES.', 2), ("THAT’S ALL IT TOOK.", 4)],
 [('ARGENTINA AND', 2), ('THE NETHERLANDS', 2), ('PLAYED 120 MINUTES', 6), ('WITHOUT A GOAL.', 3),
  ('THEN MASCHERANO', 2), ('TOLD SERGIO ROMERO', 3), ('TODAY,', 1), ('YOU BECOME A HERO.', 4)],
 [('ROMERO STOPPED', 2), ('RON VLAAR.', 2), ('MESSI SCORED.', 2), ('ROMERO STOPPED', 2), ('WESLEY SNEIJDER TOO.', 3)],
 [('MAXI RODRÍGUEZ', 2), ('HAD THE LAST KICK.', 4), ('WATCH THE STANDS.', 3), ('FOUR–TWO.', 2)],
 [('ARGENTINA WERE IN', 3), ('THEIR FIRST', 2), ('WORLD CUP FINAL', 3), ('SINCE 1990.', 3)],
]
EMPHASIS = {'24 YEARS.', 'TWO SAVES.', 'PLAYED 120 MINUTES', 'WITHOUT A GOAL.', 'TODAY,', 'YOU BECOME A HERO.',
            'RON VLAAR.', 'MESSI SCORED.', 'WESLEY SNEIJDER TOO.', 'FOUR–TWO.', 'WORLD CUP FINAL', 'SINCE 1990.'}


def flags(draw, scale, middle, y):
    width, height = 94, 58
    for left, colours in ((middle - 116, ('#75aadb', '#fdfbf4', '#75aadb')),
                          (middle + 22, ('#ae1c28', '#fefefe', '#21468b'))):
        for n, colour in enumerate(colours):
            top = y + n * height / 3
            draw.rectangle((left*scale, int(top)*scale, (left+width)*scale, int(top+height/3)*scale), fill=colour)
    center = (middle - 116 + 47) * scale, (y + 29) * scale
    for ray in range(16):
        direction = ray * pi / 8
        draw.line((*center, center[0] + 8*scale*np.cos(direction), center[1] + 8*scale*sin(direction)),
                  fill='#edb229', width=max(1, scale))
    draw.ellipse((center[0]-4*scale, center[1]-4*scale, center[0]+4*scale, center[1]+4*scale), fill='#e9ae20')


def photo(name, box, size):
    with Image.open(MEDIA / name) as image:
        x0, y0, x1, y1 = [round(v * (image.height if i % 2 else image.width)) for i, v in enumerate(box)]
        result = image.convert('RGB').crop((x0, y0, x1, y1))
    return ImageOps.fit(result, size, Image.Resampling.LANCZOS)


def poster(scale):
    size = W*scale, H*scale
    dark = Image.new('RGB', size, '#090e21')
    live = next(live_images(ARENA, 94.24, 1))
    background = ImageOps.fit(live, size, Image.Resampling.BICUBIC)
    canvas = Image.blend(background, dark, .78)
    draw = ImageDraw.Draw(canvas)
    for i in range(-19, 30):
        x = i * 95
        draw.line((x*scale, 198*scale, (x+790)*scale, 1420*scale), fill='#263853', width=2*scale)
        draw.line((x*scale, 204*scale, (x-810)*scale, 1380*scale), fill='#182844', width=2*scale)
    draw.polygon(((0, 1260*scale), (W*scale, 1170*scale), (W*scale, H*scale), (0, H*scale)), fill='#101d38')
    flags(draw, scale, 540, 63)
    TITLE(draw, 'WORLD CUP SEMI-FINAL · 9 JULY 2014', 540*scale, 174*scale, 61*scale, CREAM, 966*scale)
    plates = [('romero-final.jpg', (.31,.15,.74,.72), 35, 245, 625, 936, GOLD),
              ('mascherano-final.jpg', (.53,.08,.99,.73), 680, 412, 363, 535, ICE)]
    for name, box, x, y, w, h, accent in plates:
        draw.rectangle((x*scale,y*scale,(x+w)*scale,(y+h)*scale),fill=accent)
        canvas.paste(photo(name, box, ((w-12)*scale,(h-12)*scale)), ((x+6)*scale, (y+6)*scale))
    TITLE(draw, 'SERGIO ROMERO', 346*scale, 1128*scale, 72*scale, CREAM, 586*scale)
    TITLE(draw, 'MASCHERANO', 861*scale, 902*scale, 48*scale, CREAM, 340*scale)
    TITLE(draw, 'MARACANÃ · 13 JULY 2014', 540*scale, 1235*scale, 44*scale, CREAM, 970*scale)
    TITLE(draw, '2 SAVES.', 540*scale, 1385*scale, 191*scale, GOLD, 990*scale)
    TITLE(draw, '24 YEARS.', 540*scale, 1553*scale, 174*scale, ICE, 990*scale)
    EDITOR['paint_mark'](canvas, 320*scale, 380*scale, 1740*scale)
    return canvas


def live_images(recording, source_in, count):
    command = ['ffmpeg', '-v', 'error', '-threads', '2', '-ss', str(source_in), '-i', str(MEDIA/f'{recording}.mp4'),
               '-an', '-vf', 'fps=24,scale=1280:720', '-frames:v', str(count), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    with subprocess.Popen(command, stdout=subprocess.PIPE) as source:
        stride = 1280*720*3
        try:
            for _ in range(count):
                frame = source.stdout.read(stride)
                if len(frame) != stride:
                    raise RuntimeError(f'Source ended early: {recording} at {source_in}')
                yield Image.frombytes('RGB', (1280,720), frame)
        finally:
            source.stdout.close()
            assert source.wait() == 0


def sprites(cues):
    folder = ART/'cel-sequence'
    folder.mkdir(exist_ok=True)
    with Image.open(ART/'romero-mascherano-atlas.png') as image:
        sheet = image.convert('RGBA')
    assets = {}
    for name, area in SPRITE_SECTIONS.items():
        sprite = sheet.crop(area)
        sprite = sprite.crop(sprite.getchannel('A').point(lambda alpha: 255 if alpha > 38 else 0).getbbox())
        sprite.save(ART/f'{name}-cutout.png')
        assets[name] = sprite
    positions = {}
    ranges = []
    for name, phrase, duration in (('mascherano', 'TODAY,', 15), ('first-save', 'RON VLAAR.', 16),
                                    ('second-save', 'WESLEY SNEIJDER TOO.', 16)):
        start = round(FPS*next(begin for begin, _, line in cues if line == phrase))
        ranges.append([start, start+duration])
        for n in range(start, start+duration):
            actor = assets[name].copy()
            actor.thumbnail((362,300), Image.Resampling.LANCZOS)
            motion = (n-start)/(duration-1)
            opacity = min(1., (n-start+1)/3, (start+duration-n)/3)
            actor.putalpha(actor.getchannel('A').point(lambda value:round(value*opacity)))
            p = n % 10000
            actor.save(folder/f'{p:04}.png')
            x = 70 + round(85*motion) if name != 'second-save' else 900-actor.width-round(89*motion)
            y = 1450-round(28*sin(pi*motion))
            positions[n] = (name, p, x, y, actor)
    manifest = [dict(frame=n, asset=name, file=f'{p:04}.png', x=x, y=y) for n,(name,p,x,y,_) in sorted(positions.items())]
    (folder/'placement.json').write_text(json.dumps(dict(fps=24, frames=manifest), indent=2)+'\n')
    return positions, ranges


def draw_metrics(frame, number, venue):
    pen = ImageDraw.Draw(frame)
    if venue:
        TITLE(pen, venue, 540, 155, 56, CREAM, 880)
    for start,end,line in ((99,199,'0–0'), (352,379,'SAVE 1'), (426,462,'SAVE 2'), (570,625,'4–2'),
                           (679,739,'24 YEARS')):
        if start <= number < end:
            TITLE(pen, line, 540, 282 if not venue else 245, 118, GOLD, 900)
            break
    if 98 <= number < 150 or 593 <= number < 635:
        flags(pen, 1, 540, 52)


def picture(cues, total):
    opening = poster(1)
    opening.save(EXPORT/'poster-1080x1920.jpg',quality=95,subsampling=0)
    poster(2).save(EXPORT/'poster-2160x3840.jpg',quality=94,subsampling=0)
    placement, ranges = sprites(cues)
    black = Image.new('RGB', (W,H), '#121a31')
    command = ['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','24','-i','-',
               '-an','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p',str(HERE/'picture.mp4')]
    assembled = []
    with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
        for _ in range(COVER_FRAMES):
            encoder.stdin.write(opening.tobytes())
        cuts = [*CUTS, (total, '', 0.0, None)]
        for (start, name, source_in, x0), (end, *_remaining) in zip(cuts[:-1],cuts[1:],strict=True):
            is_wide = x0 is None
            length = end-start
            area = [0, 500, W, 608] if is_wide else [0, 345, W, 980]
            left = min(x0, 1280-794) if x0 is not None else None
            camera_crop = None if is_wide else [left, 0, left+794, 720]
            for index, source in zip(range(start,end),live_images(name,source_in,length),strict=True):
                x,y,w,h = area
                real = source if is_wide else source.crop(tuple(camera_crop))
                main = real.resize((w,h),Image.Resampling.BICUBIC)
                frame = Image.blend(STYLE['soft_background'](source), black, .56)
                frame.paste(main,(x,y))
                if left is not None and left + 794 < 1175:
                    mark = source.crop((1014,77,1180,207)).resize((156,122),Image.Resampling.BILINEAR)
                    frame.paste(mark,(896,80))
                venue = 'SÃO PAULO · 9 JULY 2014' if index < 85 else ''
                if 195 <= index < 214 or 293 <= index < 315 or 414 <= index < 447 or index >= 651:
                    venue = 'BUENOS AIRES'
                elif 506 <= index < 625:
                    venue = 'SÃO PAULO'
                draw_metrics(frame, index, venue)
                subtitle = next((line for a,b,line in cues if a<=index/FPS<b),None)
                if subtitle:
                    large = subtitle in EMPHASIS
                    TITLE(ImageDraw.Draw(frame), subtitle, 540, 1285 if is_wide else 1310,
                          118 if large else 108, GOLD if large else CREAM, 962)
                if index in placement:
                    _, _, sx, sy, cel = placement[index]
                    frame.paste(cel,(sx,sy),cel)
                if index >= 721:
                    EDITOR['paint_mark'](frame,285,397,1730)
                encoder.stdin.write(frame.tobytes())
            assembled.append(dict(first=start,end=end,camera=name,source_in=source_in,
                                  source_out=round(source_in+length/FPS,6),crop=camera_crop,area=area))
        encoder.stdin.close()
        assert encoder.wait() == 0
    record = dict(fps=24,frames=total,cuts=assembled,cover=[[0,COVER_FRAMES]],generated=ranges,
                  exact_winning_kick=dict(source=ARENA,source_in=84.29,output_first=506,output_end=601))
    (HERE/'103-edl.json').write_text(json.dumps(record,indent=2)+'\n')


def sound(cues, total):
    length = round(RATE*total/FPS)
    bed = np.zeros((length, 2), np.float32)
    t = np.arange(round(.57*RATE))/RATE
    rng = np.random.default_rng(1032014)
    for i,at in enumerate(np.arange(.12, length/RATE, .435)):
        start = round(at*RATE)
        n = min(len(t),length-start)
        pitch = (55., 51.91, 48.99, 65.41)[(i//6)%4]
        pulse = .049*np.sin(2*pi*pitch*t)*np.exp(-8*t)*(1-np.exp(-84*t))
        short = .006*rng.normal(size=len(t))*np.exp(-66*t)
        bed[start:start+n] += (pulse+short)[:n,None]*np.array((.87,1.))
    for a,_,line in cues:
        if line not in {'24 YEARS.','TWO SAVES.','RON VLAAR.','WESLEY SNEIJDER TOO.','FOUR–TWO.'}:
            continue
        start = round(a*RATE)
        n = min(len(t), length-start)
        thump = (.050*np.sin(2*pi*(88*t+.85*(1-np.exp(-26*t))))+.022*rng.normal(size=len(t)))*np.exp(-23*t)
        bed[start:start+n] += thump[:n,None]
    audio_in, camera_start = 85.6, 84.29
    burst = subprocess.check_output(['ffmpeg','-v','error','-ss',str(audio_in),'-i',str(MEDIA/f'{ARENA}.m4a'),
        '-t','2.73','-vn','-af','highpass=f=60,lowpass=f=8000','-ac','2','-ar',str(RATE),'-f','f32le','-'])
    roar = np.frombuffer(burst,dtype='<f4').reshape(-1,2).copy()
    fade = round(.18*RATE)
    roar[:fade] *= np.linspace(0,1,fade)[:,None]
    roar[-fade:] *= np.linspace(1,0,fade)[:,None]
    start = round((506/FPS + audio_in-camera_start)*RATE)
    bed[start:start+len(roar)] += roar*.27
    fade = round(.32*RATE)
    bed[-fade:] *= np.linspace(1,0,fade)[:,None]
    waveform = HERE/'103-music-and-foley.wav'
    with wave.open(str(waveform),'wb') as audio:
        audio.setparams((2,2,RATE,0,'NONE','not compressed'))
        audio.writeframes((32767*np.clip(bed,-1,1)).astype('<i2').tobytes())
    title = json.loads((HERE/'story.json').read_text())['title']
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(HERE/'picture.mp4'),'-i',str(HERE/'103-voice.wav'),'-i',str(waveform),
        '-filter_complex','[1:a]pan=stereo|c0=c0|c1=c0[v];[v][2:a]amix=inputs=2:normalize=0,loudnorm=I=-14.4:TP=-1.7:LRA=7,aresample=44100[a]',
        '-map','0:v:0','-map','[a]','-c:v','copy','-c:a','aac','-b:a','256k','-ar',str(RATE),'-t',str(total/FPS),
        '-movflags','+faststart','-metadata',f'title={title}',str(EXPORT/'103-romero-two-saves.mp4')],check=True)


def main():
    timing = json.loads((HERE/'103-voice-timing.json').read_text())
    EDITOR['captions'].__globals__['PHRASES'] = GROUPS
    cues = EDITOR['captions'](timing)
    total = max(CUTS[-1][0]+24, ceil((timing['duration']+1.35)*FPS))
    captions = ''.join(f'{i}\n{EDITOR["timecode"](a)} --> {EDITOR["timecode"](b)}\n{line}\n\n'
                       for i,(a,b,line) in enumerate(cues,1))
    (EXPORT/'103-romero-two-saves.srt').write_text(captions)
    picture(cues,total)
    sound(cues,total)


if __name__ == '__main__':
    main()
