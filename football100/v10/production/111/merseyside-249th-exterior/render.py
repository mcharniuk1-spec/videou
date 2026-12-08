"""Edit genuine footage from the Merseyside derby around two decisive touches."""

import json
from math import pi
from pathlib import Path
import runpy
import subprocess
import wave

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageOps


HERE = Path(__file__).resolve().parent
PRODUCTION = HERE.parents[1]
EXPORT, MEDIA, ART = (HERE / part for part in ('export', 'media', 'art'))
FPS, W, H, RATE = 24, 1080, 1920, 44100
MASTER = EXPORT / '111-merseyside-249th.mp4'
DOCK, STREET, PANEL, REACTION = '3PGBSfz8H_c', 'lqp9R7YfF7M', 'O8m9NkXBjP8', 'bCd3-Z9L0hI'
REEL = runpy.run_path(str(PRODUCTION / '103/romero-two-saves/render.py'))
STYLE, EDITOR, TITLE, live_images = (REEL[name] for name in ('STYLE', 'EDITOR', 'TITLE', 'live_images'))
live_images.__globals__['MEDIA'] = MEDIA
CREAM, ICE, RED, DARK = '#fff6e8', '#95ecff', '#ff526e', '#151631'
COVER, FRAMES = 10, 662

# Output frame, original camera, source second, and safe rectangle in 1280×720.
CUTS = [
    (10, DOCK, 7.15, (35, 38, 1225, 654)), (35, STREET, 505.65, (144, 0, 1280, 718)),
    (60, DOCK, 2.26, (57, 84, 1050, 668)), (85, STREET, 496.25, (164, 0, 1280, 716)),
    (108, REACTION, 13.10, (0, 0, 1280, 720)), (135, PANEL, 10.25, (0, 0, 1280, 720)),
    (158, DOCK, 43.30, (111, 63, 1174, 669)), (184, DOCK, 85.13, (69, 84, 1143, 647)),
    (211, PANEL, 18.20, (0, 0, 1280, 720)), (240, STREET, 514.28, (204, 0, 1280, 717)),
    (260, DOCK, 61.55, (179, 67, 1172, 678)), (287, REACTION, 23.70, (0, 0, 1280, 720)),
    (314, REACTION, 30.20, (0, 0, 1280, 720)), (342, DOCK, 95.26, (85, 84, 1138, 661)),
    (369, STREET, 484.83, (125, 0, 1280, 708)), (397, DOCK, 114.74, (132, 71, 1216, 691)),
    (425, PANEL, 33.65, (0, 0, 1280, 720)), (454, STREET, 489.79, (121, 0, 1280, 709)),
    (479, PANEL, 41.30, (0, 0, 1280, 720)), (505, DOCK, 137.62, (171, 75, 1207, 679)),
    (526, STREET, 510.16, (106, 0, 1280, 714)), (549, DOCK, 158.46, (74, 77, 1177, 668)),
    (574, REACTION, 62.55, (0, 0, 1280, 720)), (602, PANEL, 49.35, (0, 0, 1280, 720)),
    (632, DOCK, 171.04, (47, 43, 1108, 683)),
]
GROUPS = [
    [('TWO LIVERPOOL',2),('PLAYERS SCORED.',2),('AT OPPOSITE ENDS.',3)],
    [('5 MINUTES INTO',3),('DERBY 249,',3),('WIRTZ FOUND',2),('SZOBOSZLAI.',1),('FIRST TIME,',2),('BOTTOM CORNER.',2)],
    [('20 MINUTES LATER,',3),('DEWSBURY-HALL WHIPPED',2),('A FREE KICK',3),('ACROSS GOAL.',2),('FRIMPONG TRIED',2),
     ('TO CLEAR IT.',3),('ONE ALL.',2)],
    [('THEN DEWSBURY-HALL',2),('NEARLY WON IT',3),('FOR EVERTON.',2),('HIS SHOT HIT',3),('HIS OWN TEAMMATE.',3)],
    [('ONE ALL.',2),('TWO LIVERPOOL TOUCHES.',3),('WHICH ONE CHANGED',3),('THE DERBY?',2)],
]
EMPHASIS = {'PLAYERS SCORED.', 'AT OPPOSITE ENDS.', 'DERBY 249,', 'SZOBOSZLAI.', 'BOTTOM CORNER.',
            '20 MINUTES LATER,', 'FRIMPONG TRIED', 'ONE ALL.', 'HIS OWN TEAMMATE.', 'THE DERBY?'}


