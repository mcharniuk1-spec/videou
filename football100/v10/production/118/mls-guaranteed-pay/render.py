"""Edit two MLS press-camera sources for the guaranteed-pay comparison."""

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
MASTER = EXPORT / '118-mls-guaranteed-pay.mp4'
FPS, W, H, RATE = 24, 1080, 1920, 44100
MESSI, SON = 'mls-messi-training', 'mls-son-training'
PINK, PALE, GOLD, DARK = '#ffa9cf', '#fff6e8', '#ffd688', '#271923'
TOOLS = runpy.run_path(str(PRODUCTION / '103/romero-two-saves/render.py'))
STYLE, EDITOR, TITLE, live_images = (TOOLS[name] for name in ('STYLE', 'EDITOR', 'TITLE', 'live_images'))
live_images.__globals__['MEDIA'] = MEDIA

CUTS = [
    (10, MESSI, 46.14, (161, 67, 693, 681)), (40, MESSI, 77.95, (262, 50, 962, 707)),
    (67, MESSI, 16.97, (109, 88, 1179, 702)), (93, MESSI, 100.12, (320, 71, 1050, 703)),
    (120, MESSI, 22.95, (184, 70, 1019, 701)), (145, MESSI, 36.10, (493, 21, 1076, 710)),
    (171, MESSI, 53.38, (224, 89, 737, 703)), (196, MESSI, 79.16, (226, 89, 896, 713)),
    (219, MESSI, 114.94, (217, 101, 923, 705)), (244, MESSI, 86.14, (91, 123, 1238, 705)),
    (272, MESSI, 8.32, (111, 32, 1138, 703)), (297, MESSI, 74.59, (389, 100, 1040, 705)),
    (322, MESSI, 62.98, (101, 89, 1196, 709)), (347, MESSI, 102.96, (203, 85, 1008, 710)),
    (373, MESSI, 97.31, (136, 71, 763, 700)), (392, SON, 0.18, (474, 75, 918, 712)),
    (419, SON, 17.68, (246, 30, 1018, 716)), (446, SON, 4.82, (157, 88, 812, 712)),
    (472, SON, 25.60, (248, 76, 951, 711)), (500, MESSI, 30.14, (284, 69, 910, 709)),
    (525, MESSI, 41.32, (543, 56, 1216, 710)), (552, MESSI, 56.06, (99, 85, 960, 708)),
    (579, MESSI, 105.15, (456, 95, 1196, 714)), (606, MESSI, 64.15, (217, 83, 946, 710)),
    (632, MESSI, 113.18, (264, 52, 954, 706)), (656, MESSI, 107.94, (316, 95, 1079, 704)),
]
GROUPS = [
    [('ONE PLAYER.', 2), ('25 ROSTERS.', 2), ('MESSI’S NUMBER', 2), ('IS BIGGER.', 2)],
    [('THE MLS', 2), ('PLAYERS’ UNION', 2), ('PUTS HIS', 2), ('GUARANTEED PAY', 2), ('AT $28.33M.', 7)],
    [('ADD EVERY', 2), ('LISTED PLAYER', 2), ('AT EACH', 2), ('RIVAL CLUB.', 2), ('ONLY 4 CLUBS', 3), ('CLEAR THAT NUMBER.', 3)],
    [('EVEN SON,', 2), ('NUMBER 4', 2), ('ON THE LIST,', 3), ('IS AT $11.15M.', 6)],
    [('THE CATCH?', 2), ('ONLY PART', 2), ('OF A DESIGNATED', 3), ('PLAYER’S PAY', 2), ('COUNTS TOWARDS', 2),
     ('THE SALARY CAP.', 3), ('WHERE WOULD YOU', 3), ('SPEND THE MONEY?', 3)],
]
NUMBERS = {'25 ROSTERS.': '25 / 29 RIVALS', 'AT $28.33M.': '$28.33M', 'RIVAL CLUB.': '29 RIVAL CLUBS',
           'ONLY 4 CLUBS': '4 OF 29', 'IS AT $11.15M.': '$11.15M', 'THE SALARY CAP.': 'DESIGNATED PLAYER RULE'}


def flags(draw, scale):
    x, y = 418, 36
    for i, colour in enumerate(('#7cbdea', '#ffffff', '#7cbdea')):
        draw.rectangle(((x)*scale, (y+i*17)*scale, (x+92)*scale, (y+(i+1)*17)*scale), fill=colour)
    draw.ellipse(((x+41)*scale, (y+19)*scale, (x+51)*scale, (y+30)*scale), fill=GOLD)
    draw.rectangle((566*scale, y*scale, 658*scale, (y+51)*scale), fill='white')
    draw.pieslice((601*scale, (y+13)*scale, 625*scale, (y+37)*scale), 180, 360, fill='#ce354c')
    draw.pieslice((601*scale, (y+13)*scale, 625*scale, (y+37)*scale), 0, 180, fill='#325bac')


