#!/usr/bin/env python3
"""Cut the 2026 final’s own medal camera and a brief original finish illustration."""

from bisect import bisect_right
from functools import lru_cache
import json
from pathlib import Path
import runpy
import shutil
import subprocess as sp
import tempfile

from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parent
PARENT = ROOT.parent
BASE = runpy.run_path(str(ROOT.parents[1] / '178' / 'render.py'))
line, backdrop, stamp = (BASE[key] for key in ('line', 'backdrop', 'stamp'))
prior = runpy.run_path(str(PARENT / 'render.py'))
SOURCE = PARENT / 'media/white-house-ceremony-480p.webm'
W, H, FPS = 1080, 1920, 24
PW, PH, PY = 1080, 608, 400
TOTAL = 739
OVERLAYS = [('cover', 0, 14), ('ceremony context', 14, 28), ('illustrated finish', 469, 509)]
RESAMPLE = Image.Resampling.LANCZOS
WHITE, GOLD = (253, 250, 244), (255, 210, 86)


def cuts():
    windows = [
        (0, 30, 547.55, 'Messi approaches the medal podium'),
        (30, 83, 879.4, 'Yamal enters view wearing 19'),
        (83, 199, 788.0, 'Ferran Torres in number 7'),
        (199, 273, 563.8, 'Argentina players approach the podium'),
        (273, 358, 1032.2, 'Spain gathers after receiving medals'),
        (358, 411, 1044.4, 'Spain players climb the winners’ platform'),
        (411, 458, 573.4, 'Argentina medal line'),
        (458, 539, 1035.8, 'Spain players holding medals on the podium'),
        (539, 613, 1062.35, 'Spain gathers together behind the trophy'),
        (613, 700, 1066.4, 'Spain team with trophy lifted'),
        (700, TOTAL, 1074.25, 'Spain team holds trophy aloft'),
    ]
    return [dict(first=a, end=b, source_in=s, source_out=round(s + (b-a)/FPS, 6), scene=scene)
            for a, b, s, scene in windows]


def camera(shot):
    n = shot['end'] - shot['first']
    return sp.Popen(['ffmpeg', '-hide_banner', '-v', 'error', '-threads', '3', '-ss', str(shot['source_in']),
                     '-i', str(SOURCE), '-map', '0:v:0', '-an', '-vf', f'fps={FPS},scale={PW}:{PH}:flags=lanczos',
                     '-frames:v', str(n), '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'], stdout=sp.PIPE)


@lru_cache(maxsize=7)
def rgba(path):
    with Image.open(path) as file:
        return ImageOps.exif_transpose(file).convert('RGBA')


def put(frame, key, width, x, y):
    asset = rgba(PARENT / 'art/cels' / f'{key}.png')
    image = asset.resize((width, round(width * asset.height/asset.width)), RESAMPLE)
    frame.paste(image, (x, y), image)


def overlays(frame, index):
    draw = ImageDraw.Draw(frame)
    if index < 14:
        photo = prior['photograph']('ferran', 453, 342, 1)
        frame.paste(photo, (30, 29))
        line(draw, 510, 116, 'FERRAN', 90, WHITE, 533, 8, 'lm')
        line(draw, 510, 231, 'AT 106′', 118, GOLD, 533, 9, 'lm')
    if index < 28:
        line(draw, 527 if index < 14 else 540, 338, 'MEDAL CEREMONY', 29, WHITE, 515, 4,
             'lm' if index < 14 else 'mm', False)
    if 469 <= index < 509:
        p = (index-469)/39
        f = max(0, min(1, (p-.30)/.44))
        d = ImageDraw.Draw(frame, 'RGBA')
        d.rounded_rectangle((167, 1277, 913, 1767), radius=37, fill=(16,25,32,220), outline=(222,185,112,210), width=4)
        line(draw, 540, 1326, 'ILLUSTRATED FINISH', 28, WHITE, 502, 3, italic=False)
        put(frame, 'goal', 215, 254, 1455)
        put(frame, 'ferran', 332, 488 + round(29*p), 1373 - round(24*p))
        x = round(543 - 185*f)
        y = round(1574 - 49*f - 26*4*f*(1-f))
        put(frame, 'ball', 37, x, y)


