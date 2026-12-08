#!/usr/bin/env python3
"""Render an archive-first 24 fps episode with separately dated context."""
from functools import lru_cache
import json
from math import ceil, pi
import os
from pathlib import Path
import subprocess
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[2]
ART = HERE / "art"
OUT = HERE / "export"
FRAMES = HERE / "frames"
ARCHIVE = HERE / "archive"
FONTS = HERE.parent / "029" / "fonts"
BADGE = PROJECT / "brand/portrait/aboutfootball_corner_badge.png"
W, H, FPS, SR = 1080, 1920, 24, 44100
ICE = "#f4fbff"
CYAN = "#89f8f2"
PINK = "#fe59bc"
FROST = "#bacbed"
NIGHT = "#090f26"
CARD = "#151e3b"
FIT = Image.Resampling.LANCZOS
TEMPO = 114
PRESETS = {
    "mbappe": ("mbappe-juventus.jpeg", "KYLIAN MBAPPÉ", "ARCHIVE · REAL MADRID v JUVENTUS · 22 OCT 2025", "SdHb · CC BY-SA 4.0", (0.50, 0.19)),
    "bellingham": ("bellingham-ghana.jpg", "JUDE BELLINGHAM", "ARCHIVE · ENGLAND v GHANA · 23 JUN 2026", "Bryan Berlin / WikiPortraits · CC BY-SA 4.0", (0.50, 0.20)),
}


def run(*args, capture=False, **kwargs):
    return subprocess.run([str(x) for x in args], check=True, capture_output=capture, **kwargs)


def ff(*args, **kwargs):
    return run("ffmpeg", "-v", "error", "-y", *args, **kwargs)


@lru_cache(maxsize=100)
def font(size, display):
    name = "Orbitron.ttf" if display else "Rajdhani-Bold.ttf"
    value = ImageFont.truetype(FONTS / name, size)
    if display:
        value.set_variation_by_axes([815])
    return value


def tx(base, xy, words, size, colour, *, display=False, scale=1, width=900, anchor="lt"):
    words = words.replace("′", "'")
    d = ImageDraw.Draw(base)
    face = font(round(size*scale), display)
    while d.textlength(words, font=face) > width*scale:
        size -= 1
        face = font(round(size*scale), display)
    d.text(tuple(x*scale for x in xy), words, font=face, fill=colour, anchor=anchor)


def rect(base, coords, colour, scale=1):
    ImageDraw.Draw(base).rectangle(tuple(x*scale for x in coords), fill=colour)


def right_arrow(base, x, y, colour, scale=1, length=91):
    draw=ImageDraw.Draw(base)
    line=(x*scale,y*scale,(x+length)*scale,y*scale)
    draw.line(line,fill=colour,width=6*scale)
    head=[((x+length-a)*scale,(y+b)*scale) for a,b in ((0,0),(22,-17),(22,17))]
    draw.polygon(head,fill=colour)


@lru_cache(maxsize=2)
def background(scale):
    image = ImageOps.fit(Image.open(ART / "stadium.png").convert("RGB"), (W*scale,H*scale), FIT)
    return Image.blend(image, Image.new("RGB", image.size, NIGHT), .24)


def logo(base, scale=1, y=227):
    mark = Image.open(BADGE).convert("RGBA").resize((214*scale,57*scale), FIT)
    base.paste(mark, (72*scale,y*scale), mark)


def image_box(base, image, box, scale=1, centering=(.5,.5)):
    x,y,w,h = box
    fit = ImageOps.fit(image.convert("RGB"), (w*scale,h*scale), FIT, centering=centering)
    base.paste(fit,(x*scale,y*scale))


@lru_cache(maxsize=2)
def original(which):
    return ImageOps.exif_transpose(Image.open(ARCHIVE / PRESETS[which][0])).convert("RGB")


def photo(base, which, box, scale=1):
    image_box(base, original(which), box, scale, PRESETS[which][4])


