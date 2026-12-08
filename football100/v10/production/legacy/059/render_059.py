#!/usr/bin/env python3
"""Render the verified Fleetwood legacy recut from re-voicing and admissible local media."""

import json
from pathlib import Path
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFont, ImageOps

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[3]
W, H, FPS, END = 1080, 1920, 24, 50
NAVY, PAPER, GOLD = '#0d1b32', '#fff3dc', '#ffc247'
FONT = ROOT / 'v8/brand/Barlow.woff2'
CUP = 'https://www.youtube.com/watch?v=hrPIy8bBLtc'
SKY = 'https://www.skysports.com/football/fleetwood-vs-arsenal/report/578610'
VENUE = 'https://commons.wikimedia.org/wiki/File:FTFC01.jpg'
ARCHIVE = 'v9/art/inserts/059/wm/w02.jpg'
ART = 'v9/art/_src/059/s1k1/plate.png'
ENDCARD = 'v8/brand/outro_v8.png'
MUSIC = ROOT.parent / 'video_build/music/hiphop_lead.wav'

# c0/c2 and two clean c1 spans retain the whole stored vertical frame. For shots
# around an undocumented exact kick, the lower third identifies match context.
EDITS = [
    (0, .5, 'poster', None, None, '', ''),
    (.5, 3.0, 'c2', .12, 2.85, 'FIVE FROM FIVE', 'HIGHBURY SHOOTOUT CONTEXT'),
    (3.0, 5.9, 'c0', 5.8, 8.8, 'FLEETWOOD TOWN', 'MATCH ARCHIVE · 27 OCT 2026'),
    (5.9, 8.7, 'c0', 9.0, 11.6, 'PREMIER LEAGUE CHAMPIONS OUT', 'MATCH ARCHIVE · 27 OCT 2026'),
    (8.7, 11.8, 'c0', .65, 3.3, 'FLEETWOOD TOOK THE LEAD', 'OPEN-PLAY CONTEXT'),
    (11.8, 15.0, 'c1', 5.5, 7.45, '1–1 AFTER THE BREAK', 'MATCH ARCHIVE · 27 OCT 2026'),
    (15.0, 17.2, 'c0', 3.3, 5.16, '1–1 AFTER 90 MINUTES', 'OPEN-PLAY CONTEXT'),
    (17.2, 19.65, 'graphic', None, None, 'FROM 1–1 TO A SHOOTOUT', 'AROUND THE PENALTY SPOT'),
    (19.65, 22.8, 'c2', 2.66, 4.65, 'BOTH TEAMS SCORED THEIR FIRST THREE', 'EARLIER SHOOTOUT CONTEXT'),
    (22.8, 24.9, 'c2', 6.15, 8.33, 'THREE EACH. THEN A TWIST.', 'EARLIER SHOOTOUT CONTEXT'),
    (24.9, 27.8, 'graphic', None, None, 'JAY LYNCH MADE THE SAVE', 'ARSENAL’S FOURTH KICK'),
    (27.8, 29.7, 'c2', 11.62, 13.82, 'ONE KICK LEFT TO WIN IT', 'EARLIER SHOOTOUT CONTEXT'),
    (29.7, 33.25, 'graphic', None, None, 'CONOR HAUGHEY SCORED', '19-YEAR-OLD CENTRE-BACK'),
    (33.25, 35.6, 'c0', 11.63, 13.80, 'FLEETWOOD WON 5–3 ON PENS', 'MATCH ARCHIVE · 27 OCT 2026'),
    (35.6, 37.9, 'venue', None, None, 'THE MANAGER’S POST-MATCH ACCOUNT', 'HIGHBURY ARCHIVE · APRIL 2007'),
    (37.9, 40.55, 'c2', 8.34, 11.5, 'NO PENALTY PRACTICE FOR THE MATCH', 'MATT LAWLOR TO SKY SPORTS'),
    (40.55, 43.05, 'c1', .15, 1.60, 'FIVE CHANCES, FIVE GOALS', 'MATCH ARCHIVE · 27 OCT 2026'),
    (43.05, 46.5, 'c0', 6.7, 9.4, 'WOULD YOU DRILL PENALTIES?', 'MATCH ARCHIVE · 27 OCT 2026'),
    (46.5, END, 'end', None, None, '', ''),
]


def frame(path, sec):
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-ss', str(sec), '-i', str(path),
                                  '-frames:v', '1', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'])
    return Image.frombytes('RGB', (W, H), raw)


