#!/usr/bin/env python3
"""Render the dated Benzema recut with source labels and preserved footage framing."""

from bisect import bisect_right
import json
from pathlib import Path
import subprocess
import wave

import numpy as np

from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
V9 = ROOT / 'v9'
W, H, FPS = 1080, 1920, 24
WIDTH = W * H * 3
INK, AMBER, PAPER = '#071729', '#ffc247', '#fff6e3'
FONT = ROOT / 'v8/brand/Barlow.woff2'
MEDIA = V9 / 'art/inserts/010/wm'
LEAGUE = 'https://www.spl.com.sa/en/news/benzema-completes-move-to-rsl-leaders-al-hilal'
AWARD = 'https://www.youtube.com/watch?v=UT2cqenWLso'
PHOTOS = {
    'giroud': ('w04.jpg', 'GIROUD ARCHIVE · 2013', 'Kieran Clarke / CC BY 2.0', 'https://commons.wikimedia.org/wiki/File:Olivier_Giroud_(10438176944).jpg'),
    'madrid': ('w03.jpg', 'BENZEMA ARCHIVE · REAL MADRID 2021', 'Real Madrid / CC BY 3.0', 'https://commons.wikimedia.org/wiki/File:Karim_Benzema_during_an_interview_in_2021.jpg'),
    'portrait': ('w02.jpg', 'BENZEMA ARCHIVE · REAL MADRID 2021', 'Real Madrid / CC BY 3.0', 'https://commons.wikimedia.org/wiki/File:Karim_Benzema_2021.jpg'),
    'ittihad': ('w01.jpg', 'BENZEMA ARCHIVE · AL-ITTIHAD 2025', 'MohaESP88 / CC BY 3.0', 'https://commons.wikimedia.org/wiki/File:Karim_Benzema_with_Al_ittihad_in_August_2025.jpg'),
}
# Every source is already local. Club-era footage carries its original stored frame without an extra crop.
VOICE_CUTS = [
    [('video', 'c1', 4.65, 7.55, 'BALLON D’OR CEREMONY ARCHIVE · 2022', AWARD)],
    [('photo', 'giroud'), ('art', 's1k1'),
     ('video', 'c0', 0.4, 2.85, 'BALLON D’OR CEREMONY ARCHIVE · 2022', AWARD)],
    [('video', 'c1', 4.1, 6.7, 'BALLON D’OR CEREMONY ARCHIVE · 2022', AWARD),
     ('video', 'c0', 2.3, 4.3, 'BALLON D’OR CEREMONY ARCHIVE · 2022', AWARD)],
    [('photo', 'ittihad'), ('video', 'c2', 1.65, 4.37, 'AL-ITTIHAD MATCH ARCHIVE', LEAGUE),
     ('video', 'c2', 6.45, 8.25, 'AL-ITTIHAD MATCH ARCHIVE', LEAGUE)],
    [('photo', 'madrid'), ('art', 's5k1'), ('photo', 'portrait')],
    [('photo', 'portrait'), ('photo', 'madrid')],
    [('photo', 'madrid'), ('photo', 'portrait'), ('photo', 'ittihad')],
    [('photo', 'portrait'), ('photo', 'madrid'), ('photo', 'portrait')],
    [('art', 's7k1'), ('photo', 'madrid')],
    [('video', 'c2', 10.1, 12.45, 'AL-ITTIHAD MATCH ARCHIVE', LEAGUE),
     ('photo', 'madrid'), ('video', 'c1', 8.25, 9.55, 'BALLON D’OR CEREMONY ARCHIVE · 2022', AWARD)],
]


def loaded(path):
    with Image.open(path) as src:
        return ImageOps.exif_transpose(src).convert('RGB')


def typography(canvas, at, words, size, colour=PAPER, centre=False, max_width=936):
    d = ImageDraw.Draw(canvas)
    font = ImageFont.truetype(FONT, size)
    while d.textlength(words, font=font) > max_width:
        size -= 2
        font = ImageFont.truetype(FONT, size)
    d.text(at, words, fill=colour, font=font, anchor='mt' if centre else 'lt')


