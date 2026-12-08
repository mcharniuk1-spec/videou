#!/usr/bin/env python3
"""Assemble the dated archive edit at 24 fps and verify its release-relevant outputs."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from math import ceil, pi
from pathlib import Path
import subprocess

import numpy as np
from PIL import Image, ImageDraw, ImageOps

from layout import AMBER, ARCHIVES, HERE, PAPER, font, illustration, photo_frame
from retrieve_archives import FILES

OUT = HERE / 'export'
SCENES = HERE / 'scenes'
FPS = 24
WIDTH = 1080
HEIGHT = 1920
SR = 44100
POSTER_FRAMES = 12
AI_FRAMES = 48
RATE = 108
AUDIO_PATH = OUT / 'narration.wav'


def run(*args, capture=False):
    return subprocess.run([str(x) for x in args], check=True, capture_output=capture, text=capture)


def ff(*args):
    return run('ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', *args)


def timed_plan(story, voice):
    beats = story['beats']
    starts = [round(FPS * b['start']) for b in voice['beats']]
    starts.append(round(FPS * (voice['duration'] + .90)))
    assert 45*FPS <= starts[-1] <= 58*FPS
    cuts = [{'kind':'poster', 'asset':'export/poster-1080x1920.jpg','first_frame':0,'end_frame':POSTER_FRAMES,'beat':1, 'source':'CC archive photographs over original ImageGen illustration'}]
    credits = {name: f'{author} · {licence} · {date} · https://commons.wikimedia.org/wiki/File:{file}' for name,file,author,licence,date,setting in FILES}
    for i, beat in enumerate(beats):
        start = POSTER_FRAMES if i == 0 else starts[i]
        end = starts[i+1]
        photos = [x for x in beat['assets'] if x in ARCHIVES]
        art = [x for x in beat['assets'] if x not in ARCHIVES]
        if art:
            end -= AI_FRAMES
        count = max(ceil((end-start)/84), len(photos))
        starts_here = [round(start + (end-start)*k/count) for k in range(count+1)]
        for k in range(count):
            name = photos[k % len(photos)]
            if not (HERE/'archive'/name).is_file():
                name = 'kane-ghana.jpg'
            cuts.append({'kind':'photo', 'asset':f'archive/{name}', 'source':credits[name], 'first_frame':starts_here[k], 'end_frame':starts_here[k+1], 'beat':i+1})
        if art:
            cuts.append({'kind':'animation','asset':f'scenes/{art[0]}-24fps.mp4','art':art[0],'source':'Original ImageGen key drawings; visual assembly by About Football','first_frame':end,'end_frame':starts[i+1],'beat':i+1})
    assert all(x['end_frame'] == y['first_frame'] for x,y in zip(cuts,cuts[1:]))
    assert max(x['end_frame']-x['first_frame'] for x in cuts if x['kind']=='photo') <= 84
    real = sum(x['end_frame']-x['first_frame'] for x in cuts if x['kind']=='photo')
    b_roll = sum(x['end_frame']-x['first_frame'] for x in cuts if x['kind']=='animation')
    assert real/starts[-1] >= .75 and b_roll/starts[-1] <= .25
    plan = {'id':story['id'], 'style':story['style'], 'title':story['title'], 'event_key':story['event_key'], 'poster':'export/poster-1080x1920.jpg', 'fps':FPS, 'frames':starts[-1], 'seconds':starts[-1]/FPS, 'real_photo_frames':real, 'exact_match_footage_frames':0, 'animation_frames':b_roll, 'source_mode':'Explicitly dated archive edit', 'beats':[]}
    for beat in beats:
        shots = []
        for c in cuts:
            if c['beat'] != beat['id'] or c['kind'] == 'poster':
                continue
            shots.append({'kind':c['kind'], 'asset':c['asset'], 'source':c['source'], 'weight':c['end_frame']-c['first_frame'], 'at_frame':[c['first_frame'], c['end_frame']], 'overlay':beat['overlay'], 'secondary_overlay':beat['detail'], 'transition':'short punch cut' if c['kind']=='photo' else 'held-anticipation and animated light handoff', 'sfx':'original synthesized beat accent' if c['kind']=='animation' else 'voice and score'})
        plan['beats'].append({'id':beat['id'], 'role':beat['role'], 'narration':beat['vo'], 'shots':shots})
    (HERE/'render-plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2)+'\n')
    return plan, cuts


def caps_words(words):
    out = []
    for item in words:
        w = item['text']
        replacements = {'Cain':'Kane','Petr':'Petar','nation\'s':'Nations','quarter':'quarter','goals':'goals','-finals':'finals','-off,':'off,','.uk':'UK.'}
        if w in replacements:
            w = replacements[w]
        out.append({**item,'text':w})
    for i in range(len(out)-2):
        if [out[j]['text'].strip(',') for j in (i,i+1,i+2)]==['1','-2','-1']:
            out[i]['text']='won'
            out[i+1]['text']='2–1,'
            out[i+1]['end']=out[i+2]['end']
            out[i+2]['text']=''
    for i in range(len(out)-1):
        if out[i]['text']=='goals' and out[i+1]['text'].startswith('settled'):
            out[i]['text']='goal'
    return [w for w in out if w['text']]


def subtitles(voice):
    words = caps_words(voice['raw_words'])
    cues = []
    group = []
    for word in words:
        if group and (len(group)==4 or word['start'] - group[-1]['end'] > .34 or group[-1]['text'].endswith(('.', '?', '!'))):
            cues.append(group)
            group = []
        group.append(word)
    if group:
        cues.append(group)
    def stamp(seconds, ms):
        t = round(seconds*ms)
        hrs,t = divmod(t,3600*ms)
        mins,t = divmod(t,60*ms)
        sec,fract = divmod(t,ms)
        return f'{hrs:02}:{mins:02}:{sec:02},{fract:03}' if ms==1000 else f'{hrs}:{mins:02}:{sec:02}.{fract:02}'
    srt = []
    ass = ['[Script Info]','ScriptType: v4.00+','PlayResX: 1080','PlayResY: 1920','WrapStyle: 2','[V4+ Styles]','Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding','Style: Caption,Rajdhani,63,&H00FFFFFF,&H0000CFFF,&H00211206,&H75211206,-1,0,0,0,100,100,0,0,3,11,0,2,70,70,365,1','[Events]','Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
    captions = []
    for n, group in enumerate(cues):
        text = ' '.join(x['text'] for x in group)
        start=max(POSTER_FRAMES/FPS,group[0]['start'])
        end=max(start+.15, group[-1]['end'])
        if n+1 < len(cues):
            end=min(end, max(start+.05,cues[n+1][0]['start']))
        srt += [str(n+1),f'{stamp(start,1000)} --> {stamp(end,1000)}',text,'']
        ass.append(f'Dialogue: 0,{stamp(start,100)},{stamp(end,100)},Caption,,0,0,0,,{text.upper()}')
        captions.append((round(start*FPS),round(end*FPS),text.upper()))
    (OUT/'029.srt').write_text('\n'.join(srt)+'\n')
    (OUT/'029.ass').write_text('\n'.join(ass)+'\n')
    return captions


def music(timeline):
    rng = np.random.default_rng(126)
    rate = SR
    total = round(timeline*rate)
    t = np.arange(total)/rate
    pulse = 60/RATE
    bed = np.zeros((total,2),dtype=np.float32)
    chords = ((49.,58.27,73.42,98.),(43.65,58.27,65.41,87.31),(38.89,51.91,61.74,77.78),(41.20,55.,65.41,82.41))
    position = (t % (pulse*4))/(pulse*4)
    swell=np.minimum(1,position*12)*np.minimum(1,(1-position)*7)
    for i, notes in enumerate(chords):
        select=(np.floor(t/(pulse*4))%4)==i
        for k, hz in enumerate(notes):
            bed[:,0]+=select*swell*.026*(np.sin(2*pi*t*hz)+.29*np.sin(2*pi*t*hz*2.004+.28*k))
            bed[:,1]+=select*swell*.026*(np.sin(2*pi*t*hz*1.001)+.25*np.sin(2*pi*t*hz*1.997-.36*k))
    bar = 0
    for start in range(0,total,round(rate*pulse)):
        count=min(total-start,round(rate*.42))
        d=np.arange(count)/rate
        hit=.21*np.sin(2*pi*(45*d+28*(1-np.exp(-23*d))/23))*np.exp(-d*20)
        if bar%4 in (1,3):
            hit+=.11*rng.normal(0,.84,len(d))*np.exp(-d*45)
        bed[start:start+count,:]+=hit[:,None]
        substart=start+round(rate*.5*pulse)
        hcount=min(total-substart,round(rate*.05))
        if hcount>0:
            hat=np.diff(rng.normal(0,.8,hcount+1))*.026*np.exp(-np.arange(hcount)/rate*75)
            bed[substart:substart+hcount,:]+=hat[:,None]
        bar+=1
    f=np.clip(t/.35,0,1)*np.clip((timeline-t)/1.1,0,1)
    bed *= f[:,None]
    target=OUT/'original-score.f32le'
    target.write_bytes(bed.astype('<f4').tobytes())
    ff('-f','f32le','-ar',SR,'-ac',2,'-i',target,'-c:a','pcm_s16le',OUT/'original-score.wav')
    target.unlink()


KEY_BOXES = {
    'caps':[(52,48,494,973),(544,48,984,973),(1034,48,1471,973)],
    'clock':[(12,17,703,713),(728,17,1420,713),(1443,17,2133,713)],
    'penalty':[(12,17,713,704),(736,17,1433,704),(1455,17,2155,704)],
}


def cells(asset):
    key=HERE/'art'/f'{asset}-keys.png'
    boxes=KEY_BOXES[asset]
    more=HERE/'art'/'penalty-six-keys.png'
    if asset=='penalty' and more.is_file():
        with Image.open(more) as sheet:
            w,h=sheet.size
            boxes=[(round(w*c/3)+9,round(h*r/2)+12,round(w*(c+1)/3)-9,round(h*(r+1)/2)-12) for r in range(2) for c in range(3)]
            return [ImageOps.fit(sheet.crop(box).convert('RGB'),(918,732),Image.Resampling.LANCZOS) for box in boxes]
    with Image.open(key) as sheet:
        return [ImageOps.fit(sheet.crop(box).convert('RGB'),(918,732),Image.Resampling.LANCZOS) for box in boxes]


def animation(cut, beat):
    asset=cut['art']
    art=cells(asset)
    dest=SCENES/asset
    dest.mkdir(exist_ok=True)
    saved_inline=[]
    for index,key in enumerate(art,1):
        key.save(dest/f'key-{index:02}.png')
        saved_inline.append(illustration(key,beat))
    n=cut['end_frame']-cut['first_frame']
    for f in range(n):
        t=max(0,(f-3)/(n-4))*(len(art)-1)
        i=min(len(art)-2,int(t))
        rest=min(1,max(0,t-i))
        rest=rest*rest*(3-2*rest)
        frame=Image.blend(saved_inline[i],saved_inline[i+1],rest)
        light=Image.new('RGB',(918,4),'#68eafa')
        y=593+round(706*f/n)
        frame.paste(Image.blend(frame.crop((78,y,996,y+4)),light,.1), (78,y))
        frame.save(dest/f'f{f+1:04}.png',compress_level=2)
    ff('-framerate',FPS,'-i',dest/'f%04d.png','-frames:v',n,'-an','-c:v','libx264','-preset','ultrafast','-crf',15,'-pix_fmt','yuv420p',HERE/cut['asset'])
    return HERE/cut['asset']


def still_video(index,cut,beat):
    file=HERE/cut['asset']
    if cut['kind']=='photo':
        file=SCENES/f'shot-{index:02}.jpg'
        frame=photo_frame(Path(cut['asset']).name,beat,index)
        frame.save(file,quality=95,subsampling=0)
    n=cut['end_frame']-cut['first_frame']
    target=SCENES/f'edit-{index:02}.mp4'
    if cut['kind']=='poster':
        effect=f'fps={FPS},format=yuv420p'
        args=['-loop','1','-i',file]
    else:
        zoom=(f'1+0.026*(on/{n})' if index%2 else f'1.026-0.026*(on/{n})')
        effect=f"scale=2160:3840,zoompan=z='{zoom}':x='iw/2-iw/(2*zoom)':y='ih*.51-ih*.51/zoom':d={n}:s=1080x1920:fps={FPS},format=yuv420p"
        args=['-i',file]
    ff(*args,'-frames:v',n,'-vf',effect,'-an','-c:v','libx264','-preset','ultrafast','-crf',15,'-threads',3,target)
    return target


def make_picture_and_sound(plan, cuts, story):
    jobs=[]
    with ThreadPoolExecutor(max_workers=3) as worker:
        for idx,cut in enumerate(cuts):
            beat=story['beats'][cut['beat']-1]
            jobs.append(worker.submit(animation,cut,beat) if cut['kind']=='animation' else worker.submit(still_video,idx,cut,beat))
        clips=[job.result() for job in jobs]
    concat=SCENES/'concat.txt'
    concat.write_text(''.join(f"file '{p.name}'\n" for p in clips))
    visual=SCENES/'timing.mp4'
    ff('-f','concat','-safe','0','-i',concat,'-c:v','copy',visual)
    metadata='[0:a]aformat=channel_layouts=stereo,apad[voice];[1:a]volume=-22dB[bed];[voice][bed]amix=inputs=2:duration=shortest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=8,aresample=44100'
    mix=OUT/'mix.wav'
    ff('-i',AUDIO_PATH,'-i',OUT/'original-score.wav','-filter_complex',metadata,'-t',plan['seconds'],'-c:a','pcm_s16le',mix)


def caption_panel(caption):
    canvas = Image.new('RGBA',(WIDTH,156))
    draw = ImageDraw.Draw(canvas)
    if not caption:
        return canvas.tobytes()
    size = 72
    title = font(size,False)
    while draw.textlength(caption,font=title) > 864:
        size -= 1
        title = font(size,False)
    line_width = round(draw.textlength(caption,font=title))
    edge = round((WIDTH-line_width)/2)
    draw.rounded_rectangle((edge-29,22,WIDTH-edge+29,122),radius=9,fill=(5,15,28,246))
    draw.rectangle((edge-29,22,edge-23,122), fill=AMBER)
    left = edge
    for word in caption.split(' '):
        strong = any(c.isdigit() for c in word)
        draw.text((left,46),word,fill=AMBER if strong else PAPER,font=title,anchor='lt')
        left += draw.textlength(word+' ',font=title)
    return canvas.tobytes()


def mux_with_captions(plan, captions):
    visual=SCENES/'timing.mp4'
    mix=OUT/'mix.wav'
    master=OUT/'029-archive-review.mp4'
    args=['ffmpeg','-hide_banner','-loglevel','error','-y','-i',visual,'-i',mix,'-f','rawvideo','-pixel_format','rgba','-video_size','1080x156','-framerate',FPS,'-i','-', '-filter_complex','[0:v][2:v]overlay=y=1435,scale=out_range=tv,format=yuv420p[v]','-map','[v]','-map','1:a','-af','apad','-t',plan['seconds'],'-c:v','libx264','-preset','veryfast','-crf',19,'-pix_fmt','yuv420p','-color_range','tv','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:a','aac','-b:a','160k','-ac',2,'-ar',44100,'-movflags','+faststart',master]
    with subprocess.Popen([str(x) for x in args],stdin=subprocess.PIPE) as encoder:
        assert encoder.stdin is not None
        blank=caption_panel('')
        position=0
        rendered=blank
        loaded=-1
        for i in range(plan['frames']):
            while position<len(captions) and i>=captions[position][1]:
                position+=1
            active=position if position<len(captions) and i>=captions[position][0] else -1
            if active!=loaded:
                rendered=caption_panel(captions[active][2]) if active>=0 else blank
                loaded=active
            encoder.stdin.write(rendered)
        encoder.stdin.close()
        if encoder.wait() != 0:
            raise RuntimeError('FFmpeg caption overlay failed')
    return master


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mux-only',action='store_true',help='Use the last assembled picture and sound.')
    args=parser.parse_args()
    story=json.loads((HERE/'story.json').read_text())
    voice=json.loads((OUT/'narration.json').read_text())
    plan,cuts=timed_plan(story,voice)
    captions=subtitles(voice)
    if not args.mux_only:
        music(plan['seconds'])
        make_picture_and_sound(plan,cuts,story)
    master=mux_with_captions(plan,captions)
    result=run('ffprobe','-v','error','-show_format','-show_streams','-of','json',master,capture=True)
    proof=json.loads(result.stdout)
    v,a=proof['streams']
    assert (v['codec_name'],v['width'],v['height'],v['pix_fmt'],v['r_frame_rate'])==('h264',1080,1920,'yuv420p','24/1')
    assert int(v['nb_frames'])==plan['frames'], (v['nb_frames'],plan['frames'])
    assert a['codec_name']=='aac' and a['sample_rate']=='44100' and a['channels']==2
    (OUT/'technical-qa.json').write_text(json.dumps(proof,indent=2)+'\n')
    print(master, f"{plan['seconds']:.3f}s | photo {plan['real_photo_frames']/plan['frames']:.1%} | generated B-roll {plan['animation_frames']/plan['frames']:.1%}",flush=True)


if __name__ == '__main__':
    main()