def panel_pair(base, y, h, scale=1):
    for which, x, w, colour in (("mbappe",77,486,CYAN),("bellingham",580,415,PINK)):
        rect(base,(x-3,y-3,x+w+3,y+h+95),colour,scale)
        photo(base,which,(x,y,w,h),scale)
        rect(base,(x,y+h,x+w,y+h+92),CARD,scale)
        tx(base,(x+13,y+h+7),PRESETS[which][1],43,ICE,scale=scale,width=w-24)
        short_credit = "SDHB · 22 OCT 2025" if which=="mbappe" else "BRYAN BERLIN · 23 JUN 2026"
        tx(base,(x+13,y+h+54),short_credit,29,colour,scale=scale,width=w-24)


def poster(scale):
    base = background(scale).copy()
    logo(base,scale,242)
    tx(base,(991,255),"24 NOV 2026  /  CHAMPIONS LEAGUE",30,FROST,scale=scale,anchor="rt",width=676)
    rect(base,(74,319,1002,323),CYAN,scale)
    rect(base,(74,319,255,325),PINK,scale)
    tx(base,(72,355),"DOWN AT HALF-TIME.",93,ICE,display=True,scale=scale,width=933)
    tx(base,(74,487),"THEN MBAPPÉ HIT",90,ICE,display=True,scale=scale,width=910)
    panel_pair(base,635,447,scale)
    rect(base,(74,1224,997,1431),NIGHT,scale)
    tx(base,(97,1237),"75",153,CYAN,display=True,scale=scale,width=260)
    right_arrow(base,350,1327,PINK,scale,114)
    tx(base,(494,1237),"76",153,CYAN,display=True,scale=scale,width=260)
    tx(base,(91,1459),"REAL MADRID 5–1 PSV",50,ICE,scale=scale,width=825)
    tx(base,(93,1522),"CHAMPIONS LEAGUE CAREER GOALS",35,PINK,scale=scale)
    path=OUT / f"poster-{W*scale}x{H*scale}.jpg"
    base.save(path, quality=95, subsampling=0)
    return base


def header(beat):
    base = background(1).copy()
    logo(base)
    tx(base,(995,243),"REAL MADRID v PSV · 24 NOV 2026",31,FROST,anchor="rt",width=665)
    rect(base,(74,305,1000,308),CYAN)
    rect(base,(74,305,263,310),PINK)
    tx(base,(76,352),beat["overlay"],112,ICE,display=True,width=930)
    tx(base,(79,506),beat["detail"],44,CYAN,width=934)
    tx(base,(78,1574),"AboutFootball.uk",35,CYAN)
    return base


def proof_panel(beat, shot):
    base=header(beat)
    if shot=="both":
        panel_pair(base,605,685)
        return base
    subject = PRESETS[shot]
    rect(base,(75,598,1002,1409),PINK if shot=="bellingham" else CYAN)
    image = original(shot)
    # With a tall source, crop to the footballer rather than filling the card
    # with a portion that removes the head. The image is kept photographic.
    area=(79,602,919,694)
    image_box(base,image,area,centering=subject[4])
    rect(base,(79,1288,998,1405),CARD)
    tx(base,(96,1298),subject[1],43,ICE,width=887)
    tx(base,(98,1351),subject[2],28,FROST,width=887)
    tx(base,(977,1356),subject[3],22,CYAN,anchor="rt",width=410)
    return base


def soccer_art_label(base,title="ILLUSTRATED MOTION"):
    rect(base,(79,1303,998,1405),CARD)
    tx(base,(97,1326),title,31,CYAN,width=878)
    rect(base,(79,602,996,605),PINK)