def poster(sprites, scale):
    size = (W*scale, H*scale)
    result = Image.new('RGB', size, DARK)
    draw = ImageDraw.Draw(result)
    for i in range(-7, 17):
        y = i * 114
        draw.polygon([(0, (y+210)*scale), (W*scale, (y-105)*scale),
                      (W*scale, (y-31)*scale), (0, (y+284)*scale)], fill=('#372233' if i%2 else '#4c2b43'))
    comic = sprites[2].copy()
    comic.thumbnail((550*scale, 600*scale), Image.Resampling.LANCZOS)
    result.paste(comic, (550*scale, 980*scale), comic)
    profiles = [
        ('messi-berlin-2025.jpg', (520, 265, 3005, 3580), 35, 213, 641, 840, PINK, 'LIONEL MESSI', 'INTER MIAMI · SEP 2025'),
        ('son-mls-training-photo.jpg', (1545, 350, 2307, 1530), 700, 380, 343, 560, GOLD, 'SON HEUNG-MIN', 'LAFC TRAINING'),
    ]
    for file, crop, x, y, w, h, accent, name, team in profiles:
        with Image.open(MEDIA / file) as photo:
            pic = ImageOps.fit(photo.crop(crop).convert('RGB'), ((w-12)*scale, (h-81)*scale), Image.Resampling.LANCZOS)
        draw.rectangle((x*scale, y*scale, (x+w)*scale, (y+h)*scale), fill=accent)
        result.paste(pic, ((x+6)*scale, (y+6)*scale))
        draw.rectangle(((x+6)*scale, (y+h-74)*scale, (x+w-6)*scale, (y+h-6)*scale), fill=DARK)
        TITLE(draw, name, (x+w/2)*scale, (y+h-56)*scale, 49*scale, PALE, (w-30)*scale)
        TITLE(draw, team, (x+w/2)*scale, (y+h-23)*scale, 29*scale, accent, (w-20)*scale)
    flags(draw, scale)
    TITLE(draw, 'MLS PAY · 2026', 540*scale, 144*scale, 75*scale, PALE, 930*scale)
    TITLE(draw, '$28.33M', 510*scale, 1223*scale, 179*scale, PINK, 969*scale)
    TITLE(draw, '25 CLUBS BELOW HIM', 540*scale, 1435*scale, 99*scale, PALE, 970*scale)
    EDITOR['paint_mark'](result, 308*scale, 385*scale, 1705*scale)
    return result


