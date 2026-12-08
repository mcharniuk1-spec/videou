#!/usr/bin/env python3
"""Render the 027 neo-synthwave archive proof using the existing shot timeline engine."""

from functools import lru_cache
import importlib.util
import json
from pathlib import Path
import subprocess
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
SHARED = HERE.parent / '040' / 'render_archive_proof.py'
SPEC = importlib.util.spec_from_file_location('archive_engine', SHARED)
ENGINE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ENGINE)
ENGINE.HERE = HERE
W, H, FPS = ENGINE.W, ENGINE.H, ENGINE.FPS
CYAN, PINK, AMBER, PAPER = (112, 227, 248), (231, 82, 166), (255, 195, 72), (247, 247, 250)
INK = (11, 12, 30)


def flat_background():
    weather = ImageOps.fit(Image.open(HERE / 'art/stadium-reference.png').convert('RGB'), (W,H), Image.Resampling.LANCZOS)
    return Image.blend(weather, Image.new('RGB',(W,H),(10,13,31)),.76)


@lru_cache(maxsize=10)
def photo_base(asset):
    picture = ImageOps.exif_transpose(Image.open(HERE / asset)).convert('RGB')
    if picture.width > picture.height * 3:
        middle = picture.width // 2
        half = round(picture.height * 1.05)
        picture = picture.crop((middle-half,0,middle+half,picture.height))
    picture.thumbnail((1220,1400),Image.Resampling.LANCZOS)
    return picture


def photo_frame(shot, elapsed, ordinal, backdrop):
    canvas = backdrop.copy()
    photo = photo_base(shot['asset'])
    zoom = 1.015 + .039 * elapsed
    scale = min(900 / photo.width, 820 / photo.height) * zoom
    image = photo.resize((round(photo.width*scale),round(photo.height*scale)),Image.Resampling.BICUBIC)
    x = (W-image.width)//2 + round(((-1)**ordinal)*20*(elapsed-.5))
    y = 373 + (826-image.height)//2
    canvas.paste(image,(x,y))
    painter = ImageDraw.Draw(canvas)
    colour = (CYAN if ordinal%2 else PINK)
    painter.rectangle((x,y,x+image.width,y+image.height),outline=colour,width=4)
    painter.line((78,335,1000,335),fill=colour,width=3)
    painter.text((78,287),'ABOUT FOOTBALL',font=ENGINE.font(ENGINE.BOLD,29),fill=AMBER,anchor='lm')
    beat_date = '19 OCT 2026  /  DEAL SIGNED' if shot['asset'] in ('media/ronaldo-2019.jpg','media/roberto-carlos-2023.jpg') else '11 OCT 2026  /  SÉRIE C'
    painter.text((1000,287),beat_date,fill=PAPER,font=ENGINE.font(ENGINE.BOLD,27),anchor='rm')
    painter.rounded_rectangle((76, y+image.height+14,1000,y+image.height+87),radius=6,fill=INK)
    painter.text((83,y+image.height+34),shot['label'],fill=AMBER,font=ENGINE.font(ENGINE.BOLD,26),anchor='lm')
    attribution = ' · '.join(shot['source'].split(' · ')[:2])
    painter.text((83,y+image.height+63),attribution,fill=PAPER,font=ENGINE.font(ENGINE.BOLD,22),anchor='lm')
    painter.rounded_rectangle((76,1324,1001,1405),radius=6,fill=INK,outline=colour,width=2)
    ENGINE.letter(painter,(93,1365),shot['overlay'],53,PAPER,width=887)
    return canvas


def illustration_frame(shot, t):
    folder = (HERE / shot['asset']).with_suffix('')
    frame = min(72, max(1, 1 + round(t*71)))
    with Image.open(folder / f'f{frame:04d}.png') as image:
        return image.convert('RGB')


