#!/usr/bin/env python3
"""Render the 112 archive-led, captioned internal master at 24 fps."""

from bisect import bisect_right
from collections import Counter
from functools import lru_cache
import json
from math import ceil, pi
from pathlib import Path
import subprocess
import tempfile
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = HERE / 'export'
WIDTH, HEIGHT, FPS = 1080, 1920, 24
NAVY, BLACK, WHITE, GOLD, MUTED = '#102339', '#071323', '#fff4df', '#ffc65a', '#d2dde9'
BARLOW = ROOT / 'v8/brand/Barlow.woff2'
INTER = ROOT / 'v8/brand/Inter.woff2'
ASSETS = {
    'maddison': ('RANGERS v SPURS · 12 DEC 2024', 'JIM EASTON / CC0', (175, 0, 1361, 1158)),
    'maddison-warmup': ('SPURS v PALACE · 2 MAR 2024', 'KRISPYKRUMPETS / CC BY 4.0', (85, 0, 1264, 1152)),
    'robertson': ('FULHAM v LIVERPOOL · 6 APR 2025', 'TIMMY96 / CC0', (28, 8, 1167, 1124)),
    'roefs': ('BRENTFORD v SUNDERLAND · 5 SEP 2026', 'TIMMY96 / CC0', (155, 22, 2562, 2364)),
    'stadium': ('SUNDERLAND v NEWCASTLE · 14 DEC 2025', 'QUINTIN SOLOVIEV / CC BY 4.0', (0, 0, 5712, 3808)),
}
# Scene edges follow the same spoken words in the narration and the remapped SRT.
SHOTS = [
    (0.00, 'poster', 'poster-1080x1920', '', ''),
    (.58, 'photo', 'maddison', 'STRAIGHT FROM THE CORNER', 'JAMES MADDISON'),
    (3.72, 'photo', 'maddison-warmup', 'ONE PLAYER. TWO GOALS.', '35′ / 70′'),
    (6.15, 'photo', 'robertson', '35′ · ROBERTSON', 'CUTBACK'),
    (9.40, 'comic', 'flick', '35′ · MADDISON', 'NEAR-POST FLICK'),
    (12.35, 'photo', 'maddison', 'SUNDERLAND 0–1 SPURS', '35′ · MADDISON'),
    (14.37, 'photo', 'stadium', 'STADIUM OF LIGHT', '29 NOV 2026 · MATCH CONTEXT'),
    (17.08, 'photo', 'maddison-warmup', '70′ · A SPURS CORNER', 'SUNDERLAND 0–1 SPURS'),
    (19.65, 'comic', 'corner', '70′ · THE CORNER', 'RIGHT-FOOTED'),
    (21.23, 'photo', 'roefs', 'WATCH THE FAR POST', 'ROBIN ROEFS'),
    (24.36, 'diagram', 'flight', '70′ · INSWINGING CORNER', 'SCHEMATIC FLIGHT PATH'),
    (26.92, 'comic', 'over', 'OVER THE KEEPER', '70′ · ROBIN ROEFS'),
    (30.23, 'photo', 'roefs', 'NO OTHER TOUCH', 'THE BALL KEEPS CURLING'),
    (32.22, 'comic', 'post', 'IN OFF THE FAR POST', '70′ · NO OTHER TOUCH'),
    (34.80, 'photo', 'maddison', '35′ · A TEAM-MATE’S PASS', '70′ · DIRECT FROM A CORNER'),
    (36.74, 'photo', 'robertson', '35′ · ALONG THE GRASS', 'ROBERTSON → MADDISON'),
    (38.20, 'photo', 'roefs', '70′ · OVER EVERYONE', 'NO OTHER TOUCH'),
    (40.40, 'photo', 'maddison-warmup', 'A SPURS FIRST', 'PREMIER LEAGUE'),
    (43.10, 'photo', 'stadium', 'SUNDERLAND 0–2 TOTTENHAM', 'FULL TIME · 29 NOV 2026'),
    (46.50, 'photo', 'roefs', 'COME OUT OR STAY BACK?', 'WHAT WOULD YOU DO?'),
    (49.72, 'photo', 'maddison', 'ABOUTFOOTBALL.UK', 'SEE THE FULL NUMBERS'),
    (52.54, 'photo', 'maddison-warmup', 'ABOUTFOOTBALL.UK', 'SEE THE FULL NUMBERS'),
]


@lru_cache(maxsize=66)
def font(size, display=True):
    face = ImageFont.truetype(BARLOW if display else INTER, size)
    if not display:
        face.set_variation_by_axes([680, 0])
    return face