def photo(name, fractions, size):
    with Image.open(MEDIA / name) as original:
        box = tuple(round(v * (original.height if i % 2 else original.width)) for i, v in enumerate(fractions))
        return ImageOps.fit(original.crop(box).convert('RGB'), size, Image.Resampling.LANCZOS)


def cover(sheet, scale):
    sky = ImageOps.fit(sheet.crop((0,0,506,1024)).convert('RGB'), (W*scale,H*scale), Image.Resampling.LANCZOS)
    design = Image.blend(sky, Image.new('RGB', sky.size, '#100f27'), .38)
    draw = ImageDraw.Draw(design)
    portraits = [
        ('szoboszlai-2025.jpg',(.16,.035,.83,.47),45,225,475,759,RED,'SZOBOSZLAI','2025'),
        ('frimpong-2026.jpg',(.16,0,.81,.74),525,225,492,632,RED,'FRIMPONG','JAN 2026'),
        ('dewsbury-hall-2025.jpg',(.29,.08,.91,.58),666,906,351,387,ICE,'DEWSBURY-HALL','2025'),
    ]
    draw.rectangle((0,0,W*scale,209*scale), fill='#121329')
    TITLE(draw,'MERSEYSIDE DERBY · 29 NOV 2026',540*scale,126*scale,62*scale,CREAM,978*scale)
    for name, fractions, x, y, width, height, colour, who, date in portraits:
        draw.rectangle((x*scale,y*scale,(x+width)*scale,(y+height)*scale),fill=colour)
        panel=photo(name,fractions,((width-10)*scale,(height-78)*scale))
        design.paste(panel,((x+5)*scale,(y+5)*scale))
        draw.rectangle(((x+5)*scale,(y+height-74)*scale,(x+width-5)*scale,(y+height-5)*scale),fill='#18182c')
        TITLE(draw,who,(x+width*.50)*scale,(y+height-54)*scale,47*scale,CREAM,(width-29)*scale)
        TITLE(draw,date,(x+width*.50)*scale,(y+height-22)*scale,25*scale,colour,(width-29)*scale)
    draw.rounded_rectangle((51*scale,1022*scale,618*scale,1254*scale),radius=12*scale,fill='#15162c')
    TITLE(draw,'1–1',332*scale,1136*scale,187*scale,ICE,523*scale)
    TITLE(draw,'TWO REDS.',540*scale,1426*scale,130*scale,RED,978*scale)
    TITLE(draw,'TWO ENDS.',540*scale,1574*scale,129*scale,CREAM,978*scale)
    EDITOR['paint_mark'](design,334*scale,374*scale,1735*scale)
    return design


def artwork(sheet, cues):
    directory = ART / 'cel-sequence'
    directory.mkdir(exist_ok=True)
    sprites = {}
    for name, points in {
        'szoboszlai':[(519,237),(630,174),(643,125),(695,101),(740,115),(757,181),(746,233),(722,325),(769,506),
                      (797,610),(849,690),(900,704),(897,752),(832,769),(775,789),(742,765),(717,726),(692,686),
                      (656,631),(601,738),(542,807),(518,780)],
        'frimpong':[(1110,286),(1213,242),(1254,194),(1324,191),(1348,225),(1343,299),(1380,347),(1439,372),
                     (1460,412),(1440,445),(1366,418),(1305,374),(1289,474),(1318,517),(1357,577),(1393,621),
                     (1360,664),(1318,658),(1293,637),(1244,586),(1200,657),(1142,759),(1101,776),(1066,746),
                     (1088,705),(1128,619),(1131,524),(1101,467),(1119,389)],
        'ball':[(846,688),(871,674),(898,680),(920,705),(923,732),(907,754),(879,765),(852,751),(833,725),(833,704)],
    }.items():
        mask = Image.new('L', sheet.size)
        ImageDraw.Draw(mask).polygon(points, fill=255)
        sprite = sheet.copy()
        sprite.putalpha(ImageChops.multiply(sprite.getchannel('A'), mask))
        asset = sprite.crop(mask.getbbox())
        asset.save(ART / f'{name}-cutout.png')
        sprites[name] = asset
    frames, ranges = {}, []
    for name, caption, length in [('szoboszlai','BOTTOM CORNER.',17),('frimpong','TO CLEAR IT.',20)]:
        start = round(FPS * next(a for a, _, line in cues if line == caption))
        ranges.append([start,start+length])
        for k in range(length):
            opacity=min(1., (k+1)/3, (length-k)/3)
            cel=Image.new('RGBA',(400,372))
            figure=sprites[name].copy();figure.thumbnail((277,343),Image.Resampling.LANCZOS)
            cel.alpha_composite(figure,(13+round(k*1.6),22))
            ball=sprites['ball'].resize((67,67),Image.Resampling.LANCZOS)
            cel.alpha_composite(ball,(255+round(k*3.1),284-round(k*2.7)))
            cel.putalpha(cel.getchannel('A').point(lambda alpha: round(alpha*opacity)))
            filename=f'{start+k:04}.png'
            cel.save(directory / filename)
            frames[start+k]=(cel,filename)
    (directory/'placement.json').write_text(json.dumps({'fps':FPS,'frames':[
        {'frame':n,'file':path,'x':597,'y':1432} for n,(_,path) in frames.items()]},indent=2)+'\n')
    return frames, ranges


