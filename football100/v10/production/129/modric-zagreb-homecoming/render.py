"""Edit an eyewitness camera from Croatia's World Cup silver homecoming."""

import json
from math import ceil, pi
from pathlib import Path
import runpy
import subprocess as sp
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
PRODUCTION = HERE.parents[1]
EXPORT, MEDIA, ART = (HERE / part for part in ('export', 'media', 'art'))
MASTER = EXPORT / '129-modric-zagreb-homecoming.mp4'
FPS, W, H, RATE = 24, 1080, 1920, 44100
SOURCE = 'pHqS_oem-EE'
CREAM, RED, BLUE, DARK = '#fff2db', '#ff614f', '#9cdbfc', '#271b26'
TOOLS = runpy.run_path(str(PRODUCTION / '103/romero-two-saves/render.py'))
STYLE, EDITOR, TITLE, live_images = (TOOLS[name] for name in ('STYLE', 'EDITOR', 'TITLE', 'live_images'))
live_images.__globals__['MEDIA'] = MEDIA

CUTS = [
    (10, 145.85, (140, 63, 1172, 706)), (36, 155.76, (212, 41, 1065, 697)),
    (62, 132.03, (249, 86, 940, 707)), (88, 136.20, (121, 104, 1205, 708)),
    (114, 139.45, (186, 36, 1084, 701)), (139, 158.45, (158, 53, 1195, 716)),
    (164, 161.42, (122, 74, 1204, 709)), (190, 163.68, (160, 61, 1107, 705)),
    (216, 144.08, (125, 22, 1114, 705)), (241, 153.42, (184, 26, 1137, 711)),
    (267, 181.15, (249, 57, 1189, 705)), (293, 186.68, (172, 44, 1045, 710)),
    (320, 191.43, (214, 27, 1055, 713)), (347, 176.03, (178, 98, 973, 711)),
    (373, 169.45, (204, 64, 982, 706)), (399, 174.13, (220, 37, 926, 711)),
    (425, 197.32, (179, 52, 1206, 711)), (451, 200.38, (263, 57, 1042, 706)),
    (477, 190.15, (102, 47, 1056, 704)), (503, 192.95, (152, 64, 1063, 715)),
    (529, 204.68, (224, 18, 1094, 713)), (555, 195.76, (145, 42, 1168, 705)),
    (581, 184.46, (180, 51, 1175, 708)), (606, 188.37, (204, 42, 1167, 710)),
    (632, 159.86, (82, 59, 1204, 713)),
]
GROUPS = [
    [('THEY LOST', 2), ('THE FINAL.', 2), ('LOOK AT ZAGREB', 3), ('THE NEXT DAY.', 3)],
    [('ABOUT HALF A MILLION', 4), ('PEOPLE TURNED UP,', 3), ('ACROSS THE SQUARE', 3), ('AND THE STREETS.', 3)],
    [('LUKA MODRIĆ', 2), ('CAME HOME', 2), ('WITH THE GOLDEN BALL.', 4), ('ZLATKO DALIĆ', 2),
     ('HAD TAKEN CROATIA', 3), ('TO ITS FIRST FINAL.', 4)],
    [('BRONZE IN ’98.', 3), ('SILVER', 1), ('20 YEARS LATER.', 3)],
    [('THEIR BUS TOOK', 3), ('ALMOST 6 HOURS', 3), ('TO REACH', 2), ('THE SQUARE.', 2), ('FOR SECOND PLACE.', 3),
     ('WHAT WOULD IT TAKE', 4), ('TO GET YOUR CITY', 4), ('OUT LIKE THIS?', 3)],
]
FACTS = {'ABOUT HALF A MILLION': '≈500,000', 'WITH THE GOLDEN BALL.': 'GOLDEN BALL',
         'BRONZE IN ’98.': '1998', '20 YEARS LATER.': '2018', 'ALMOST 6 HOURS': '≈6 HOURS'}


def checker(draw, x, y, d):
    for row in range(5):
        for col in range(5):
            sx, sy = x + d*col, y + d*row
            draw.rectangle((sx, sy, sx+d, sy+d), fill=('#d92945' if (row+col)%2 == 0 else '#fff0d9'))


def photograph(person, target):
    with Image.open(MEDIA / f'{person}-2018.jpg') as source:
        photo = source.convert('RGB')
        return ImageOps.fit(photo, target, Image.Resampling.LANCZOS, centering=(.5, .37))