def captions(voice):
    timed = [item for beat in voice['beats'] for item in beat['words']]
    merged = [('WORLD', 'CUP'), ('CAME', 'OFF'), ('THE', 'BENCH'), ('NIL', 'NIL'),
              ('THE', 'BALL'), ('PEDRO', 'PORRO'), ('NICO', 'WILLIAMS'),
              ('ONE', 'HUNDRED', 'AND', 'SIX', 'MINUTES'), ('FIRST', 'TIME'),
              ('WITH', 'HIS', 'LEFT'), ('SPAIN', 'ONE', 'ARGENTINA', 'NIL'),
              ('FIRST', 'GOAL'), ('OF', 'THE'), ('THEIR', 'SECOND')]
    result = []
    i = 0
    while i < len(timed):
        group = 1
        for match in merged:
            upcoming = tuple(o['word'].strip('.,!?').upper() for o in timed[i:i+len(match)])
            if upcoming == match:
                group = len(match)
                break
        chunk = timed[i:i+group]
        speech = ' '.join(x['word'].upper() for x in chunk)
        picture = speech.strip('.,!?')
        picture = {'SIXTY-TWO':'62′', 'NINETY':'90′', 'ONE HUNDRED AND SIX MINUTES':'106′',
                   'SPAIN ONE, ARGENTINA NIL':'1–0'}.get(picture, picture)
        start = round(chunk[0]['start']*FPS)
        end = max(start+1, round(chunk[-1]['end']*FPS))
        result.append((start, end, speech, picture))
        i += group
    return result


def render(outfile, shots, subs):
    command = ['ffmpeg', '-hide_banner', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
               '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-an', '-c:v', 'libx264', '-preset', 'veryfast',
               '-crf', '18', '-pix_fmt', 'yuv420p', '-threads', '4', str(outfile)]
    starts = [c[0] for c in subs]
    with sp.Popen(command, stdin=sp.PIPE) as writer:
        for i, shot in enumerate(shots, 1):
            bg = None
            with camera(shot) as reader:
                for n in range(shot['first'], shot['end']):
                    raw = reader.stdout.read(PW*PH*3)
                    assert len(raw) == PW*PH*3, shot
                    pane = Image.frombytes('RGB', (PW, PH), raw)
                    if bg is None:
                        bg = backdrop(pane)
                    frame = bg.copy()
                    frame.paste(pane, (0, PY))
                    overlays(frame, n)
                    cue = bisect_right(starts, n)-1
                    if cue >= 0:
                        first, end, _, word = subs[cue]
                        if first <= n < max(first+3, end+2):
                            accent = word in {'62′', '90′', '106′', '1–0', 'SECOND'}
                            line(ImageDraw.Draw(frame), 540, 1114, word, 154 if accent else 142,
                                 GOLD if accent else WHITE, 971, 14)
                    writer.stdin.write(frame.tobytes())
                reader.stdout.close()
                assert reader.wait() == 0
            print(f'{i:02}/{len(shots)} {shot["first"]}–{shot["end"]}', flush=True)
        writer.stdin.close()
        assert writer.wait() == 0


def main():
    shots = cuts()
    for original, new in (('poster.jpg', 'poster-1080x1920.jpg'), ('poster-4k.jpg', 'poster-2160x3840.jpg')):
        shutil.copyfile(PARENT/original, ROOT/new)
    voice = json.loads((ROOT/'167-voice-timing.json').read_text())
    subs = captions(voice)
    srt = [f'{i}\n{stamp(a/FPS)} --> {stamp(min(b,subs[i][0] if i<len(subs) else b)/FPS)}\n{words}\n'
           for i, (a, b, words, _) in enumerate(subs, 1)]
    (ROOT/'167.srt').write_text('\n'.join(srt), encoding='utf-8')
    data = dict(fps=FPS, frames=TOTAL, shots=shots,
                active_overlays=[dict(layer=kind, first=a, end=b) for kind, a, b in OVERLAYS])
    (ROOT/'167-edl.json').write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n')
    sound = runpy.run_path(str(PARENT/'sound.py'))['render_mix_layers']
    sound.__globals__['ROOT'] = ROOT
    effects = [('finish', 482, 508, '106′'), ('ceremony', 545, 613, 'SPAIN 1–0 ARGENTINA'),
               ('red', 675, 699, 'SECOND WORLD CUP')]
    music = sound([dict(scene=k, start_frame=a, end_frame=b, headline=t) for k,a,b,t in effects], FPS, TOTAL/FPS)
    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        silent = Path(temp)/'picture.mp4'
        render(silent, shots, subs)
        sp.run(['ffmpeg', '-hide_banner', '-v', 'error', '-y', '-i', str(silent), '-i', str(ROOT/'167-voice.wav'),
                '-i', str(music), '-filter_complex', '[1:a]pan=stereo|c0=c0|c1=c0,volume=1.16[v];'
                '[2:a]volume=.66[b];[v][b]amix=inputs=2:duration=longest:normalize=0,'
                'loudnorm=I=-14:TP=-1.5:LRA=7,aresample=44100[a]',
                '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ac', '2',
                '-ar', '44100', '-t', f'{TOTAL/FPS:.8f}', '-movflags', '+faststart',
                '-metadata', 'title=MESSI VS YAMAL? FERRAN WON THE FINAL.', str(ROOT/'167-motion-first.mp4')], check=True)


if __name__ == '__main__':
    main()
