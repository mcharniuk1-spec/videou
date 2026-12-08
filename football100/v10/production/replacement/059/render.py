#!/usr/bin/env python3
"""Assemble the original CWC view and the illustrated Palmer scoring sequence."""

import argparse
import json
from functools import lru_cache
from pathlib import Path
import runpy
import subprocess as sp

from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parent
ART = ROOT / 'art'
MEDIA = ROOT / 'media'
BRAND = ROOT.parents[3] / 'brand' / 'portrait'
SOURCE = MEDIA / 'whitehouse-cwc.webm'
CORE = runpy.run_path(str(ROOT.parents[1] / '176' / 'render.py'))
label, box, at, rgba, caption = (CORE[key] for key in ('label', 'box', 'at', 'rgba', 'caption'))
W, H, FPS = 1080, 1920, 24
OPENING_HOLD, OPENING_WIPE = 14, 8
PW, PH = 944, 531
NAVY, GOLD, WHITE = (10, 22, 50), (255, 207, 97), (249, 246, 232)
BLUE, MIST = (31, 72, 196), (188, 206, 245)
P = Image.Resampling.LANCZOS
COMICS = {'first', 'second', 'assist'}


@lru_cache(maxsize=3)
def base(scale=1):
    plate = ImageOps.fit(rgba(ART / 'metlife-plate.png'), (W*scale, H*scale), method=P)
    shade = Image.new('RGBA', plate.size, (3, 11, 40, 100))
    return Image.alpha_composite(plate, shade).convert('RGB')


def logo(canvas, scale=1):
    at(canvas, rgba(BRAND / 'aboutfootball_corner_badge.png'), (60, 110, 266, 71), scale)


def header(draw, text, scale=1):
    label(draw, 62, 234, text, 25, GOLD, width=890, bold=False, scale=scale)
    draw.rectangle(tuple(round(i*scale) for i in (62, 264, 946, 268)), fill=GOLD)


def photo(canvas, image, rect, scale):
    x, y, w, h = rect
    box(ImageDraw.Draw(canvas), (x-4, y-4, x+w+4, y+h+4), GOLD, scale=scale)
    at(canvas, image, rect, scale)


def poster(scale):
    canvas = base(scale).copy()
    draw = ImageDraw.Draw(canvas)
    logo(canvas, scale)
    label(draw, 943, 148, 'ABOUTFOOTBALL.UK', 22, WHITE, anchor='rm', scale=scale)
    header(draw, 'CLUB WORLD CUP FINAL  /  METLIFE  /  13 JUL 2025', scale)
    label(draw, 60, 345, 'COLE PALMER.', 103, WHITE, width=883, scale=scale)
    label(draw, 61, 460, 'TWO IN EIGHT.', 108, GOLD, width=883, scale=scale)
    portrait = rgba(MEDIA / 'palmer-13jul2025.png').crop((1420, 290, 2910, 1950))
    photo(canvas, portrait, (62, 540, 479, 533), scale)
    label(draw, 64, 1097, 'COLE PALMER  /  13 JUL 2025', 19, GOLD, width=480, bold=False, scale=scale)
    box(draw, (576, 540, 948, 725), NAVY, scale=scale)
    label(draw, 595, 599, 'CHELSEA  3–0  PSG', 34, WHITE, width=335, scale=scale)
    label(draw, 596, 665, '22′  /  30′', 67, GOLD, width=330, scale=scale)
    label(draw, 574, 790, 'THEN TRUMP', 32, WHITE, width=194, scale=scale)
    label(draw, 574, 842, 'STAYED FOR', 36, WHITE, width=194, scale=scale)
    label(draw, 574, 908, 'THE LIFT.', 42, GOLD, width=196, scale=scale)
    photo(canvas, rgba(MEDIA / 'joao-pedro-13jul2025.jpg'), (789, 760, 153, 188), scale)
    label(draw, 788, 970, 'JOÃO PEDRO', 20, WHITE, width=156, scale=scale)
    label(draw, 788, 998, '43′  /  13 JUL 2025', 15, GOLD, width=156, bold=False, scale=scale)
    label(draw, 575, 1045, '2 GOALS  ·  1 ASSIST', 24, WHITE, width=369, scale=scale)
    photo(canvas, rgba(MEDIA / 'reece-lift-13jul2025.png'), (62, 1137, 880, 495), scale)
    label(draw, 62, 1665, 'REECE JAMES LIFTS THE TROPHY  /  13 JUL 2025', 21, GOLD, width=880, bold=False, scale=scale)
    label(draw, 62, 1696, 'REAL FRAMES  /  WHITE HOUSE CAMERA & MIKAELA MCGEE, DHS', 18, WHITE, width=880, bold=False, scale=scale)
    return canvas


