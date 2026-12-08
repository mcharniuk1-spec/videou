#!/usr/bin/env python3
"""Reframe the V9 Ronaldo edit without trimming any of the stored source picture."""

import json
from pathlib import Path
import runpy
import subprocess

from PIL import Image, ImageDraw, ImageFont, ImageOps

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[3]
V9 = ROOT / 'v9'
SOURCE = V9 / 'art/exports/upload_full/028.mp4'
PORTRAITS = V9 / 'art/inserts/028/wm'
FONT = ROOT / 'v8/brand/Barlow.woff2'
W, H, FPS = 1080, 1920, 24
BYTES = W * H * 3


def resize_photo(path, size):
    with Image.open(path) as original:
        return ImageOps.fit(ImageOps.exif_transpose(original).convert('RGB'), size, Image.Resampling.LANCZOS)


def make_poster(scale):
    background = V9 / 'art/_src/028/s1k1/plate-revised.png'
    poster = resize_photo(background, (W * scale, H * scale))
    poster = Image.blend(poster, Image.new('RGB', poster.size, '#071827'), 0.51)
    draw = ImageDraw.Draw(poster)
    coords = lambda pair: tuple(v * scale for v in pair)

    def block(box, colour):
        draw.rectangle(coords(box), fill=colour)

    def text(at, value, size, colour, max_width=930):
        font = ImageFont.truetype(FONT, size * scale)
        while draw.textlength(value, font=font) > max_width * scale:
            size -= 1
            font = ImageFont.truetype(FONT, size * scale)
        draw.text(coords(at), value, fill=colour, font=font, anchor='lt')

    ink, amber, white = '#091827', '#ffc247', '#fff4df'
    with Image.open(ROOT / 'brand/portrait/aboutfootball_corner_badge.png') as source:
        badge = source.convert('RGBA').resize(coords((260, 70)), Image.Resampling.LANCZOS)
    poster.paste(badge, coords((74, 236)), badge)
    block((72, 329, 1008, 602), ink)
    text((95, 348), 'RONALDO SAID SORRY.', 102, white)
    text((95, 464), 'FOR A HAIRCUT.', 134, amber)
    block((247, 641, 833, 1294), amber)
    with Image.open(PORTRAITS / 'w02.jpg') as source:
        portrait = ImageOps.fit(source.convert('RGB'), coords((566, 545)), Image.Resampling.LANCZOS,
                                centering=(0.5, 0.32))
    poster.paste(portrait, coords((257, 652)))
    block((257, 1196, 823, 1285), ink)
    text((275, 1210), 'RONALDO NAZÁRIO · 2019 ARCHIVE', 36, white, 520)
    text((275, 1253), 'STEPHEN MCCARTHY / WEB SUMMIT · CC BY 2.0', 22, '#d6e1eb', 524)
    block((72, 1345, 1008, 1510), ink)
    text((95, 1370), '8 GOALS · 2002 WORLD CUP', 81, amber)
    text((95, 1463), 'BARBERSHOP SETTING ILLUSTRATED', 29, white)
    return poster


