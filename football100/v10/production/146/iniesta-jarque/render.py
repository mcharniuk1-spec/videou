"""Render the original club camera, UK narration, and Iniesta and Jarque tribute."""

import json
from functools import lru_cache
from pathlib import Path
import math
import runpy
import subprocess as sp
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parent
PRODUCTION = ROOT.parents[1]
CAMERAS = {
    'iniesta': ROOT / 'media/moncloa-iniesta-retry.mp4',
    'reception': ROOT / 'media/moncloa-seleccion_new.mp4',
}
JARQUE = ROOT / 'media/jarque-porras.jpg'
OUT = ROOT / 'export'
PUBLIC_TITLE = 'INIESTA WON THE WORLD CUP. THEN HE SHOWED ONE NAME.'
WIDTH, HEIGHT, FPS = 1080, 1920, 24
PANEL_WIDTH, PANEL_HEIGHT, PANEL_TOP = 1080, 608, 551
RATE = 44100
GOLD, CREAM = '#ffd053', '#fffdf1'
TYPESET = runpy.run_path(str(PRODUCTION / '163/render.py'))
BADGE = PRODUCTION.parents[1] / 'brand/portrait/aboutfootball_corner_badge.png'
EDL = ROOT / '146-edl.json'

CAPTIONS = [
    [('116 MINUTES.', 5), ('THEN ANDRÉS INIESTA', 3), ('HAD ONE CHANCE.', 3)],
    [('CESC FÀBREGAS', 2), ('SLIPPED HIM IN.', 3), ('INIESTA DROVE IT', 3), ('ACROSS GOAL.', 2),
     ('SPAIN HAD THEIR', 3), ('FIRST WORLD CUP.', 3)],
    [('BUT LOOK UNDER', 3), ('THE SHIRT.', 2), ('INIESTA HAD A MESSAGE', 4), ('FOR DANI JARQUE.', 3),
     ('HIS FRIEND,', 2), ('THE ESPANYOL CAPTAIN,', 3), ('HAD DIED', 2), ('A YEAR EARLIER.', 3)],
    [('FOUR MONTHS LATER,', 3), ('INIESTA GAVE ESPANYOL', 3), ('THE SHIRT.', 2),
     ('AT THEIR GROUND,', 3), ('FANS STILL APPLAUD', 3), ('DANI IN MINUTE 21.', 4)],
]


def load_plan():
    return json.loads((ROOT / 'picture-plan.json').read_text())