def screen(category):
    canvas = base().copy()
    draw = ImageDraw.Draw(canvas)
    logo(canvas)
    header(draw, category)
    return canvas, draw


def documentary(shot, source_picture):
    canvas, draw = screen('ORIGINAL STADIUM CAMERA  /  METLIFE  /  13 JUL 2025')
    label(draw, 63, 371, shot['headline'], 78, WHITE, width=880)
    label(draw, 66, 454, shot['detail'], 26, GOLD, width=870, bold=False)
    box(draw, (58, 506, 1010, 1045), GOLD)
    canvas.paste(source_picture, (62, 510))
    label(draw, 64, 1078, 'THE WHITE HOUSE  /  ORIGINAL CAMERA  /  U.S. PUBLIC DOMAIN', 19, WHITE, width=860, bold=False)
    if shot['rate'] != 1:
        label(draw, 65, 1107, 'SLOWED FOR ANALYSIS', 17, GOLD, bold=False)
    box(draw, (62, 1155, 958, 1363), NAVY, outline=BLUE)
    label(draw, 83, 1235, shot['metric'], 70, GOLD, width=840)
    label(draw, 86, 1316, shot['metric_detail'], 25, MIST, width=832, bold=False)
    return canvas


def prepare_layers():
    atlas = rgba(ART / 'cels-atlas.png')
    cuts = {
        'palmer-cold': (0, 0, 506, 505), 'palmer-strike': (505, 0, 1006, 505),
        'palmer-run': (1008, 0, 1536, 507), 'pedro': (0, 506, 390, 1024),
        'reece': (510, 507, 986, 1024), 'ball': (1004, 688, 1205, 904),
        'trophy': (1205, 508, 1536, 1024),
    }
    alpha = [0 if x < 42 else min(255, round((x-42)*255/204)) for x in range(256)]
    for key, rect in cuts.items():
        piece = atlas.crop(rect)
        piece.putalpha(piece.getchannel('A').point(alpha))
        bounds = piece.getchannel('A').getbbox()
        assert bounds, key
        piece.crop(bounds).save(ART / 'cels' / f'{key}.png')
    source = rgba(ART / 'goal-panels-clean.png')
    w, h = source.size
    for col, key in enumerate(('first', 'second', 'assist')):
        panel = source.crop((col*w//3+8, 6, (col+1)*w//3-8, h-6)).convert('RGB')
        if key == 'first':
            panel = ImageOps.mirror(panel)
        panel.save(ART / 'panels' / f'{key}.jpg', quality=96)


@lru_cache(maxsize=56)
def cel(name, height):
    image = rgba(ART / 'cels' / f'{name}.png')
    return image.resize((round(height*image.width/image.height), height), P)


def place(canvas, name, x, y, h, spin=0):
    img = cel(name, round(h))
    if spin:
        img = img.rotate(spin, Image.Resampling.BICUBIC, expand=True)
    canvas.paste(img, (round(x-img.width/2), round(y-img.height/2)), img)


def comic(shot, q):
    key = shot['scene']
    canvas, draw = screen('COMIC RECONSTRUCTION  /  13 JUL 2025 FINAL')
    label(draw, 60, 377, shot['headline'], 76, WHITE, width=871)
    label(draw, 63, 444, shot['detail'], 30, GOLD, width=868, bold=False)
    panel = rgba(ART / 'panels' / f'{key}.jpg')
    zoom = .94 - q*.08
    want = min(panel.size)
    panel = ImageOps.fit(panel, (want, want), method=P)
    pad = round(want*(1-zoom)/2)
    panel = panel.crop((pad, pad, want-pad, want-pad))
    photo(canvas, panel, (62, 497, 690, 690), 1)
    shade = Image.new('RGBA', (204, 690), (15, 41, 101, 238))
    at(canvas, shade, (758, 497, 204, 690))
    label(draw, 856, 561, shot['metric'], 77, GOLD, width=183, anchor='mm')
    label(draw, 856, 627, 'PALMER' if key != 'assist' else 'JOÃO PEDRO', 20, WHITE, width=180, anchor='mm')
    place(canvas, {'first':'palmer-strike', 'second':'palmer-run', 'assist':'pedro'}[key],
          842+q*16, 871-43*q, 270+36*q, round(7-13*q))
    phase = max(0, min(1, (q-.19)/.69))
    draw.line((790, 1061, 921, 1061), fill=MIST, width=4)
    draw.line((790, 1061, 790+round(131*phase), 1061), fill=GOLD, width=6)
    place(canvas, 'ball', 794+phase*130, 1058-28*phase+5*(1-phase), 57, round(-58*phase))
    label(draw, 64, 1252, shot['metric_detail'], 42, WHITE, width=881)
    box(draw, (62, 1306, 952, 1330), NAVY)
    box(draw, (62, 1306, 62+round(890*q), 1330), GOLD)
    return canvas


def timeline(timing):
    starts = [b['start'] for b in timing['beats']] + [timing['duration']]
    shots = []

    def add(key, a, b, title='', detail='', metric='', metric_detail='', src=None, rate=1):
        a, b = round(a*FPS), round(b*FPS)
        assert a < b, key
        shot = dict(scene=key, start_frame=a, end_frame=b, headline=title, detail=detail,
                    metric=metric, metric_detail=metric_detail)
        if src is not None:
            shot.update(source_in=src, source_out=round(src+(b-a)*rate/FPS, 6), rate=rate)
        shots.append(shot)

    add('poster', 0, (OPENING_HOLD+OPENING_WIPE)/FPS)
    shots[0].update(static_frames=OPENING_HOLD, transition_frames=OPENING_WIPE)
    add('archive', .92, 4.20, 'TWO IN EIGHT.', 'CLUB WORLD CUP FINAL AT METLIFE', '22′   30′', 'COLE PALMER’S TWO GOALS', .22)
    add('archive', 4.20, starts[1], 'THEN CAME THE LIFT.', 'THE CLUB WORLD CUP TROPHY', '3–0', 'CHELSEA VS PARIS SAINT-GERMAIN', 3.51)
    add('archive', starts[1], 11.26, 'THE EUROPEAN CHAMPIONS.', 'CHELSEA HAD TO FACE THE CHAMPIONS LEAGUE WINNERS', 'PSG', 'WINNERS OF THE 2024/25 UEFA CHAMPIONS LEAGUE', 12.02)
    add('archive', 11.26, starts[2], 'CHELSEA WENT AT THEM.', 'LIVE FIELD VIEW  /  ORIGINAL CAMERA', 'CHELSEA VS PSG', 'FINAL  /  METLIFE STADIUM', 15.58, .82)
    add('first', starts[2], starts[3], 'LEFT FOOT. FAR CORNER.', 'MALO GUSTO SET UP THE OPENER', '22′', 'CHELSEA 1–0 PARIS SAINT-GERMAIN')
    add('second', starts[3], 22.91, 'SAME FOOT. SAME CORNER.', 'A SECOND FINISH EIGHT MINUTES LATER', '30′', 'CHELSEA 2–0 PARIS SAINT-GERMAIN')
    add('assist', 22.91, starts[4], 'THE PASS FOR THREE.', 'PALMER SENDS JOÃO PEDRO THROUGH', '43′', 'CHELSEA 3–0 PARIS SAINT-GERMAIN')
    add('archive', starts[4], 29.49, 'THREE AT HALF-TIME.', 'FIELD AND STAND VIEWS FROM THE FINAL', '3–0', 'THE SCORE HELD UNTIL THE FINAL WHISTLE', 21.63)
    add('archive', 29.49, 31.7, 'THE GOLDEN BALL.', 'COLE PALMER CARRIES HIS AWARD', 'COLE PALMER', 'PLAYER OF THE TOURNAMENT', 26.38, .48)
    add('archive', 31.7, starts[5], 'TWO GOALS. ONE ASSIST.', 'CHELSEA WALK UP TO THE PODIUM', '3 GOALS INVOLVED', 'PALMER’S FINAL  /  22′, 30′, 43′', 25.32, .49)
    add('archive', starts[5], 36.72, 'REECE JAMES LIFTS IT.', 'CHELSEA’S CAPTAIN RAISES THE TROPHY', 'CWC WINNERS', 'CHELSEA  /  3–0', 32.46, .52)
    add('archive', 36.72, 39.91, 'ON THE PODIUM.', 'CHELSEA’S PLAYERS RECEIVE THEIR AWARDS', 'THE PRESENTATION', 'THE U.S. PRESIDENT AND FIFA OFFICIALS', 27.54, .74)
    add('archive', 39.91, starts[6], 'HE STAYED FOR THE LIFT.', 'WATCH THE RED TIE BESIDE THE TROPHY', 'THE TROPHY LIFT', 'REECE JAMES AND CHELSEA  /  13 JUL 2025', 32.69, .54)
    add('archive', starts[6], 45.67, 'WHICH GETS THE REPLAY?', 'PALMER’S SECOND OR CHELSEA’S TROPHY LIFT?', '22′  /  30′  /  43′', 'TWO FINISHES AND A THROUGH BALL', 30.02, .71)
    add('poster', 45.67, starts[7])
    assert all(a['end_frame'] == b['start_frame'] for a, b in zip(shots, shots[1:]))
    return shots


def reader(shot):
    count = shot['end_frame']-shot['start_frame']
    return sp.Popen(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-threads', '3', '-ss', str(shot['source_in']),
                     '-i', str(SOURCE), '-map', '0:v:0', '-an', '-vf',
                     f"setpts=(PTS-STARTPTS)/{shot['rate']},fps={FPS},scale={PW}:{PH}:flags=lanczos",
                     '-frames:v', str(count), '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'], stdout=sp.PIPE)


def encode(shots, groups, silent):
    command = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
               '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-an', '-c:v', 'libx264', '-preset', 'veryfast',
               '-crf', '18', '-pix_fmt', 'yuv420p', '-threads', '4', str(silent)]
    starts = [group[0]['start'] for group in groups]
    opening = poster(1)
    opening_shot = shots[1]
    first_image = dict(opening_shot, end_frame=opening_shot['start_frame']+1)
    with reader(first_image) as preview:
        raw = preview.communicate()[0]
        if preview.returncode != 0 or len(raw) != PW*PH*3:
            raise RuntimeError('The opening transition could not read its archive target')
    opening_target = documentary(opening_shot, Image.frombytes('RGB', (PW, PH), raw))
    with sp.Popen(command, stdin=sp.PIPE) as writer:
        for index, shot in enumerate(shots, 1):
            a, b, key = (shot[x] for x in ('start_frame', 'end_frame', 'scene'))
            capture = reader(shot) if 'source_in' in shot else None
            moving = key in COMICS
            folder = ROOT / 'frames' / f'{index:02}-{key}'
            if moving:
                folder.mkdir(parents=True, exist_ok=True)
            review = {a, (a+b)//2, b-1}
            try:
                for n in range(a, b):
                    if capture:
                        raw = capture.stdout.read(PW*PH*3)
                        if len(raw) != PW*PH*3:
                            raise RuntimeError(f'Original source ended at frame {n}')
                        canvas = documentary(shot, Image.frombytes('RGB', (PW, PH), raw))
                    elif moving:
                        canvas = comic(shot, (n-a)/max(1, b-a-1))
                        canvas.resize((540, 960), Image.Resampling.BOX).save(folder / f'{n-a:04}.png', compress_level=2)
                    elif index == 1 and n >= OPENING_HOLD:
                        part = (n-OPENING_HOLD+1)/OPENING_WIPE
                        edge = round((W+180)*part-90)
                        mask = Image.new('L', (W, H))
                        ImageDraw.Draw(mask).polygon(((-100,0),(edge+90,0),(edge-90,H),(-100,H)), fill=255)
                        canvas = Image.composite(opening_target, opening, mask)
                        if part < 1:
                            ImageDraw.Draw(canvas).line((edge+90,0,edge-90,H), fill=GOLD, width=5)
                    else:
                        canvas = opening.copy()
                    if key != 'poster' or (index == 1 and n >= OPENING_HOLD):
                        caption(canvas, n/FPS, groups, starts)
                    elif n >= round(45.75*FPS):
                        # Keep the cover readable while displaying the final spoken words lower down.
                        draw = ImageDraw.Draw(canvas)
                        elapsed = n/FPS
                        group = next((g for g in groups if g[0]['start'] <= elapsed <= g[-1]['end']+.11), None)
                        if group:
                            label(draw, 500, 1770, ' '.join(x['word'].upper() for x in group), 43, WHITE, width=815, anchor='mm')
                    writer.stdin.write(canvas.tobytes())
                    if n in review:
                        canvas.resize((270, 480), P).save(ROOT / 'qa' / f'{index:02}-{key}-{n:04}.jpg', quality=87)
            finally:
                if capture:
                    capture.stdout.close()
                    if capture.wait() != 0:
                        raise RuntimeError(f'Source decode failed in shot {index}')
            print(f'{index:02}/{len(shots)} {key}', flush=True)
        writer.stdin.close()
        if writer.wait() != 0:
            raise RuntimeError('Picture did not encode')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--poster-only', action='store_true')
    options = parser.parse_args()
    poster(1).save(ROOT / 'poster.jpg', quality=94, subsampling=0)
    poster(2).save(ROOT / 'poster-4k.jpg', quality=95, subsampling=0)
    if options.poster_only:
        return
    prepare_layers()
    timing = json.loads((ROOT / '059-voice-timing.json').read_text())
    shots = timeline(timing)
    duration = shots[-1]['end_frame']/FPS
    groups = CORE['caption_groups'](timing)
    (ROOT / '059-edit-timeline.json').write_text(json.dumps({'fps': FPS, 'duration': duration, 'source': 'media/whitehouse-cwc.webm', 'shots': shots}, ensure_ascii=False, indent=2)+'\n')
    srt = ROOT / '059.srt'
    srt.write_text(srt.read_text().upper())
    from sound import render_mix_layers
    bed = render_mix_layers(shots, FPS, duration)
    silent = ROOT / '059-picture.mp4'
    encode(shots, groups, silent)
    samples = round(44_100*duration)
    filters = ('[1:a]pan=stereo|c0=c0|c1=c0[speech];[speech][2:a]amix=inputs=2:normalize=0,'
               'loudnorm=I=-14:TP=-1.5:LRA=8,'
               f'aresample=44100,apad=whole_len={samples},atrim=end_sample={samples},asetpts=N/SR/TB[a]')
    sp.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', str(silent), '-i', str(ROOT/'059-voice.wav'),
            '-i', str(bed), '-filter_complex', filters, '-map', '0:v:0', '-map', '[a]', '-c:v', 'copy', '-c:a',
            'aac', '-b:a', '192k', '-movflags', '+faststart', str(ROOT/'059-upload.mp4')], check=True)
    silent.unlink()


if __name__ == '__main__':
    main()