def layered_cel():
    sheet=Image.open(ART/"detached-heroes-props.png").convert("RGBA")
    w,h=sheet.size
    crop_boxes=((0,0,w//2,h//2),(w//2,0,w,h//2),(0,h//2,w//2,h),(w//2,h//2,w,h))
    out=[]
    for i,coords in enumerate(crop_boxes):
        piece=sheet.crop(coords)
        data=piece.getchannel("A")
        bbox=data.point(lambda op: 255 if op > 12 else 0).getbbox()
        if not bbox:
            raise ValueError(f"Unusable alpha for cel {i}")
        tone=piece.crop(bbox)
        tone.save(ART/f"cel-{i+1:02}.png")
        out.append(tone)
    return out


def key_drawings():
    sheet=Image.open(ART/"finish-six-keys.png").convert("RGB")
    w,h=sheet.size
    out=[]
    for i in range(6):
        x,y=i%3,i//3
        cell=sheet.crop((round(x*w/3)+5,round(y*h/2)+5,round((x+1)*w/3)-5,round((y+1)*h/2)-5))
        cell.save(ART/f"shot-key-{i+1:02}.png")
        out.append(cell)
    return out


def paste_alpha(base, art, xy, size):
    cut=art.copy()
    cut.thumbnail(size,FIT)
    base.paste(cut,xy,cut)


def frame_animated(source, n, frames, base, key_cells, cel):
    t=n/max(1,frames-1)
    smooth=t*t*(3-2*t)
    stage=base.copy()
    if source=="keys":
        # Hold the generated poses as discrete animation drawings.
        k=min(len(key_cells)-1,int(t*len(key_cells)))
        source_pic=key_cells[k]
        image_box(stage,source_pic,(79,602,919,696),centering=(.45,.54))
    else:
        stadium=Image.open(ART/"stadium.png")
        image_box(stage,stadium,(79,602,919,696),centering=(.50,.51))
        if source=="diagram":
            d=ImageDraw.Draw(stage)
            d.rounded_rectangle((141,738,922,1167),24,outline=CYAN,width=4)
            d.line((533,739,533,1167),fill=CYAN,width=4)
            d.ellipse((432,854,634,1057),outline=CYAN,width=4)
            d.rounded_rectangle((149,907,919,975),16,fill=NIGHT)
            tx(stage,(191,927),"0–1",47,FROST)
            right_arrow(stage,492,942,PINK,1,77)
            tx(stage,(832,927),"1–1",47,CYAN,anchor="rt")
            paste_alpha(stage,cel[2],(232+int(460*smooth),1034-int(125*t)),(100,100))
        else:
            paste_alpha(stage,cel[3],(636,796),(275,210))
            paste_alpha(stage,cel[0],(125+int(142*smooth),761+int(35*t)),(256,364))
            paste_alpha(stage,cel[1],(454-int(15*smooth),794),(230,372))
            paste_alpha(stage,cel[2],(549+int(157*smooth),1122-int(174*smooth)),(87-int(19*t),87-int(19*t)))
    soccer_art_label(stage,"ILLUSTRATED ACTION · BASED ON MATCH DATA")
    return stage


def fan_mask(beat):
    base=header(beat).convert("RGBA")
    # Keep the actual phone image as a dated insert with no competing match score
    # over the archive content itself.
    rect(base,(74,586,1004,1399),CYAN)
    rect(base,(78,590,1000,1395),NIGHT)
    rect(base,(339,591,741,1304),(0,0,0,0))
    rect(base,(78,1304,1000,1402),CARD)
    tx(base,(90,1314),"ARCHIVE  /  REAL MADRID v JUVENTUS",31,ICE,width=902)
    tx(base,(90,1355),"22 OCTOBER 2025  /  FAN FOOTAGE",32,CYAN,width=910)
    tx(base,(983,1359),"SdHb · CC BY-SA 4.0",27,FROST,anchor="rt",width=422)
    return base


def captions_layer(captions, frames):
    output=FRAMES/"captions"
    output.mkdir(exist_ok=True)
    blank=output/"blank.png"
    Image.new("RGBA",(944,146),(0,0,0,0)).save(blank)
    states=[blank]*frames
    for i,(start,end,caption) in enumerate(captions):
        art=Image.new("RGBA",(944,146),(0,0,0,0))
        draw=ImageDraw.Draw(art)
        face=font(54,False)
        if draw.textlength(caption,font=face)>865:
            words=caption.split()
            split=min(range(1,len(words)),key=lambda j:abs(len(" ".join(words[:j]))-len(" ".join(words[j:]))))
            lines=[" ".join(words[:split])," ".join(words[split:])]
        else:
            lines=[caption]
        width=max(round(draw.textlength(line,font=face)) for line in lines)+51
        y=round((146-(61*len(lines)))/2)
        draw.rounded_rectangle((472-width//2,y,472+width//2,y+61*len(lines)),12,fill=(9,15,38,235))
        for line_no,line in enumerate(lines):
            draw.text((472,y+8+61*line_no),line,fill=ICE,font=face,anchor="mt")
        path=output/f"cue-{i:02}.png"
        art.save(path)
        a,b=round(start*FPS),round(end*FPS)
        states[a:b]=[path]*(b-a)
    for i,path in enumerate(states):
        frame=output/f"{i:04}.png"
        frame.unlink(missing_ok=True)
        os.link(path,frame)
    return output/"%04d.png"


def sound(timing, frames):
    total=round(frames/FPS*SR)
    t=np.arange(total,dtype=np.float32)/SR
    beat_period=60/TEMPO
    pad=np.zeros((total,2),dtype=np.float32)
    r=np.random.default_rng(20261124106)
    phase=(t/(4*beat_period))%1
    gain=np.minimum(1,phase*9)*np.minimum(1,(1-phase)*5)
    chords=((48.99,58.27,73.42,116.54),(38.89,58.27,69.30,92.50),(43.65,51.91,65.41,103.83),(41.20,61.74,73.42,123.47))
    for k, chord in enumerate(chords):
        selected=(np.floor(t/(beat_period*4))%4)==k
        for voice,hz in enumerate(chord):
            depth=0.07 if voice==0 else .03
            ph=t*(2*pi*hz)
            pad[:,0]+=selected*gain*depth*(np.sin(ph)+.25*np.sin(2*ph))
            pad[:,1]+=selected*gain*depth*(np.sin(ph*1.001)+.25*np.sin(2.003*ph))
    for step, start in enumerate(range(0,total,round(beat_period*SR))):
        length=min(total-start,round(.20*SR))
        p=np.arange(length)/SR
        kick=.35*np.sin(2*pi*(45*p+33*(1-np.exp(-23*p))/23))*np.exp(-24*p)
        if step%2:
            kick+=r.standard_normal(length)*.065*np.exp(-42*p)
        pad[start:start+length]+=kick[:,None]
        j=start+round(.52*beat_period*SR)
        count=min(total-j,round(.059*SR))
        if count>0:
            hat=r.standard_normal(count)*np.exp(-80*np.arange(count)/SR)*.026
            pad[j:j+count]+=hat[:,None]
    crowd=np.zeros_like(pad)
    for beat_index in (2,3,4,5,6):
        moment=timing["beats"][beat_index]["start"]
        start=max(0,round(moment*SR))
        tlen=min(total-start,round(.89*SR))
        dt=np.arange(tlen)/SR
        white=r.standard_normal(tlen)
        murmur=np.convolve(white,np.ones(24)/24,mode="same")
        hit=(.19*np.sin(2*pi*96*dt)*np.exp(-50*dt)
             +.075*white*np.exp(-97*dt))
        swell=.21*murmur*np.minimum(1,dt*13)*np.exp(-3.4*dt)
        tonal=.057*np.sin(2*pi*(438*dt+44*dt*dt))*np.exp(-6.1*dt)
        crowd[start:start+tlen,0]+=hit+swell+tonal
        crowd[start:start+tlen,1]+=hit+np.roll(swell,97)+tonal*.72
    for stamp in (timing["beats"][4]["start"],timing["beats"][5]["start"]):
        pad*=np.where((t>stamp-.34)&(t<stamp+.12),.23,1.)[:,None]
    pad*= (np.clip(t/.2,0,1)*np.clip((frames/FPS-t)/1.1,0,1))[:,None]
    for name,array in (("original-score",pad),("original-foley",crowd)):
        with wave.open(str(OUT/f"{name}.wav"),"wb") as target:
            target.setparams((2,2,SR,0,"NONE","not compressed"))
            target.writeframes((np.clip(array,-1,1)*32767).astype("<i2").tobytes())


def render_shots(story,timing):
    end_frame=ceil(timing["duration"]*FPS)
    beat_first=[0]+[round(value["start"]*FPS) for value in timing["beats"][1:]]+[end_frame]
    key_cells,cel=key_drawings(),layered_cel()
    plan=[]
    fans=0
    for i,beat in enumerate(story["beats"]):
        start,end=beat_first[i:i+2]
        names=beat["shots"]
        special={"poster":13,"fan":73,"keys":54,"cel":40,"diagram":38}
        fixed=sum(special.get(kind,0) for kind in names)
        ordinary=sum(kind not in special for kind in names)
        remain=end-start-fixed
        if remain < 16*ordinary:
            raise ValueError((i, start, end, names, remain))
        subdivision=iter(np.diff(np.rint(np.linspace(0,remain,ordinary+1)).astype(int)))
        for kind in names:
            count=special[kind] if kind in special else int(next(subdivision))
            target=FRAMES/f"shot-{len(plan):02d}.mp4"
            last=start+count
            fan_offset=None
            if kind=="fan":
                fan_offset=(.15,3.35)[fans]
                fans+=1
                mask=FRAMES/f"fan-overlay-{i}.png"
                fan_mask(beat).save(mask)
                fc="[0:v]fps=24,scale=402:714,setsar=1[vid];[vid]pad=1080:1920:339:591:color=#090f26[pad];[pad][1:v]overlay=0:0:shortest=1,scale=in_range=auto:out_range=tv,format=yuv420p,setsar=1"
                ff("-ss",fan_offset,"-i",ARCHIVE/"mbappe-juventus.webm","-loop",1,"-framerate",FPS,"-i",mask,
                   "-filter_complex",fc,"-frames:v",count,"-an","-c:v","libx264","-preset","veryfast","-crf",20,"-color_range","tv",target)
            elif kind in ("keys","cel","diagram"):
                base=header(beat)
                images=FRAMES/f"{kind}-{i}"
                images.mkdir(exist_ok=True)
                for n in range(count):
                    art_frame=frame_animated(kind,n,count,base,key_cells,cel)
                    art_frame.save(images/f"{n:04}.png",compress_level=2)
                ff("-framerate",FPS,"-i",images/"%04d.png","-vf","scale=in_range=auto:out_range=tv,setsar=1,format=yuv420p","-frames:v",count,"-an","-c:v","libx264","-preset","veryfast","-crf",20,"-pix_fmt","yuv420p","-color_range","tv",target)
            else:
                path=OUT/"poster-1080x1920.jpg"
                if kind!="poster":
                    path=FRAMES/f"image-{len(plan):02d}.jpg"
                    proof_panel(beat,kind).save(path,quality=95,subsampling=0)
                ff("-loop",1,"-framerate",FPS,"-i",path,"-vf","scale=in_range=auto:out_range=tv,setsar=1,format=yuv420p","-frames:v",count,"-an",
                   "-c:v","libx264","-preset","veryfast","-crf",20,"-color_range","tv",target)
            mode="real_archive_motion" if kind=="fan" else "original_animation" if kind in ("keys","cel","diagram") else "real_archive_photo"
            plan.append({
                "beat":i+1,"editorial_role":beat["role"],"shot":kind,"mode":mode,
                "first_frame":start,"end_frame_exclusive":last,"source_offset_seconds":fan_offset,
                "segment":str(target.relative_to(HERE)),
            })
            start=last
        assert start==end
    assert all(l["end_frame_exclusive"]==r["first_frame"] for l,r in zip(plan,plan[1:]))
    (HERE/"render-plan.json").write_text(json.dumps({
        "id":story["id"],"event_key":story["event_key"],"fps":FPS,"frames":end_frame,
        "duration":end_frame/FPS,"exact_event_footage_frames":0,
        "moving_archive_frames":sum(s["end_frame_exclusive"]-s["first_frame"] for s in plan if s["mode"]=="real_archive_motion"),
        "archive_photo_frames":sum(s["end_frame_exclusive"]-s["first_frame"] for s in plan if s["mode"]=="real_archive_photo"),
        "original_animation_frames":sum(s["end_frame_exclusive"]-s["first_frame"] for s in plan if s["mode"]=="original_animation"),
        "shots":plan,
    },indent=2,ensure_ascii=False)+"\n")
    return end_frame,plan


def mix_and_export(frames,plan,captions):
    concat=FRAMES/"concat.txt"
    concat.write_text("".join(f"file '{Path(shot['segment']).name}'\n" for shot in plan))
    duration=frames/FPS
    mix=(
        "[1:a]pan=stereo|c0=c0|c1=c0[voice];[2:a]volume=.30[m];[3:a]volume=.31[f];"
        "[voice][m][f]amix=inputs=3:duration=first:normalize=0,"
        "volume=-0.9dB,aresample=48000,alimiter=limit=0.82:level=false[a]"
    )
    caption_layer=captions_layer(captions,frames)
    filters="[0:v]setpts=N/(24*TB)[main];[main][4:v]overlay=68:1407:shortest=1,format=yuv420p[v];"+mix
    final=OUT/"106-archive-review.mp4"
    ff("-f","concat","-safe","0","-reinit_filter","0","-i",concat,"-i",OUT/"voice.wav","-i",OUT/"original-score.wav","-i",OUT/"original-foley.wav", "-framerate",FPS,"-i",caption_layer,
       "-filter_complex",filters,"-map","[v]","-map","[a]","-t",f"{duration:.6f}","-c:v","libx264","-preset","fast",
       "-threads","5","-crf",19,"-r",24,"-fps_mode","cfr","-pix_fmt","yuv420p","-color_range","tv","-c:a","aac","-b:a","176k","-movflags","+faststart",final,cwd=OUT)
    probe=run("ffprobe","-v","error","-count_frames","-show_entries",
              "stream=codec_name,codec_type,width,height,pix_fmt,nb_read_frames,r_frame_rate,channels,sample_rate:format=duration,size",
              "-of","json",final,capture=True)
    data=json.loads(probe.stdout)
    video,audio=data["streams"]
    assert (video["width"],video["height"],video["r_frame_rate"],video["pix_fmt"])==(1080,1920,"24/1","yuv420p")
    assert video["nb_read_frames"]==str(frames)
    assert audio["codec_name"]=="aac" and 45 <= float(data["format"]["duration"]) <= 58
    (OUT/"technical-qa.json").write_text(json.dumps(data,indent=2)+"\n")
    for number,s in enumerate([.22,2.4,11.8,20.8,26.8,31.0,41.1,48.2],1):
        if s < duration:
            ff("-ss",s,"-i",final,"-frames:v",1,"-vf","scale=270:480",OUT/f"qa-{number}.jpg")
    print(f"{final}: {frames} frames, {duration:.3f}s",flush=True)


def main():
    story=json.loads((HERE/"story.json").read_text())
    timing=json.loads((OUT/"voice-timing.json").read_text())
    poster(1)
    poster(2)
    frames,plan=render_shots(story,timing)
    sound(timing,frames)
    mix_and_export(frames,plan,timing['captions'])


if __name__=="__main__":
    main()