def crest_sample():
    with Image.open(MEDIA/'derby-studio-crests.png') as source:
        return (source.crop((864,50,1003,182)), source.crop((1104,54,1212,177)))


def media_frames(camera, source_at, count):
    if camera != DOCK:
        yield from live_images(camera, source_at, count)
        return
    command = ['ffmpeg', '-v', 'error', '-threads', '2', '-ss', str(source_at), '-i', str(MEDIA/f'{DOCK}.webm'),
               '-an', '-vf', 'fps=24,scale=1280:720', '-frames:v', str(count), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    with subprocess.Popen(command, stdout=subprocess.PIPE) as source:
        for _ in range(count):
            frame = source.stdout.read(1280*720*3)
            assert len(frame) == 1280*720*3
            yield Image.frombytes('RGB', (1280,720), frame)
        source.stdout.close()
        assert source.wait() == 0


def picture(cues):
    with Image.open(ART / 'derby-neo-synthwave-atlas.png') as loaded:
        sheet = loaded.convert('RGBA')
    poster = cover(sheet,1)
    poster.save(EXPORT/'poster-1080x1920.jpg',quality=97,subsampling=0)
    cover(sheet,2).save(EXPORT/'poster-2160x3840.jpg',quality=95,subsampling=0)
    figures, ranges = artwork(sheet, cues)
    club_marks = [mark.resize((79,70),Image.Resampling.LANCZOS) for mark in crest_sample()]
    dark = Image.new('RGB',(W,H),DARK)
    title_range = [(101,146,"5′"),(247,286,"25′"),(377,421,'OWN GOAL'),(526,574,'1–1')]
    ends = [cut[0] for cut in CUTS[1:]] + [FRAMES]
    audit = []
    command=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','24','-i','-',
             '-an','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p',str(HERE/'picture.mp4')]
    with subprocess.Popen(command,stdin=subprocess.PIPE) as encoder:
        for _ in range(COVER):
            encoder.stdin.write(poster.tobytes())
        for (start, camera, source_at, crop), end in zip(CUTS, ends, strict=True):
            panel_height = 876 if camera in (PANEL, REACTION) else 966
            ratio = (crop[2]-crop[0])/(crop[3]-crop[1])
            panel_width = min(W,round(ratio * panel_height)) // 2 * 2
            panel_height = round(panel_width/ratio) // 2 * 2
            left, top = (W-panel_width)//2, 327
            for n, source in zip(range(start,end),media_frames(camera,source_at,end-start),strict=True):
                active = source.crop(crop)
                frame = Image.blend(STYLE['soft_background'](active),dark,.69)
                frame.paste(active.resize((panel_width,panel_height),Image.Resampling.BICUBIC),(left,top))
                draw=ImageDraw.Draw(frame)
                source_label = {DOCK:'HILL DICKINSON STADIUM · 2024', STREET:'APPROACH TO THE STADIUM · 2025',
                                PANEL:'DERBY REACTION · 2026', REACTION:'DERBY REACTION · 2026'}[camera]
                TITLE(draw,source_label,540,121,45,CREAM,954)
                for lower,upper,metric in title_range:
                    if lower<=n<upper:
                        if metric=='1–1':
                            frame.paste(club_marks[0],(377,201));frame.paste(club_marks[1],(624,201))
                        TITLE(draw,metric,540,236,99,RED if metric=='OWN GOAL' else ICE,915)
                        break
                line=next((v for a,b,v in cues if a<=n/FPS<b),None)
                if line:
                    TITLE(draw,line,540,1366,111 if line in EMPHASIS else 98,ICE if line in EMPHASIS else CREAM,975)
                if n in figures:
                    cel,_=figures[n];frame.paste(cel,(597,1432),cel)
                if n>=613:
                    EDITOR['paint_mark'](frame,310,385,1742)
                encoder.stdin.write(frame.tobytes())
            audit.append(dict(first=start,end=end,camera=camera,source_in=source_at,source_out=round(source_at+(end-start)/FPS,7),
                              crop=crop,area=[left,top,panel_width,panel_height]))
        encoder.stdin.close();assert encoder.wait()==0
    edit=dict(fps=FPS,frames=FRAMES,cuts=audit,cover=[[0,COVER]],generated=ranges)
    (HERE/'111-edl.json').write_text(json.dumps(edit,indent=2)+'\n')