def cels(cues):
    folder = ART / 'cel-sequence'
    folder.mkdir(exist_ok=True)
    with Image.open(ART / 'mls-salary-objects-atlas.png') as image:
        atlas = image.convert('RGBA')
    sprites = []
    for i, name in enumerate(('roster-shirts', 'ball-and-coins', 'roster-chart')):
        tile = atlas.crop((i*atlas.width//3, 0, (i+1)*atlas.width//3, atlas.height))
        alpha = tile.getchannel('A').point(lambda value: value if value > 9 else 0)
        tile.putalpha(alpha)
        bounds = alpha.getbbox()
        assert bounds, name
        sprite = tile.crop(bounds)
        sprite.save(ART / f'{name}.png')
        sprites.append(sprite)
    overlays, ranges = {}, []
    for i, (phrase, length) in enumerate((('25 ROSTERS.', 13), ('AT $28.33M.', 16), ('ONLY 4 CLUBS', 13))):
        start = round(FPS * next(a for a, _, line in cues if line == phrase)) + 3
        ranges.append((start, start + length))
        sprite = sprites[i].copy()
        sprite.thumbnail((325, 360), Image.Resampling.LANCZOS)
        for n in range(length):
            tilt = -3 + n*6/(length-1)
            motion = sprite.rotate(tilt, resample=Image.Resampling.BICUBIC, expand=True)
            alpha = min(1.0, (n+1)/3, (length-n)/3)
            motion.putalpha(motion.getchannel('A').point(lambda value: round(value*alpha)))
            layer = Image.new('RGBA', (381, 409))
            layer.alpha_composite(motion, (8+n*2, 30-n))
            layer.save(folder / f'{start+n:04d}.png')
            overlays[start+n] = layer
    return sprites, overlays, ranges


def picture(cues, frames):
    sprites, art, generated = cels(cues)
    thumbnail = poster(sprites, 1)
    thumbnail.save(EXPORT / 'poster-1080x1920.jpg', quality=96, subsampling=0)
    poster(sprites, 2).save(EXPORT / 'poster-2160x3840.jpg', quality=94, subsampling=0)
    captions = {i: phrase for a, b, phrase in cues for i in range(ceil(a*FPS), ceil(b*FPS))}
    tint = Image.new('RGB', (W, H), DARK)
    edl = []
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920',
           '-r', '24', '-i', '-', '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16',
           '-pix_fmt', 'yuv420p', str(HERE / 'picture.mp4')]
    with sp.Popen(cmd, stdin=sp.PIPE) as encoder:
        for _ in range(CUTS[0][0]):
            encoder.stdin.write(thumbnail.tobytes())
        for (start, source, seek, crop), end in zip(CUTS, [cut[0] for cut in CUTS[1:]] + [frames], strict=True):
            ow, oh = crop[2]-crop[0], crop[3]-crop[1]
            h = min(991, round(1080*oh/ow))//2*2
            w = min(1080, round(h*ow/oh))//2*2
            x, y = (W-w)//2, 323
            for i, native in zip(range(start, end), live_images(source, seek, end-start), strict=True):
                active = native.crop(crop)
                frame = Image.blend(STYLE['soft_background'](active), tint, .67)
                frame.paste(active.resize((w, h), Image.Resampling.BICUBIC), (x, y))
                draw = ImageDraw.Draw(frame)
                if start in (10, 40, 67, 93):
                    TITLE(draw, 'INTER MIAMI TRAINING', 540, 139, 59, PALE, 880)
                if source == SON:
                    TITLE(draw, 'SON HEUNG-MIN · LAFC', 540, 139, 59, GOLD, 919)
                line = captions.get(i)
                if line:
                    if line in NUMBERS:
                        TITLE(draw, NUMBERS[line], 540, 245, 111 if len(NUMBERS[line]) < 12 else 70, PINK, 970)
                    TITLE(draw, line, 540, 1432, 107 if len(line) < 18 else 99, GOLD if line in NUMBERS else PALE, 970)
                if i in art:
                    frame.paste(art[i], (555, 1491), art[i])
                if i >= frames-46:
                    EDITOR['paint_mark'](frame, 297, 391, 1718)
                encoder.stdin.write(frame.tobytes())
            edl.append(dict(first=start, end=end, camera=source, source_in=seek,
                            source_out=round(seek+(end-start)/FPS, 9), crop=crop, area=[x, y, w, h]))
        encoder.stdin.close()
        assert encoder.wait() == 0
    record = dict(fps=FPS, frames=frames, cuts=edl, cover=[[0, CUTS[0][0]]], generated=generated)
    (HERE / '118-edl.json').write_text(json.dumps(record, indent=2) + '\n')


def sound(cues, frames):
    total = frames / FPS
    sample = np.arange(round(.5 * RATE))/RATE
    bed = np.zeros((round(total*RATE), 2), np.float32)
    rng = np.random.default_rng(118)
    for i, offset in enumerate(np.arange(.12, total, .45)):
        start = round(offset*RATE)
        n = min(len(sample), len(bed)-start)
        bass = (51.91, 61.74, 46.25, 55)[i//8%4]
        wavelet = np.sin(2*pi*bass*sample)*np.exp(-7*sample)
        wavelet += .57*np.sin(2*pi*(45*sample+1.04*(1-np.exp(-14*sample))))*np.exp(-18*sample)
        bed[start:start+n] += ((.05*wavelet + .007*rng.normal(size=len(sample))*np.exp(-47*sample))[:n, None])
    for offset, _, phrase in cues:
        if phrase not in NUMBERS:
            continue
        start = round(offset*RATE)
        n = min(len(sample), len(bed)-start)
        contact = np.sin(2*pi*(64*sample+1.9*(1-np.exp(-18*sample)))) + .33*rng.standard_normal(len(sample))
        bed[start:start+n] += (.052*contact*np.exp(-25*sample))[:n, None]
    fade = round(.31*RATE)
    bed[-fade:] *= np.linspace(1., 0., fade)[:, None]
    stem = HERE / '118-score.wav'
    with wave.open(str(stem), 'wb') as audio:
        audio.setparams((2, 2, RATE, 0, 'NONE', 'not compressed'))
        audio.writeframes((32767*np.clip(bed, -1, 1)).astype('<i2').tobytes())
    title = json.loads((HERE / 'story.json').read_text())['title']
    sp.run(['ffmpeg', '-v', 'error', '-y', '-i', str(HERE / 'picture.mp4'), '-i', str(HERE / '118-voice.wav'), '-i', str(stem),
            '-filter_complex', '[1:a]pan=stereo|c0=c0|c1=c0[voice];[voice][2:a]amix=inputs=2:normalize=0,loudnorm=I=-14.4:TP=-2.4:LRA=7,aresample=44100[a]',
            '-map', '0:v:0', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-ar', str(RATE),
            '-t', str(total), '-movflags', '+faststart', '-metadata', f'title={title}', str(MASTER)], check=True)


def main():
    timing = json.loads((HERE / '118-voice-timing.json').read_text())
    EDITOR['captions'].__globals__['PHRASES'] = GROUPS
    cues = EDITOR['captions'](timing)
    frames = max(CUTS[-1][0] + 25, ceil((timing['duration'] + .65)*FPS))
    captions = ''.join(f'{i}\n{EDITOR["timecode"](a)} --> {EDITOR["timecode"](b)}\n{line}\n\n'
                       for i, (a, b, line) in enumerate(cues, 1))
    MASTER.with_suffix('.srt').write_text(captions)
    picture(cues, frames)
    sound(cues, frames)


if __name__ == '__main__':
    main()