def poster(sprites, scale):
    width, height = W*scale, H*scale
    pic = Image.new('RGB', (width, height), '#1f2636')
    draw = ImageDraw.Draw(pic)
    for x in range(-4, 15):
        position = x*137*scale
        draw.polygon(((position, 0), (position+63*scale, 0),
                      (position+635*scale, height), (position+568*scale, height)), fill='#343045' if x%2 else '#3f283d')
    panel = sprites[1].copy()
    panel.thumbnail((475*scale, 645*scale))
    pic.paste(panel, (669*scale, 1054*scale), panel)
    for i, (slug, name, x, y, w, h, line) in enumerate([
        ('modric', 'LUKA MODRIĆ', 35, 229, 630, 824, 'CROATIA CAPTAIN · JUN 2018'),
        ('dalic', 'ZLATKO DALIĆ', 686, 407, 359, 563, 'HEAD COACH · JUN 2018'),
    ]):
        trim = CREAM if i == 0 else RED
        avatar = photograph(slug, ((w-12)*scale, (h-78)*scale))
        draw.rectangle((x*scale, y*scale, (x+w)*scale, (y+h)*scale), fill=trim)
        pic.paste(avatar, ((x+6)*scale, (y+6)*scale))
        draw.rectangle(((x+6)*scale, (y+h-70)*scale, (x+w-6)*scale, (y+h-6)*scale), fill=DARK)
        TITLE(draw, name, (x+w/2)*scale, (y+h-50)*scale, 51*scale, CREAM, (w-30)*scale)
        TITLE(draw, line, (x+w/2)*scale, (y+h-21)*scale, 31*scale, trim, (w-25)*scale)
    checker(draw, 510*scale, 26*scale, 11*scale)
    TITLE(draw, 'ZAGREB · 16 JULY 2018', 540*scale, 146*scale, 67*scale, CREAM, 973*scale)
    TITLE(draw, 'THEY LOST THE FINAL.', 537*scale, 1183*scale, 95*scale, CREAM, 974*scale)
    TITLE(draw, '500,000', 538*scale, 1373*scale, 184*scale, RED, 973*scale)
    TITLE(draw, 'TURNED UP.', 550*scale, 1517*scale, 98*scale, CREAM, 970*scale)
    EDITOR['paint_mark'](pic, 306*scale, 386*scale, 1720*scale)
    return pic


def overlays(cues):
    directory = ART / 'cel-sequence'
    directory.mkdir(exist_ok=True)
    with Image.open(ART / 'zagreb-fans-atlas.png') as source:
        atlas = source.convert('RGBA')
    sprites = []
    bounds_by_asset = (('fan-woman', 0, 437), ('fan-man', 437, 1079), ('silver-medal', 1079, 1536))
    for name, left, right in bounds_by_asset:
        tile = atlas.crop((left, 0, right, atlas.height))
        alpha = tile.getchannel('A').point(lambda value: value if value > 9 else 0)
        tile.putalpha(alpha)
        bounds = alpha.getbbox()
        assert bounds, name
        tile = tile.crop(bounds)
        tile.save(ART / f'{name}.png')
        sprites.append(tile)
    frame_art, art_ranges = {}, []
    for i, (phrase, length) in enumerate((('ABOUT HALF A MILLION', 11), ('ALMOST 6 HOURS', 10), ('SILVER', 11))):
        start = round(FPS*next(a for a, _, line in cues if line == phrase))+2
        art_ranges.append((start, start+length))
        sprite = sprites[i].copy()
        sprite.thumbnail((312, 343), Image.Resampling.LANCZOS)
        for index in range(length):
            figure = sprite.rotate(-4+index*8/(length-1), resample=Image.Resampling.BICUBIC, expand=True)
            opacity = min(1.0, (index+1)/3, (length-index)/3)
            figure.putalpha(figure.getchannel('A').point(lambda alpha: round(opacity*alpha)))
            layer = Image.new('RGBA', (381, 398))
            layer.alpha_composite(figure, (11+2*index, 33-index))
            layer.save(directory / f'{start+index:04d}.png')
            frame_art[start+index] = layer
    portraits = {}
    for phrase, slug, label in (('LUKA MODRIĆ', 'modric', 'MODRIĆ · JUN 2018'), ('ZLATKO DALIĆ', 'dalic', 'DALIĆ · JUN 2018')):
        start = round(FPS*next(a for a, _, line in cues if line == phrase))+1
        image = Image.new('RGB', (246, 326), DARK)
        draw = ImageDraw.Draw(image)
        draw.rectangle((0, 0, 245, 325), outline=CREAM, width=4)
        image.paste(photograph(slug, (234, 276)), (6, 6))
        TITLE(draw, label, 123, 302, 24, CREAM, 225)
        portraits[start] = image
    return sprites, frame_art, art_ranges, portraits