def synthesise(shots, duration):
    rate = 44_100
    t = np.arange(round(duration * rate), dtype=np.float64) / rate
    beat = 60 / 112
    measure = np.floor(t / (4 * beat)).astype(int)
    roots = np.array([43.654, 32.703, 36.708, 38.891])
    steps = np.floor(t / (beat / 2)).astype(int)
    bass_freq = roots[measure % 4] * 2
    subdivisions = np.mod(t, beat / 2)
    bass_envelope = np.minimum(1,subdivisions*120) * np.exp(-subdivisions*7)
    bass = (np.sin(2*np.pi*bass_freq*t) + .17*np.sin(2*np.pi*bass_freq*2*t)) * bass_envelope * .027
    melody = np.array([2, 4, 3.0, 4, 6, 4, 3.0, 4])[steps % 8]
    arp = np.sin(2*np.pi*bass_freq*melody*t) * np.exp(-subdivisions*16) * np.minimum(1,subdivisions*110)*.009
    section = np.mod(t, beat)
    kick = .025*np.sin(2*np.pi*(79*section-130*section**2))*np.exp(-section*38)
    hats = np.random.default_rng(27).uniform(-1,1,len(t))*np.exp(-subdivisions*38)*.008
    bed = bass+arp+kick+hats
    stereo = np.column_stack((bed, (bass+kick) + (arp+hats)*.82))
    for first, last, shot in shots:
        if shot['kind'] != 'animation':
            continue
        at = round((first + (last-first)*.12) / FPS * rate)
        count = min(round(rate*.24),len(t)-at)
        fx_t = np.arange(count)/rate
        effect = np.sin(2*np.pi*(70*fx_t+93*fx_t**2))*np.exp(-fx_t*25)*.065
        stereo[at:at+count] += effect[:,None]
    result=HERE/'.027-bed.wav'
    with wave.open(str(result),'wb') as sound:
        sound.setparams((2,2,rate,0,'NONE','not compressed'))
        sound.writeframes((np.clip(stereo,-1,1)*32767).astype('<i2').tobytes())
    return result


def audio_mix(picture, length, shots):
    bed = synthesise(shots,length)
    output = HERE / '027-archive-proof.mp4'
    filters = ('[1:a]aformat=channel_layouts=stereo,highpass=f=70,acompressor=threshold=-20dB:ratio=2.7,'
               'volume=1.35,apad=pad_dur=0.65,asplit=2[voice][side];[2:a][side]sidechaincompress=threshold=0.035:ratio=5:'
               'attack=25:release=100[ducked];[voice][ducked]amix=inputs=2:duration=longest:normalize=0,'
               f'atrim=duration={length},afade=t=out:st={length-.68}:d=0.68,loudnorm=I=-14:TP=-1.60:LRA=6,aresample=44100[a]')
    try:
        subprocess.run(['ffmpeg','-v','error','-y','-i',str(picture),'-i',str(HERE/'voice-dry.wav'),'-i',str(bed),
                        '-filter_complex',filters,'-map','0:v:0','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k',
                        '-movflags','+faststart',str(output)],check=True)
    finally:
        bed.unlink()


def main():
    plan,voice,words=(ENGINE.load(name) for name in ('render-plan.json','voice-beat-timing.json','voice-words.json'))
    shots,length=ENGINE.allocate(plan,voice)
    ENGINE.flat_background=flat_background
    ENGINE.photo_frame=photo_frame
    ENGINE.illustration_frame=illustration_frame
    ENGINE.AMBER=CYAN
    workfile=HERE/'.027-silent.mp4'
    ENGINE.encode_picture(plan,shots,words['groups'],workfile)
    audio_mix(workfile,length/FPS,shots)
    workfile.unlink()
    counts={kind:sum(b-a for a,b,shot in shots if shot['kind']==kind) for kind in ('photo','animation','poster')}
    data={'id':'027','status':'archive proof only','fps':FPS,'total_frames':length,'frame_count_by_kind':counts,
          'cleared_exact_match_moving_footage_seconds':0,
          'timeline':[{'first_frame':a,'end_frame':b,**shot} for a,b,shot in shots]}
    (HERE/'027-proof-edl.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    print(f'{length/FPS:.3f}s · archive {counts["photo"]/length:.2%} · generated {counts["animation"]/length:.2%} · poster {counts["poster"]/length:.2%}')


if __name__ == '__main__':
    main()