def poster():
    backdrop = V9 / 'art/_src/010/s1k1/plate-corrected.png'
    im = Image.blend(ImageOps.fit(loaded(backdrop), (W,H)), Image.new('RGB',(W,H),INK), .48)
    d = ImageDraw.Draw(im)
    badge = Image.open(ROOT / 'brand/portrait/aboutfootball_corner_badge.png').convert('RGBA').resize((260,70))
    im.paste(badge,(73,236),badge)
    d.rectangle((72,332,1008,582),fill=INK)
    typography(im,(94,354),'BENZEMA CALLED HIMSELF',86)
    typography(im,(94,455),'FORMULA ONE.',117,AMBER)
    for key, x, y, width, height in [('portrait',80,640,524,534),('giroud',640,710,356,464)]:
        file, label, credit, link = PHOTOS[key]
        d.rectangle((x-5,y-5,x+width+4,y+height+95),fill=AMBER)
        panel = ImageOps.fit(loaded(MEDIA/file),(width,height),Image.Resampling.LANCZOS,centering=(.5,.26))
        im.paste(panel,(x,y))
        d.rectangle((x,y+height,x+width,y+height+91),fill=INK)
        typography(im,(x+13,y+height+10),label,27, max_width=width-24)
        typography(im,(x+13,y+height+48),credit,23, max_width=width-24)
    d.rectangle((72,1322,1008,1540),fill=INK)
    typography(im,(92,1340),'356-POINT BALLON D’OR MARGIN',73,AMBER)
    typography(im,(92,1430),'2022 · BENZEMA AHEAD OF MANÉ',39)
    typography(im,(92,1492),'ILLUSTRATED PADDOCK',24)
    im.save(HERE/'010-poster-1080x1920.jpg',quality=95,subsampling=0)
    im.resize((2160,3840),Image.Resampling.LANCZOS).save(HERE/'010-poster-2160x3840.jpg',quality=93,subsampling=0)
    return im


def transform(shot):
    if shot[0] == 'photo':
        file, label, credit, source = PHOTOS[shot[1]]
        return {'kind':'photo','asset':str((MEDIA/file).relative_to(ROOT)),'label':label,'credit':credit,'source':source}
    if shot[0] == 'art':
        return {'kind':'animation','asset':f'v9/art/010/{shot[1]}/f*.png','label':'AI ILLUSTRATION',
                'credit':'About Football original V9 scene', 'source':'v9/art/_src/010/QA.md'}
    _, key, start, end, label, source = shot
    return {'kind':'video','asset':f'footage/010/{key}.mp4','label':label,
            'credit':'Existing local short excerpt for commentary; original recording URL unavailable',
            'source':source,'in':start,'out':end}


def open_video(shot):
    duration = (shot['end_frame'] - shot['first_frame']) / FPS
    factor = (shot['out'] - shot['in']) / duration
    args = ['ffmpeg','-v','error','-ss',str(shot['in']),'-t',str(shot['out']-shot['in']+.18),
            '-i',str(ROOT/shot['asset']),'-an','-vf',f'setpts=(PTS-STARTPTS)/{factor:.8f},fps=24',
            '-frames:v',str(shot['end_frame']-shot['first_frame']),'-pix_fmt','rgb24','-f','rawvideo','-']
    return subprocess.Popen(args,stdout=subprocess.PIPE)


def make_foley(frame_edges, duration):
    """Use original synthetic contact and transition cues under the narration."""
    rate = 44_100
    track = np.zeros(round(duration * rate), dtype=np.float32)
    rng = np.random.default_rng(10)
    for beat in (3, 4, 5, 6, 7, 9):
        offset = round(frame_edges[beat - 1] / FPS * rate)
        length = min(round(.25 * rate), len(track) - offset)
        t = np.arange(length) / rate
        noise = rng.normal(0, .54, length)
        if beat in (4, 5):
            # A short boot-on-ball attack above a decaying low drum.
            transient = .071 * np.exp(-72 * t) * noise
            body = .14 * np.exp(-23 * t) * np.sin(2 * np.pi * (110 * t - 60 * t**2))
        else:
            transient = .043 * np.exp(-37 * t) * noise
            body = .08 * np.exp(-16 * t) * np.sin(2 * np.pi * (155 * t - 70 * t**2))
        track[offset:offset + length] += transient + body
    path = HERE / '010-original-foley.wav'
    with wave.open(str(path), 'wb') as output:
        output.setnchannels(1)
        output.setsampwidth(2)
        output.setframerate(rate)
        output.writeframes(np.int16(np.clip(track, -1, 1) * 32767).tobytes())
    return path