def read_frame(seconds):
    pixels = sp.check_output(['ffmpeg', '-v', 'error', '-ss', str(seconds), '-i', str(CAMERAS['iniesta']),
        '-frames:v', '1', '-vf', 'scale=1920:1080:flags=lanczos', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
    return Image.frombytes('RGB', (1920, 1080), pixels)


def make_cover(plan, scale):
    width, height = WIDTH * scale, HEIGHT * scale
    face = ImageOps.fit(read_frame(plan['cover_at']).crop((215, 0, 1680, 1080)),
                        (width, 875*scale), method=Image.Resampling.LANCZOS)
    with Image.open(JARQUE) as original:
        portrait = ImageOps.fit(original.convert('RGB').crop((0, 0, 1271, 1500)),
                               (335*scale, 420*scale), method=Image.Resampling.LANCZOS)
    result = TYPESET['soft_background'](face, (width, height))
    draw = ImageDraw.Draw(result)
    draw.polygon([(0,1100*scale),(width,815*scale),(width,1068*scale),(0,1362*scale)], fill='#222535')
    draw.line((0,1085*scale,width,820*scale), fill='#edd09d', width=5*scale)
    result.paste(face, (0, 0))
    draw.rectangle((658*scale, 1253*scale, 1003*scale, 1683*scale), fill='#e9cf9e')
    result.paste(portrait, (663*scale,1258*scale))
    title=TYPESET['title']
    title(draw, '116′', width//2, 961*scale, 183*scale, GOLD, 975*scale)
    title(draw, 'ONE NAME.', width//2, 1146*scale, 137*scale, CREAM, 973*scale)
    title(draw, 'ANDRÉS INIESTA', 341*scale, 1358*scale, 64*scale, CREAM, 542*scale)
    title(draw, 'DANI JARQUE', 341*scale, 1458*scale, 68*scale, GOLD, 542*scale)
    title(draw, '2010 WORLD CUP', 341*scale, 1568*scale, 51*scale, CREAM, 542*scale)
    with Image.open(BADGE) as brand:
        badge = brand.convert('RGBA').resize((336*scale,90*scale),Image.Resampling.LANCZOS)
    result.paste(badge,(372*scale,1780*scale),badge)
    return result


def formatted(seconds):
    ms = round(1000 * seconds)
    return f'{ms//3600000:02d}:{(ms//60000)%60:02d}:{(ms//1000)%60:02d},{ms%1000:03d}'


def assemble_captions(timing):
    result = []
    for beat, phrases in zip(timing['beats'], CAPTIONS, strict=True):
        words = beat['words']
        position = 0
        for phrase, count in phrases:
            tokens = words[position:position + count]
            assert len(tokens) == count
            first = max(0, tokens[0]['start'] - .045)
            end = tokens[-1]['end'] + .07
            result.append((first, end, phrase))
            position += count
        assert position == len(words)
    return [(start, min(end, result[i + 1][0]) if i + 1 < len(result) else end, phrase)
            for i, (start, end, phrase) in enumerate(result)]


def camera_rgb24(source, start, count):
    w, h = PANEL_WIDTH, PANEL_HEIGHT
    scaling = f'scale={w}:{h}:flags=lanczos'
    command = ['ffmpeg', '-v', 'error', '-ss', str(start), '-i', str(CAMERAS[source]), '-an',
        '-vf', f'fps=24,{scaling},format=rgb24', '-frames:v', str(count),
        '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    decoder = sp.Popen(command, stdout=sp.PIPE)
    stride = w*h*3
    for _ in range(count):
        buf = decoder.stdout.read(stride)
        if len(buf) != stride:
            raise RuntimeError(f'Original camera ended early at {source} {start}.')
        yield Image.frombytes('RGB', (w,h), buf)
    decoder.stdout.close()
    if decoder.wait():
        raise RuntimeError(f'Original camera decode failed at {source} {start}.')


@lru_cache(maxsize=48)
def accent_frame(index, count):
    """Animate a drawn white shirt and the actual written message in its own region."""
    canvas = Image.new('RGBA',(395,228))
    draw = ImageDraw.Draw(canvas)
    alpha=max(0,min(255,round(255*min((index+1)/6,(count-index)/6))))
    y=max(0,12-index*2)
    points=[(47,64),(122,25),(151,20),(165,39),(226,39),(245,20),
            (272,26),(349,64),(317,119),(269,100),(273,212),(122,212),(128,100),(78,119)]
    outline=[(x,z+y) for x,z in points]
    draw.polygon(outline,fill=(245,235,215,alpha),outline=(29,33,48,alpha),width=6)
    if index >= 5:
        for row, text in enumerate(('DANI JARQUE', 'SIEMPRE CON', 'NOSOTROS')):
            draw.text((197, 104+y+31*row), text, font=TYPESET['font'](20), fill=(37,39,50,alpha), anchor='mm')
    return canvas.resize((505,291), Image.Resampling.LANCZOS)



def render_picture(plan, cues, frames):
    make_cover(plan, 1).save(OUT / 'poster-1080x1920.jpg', quality=96, subsampling=0)
    make_cover(plan, 2).save(OUT / 'poster-2160x3840.jpg', quality=96, subsampling=0)
    title = TYPESET['title']
    accent_first, accent_end = plan['shirt']
    cuts = plan['cuts']
    assert cuts[0][0] == 0 and cuts[-1][0] < frames
    active = 0
    edits = []
    encoder = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
        '-s', f'{WIDTH}x{HEIGHT}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast',
        '-crf', '18', '-threads', '5', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709',
        '-color_trc', 'bt709', '-colorspace', 'bt709', '-movflags', '+faststart', str(ROOT / 'picture.mp4')], stdin=sp.PIPE)
    for (first, source, start, context), (end, _, _, _) in zip(cuts, [*cuts[1:], [frames, '', 0, '']]):
        for n, panel in zip(range(first, end), camera_rgb24(source, start, end - first), strict=True):
            frame = TYPESET['soft_background'](panel)
            frame.paste(panel, (0, PANEL_TOP))
            draw = ImageDraw.Draw(frame)
            if n < 66:
                title(draw, 'MADRID · 12 JUL 2010', 524, 496, 46, max_width=900, stroke=5)
            while active + 1 < len(cues) and n / FPS >= cues[active + 1][0]:
                active += 1
            cue_start, cue_end, words = cues[active]
            if cue_start <= n / FPS < cue_end:
                highlight = any(token in words for token in ('116', '21', 'JARQUE', 'FIRST WORLD CUP'))
                title(draw, words, 524, 1290, 127 if highlight else 108,
                      GOLD if highlight else CREAM, max_width=942)
            if accent_first <= n < accent_end:
                accent = accent_frame(n - accent_first, accent_end - accent_first)
                frame.paste(accent, (287, 1388), accent)
            encoder.stdin.write(frame.tobytes())
        edits.append(dict(first=first, end=end, camera=source, source_in=start,
            source_out=round(start + (end - first) / FPS, 6), context=context))
        print(first, end, context, flush=True)
    encoder.stdin.close()
    if encoder.wait():
        raise RuntimeError('Picture encoding failed')
    EDL.write_text(json.dumps({'fps': FPS, 'frames': frames, 'shots': edits,
        'generated_overlay': dict(first=accent_first, end=accent_end, asset='original animated shirt and lettering',
        region='below the preserved moving picture panel')}, indent=2) + '\n')


def make_mix(frames, cuts):
    length = frames / FPS
    score = np.zeros((round(RATE * length), 2), dtype=np.float32)
    rng = np.random.default_rng(146)
    t = np.arange(round(.5 * RATE)) / RATE
    notes = (65.406, 82.407, 73.416, 55.0)
    pulse_t = np.arange(round(.19 * RATE)) / RATE
    def place(at, waveform, left=1, right=1):
        i = round(at * RATE)
        size = min(len(waveform), len(score) - i)
        if size > 0:
            score[i:i+size, :] += waveform[:size, None] * np.array([left, right])
    for k, onset in enumerate(np.arange(.3, length, 60 / 96)):
        hz = notes[(k // 4) % len(notes)]
        bass = .032 * np.sin(2 * np.pi * hz * t) * (1 - np.exp(-50 * t)) * np.exp(-7 * t)
        kick = .051 * np.sin(2 * np.pi * (55 * t + 3 * (1 - np.exp(-34 * t)))) * np.exp(-13 * t)
        place(onset, bass + kick)
        hat = .01 * rng.normal(size=len(pulse_t)) * np.exp(-29 * pulse_t)
        place(onset + .275, hat, .75, 1.15)
    for onset in [cut[0]/FPS for cut in cuts[2::2]] + [.55, 11.1, 15.05, 29.1]:
        ping = .037 * (np.sin(2 * np.pi * 710 * pulse_t) + .27 * np.sin(2 * np.pi * 1130 * pulse_t))
        place(onset, ping * (1 - np.exp(-75 * pulse_t)) * np.exp(-16 * pulse_t), 1.04, .91)
    fade = round(.3 * RATE)
    score[-fade:] *= np.linspace(1, 0, fade)[:, None]
    stem = ROOT / 'score-and-foley.wav'
    with wave.open(str(stem), 'wb') as audio:
        audio.setparams((2, 2, RATE, 0, 'NONE', 'not compressed'))
        audio.writeframes((32767 * np.clip(score, -1, 1)).astype('<i2').tobytes())
    destination = OUT / '146-iniesta-jarque.mp4'
    sp.run(['ffmpeg', '-v', 'error', '-y', '-i', str(ROOT / 'picture.mp4'), '-i', str(ROOT / '146-voice.wav'),
        '-i', str(stem), '-filter_complex', '[1:a]pan=stereo|c0=c0|c1=c0[v];[v][2:a]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14.5:TP=-1.7:LRA=7,aresample=44100[a]',
        '-map', '0:v:0', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-ar', str(RATE),
        '-t', f'{length:.8f}', '-movflags', '+faststart', '-metadata', f'title={PUBLIC_TITLE}', str(destination)], check=True)


def main():
    plan = load_plan()
    timing = json.loads((ROOT / '146-voice-timing.json').read_text())
    frames = math.ceil(timing['duration'] * FPS)
    cues = assemble_captions(timing)
    (OUT / '146.srt').write_text('\n'.join(f'{i}\n{formatted(start)} --> {formatted(min(end, frames/FPS))}\n{words}\n'
        for i, (start, end, words) in enumerate(cues, 1)) + '\n')
    render_picture(plan, cues, frames)
    make_mix(frames, plan['cuts'])


if __name__ == '__main__':
    main()