def decoder(path, start=None, stop=None, count=None):
    cmd = ['ffmpeg', '-v', 'error', '-threads', '2']
    if start is not None:
        cmd += ['-ss', str(start), '-t', str(stop - start + 0.14)]
    cmd += ['-i', str(path)]
    if count is not None:
        speed = (stop - start) / (count / FPS)
        cmd += ['-vf', f'setpts=(PTS-STARTPTS)/{speed:.8f},fps={FPS}', '-frames:v', str(count)]
    cmd += ['-an', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-']
    return subprocess.Popen(cmd, stdout=subprocess.PIPE)


def run():
    legacy = runpy.run_path(str(V9 / 'art/_src/reels.py'))
    voice = json.loads((V9 / 'voice/028.json').read_text())
    edl = json.loads((V9 / 'art/exports/edl/028_master.json').read_text())
    timing = legacy['F']
    shift = edl['voice_edits'][0]['out'] - edl['voice_edits'][0]['src0']
    total = round(edl['total_frames'] * timing)
    captions = legacy['chunks'](voice['words'], shift)
    covers = {scale: make_poster(scale) for scale in (1, 2)}
    for scale, cover in covers.items():
        cover.save(OUT / f'028-poster-{W*scale}x{H*scale}.jpg', quality=94, subsampling=0)

    plan = []
    shots = legacy['CUTS']['028']
    # Use the known FIFA TV archive for the opening and end callback instead of the mixed-source c0 montage.
    shots[1] = [('c4', 1.2, 3.2), ('c4', 3.8, 5.8)]
    shots[7] = [('c4', 0.7, 2.1), ('c4', 1.2, 3.2), ('c1', 0, 1.8)]
    # Cut between two archived photos when the narration turns from the pitch to club ownership.
    shots[5] = [('w02', 0, 0), ('w01', 0, 0)]
    shots[6] = [('w01', 0, 0), ('w02', 0, 0), ('w01', 0, 0)]
    info = {
        'c1': ('World Cup archive • 2002', 'https://www.fifa.com/en/tournaments/mens/worldcup/articles/tribute-ronaldo-fenomeno-brazil-moments-goal-stats-videos'),
        'c2': ('FC Barcelona archive • 1996/97', 'https://players.fcbarcelona.com/en/player/764-ronaldo-ronaldo-luis-nazario-da-lima'),
        'c4': ('FIFA TV • 2002 World Cup archive', 'https://www.fifa.com/pt/tournaments/mens/worldcup/articles/video-todos-os-gols-de-ronaldo-brasil-copa-do-mundo-1998-2002-2006'),
        'w01': ('Web Summit archive • 2019 • CC BY 2.0', 'https://commons.wikimedia.org/wiki/File:Ronaldo_Lu%C3%ADs_Naz%C3%A1rio_de_Lima_2019_(3x4_cropped).jpg'),
        'w02': ('Stephen McCarthy / Web Summit • 2019 • CC BY 2.0', 'https://commons.wikimedia.org/wiki/File:051119SMcC0014.jpg'),
    }
    for beat, items in shots.items():
        a = 0 if beat == 1 else round((voice['line_starts'][beat - 1] + shift + 0.30) * timing * FPS)
        b = round((voice['line_ends'][beat - 1] + shift - 0.40) * timing * FPS)
        edges = [a + round((b - a) * k / len(items)) for k in range(len(items) + 1)]
        for k, (key, start, stop) in enumerate(items):
            resource = ROOT / f'footage/028/{key}.mp4' if key.startswith('c') else PORTRAITS / f'{key}.jpg'
            label, event_source = info[key]
            plan.append({'beat': beat, 'first': edges[k], 'after': edges[k+1], 'source_start': start,
                         'source_end': stop, 'asset': str(resource.relative_to(ROOT)), 'caption_credit': label,
                         'source_reference': event_source,
                         'rights': 'Owner-approved existing local commentary excerpt, original upload URL unavailable'
                                   if key.startswith('c') else 'CC BY 2.0'})
    (OUT / '028-edl.json').write_text(json.dumps({'fps': FPS, 'poster_frames': 12, 'total_frames': total,
                                               'shots': plan}, ensure_ascii=False, indent=2) + '\n')

    rawbase = decoder(SOURCE)
    temp = OUT / '.028-encoding.mp4'
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-thread_queue_size', '8', '-f', 'rawvideo',
                            '-pixel_format', 'rgb24', '-video_size', f'{W}x{H}', '-framerate', str(FPS), '-i', '-',
                            '-i', str(SOURCE), '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-threads', '6',
                            '-preset', 'veryfast', '-crf', '21', '-pix_fmt', 'yuv420p', '-c:a', 'copy',
                            '-movflags', '+faststart', str(temp)], stdin=subprocess.PIPE)
    label_font = ImageFont.truetype(FONT, 30)
    brand_font = ImageFont.truetype(FONT, 48)
    current_video = None
    still = None
    last = None
    index = 0
    try:
        for tick in range(total):
            base = rawbase.stdout.read(BYTES)
            if len(base) != BYTES:
                raise RuntimeError(f'Legacy video ended after frame {tick}.')
            if index < len(plan) and tick == plan[index]['after']:
                if current_video:
                    current_video.stdout.close()
                    current_video.wait()
                index += 1
                current_video = still = last = None
            shot = plan[index] if index < len(plan) else None
            if shot and shot['first'] <= tick < shot['after']:
                asset = ROOT / shot['asset']
                if tick == shot['first']:
                    if asset.suffix == '.mp4':
                        current_video = decoder(asset, shot['source_start'], shot['source_end'], shot['after'] - shot['first'])
                    else:
                        still = legacy['card'](resize_photo(asset, (872, 1112)), 1.0, shot['caption_credit'])
                if current_video:
                    incoming = current_video.stdout.read(BYTES)
                    if len(incoming) == BYTES:
                        last = incoming
                    if last is None:
                        raise RuntimeError(f'No source picture for {asset.name}.')
                    picture = Image.frombytes('RGB', (W, H), last)
                    overlay = ImageDraw.Draw(picture)
                    overlay.text((540, 263), 'aboutfootball.uk', fill='white', font=brand_font,
                                 anchor='mm', stroke_width=3, stroke_fill='#071624')
                    overlay.rectangle((70, 1410, 1010, 1465), fill='#071624')
                    overlay.text((88, 1422), shot['caption_credit'], font=label_font, fill='white', anchor='lt')
                else:
                    picture = still.copy()
                legacy['caption'](picture, captions, tick / FPS)
                base = picture.tobytes()
            enc.stdin.write(covers[1].tobytes() if tick < 12 else base)
        enc.stdin.close()
        if enc.wait():
            raise RuntimeError('028 video encode failed.')
        temp.replace(OUT / '028.mp4')
    finally:
        for process in (current_video, rawbase, enc):
            if process and process.poll() is None:
                process.terminate()
                process.wait()


if __name__ == '__main__':
    run()