def fit_text(draw, xy, text, size, colour, max_width=920, anchor='lt', scale=1, **kwargs):
    font = ImageFont.truetype(FONT, size * scale)
    while draw.textlength(text, font=font) > max_width * scale:
        size -= 1
        font = ImageFont.truetype(FONT, size * scale)
    draw.text(tuple(v * scale for v in xy), text, font=font, fill=colour, anchor=anchor, **kwargs)


def band(image):
    # Used only for a poster foreground copy alongside the untouched video.
    # The source broadcast picture lies in y595–1325. It is not cropped in video.
    return image.crop((0, 595, W, 1325))


def poster(scale, match):
    im = ImageOps.fit(Image.open(ROOT / ART).convert('RGB'), (W*scale, H*scale))
    im = Image.blend(im, Image.new('RGB', im.size, NAVY), .48)
    d = ImageDraw.Draw(im)
    def box(points, colour):
        d.rectangle(tuple(v*scale for v in points), fill=colour)
    box((63, 312, 1017, 675), NAVY)
    fit_text(d,(86,350),'FLEETWOOD',110,PAPER,scale=scale)
    fit_text(d,(86,470),'SCORED ALL FIVE.',102,GOLD,scale=scale)
    fit_text(d,(86,596),'LEAGUE TWO SHOCK AT HIGHBURY',42,PAPER,scale=scale)
    box((63, 698, 1017, 1242), GOLD)
    picture = ImageOps.contain(band(match), (930*scale, 510*scale), Image.Resampling.LANCZOS)
    im.paste(picture,((W*scale-picture.width)//2,710*scale))
    box((63, 1253, 1017, 1517), NAVY)
    fit_text(d,(86,1270),'5–3 ON PENALTIES',95,GOLD,scale=scale)
    fit_text(d,(86,1392),'HIGHBURY MATCH ARCHIVE · 27 OCT 2026',36,PAPER,scale=scale)
    fit_text(d,(86,1454),'STADIUM SETTING ILLUSTRATED',28,PAPER,scale=scale)
    badge=Image.open(ROOT/'brand/portrait/aboutfootball_corner_badge.png').convert('RGBA')
    badge=badge.resize((242*scale,65*scale),Image.Resampling.LANCZOS)
    im.paste(badge,(66*scale,233*scale),badge)
    return im


def source_frames(clip, begin, finish, frames):
    pace = (finish-begin)/(frames/FPS)
    return subprocess.Popen(['ffmpeg','-v','error','-ss',str(begin),'-t',str(finish-begin+.18),
                             '-i',str(ROOT/f'footage/059/{clip}.mp4'),'-an','-vf',
                             f'setpts=(PTS-STARTPTS)/{pace:.8f},fps={FPS}', '-frames:v', str(frames),
                             '-pix_fmt','rgb24','-f','rawvideo','-'], stdout=subprocess.PIPE)


def plain():
    return Image.new('RGB',(W,H),NAVY)


def graphic(title, context, progress):
    im=ImageOps.fit(Image.open(ROOT/ART).convert('RGB'),(W,H))
    d=ImageDraw.Draw(im)
    d.rectangle((58,650,1022,1280),fill=NAVY)
    fit_text(d,(540,738),'THE SHOOTOUT',58,PAPER,anchor='mm')
    opening = 'ARSENAL’' in context
    fleetwood = 'CENTRE-BACK' in context
    for i in range(5):
        x=185+i*178
        on=i < (3 if opening else (5 if fleetwood else 0))
        if i==(3 if opening else 4) and progress<.3:
            on=False
        fill=GOLD if on else '#253e63'
        d.ellipse((x-40,823,x+40,903),fill=fill,outline=PAPER,width=2)
        if opening and i==3 and progress>=.30:
            d.line((x-13,850,x+13,876),fill='#ff7468',width=7)
            d.line((x+13,850,x-13,876),fill='#ff7468',width=7)
        elif on:
            d.line((x-14,861,x-4,873,x+18,850),fill=NAVY,width=8,joint='curve')
    fit_text(d,(540,1000),title,70,GOLD,anchor='mm')
    fit_text(d,(540,1132),context,41,PAPER,anchor='mm')
    fit_text(d,(540,1212),'MATCH DATA · ILLUSTRATION',27,PAPER,anchor='mm')
    return im


def source_info(clip):
    if clip=='graphic': return ART, 'In-house V9 plate, rendered numerical illustration', (SKY,CUP)
    if clip=='poster': return '059-poster-1080x1920.jpg','Own layout using preserved local match archive and in-house illustration',(CUP,)
    if clip=='venue': return ARCHIVE, 'Public domain photograph, Tangerines, April 2007',(VENUE,)
    if clip=='end': return ENDCARD,'In-house brand graphic',()
    return f'footage/059/{clip}.mp4','Existing owner-approved commentary excerpt. Original upload URL unavailable.',(CUP, SKY)


def main():
    voice = json.loads((OUT/'059-voice-timing.json').read_text())
    cues=[]
    for beat in voice['beats']:
        words=beat['words']
        for i in range(0,len(words),3):
            chunk=words[i:i+3]
            cues.append((chunk[0]['start'],chunk[-1]['end'],' '.join(x['text'].upper() for x in chunk)))
    for scale in (1,2):
        poster(scale,frame(ROOT/'footage/059/c0.mp4',7.9)).save(
            OUT/f'059-poster-{W*scale}x{H*scale}.jpg',quality=94,subsampling=0)
    cover=Image.open(OUT/'059-poster-1080x1920.jpg').convert('RGB')
    end=Image.open(ROOT/ENDCARD).convert('RGB')
    venue=plain()
    venue_photo=ImageOps.contain(Image.open(ROOT/ARCHIVE).convert('RGB'),(W,H))
    venue.paste(venue_photo,((W-venue_photo.width)//2,(H-venue_photo.height)//2))
    mix=('[1:a]volume=1.00,apad=whole_dur=50[voice];'
         '[2:a]atrim=duration=50,volume=0.075,afade=t=out:st=48:d=2[music];'
         '[voice][music]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.4:LRA=7,aresample=44100,volume=0.5dB[a]')
    plan=[]
    with tempfile.TemporaryDirectory() as work:
        temp=Path(work)/'059-master.mp4'
        enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',
                              f'{W}x{H}','-framerate',str(FPS),'-i','-','-i',str(OUT/'059-voice.wav'),
                              '-stream_loop','-1','-i',str(MUSIC),'-filter_complex',mix,'-map','0:v','-map','[a]',
                              '-c:v','libx264','-preset','veryfast','-crf','20','-threads','5','-pix_fmt','yuv420p',
                              '-c:a','aac','-b:a','192k','-ac','2','-movflags','+faststart','-t',str(END),str(temp)],
                             stdin=subprocess.PIPE)
        try:
            for a,b,clip,begin,finish,top,label in EDITS:
                first,after=round(a*FPS),round(b*FPS)
                path,rights,refs=source_info(clip)
                plan.append(dict(first=first,after=after,asset=path,source_in=begin,source_out=finish,
                                 context=label,rights=rights,event_source=list(refs)))
                decoder=source_frames(clip,begin,finish,after-first) if clip[0]=='c' else None
                last=None
                art_static = [graphic(top,label,t/4) for t in (0,2)] if clip=='graphic' else None
                try:
                    for frame_no in range(first,after):
                        t=frame_no/FPS
                        if decoder:
                            data=decoder.stdout.read(W*H*3)
                            if len(data)==W*H*3: last=data
                            if last is None: raise RuntimeError(f'No frame delivered for {clip}')
                            img=Image.frombytes('RGB',(W,H),last)
                        elif clip=='graphic': img=art_static[int((frame_no-first)/(after-first)>=.30)].copy()
                        else: img={'poster':cover,'end':end,'venue':venue}[clip].copy()
                        d=ImageDraw.Draw(img)
                        if decoder or clip=='venue':
                            fit_text(d,(540,263),'aboutfootball.uk',48,PAPER,anchor='mm',stroke_width=3,stroke_fill=NAVY)
                            d.rectangle((62,382,1018,505),fill=NAVY)
                            fit_text(d,(540,441),top,64,GOLD,anchor='mm')
                            d.rectangle((62,1388,1018,1453),fill=NAVY)
                            fit_text(d,(85,1405),label,35,PAPER)
                        if clip!='poster':
                            caption=next((x for x in cues if x[0]<=t<x[1]),None)
                            if caption:
                                fit_text(d,(540,1550),caption[2],64,PAPER,anchor='mm',stroke_width=5,stroke_fill='#0a1525')
                        enc.stdin.write(img.tobytes())
                finally:
                    if decoder:
                        decoder.stdout.close()
                        decoder.wait()
            enc.stdin.close()
            if enc.wait(): raise RuntimeError('Master encoding failed.')
            subprocess.run(['cp',str(temp),str(OUT/'059.mp4')],check=True)
        finally:
            if enc.poll() is None: enc.terminate(); enc.wait()
    real=sum(x['after']-x['first'] for x in plan if x['asset'].startswith(('footage/',ARCHIVE)))
    (OUT/'059-edit-plan.json').write_text(json.dumps({'fps':FPS,'total_frames':END*FPS,'real_frames':real,'shots':plan},ensure_ascii=False,indent=2)+'\n')
    print(f'{real} real frames out of {END*FPS}, {real/(END*FPS):.1%}')


if __name__=='__main__':
    main()