def label(draw, pos, value, size, colour, *, display=True, width=875, anchor='lt'):
    while draw.textlength(value, font=font(size, display)) > width:
        size -= 1
    draw.text(pos, value, font=font(size, display), fill=colour, anchor=anchor)


def crop_zoom(image, size, position, reverse=False, zoom_factor=.041):
    width, height = size
    image_w, image_h = image.size
    zoom = 1.012 + zoom_factor * (position if not reverse else 1 - position)
    base_w = width / max(width / image_w, height / image_h)
    base_h = height / max(width / image_w, height / image_h)
    box_w, box_h = base_w / zoom, base_h / zoom
    ox = (image_w - box_w) / 2 + (image_w - box_w) * .11 * (2 * position - 1)
    oy = (image_h - box_h) / 2
    return image.resize(size, Image.Resampling.BICUBIC, (ox, oy, ox + box_w, oy + box_h))


def load_image(path):
    with Image.open(path) as image:
        return ImageOps.exif_transpose(image).convert('RGB')


def prepare_assets():
    archive = {}
    for key, (_, _, crop) in ASSETS.items():
        image = load_image(HERE / 'archive' / f'{key}.jpg').crop(crop)
        image.thumbnail((1450, 1600), Image.Resampling.LANCZOS)
        archive[key] = image
    sheet = load_image(HERE / 'art' / 'match-key-sheet.png')
    width, height = sheet.size
    panels = {}
    for key, column, row in (('flick', 0, 0), ('corner', 1, 0), ('over', 0, 1), ('post', 1, 1)):
        left, top = (width * column) // 2, (height * row) // 2
        right, bottom = (width * (column + 1)) // 2, (height * (row + 1)) // 2
        panels[key] = sheet.crop((left + 4, top + 5, right - 4, bottom - 5))
    flight = load_image(HERE / 'art' / 'keeper-flight-keys.png')
    fw, fh = flight.size
    for i, (column, row) in enumerate(((0,0), (1,0), (0,1), (1,1))):
        panels[f'flight-{i}'] = flight.crop((fw*column//2+4, fh*row//2+4, fw*(column+1)//2-4, fh*(row+1)//2-4))
    plate = ImageOps.fit(load_image(HERE / 'art' / 'fictional-corner.png'), (WIDTH, HEIGHT))
    tint = Image.new('RGB', (WIDTH, HEIGHT), NAVY)
    return archive, panels, Image.blend(plate, tint, .60), load_image(OUT / 'poster-1080x1920.jpg')


def curve(draw, progress):
    draw.rounded_rectangle((76, 434, 1007, 1267), 27, fill='#163c3f', outline=GOLD, width=5)
    draw.line([(148, 1054), (905, 1054), (905, 553), (148, 553), (148, 1054)], fill=WHITE, width=5)
    draw.rectangle((148, 646, 410, 963), outline='#c4d7d1', width=4)
    draw.rectangle((148, 736, 282, 873), outline='#c4d7d1', width=4)
    draw.arc((123, 1026, 181, 1082), 270, 360, fill=WHITE, width=4)
    draw.rectangle((109, 738, 147, 864), outline=WHITE, width=4)
    for py in (738, 864):
        draw.ellipse((141, py-7, 155, py+7), fill=WHITE)
    draw.ellipse((228, 827, 257, 856), fill='#80d6e5')
    label(draw, (275, 824), 'KEEPER', 30, WHITE, display=False)
    label(draw, (173, 692), 'FAR POST', 29, WHITE, display=False)
    label(draw, (173, 1075), 'CORNER', 30, WHITE, display=False)
    # A perspective-free schematic of launch, arc into the field, then bend back inside the far upright.
    start, control_a, control_b, end = (150, 1047), (455, 928), (313, 750), (137, 751)
    if progress < .99:
        progress = max(.035, min(1.0, (progress - .05) / .81))
    path = []
    path_samples = 80
    for i in range(path_samples):
        p = progress * i / (path_samples - 1)
        q = 1 - p
        path.append(tuple(round(q**3 * a + 3*q*q*p*b + 3*q*p*p*c + p**3*d) for a,b,c,d in zip(start, control_a, control_b, end)))
    draw.line(path, fill=BLACK, width=22, joint='curve')
    draw.line(path, fill=GOLD, width=10, joint='curve')
    bx, by = path[-1]
    draw.ellipse((bx-13, by-13, bx+13, by+13), fill=WHITE, outline=BLACK, width=3)
    label(draw, (125, 1144), 'SCHEMATIC • TOP VIEW', 28, MUTED, display=False)
    label(draw, (125, 1187), 'ILLUSTRATIVE POSITIONS', 24, MUTED, display=False)


def paint_frame(kind, key, heading, detail, progress, caption, layers, index):
    photos, panels, plate, poster = layers
    if kind == 'poster':
        return poster
    picture = plate.copy()
    draw = ImageDraw.Draw(picture)
    draw.rectangle((70, 217, 1010, 388), fill=BLACK)
    draw.rectangle((70, 217, 80, 388), fill=GOLD)
    label(draw, (103, 237), heading, 92, WHITE)
    label(draw, (106, 329), detail, 38, GOLD, display=False)
    if kind == 'diagram':
        curve(draw, progress)
    else:
        photo = kind == 'photo'
        if key == 'over':
            panel_key = 'flight-0' if progress < .24 else 'flight-1' if progress < .54 else 'flight-2'
        elif key == 'post' and progress >= .62:
            panel_key = 'flight-3'
        else:
            panel_key = key
        correct = photos[key] if photo else panels[panel_key]
        if photo and key == 'stadium':
            width, height, y = 926, 670, 499
        else:
            width, height, y = 926, 907 if photo else 852, 433
        draw.rectangle((70, y-6, 1010, y+height+6), fill=GOLD if not photo else '#d3b27e')
        # A short controlled crop advance at each cut keeps the subject legible during the full shot.
        picture.paste(crop_zoom(correct, (width, height), progress, index % 2, .055 if photo else .10), (77, y))
        if photo:
            context, credit = ASSETS[key][:2]
            draw.rectangle((77, y+height-99, 1003, y+height), fill=BLACK)
            label(draw, (99, y+height-85), 'ARCHIVE • ' + context, 32, WHITE, display=False)
            label(draw, (99, y+height-42), credit, 27, MUTED, display=False)
        else:
            draw.rectangle((77, y+height-53, 1003, y+height), fill=BLACK)
            label(draw, (99, y+height-42), 'ILLUSTRATED RECONSTRUCTION', 29, WHITE, display=False)
            fill = min(926, round(926 * progress))
            draw.rectangle((77, y+height+8, 77+fill, y+height+14), fill=GOLD)
    if caption:
        size = 69
        while draw.textlength(caption, font=font(size)) > 840:
            size -= 1
        text_w = round(draw.textlength(caption, font=font(size)))
        draw.rounded_rectangle((max(75, 540-text_w//2-31), 1418, min(1007, 540+text_w//2+31), 1515), 14, fill=BLACK)
        draw.text((540, 1465), caption, fill=WHITE, font=font(size), anchor='mm')
    draw.line((78, 1569, 1002, 1569), fill='#6d8392', width=2)
    label(draw, (81, 1579), 'ABOUTFOOTBALL.UK', 31, WHITE, display=False)
    return picture


def timecode(seconds):
    ms = round(seconds * 1000)
    return f'00:{ms // 60000:02d}:{(ms // 1000) % 60:02d},{ms % 1000:03d}'


def captions(timing):
    out = []
    for beat in timing['beats']:
        words = beat['words']
        for start in range(0, len(words), 3):
            group = words[start:start+3]
            text = ' '.join(x['word'] for x in group)
            text = text.replace('Roofs', 'Roefs').replace('U K.', 'UK.')
            out.append((group[0]['start'], group[-1]['end'], text))
    # Adjacent inferred word times can touch, so millisecond equality is valid.
    assert all(0 <= a < b for a,b,_ in out)
    assert all(a <= b for a,b in zip([row[0] for row in out], [row[0] for row in out][1:]))
    (OUT / '112.srt').write_text(''.join(f'{i}\n{timecode(a)} --> {timecode(b)}\n{text}\n\n' for i,(a,b,text) in enumerate(out,1)))
    return out


def original_score(path, duration):
    rate = 44100
    samples = np.zeros(ceil(rate*duration), np.float32)
    # Original low tonal accents and brushed percussion give the speech space.
    rng = np.random.default_rng(112)
    for i, second in enumerate(np.arange(.20, duration-1.10, .45)):
        begin = round(second * rate)
        length = min(round(.25 * rate), len(samples)-begin)
        time = np.arange(length) / rate
        pitch = (55, 55, 65.406, 49)[(i // 8) % 4]
        strength = .062 if i % 4 == 0 else .024
        tonal = np.sin(2*pi*pitch*time) + .21*np.sin(4*pi*pitch*time)
        envelope = (1 - np.exp(-time*110)) * np.exp(-time * (19 if i % 4 == 0 else 31))
        noise = rng.normal(0, .009, length) * np.exp(-time*67)
        samples[begin:begin+length] += strength*tonal*envelope + noise
    for second, pitch in ((9.65, 111), (20.18, 123), (24.43, 104), (32.90, 237), (43.1, 92)):
        begin = round(second * rate)
        time = np.arange(round(.34 * rate)) / rate
        ring = .054 * np.sin(2*pi*pitch*time) * (1-np.exp(-time*160))*np.exp(-time*22)
        samples[begin:begin+len(time)] += ring
    with wave.open(str(path), 'wb') as audio:
        audio.setparams((1, 2, rate, 0, 'NONE', 'not compressed'))
        audio.writeframes((samples.clip(-1,1)*32767).astype('<i2').tobytes())


def render():
    timing = json.loads((HERE / '112-voice-timing.json').read_text())
    total = round((timing['duration']+.56)*FPS)
    assert 45*FPS <= total <= 58*FPS
    edges = [round(shot[0]*FPS) for shot in SHOTS] + [total]
    assert all(0 < b-a <= 3.5*FPS for a,b in zip(edges, edges[1:]))
    counts = Counter()
    timeline = []
    for (a,b), (_,kind,key,heading,detail) in zip(zip(edges,edges[1:]), SHOTS):
        shot = {'first_frame':a,'end_frame':b,'kind':kind,'asset':key,'overlay':heading,'detail':detail}
        if key == 'over':
            shot['key_order'] = ['flight-0', 'flight-1', 'flight-2']
        if key == 'post':
            shot['key_order'] = ['post', 'flight-3']
        timeline.append(shot)
        counts[kind] += b-a
    assert counts['photo']/total >= .70
    (HERE / 'render-plan.json').write_text(json.dumps({'fps':FPS,'total_frames':total,'duration':total/FPS,'frames_by_kind':dict(counts),'exact_match_frames':0,'timeline':timeline}, ensure_ascii=False,indent=2)+'\n')
    texts = captions(timing)
    starts = [a for a,_,_ in texts]
    layers = prepare_assets()
    with tempfile.TemporaryDirectory() as temp:
        video = Path(temp) / 'picture.mp4'
        command = ['ffmpeg','-hide_banner','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{WIDTH}x{HEIGHT}','-r',str(FPS),'-i','-',
                   '-vf','scale=1080:1920:out_color_matrix=bt709:out_range=tv,format=yuv420p','-an','-c:v','libx264','-preset','veryfast','-crf','19',
                   '-threads','4','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',str(video)]
        with subprocess.Popen(command, stdin=subprocess.PIPE, bufsize=WIDTH*HEIGHT*3) as encoder:
            for i, shot in enumerate(timeline):
                first, end = shot['first_frame'], shot['end_frame']
                for frame in range(first,end):
                    seconds = frame/FPS
                    at = bisect_right(starts,seconds)-1
                    caption = texts[at][2] if at >= 0 and seconds <= texts[at][1]+.09 else ''
                    pic = paint_frame(shot['kind'],shot['asset'],shot['overlay'],shot['detail'],(frame-first)/max(1,end-first-1),caption,layers,i)
                    encoder.stdin.write(pic.tobytes())
                print(f'Shot {i+1:02}/{len(timeline)}', flush=True)
            encoder.stdin.close()
            if encoder.wait():
                raise RuntimeError('Picture did not encode')
        duration = total / FPS
        score = OUT / 'original-score.wav'
        original_score(score, duration)
        mix = ('[1:a]aformat=channel_layouts=stereo,highpass=f=70,apad[voice];'
               '[2:a]aformat=channel_layouts=stereo[score];'
               f'[voice][score]amix=inputs=2:duration=shortest:normalize=0,atrim=duration={duration},'
               f'afade=t=out:st={duration-.55}:d=0.55,loudnorm=I=-14:TP=-1.60:LRA=7,aresample=44100[a]')
        subprocess.run(['ffmpeg','-v','error','-y','-i',str(video),'-i',str(HERE/'112-voice.wav'),'-i',str(score),'-filter_complex',mix,
                        '-map','0:v:0','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',str(OUT/'112-archive-review.mp4')],check=True)
    print(f'{total/FPS:.3f}s · {total} frames · {counts["photo"]/total:.2%} authentic archive stills')


if __name__ == '__main__':
    render()