def picture(cues, frames):
    sprites, art, generated, portraits = overlays(cues)
    thumbnail = poster(sprites, 1)
    thumbnail.save(EXPORT / 'poster-1080x1920.jpg', quality=96, subsampling=0)
    poster(sprites, 2).save(EXPORT / 'poster-2160x3840.jpg', quality=94, subsampling=0)
    captions = {i: phrase for a, b, phrase in cues for i in range(ceil(a*FPS), ceil(b*FPS))}
    tint = Image.new('RGB', (W, H), DARK)
    pins = {i: photo for start, photo in portraits.items() for i in range(start, start+11)}
    audit = []
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920',
           '-r', '24', '-i', '-', '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16',
           '-pix_fmt', 'yuv420p', str(HERE / 'picture.mp4')]
    with sp.Popen(cmd, stdin=sp.PIPE) as encoder:
        for _ in range(CUTS[0][0]):
            encoder.stdin.write(thumbnail.tobytes())
        for (start, seek, crop), end in zip(CUTS, [cut[0] for cut in CUTS[1:]] + [frames], strict=True):
            ow, oh = crop[2]-crop[0], crop[3]-crop[1]
            h = min(1009, round(1080*oh/ow))//2*2
            w = min(1080, round(h*ow/oh))//2*2
            x, y = (W-w)//2, 293
            for i, native in zip(range(start, end), live_images(SOURCE, seek, end-start), strict=True):
                active = native.crop(crop)
                frame = Image.blend(STYLE['soft_background'](active), tint, .52)
                frame.paste(active.resize((w, h), Image.Resampling.BICUBIC), (x, y))
                draw = ImageDraw.Draw(frame)
                if start in (10, 36, 62, 88, 114):
                    TITLE(draw, 'ZAGREB · 16 JULY 2018', 540, 113, 56, CREAM, 950)
                line = captions.get(i)
                if line:
                    if line in FACTS:
                        if line == 'ABOUT HALF A MILLION':
                            checker(draw, 114, 182, 13)
                        TITLE(draw, FACTS[line], 540, 208, 108 if len(FACTS[line]) < 12 else 82, RED, 958)
                    TITLE(draw, line, 540, 1400, 108 if len(line) < 19 else 96, BLUE if line in FACTS else CREAM, 964)
                if i in art:
                    frame.paste(art[i], (552, 1491), art[i])
                if i in pins:
                    frame.paste(pins[i], (695, 1484))
                if i >= frames-41:
                    EDITOR['paint_mark'](frame, 302, 390, 1722)
                encoder.stdin.write(frame.tobytes())
            audit.append(dict(first=start, end=end, camera=SOURCE, source_in=seek,
                              source_out=round(seek+(end-start)/FPS, 9), crop=crop, area=[x, y, w, h]))
        encoder.stdin.close()
        assert encoder.wait() == 0
    record = dict(fps=FPS, frames=frames, cuts=audit, cover=[[0, CUTS[0][0]]], generated=generated,
                  genuine_stills=[[start, start+11] for start in portraits])
    (HERE / '129-edl.json').write_text(json.dumps(record, indent=2)+'\n')


def sound(cues, frames):
    total = frames/FPS
    pulse = np.arange(round(.65*RATE))/RATE
    bed = np.zeros((round(total*RATE), 2), np.float32)
    rng = np.random.default_rng(550)
    for n, offset in enumerate(np.arange(.20, total, .42)):
        start = round(offset*RATE)
        length = min(len(pulse), len(bed)-start)
        bass = (65.41, 55, 58.27, 49)[n//8%4]
        kick = np.sin(2*pi*(45*pulse+1.23*(1-np.exp(-14*pulse))))*np.exp(-17*pulse)
        chord = np.sin(2*pi*bass*pulse)*np.exp(-7*pulse)
        bed[start:start+length] += ((.035*(kick+chord)+.007*rng.normal(size=len(pulse))*np.exp(-43*pulse))[:length, None])
    for offset, _, phrase in cues:
        if phrase not in FACTS:
            continue
        start = round(offset*RATE)
        n = min(len(pulse), len(bed)-start)
        strike = np.sin(2*pi*(53*pulse+1.4*(1-np.exp(-17*pulse))))+.3*rng.normal(size=len(pulse))
        bed[start:start+n] += (.052*strike*np.exp(-22*pulse))[:n, None]
    fade = round(.35*RATE)
    bed[-fade:] *= np.linspace(1., 0., fade)[:, None]
    stem = HERE / '129-score.wav'
    with wave.open(str(stem), 'wb') as audio:
        audio.setparams((2, 2, RATE, 0, 'NONE', 'not compressed'))
        audio.writeframes((32767*np.clip(bed,-1,1)).astype('<i2').tobytes())
    title = json.loads((HERE / 'story.json').read_text())['title']
    sp.run(['ffmpeg', '-v', 'error', '-y', '-i', str(HERE / 'picture.mp4'), '-i', str(HERE / '129-voice.wav'), '-i', str(stem),
            '-filter_complex', '[1:a]pan=stereo|c0=c0|c1=c0[voice];[voice][2:a]amix=inputs=2:normalize=0,loudnorm=I=-14.4:TP=-2.4:LRA=7,aresample=44100[a]',
            '-map', '0:v:0', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-ar', str(RATE),
            '-t', str(total), '-movflags', '+faststart', '-metadata', f'title={title}', str(MASTER)], check=True)


def main():
    timing = json.loads((HERE / '129-voice-timing.json').read_text())
    EDITOR['captions'].__globals__['PHRASES'] = GROUPS
    cues = EDITOR['captions'](timing)
    frames = max(CUTS[-1][0]+29, ceil((timing['duration']+.70)*FPS))
    MASTER.with_suffix('.srt').write_text(''.join(f'{i}\n{EDITOR["timecode"](a)} --> {EDITOR["timecode"](b)}\n{line}\n\n'
                                                for i, (a, b, line) in enumerate(cues, 1)))
    picture(cues, frames)
    sound(cues, frames)


if __name__ == '__main__':
    main()