def main():
    story = json.loads((HERE/'010-story.json').read_text())
    timing = json.loads((HERE/'010-voice-timing.json').read_text())
    duration = timing['duration']
    total = round(FPS * duration)
    edges = [0] + [round(b['start']*FPS) for b in timing['beats'][1:]] + [total]
    shots = []
    captions = []
    for i, (beat, cue) in enumerate(zip(story['beats'],timing['beats'])):
        group = [transform(item) for item in VOICE_CUTS[i]]
        for k, item in enumerate(group):
            count = edges[i+1]-edges[i]
            item.update(beat=i+1,first_frame=edges[i]+round(count*k/len(group)),
                        end_frame=edges[i]+round(count*(k+1)/len(group)),overlay=beat['overlay'])
        shots.extend(group)
        for k in range(0,len(cue['words']),3):
            words=cue['words'][k:k+3]
            captions.append((words[0]['start'], min(cue['end'],words[-1]['end']+.11),' '.join(w['word'] for w in words).upper()))
    assert all(x['end_frame']==y['first_frame'] for x,y in zip(shots,shots[1:]))
    real = sum(s['end_frame']-s['first_frame'] for s in shots if s['kind']!='animation')
    assert real/total >= .70
    (HERE/'010-release-plan.json').write_text(json.dumps({'title':story['title'],'event_key':story['event_key'],'fps':24,'poster_frames':12,'frames':total,'real_frames':real,'shots':shots,
                                                          'sound_accent_beats':[3,4,5,6,7,9]},ensure_ascii=False,indent=2)+'\n')
    cover = poster().tobytes()
    photo_assets = {k: loaded(MEDIA/v[0]) for k,v in PHOTOS.items()}
    photo_lookup = {str((MEDIA/v[0]).relative_to(ROOT)):k for k,v in PHOTOS.items()}
    cap_starts=[c[0] for c in captions]
    silent=HERE/'.010-silent.mp4'
    encoder=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-',
                              '-c:v','libx264','-threads','6','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',str(silent)],stdin=subprocess.PIPE)
    try:
        for shot in shots:
            kind=shot['kind']; start=shot['first_frame']; end=shot['end_frame']
            motion=open_video(shot) if kind=='video' else None
            cels=list(sorted(ROOT.glob(shot['asset']))) if kind=='animation' else []
            src=photo_assets[photo_lookup[shot['asset']]] if kind=='photo' else None
            last=None
            for f in range(start,end):
                if f < 12:
                    if motion:
                        intro_source = motion.stdout.read(WIDTH)
                        if len(intro_source) != WIDTH:
                            raise RuntimeError('Opening source ended during the poster hold.')
                        last = intro_source
                    encoder.stdin.write(cover)
                    continue
                pct=(f-start)/max(1,end-start-1)
                if motion:
                    frame=motion.stdout.read(WIDTH)
                    last=frame if len(frame)==WIDTH else last
                    if last is None:
                        raise RuntimeError(f'No decoded source frame: {shot["asset"]}.')
                    picture=Image.frombytes('RGB',(W,H),last)
                elif cels:
                    picture=ImageOps.fit(loaded(cels[round(pct*(len(cels)-1))]),(W,H))
                else:
                    picture=Image.new('RGB',(W,H),'#102641')
                    pan = .48 + .065 * pct if (start // 20) % 2 else .54 - .065 * pct
                    if photo_lookup[shot['asset']] == 'ittihad':
                        pan = .06 + .055 * pct
                    panel = ImageOps.fit(src, (884, 985), Image.Resampling.BILINEAR, centering=(.5, pan))
                    picture.paste(panel,(98,529))
                d=ImageDraw.Draw(picture)
                d.rectangle((65,230,1015,419), fill=INK)
                typography(picture,(540,247),'ABOUTFOOTBALL.UK',34,AMBER,centre=True)
                typography(picture,(540,309),shot['overlay'],77,centre=True, max_width=906)
                if shot['beat'] == 5:
                    active = min(3, 1 + (f - edges[4]) // 15)
                    for j, minute in enumerate(('31′', '60′', '64′')):
                        x = 225 + j * 235
                        highlighted = j < active
                        d.rounded_rectangle((x, 439, x + 157, 510), radius=12,
                                            fill=AMBER if highlighted else INK)
                        typography(picture, (x + 78, 450), minute, 53,
                                   INK if highlighted else PAPER, centre=True)
                y=1405 if motion or cels else 1446
                d.rectangle((64,y,1016,y+67),fill=INK)
                typography(picture,(540,y+11),shot['label'],37,AMBER,centre=True)
                c=bisect_right(cap_starts,f/FPS)-1
                if c>=0 and f/FPS<captions[c][1]:
                    d.rectangle((73,1515,1007,1595),fill=INK)
                    typography(picture,(540,1525),captions[c][2],60,centre=True)
                encoder.stdin.write(picture.tobytes())
            if motion:
                motion.stdout.close(); motion.wait()
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError('010 encoding failed.')
    finally:
        if encoder.poll() is None:
            encoder.terminate(); encoder.wait()
    beat=ROOT.parent/'video_build/music/trap_drums.mp3'
    bass=ROOT.parent/'video_build/music/bass140.mp3'
    foley = make_foley(edges, total / FPS)
    filt = ('[2:a]volume=0.105[drums];[3:a]volume=0.045[bass];'
            '[1:a][drums][bass][4:a]amix=inputs=4:duration=first:normalize=0,'
            'loudnorm=I=-14:TP=-1.5:LRA=7,aresample=44100[a]')
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(silent),'-i',str(HERE/'010-voice.wav'),'-stream_loop','-1','-i',str(beat),
                    '-stream_loop','-1','-i',str(bass),'-i',str(foley),'-filter_complex',filt,'-map','0:v','-map','[a]','-c:v','copy',
                    '-c:a','aac','-b:a','160k','-ac','2','-ar','44100','-shortest','-movflags','+faststart',str(HERE/'010-release.mp4')],check=True)
    silent.unlink()
    print(f'{total/FPS:.3f}s · {len(shots)} shots · {real/total:.1%} real (photos and archives)')


if __name__ == '__main__':
    main()