def sound(cues):
    duration = FRAMES / FPS
    length = round(duration*RATE)
    time = np.arange(round(.57*RATE))/RATE
    bed=np.zeros((length,2),np.float32)
    rng=np.random.default_rng(111)

    def add(at, values, pan=(.90,1.)):
        start=round(at*RATE)
        if start>=length:
            return
        n=min(len(values),length-start)
        bed[start:start+n]+=values[:n,None]*np.asarray(pan)

    for n,at in enumerate(np.arange(.20,duration,.456)):
        bass=(55,49,65.41,58.27)[(n//6)%4]
        kick=.040*np.sin(2*pi*(45*time+1.6*(1-np.exp(-25*time))))*np.exp(-13*time)
        chord=.036*(np.sin(2*pi*bass*time)+.18*np.sin(4*pi*bass*time))*np.exp(-7*time)
        add(at,(kick+chord)*(1-np.exp(-88*time)))
        if n%2==0:
            add(at+.20,.009*rng.normal(size=len(time))*np.exp(-36*time),(.92,.78))
    for start,_,line in cues:
        if line in {'PLAYERS SCORED.','BOTTOM CORNER.','TO CLEAR IT.','ONE ALL.','HIS OWN TEAMMATE.'}:
            hit=.045*np.sin(2*pi*(105*time+1.85*(1-np.exp(-21*time))))*np.exp(-19*time)
            add(start,hit+.019*rng.normal(size=len(time))*np.exp(-28*time))
    fade=round(.3*RATE);bed[-fade:]*=np.linspace(1.,0.,fade)[:,None]
    score=HERE/'111-score.wav'
    with wave.open(str(score),'wb') as audio:
        audio.setparams((2,2,RATE,0,'NONE','not compressed'))
        audio.writeframes((32767*np.clip(bed,-1,1)).astype('<i2').tobytes())
    title=json.loads((HERE/'story.json').read_text())['title']
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(HERE/'picture.mp4'),'-i',str(HERE/'111-voice.wav'),'-i',str(score),
        '-filter_complex','[1:a]pan=stereo|c0=c0|c1=c0[v];[v][2:a]amix=inputs=2:normalize=0,loudnorm=I=-14.4:TP=-2.6:LRA=7,aresample=44100[a]',
        '-map','0:v:0','-map','[a]','-c:v','copy','-c:a','aac','-b:a','256k','-ar',str(RATE),'-t',str(duration),
        '-movflags','+faststart','-metadata',f'title={title}',str(MASTER)],check=True)


def main():
    timing=json.loads((HERE/'111-voice-timing.json').read_text())
    EDITOR['captions'].__globals__['PHRASES']=GROUPS
    cues=EDITOR['captions'](timing)
    MASTER.with_suffix('.srt').write_text(''.join(f'{i}\n{EDITOR["timecode"](a)} --> {EDITOR["timecode"](b)}\n{line}\n\n'
                                                for i,(a,b,line) in enumerate(cues,1)))
    picture(cues)
    sound(cues)


if __name__=='__main__':
    main()
