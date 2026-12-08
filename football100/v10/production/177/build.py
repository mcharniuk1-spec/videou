#!/usr/bin/env python3
"""Build a source-labelled original 9:16 match story from full-width Mehr inserts."""
from functools import lru_cache
import json
from math import ceil, pi
from pathlib import Path
import runpy
import subprocess
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[2]
ART, MEDIA, OUT, FRAMES, QA = (HERE / x for x in ("art", "media", "export", "frames", "qa"))
SHARED = runpy.run_path(str(HERE.parent/"106"/"build.py"))
ff = SHARED["ff"]
captions_layer = SHARED["captions_layer"]
captions_layer.__globals__["FRAMES"] = FRAMES
FPS, W, H, SR = 24, 1080, 1920, 44100
PAPER, RED, BLUE, SKY, DARK, STEEL = "#f4f4e8","#ff6657","#315bdf","#98d8ff","#080d23","#c7d7f0"
BORDER = "#254fd0"
BADGE = PROJECT / "brand/portrait/aboutfootball_corner_badge.png"
FIT = Image.Resampling.LANCZOS
LIVE_BOX = (44,630,992,558)
MEDIA_CONTEXT = {"japan":"JAPAN CELEBRATION  /  MATCH CONTEXT", "germany":"GERMANY REACTION  /  MATCH CONTEXT"}
PHOTOS = {
    "asano": ("asano-celebration.jpg","TAKUMA ASANO","23 NOV 2022 · THIS MATCH","HOSSEIN ZOHREVAND / TASNIM",(.5,.42)),
    "doan": ("doan.jpg","RITSU DŌAN","JAN 2019 · ASIAN CUP ARCHIVE","EL LOKO FOTO",(.52,.12)),
}


@lru_cache(maxsize=64)
def face(size, kind):
    fonts=Path("/System/Library/Fonts/Supplemental")
    choice="DIN Condensed Bold.ttf" if kind=="display" else "DIN Alternate Bold.ttf"
    return ImageFont.truetype(fonts/choice,size)


def tx(base, xy, words, size, colour, *, display=False, scale=1, width=900, anchor="lt"):
    text=words.replace("′","'").replace("·"," / ")
    d=ImageDraw.Draw(base)
    f=face(size*scale,"display" if display else "body")
    while d.textlength(text,font=f)>width*scale:
        size-=1
        f=face(size*scale,"display" if display else "body")
    d.text(tuple(x*scale for x in xy),text,font=f,fill=colour,anchor=anchor)


def rect(base, coords, colour, scale=1):
    ImageDraw.Draw(base).rectangle(tuple(x*scale for x in coords),fill=colour)


def rule(base, y, scale=1):
    rect(base,(58,y,1020,y+3),STEEL,scale)
    rect(base,(58,y,236,y+8),RED,scale)


@lru_cache(maxsize=2)
def background(scale):
    img=ImageOps.fit(Image.open(ART/"arena.png").convert("RGB"),(W*scale,H*scale),FIT)
    return Image.blend(img,Image.new("RGB",img.size,DARK),.24)


def logo(base, scale=1, y=225):
    mark=Image.open(BADGE).convert("RGBA").resize((214*scale,57*scale),FIT)
    base.paste(mark,(57*scale,y*scale),mark)


def image_box(base, image, box, scale=1, focus=(.5,.5)):
    x,y,w,h=box
    detail=ImageOps.fit(image.convert("RGB"),(w*scale,h*scale),FIT,centering=focus)
    base.paste(detail,(x*scale,y*scale))


@lru_cache(maxsize=2)
def original(which):
    return ImageOps.exif_transpose(Image.open(MEDIA/PHOTOS[which][0])).convert("RGB")


def photo_card(base, which, box, scale=1):
    x,y,w,h=box
    tint=RED if which=="asano" else SKY
    rect(base,(x-3,y-3,x+w+3,y+h+125),tint,scale)
    image=original(which)
    if which=="doan" and image.size==(1200,800):
        image=image.crop((315,5,1012,790))
    image_box(base,image,box,scale,PHOTOS[which][4])
    rect(base,(x,y+h,x+w,y+h+122),DARK,scale)
    tx(base,(x+13,y+h+10),PHOTOS[which][1],43,PAPER,display=True,scale=scale,width=w-30)
    tx(base,(x+14,y+h+58),PHOTOS[which][2],22,tint,scale=scale,width=w-30)
    tx(base,(x+14,y+h+92),PHOTOS[which][3],19,STEEL,scale=scale,width=w-30)


def photos(base, y, h, scale=1):
    photo_card(base,"asano",(59,y,520,h),scale)
    photo_card(base,"doan",(601,y,419,h),scale)


def arrow(base,x,y,n,colour,scale=1):
    d=ImageDraw.Draw(base)
    d.line((x*scale,y*scale,(x+n)*scale,y*scale),fill=colour,width=6*scale)
    d.polygon([((x+n-a)*scale,(y+b)*scale) for a,b in [(0,0),(21,-15),(21,15)]],fill=colour)


def poster(scale):
    base=background(scale).copy()
    logo(base,scale,225)
    tx(base,(1011,240),"WORLD CUP  /  23 NOV 2022",34,STEEL,scale=scale,anchor="rt",width=720)
    rule(base,315,scale)
    tx(base,(53,343),"TWO SUBS.",126,PAPER,display=True,scale=scale)
    tx(base,(54,466),"EIGHT MINUTES.",145,SKY,display=True,scale=scale,width=972)
    photos(base,623,482,scale)
    rect(base,(56,1273,1024,1458),DARK,scale)
    tx(base,(78,1289),"75'  1–1",102,PAPER,display=True,scale=scale,width=405)
    arrow(base,490,1370,115,RED,scale)
    tx(base,(637,1290),"83'  1–2",102,SKY,display=True,scale=scale,width=354)
    tx(base,(76,1476),"GERMANY 1–2 JAPAN",51,PAPER,display=True,scale=scale)
    base.save(OUT/f"poster-{W*scale}x{H*scale}.jpg",quality=95,subsampling=0)
    return base


def header(beat):
    base=background(1).copy()
    logo(base)
    tx(base,(1016,242),"GERMANY v JAPAN · 23 NOV 2022",30,STEEL,anchor="rt",width=655)
    rule(base,306)
    tx(base,(57,349),beat["overlay"],128,PAPER,display=True,width=971)
    rect(base,(51,489,1026,572),DARK)
    rect(base,(53,489,60,572),BLUE)
    tx(base,(70,508),beat["detail"],42,SKY,width=948)
    tx(base,(62,1570),"AboutFootball.uk",35,SKY)
    return base


def live_mask(beat, kind):
    base=header(beat).convert("RGBA")
    x,y,w,h=LIVE_BOX
    rect(base,(x-4,y-4,x+w+4,y+h+4),BORDER)
    # This transparent area contains the source's entire 16:9 image, including Mehr’s logo.
    rect(base,(x,y,x+w-1,y+h-1),(0,0,0,0))
    rect(base,(44,1194,1036,1367),DARK)
    tx(base,(59,1210),MEDIA_CONTEXT[kind],36,PAPER,width=966)
    tx(base,(61,1268),"KHALIFA INTERNATIONAL STADIUM  /  23 NOV 2022",28,SKY,width=956)
    tx(base,(61,1317),"MEHDI MORTAZAVIAN / MEHR NEWS AGENCY · CC BY 4.0",25,STEEL,width=952)
    return base


def portrait_frame(beat, kind):
    base=header(beat)
    if kind=="both":
        photos(base,617,588)
    else:
        photo_card(base,"asano",(195,608,691,626))
        tx(base,(1021,600),"MATCH ARCHIVE",22,SKY,anchor="rt")
    return base


def split_art():
    keys=Image.open(ART/"two-goals-key-sheet.png").convert("RGB")
    cels=Image.open(ART/"action-cels.png").convert("RGBA")
    pieces=["asano-run","doan-follow-up","goalkeeper","ball","net","itakura-kick"]
    prepared=[]
    for sheet,prefix,alpha in ((keys,"goal-key",False),(cels,"cel",True)):
        w,h=sheet.size
        parts=[]
        for i in range(6):
            x,y=i%3,i//3
            pad=4 if not alpha else 0
            piece=sheet.crop((round(w*x/3)+pad,round(h*y/2)+pad,round(w*(x+1)/3)-pad,round(h*(y+1)/2)-pad))
            if alpha:
                bounds=piece.getchannel("A").point(lambda x:255 if x>16 else 0).getbbox()
                if not bounds:
                    raise ValueError(f"No alpha content in sprite {i}")
                piece=piece.crop(bounds)
                name=pieces[i]
            else:
                name=f"{i+1:02d}"
            piece.save(ART/f"{prefix}-{name}.png")
            parts.append(piece)
        prepared.append(parts)
    return prepared


def paste_alpha(base, art, xy, size):
    item=art.copy()
    item.thumbnail(size,FIT)
    base.paste(item,xy,item)


def art_frame(base, kind, i, count, keys, cels):
    stage=base.copy()
    t=i/(count-1)
    ease=t*t*(3-2*t)
    rect(stage,(44,626,1034,1268),RED)
    if kind=="route":
        image_box(stage,Image.open(ART/"arena.png"),(48,631,982,567),focus=(.44,.55))
        rect(stage,(67,658,1014,1189),DARK)
        d=ImageDraw.Draw(stage)
        d.rounded_rectangle((95,745,986,1133),19,outline=BLUE,width=4)
        d.line((540,746,540,1132),fill=BLUE,width=3)
        d.ellipse((461,862,620,1018),outline=BLUE,width=3)
        arrow(stage,297,1004,371,RED)
        paste_alpha(stage,cels[1],(121,728),(230,265))
        paste_alpha(stage,cels[0],(670,731),(255,263))
        paste_alpha(stage,cels[3],(285+round(346*ease),1017-round(91*ease)),(71,71))
        tx(stage,(115,1090),"75′  /  1–1",40,PAPER,width=240)
        tx(stage,(946,1090),"83′  /  1–2",40,SKY,anchor="rt",width=240)
    else:
        row=0 if kind=="equaliser" else 3
        k=min(2,int(t*3))
        image_box(stage,keys[row+k],(48,630,982,573),focus=(.52,.47))
        if i<9:
            # Give the detached subject a brief entrance before the full key frames.
            selected=1 if kind=="equaliser" else 5
            paste_alpha(stage,cels[selected],(57+int(i*9),1030-int(i*7)),(112,154))
    rect(stage,(48,1204,1030,1331),DARK)
    label="ILLUSTRATED SEQUENCE  /  JFA MATCH REPORT" if kind!="route" else "ILLUSTRATED CHRONOLOGY  /  FIFA MATCH DATA"
    tx(stage,(61,1230),label,32,SKY,width=956)
    return stage


def render_shots(story,timing):
    frames=ceil(timing["duration"]*FPS)
    starts=[0]+[round(y["start"]*FPS) for y in timing["beats"][1:]]+[frames]
    keys,cels=split_art()
    shots=[]
    for i, beat in enumerate(story["beats"]):
        start,end=starts[i:i+2]
        have_frames=sum(x.get("frames",0) for x in beat["shots"])
        assert len([x for x in beat["shots"] if "frames" not in x])==1
        for shot in beat["shots"]:
            kind=shot["kind"]
            count=shot.get("frames",end-starts[i]-have_frames)
            assert count>=12,(i,shot,count)
            output=FRAMES/f"shot-{len(shots):02d}.mp4"
            mode="illustration"
            encode=["-frames:v",count,"-an","-c:v","libx264","-preset","veryfast","-crf",20,"-pix_fmt","yuv420p","-color_range","tv",output]
            if kind in MEDIA_CONTEXT:
                mode="actual_match_motion"
                mask=FRAMES/f"live-mask-{len(shots):02d}.png"
                live_mask(beat,kind).save(mask)
                x,y,w,h=LIVE_BOX
                graph=(f"[0:v]fps=24,scale={w}:{h},setsar=1[clip];[clip]pad=1080:1920:{x}:{y}:color=#080d23[frame];"
                       "[frame][1:v]overlay=0:0:shortest=1,scale=in_range=auto:out_range=tv,format=yuv420p,setsar=1")
                ff("-ss",shot["in"],"-i",MEDIA/f"{kind}-reaction.webm","-loop",1,"-framerate",FPS,"-i",mask,
                   "-filter_complex",graph,*encode)
            elif kind in ("poster","both","asano"):
                mode="real_photo"
                still=OUT/"poster-1080x1920.jpg"
                if kind!="poster":
                    still=FRAMES/f"image-{len(shots):02d}.jpg"
                    portrait_frame(beat,kind).save(still,quality=95,subsampling=0)
                ff("-loop",1,"-framerate",FPS,"-i",still,"-vf","scale=in_range=auto:out_range=tv,setsar=1,format=yuv420p",*encode)
            else:
                stage=header(beat)
                directory=FRAMES/f"keys-{kind}"
                directory.mkdir(exist_ok=True)
                for j in range(count):
                    art_frame(stage,kind,j,count,keys,cels).save(directory/f"{j:04d}.png",compress_level=2)
                ff("-framerate",FPS,"-i",directory/"%04d.png",
                   "-vf","scale=in_range=auto:out_range=tv,setsar=1,format=yuv420p",*encode)
            shots.append({
                "beat":i+1,"kind":kind,"mode":mode,"scene_role":beat["role"],
                "first_frame":start,"end_frame_exclusive":start+count,"source_offset_seconds":shot.get("in"),
                "segment":str(output.relative_to(HERE)),
                "visible_credit":"Mehdi Mortazavian / Mehr News Agency / CC BY 4.0" if mode=="actual_match_motion" else None,
            })
            start+=count
        assert start==end
    counts={mode:sum(x["end_frame_exclusive"]-x["first_frame"] for x in shots if x["mode"]==mode)
            for mode in ("actual_match_motion","real_photo","illustration")}
    assert counts["actual_match_motion"]>frames*.6
    plan={"id":"177","event_key":story["event_key"],"duration":frames/FPS,"frames":frames,"fps":FPS,
          "source_mode_counts":counts,"shots":shots,"featured_goal_contacts_confirmed_in_source_motion":0}
    (HERE/"render-plan.json").write_text(json.dumps(plan,ensure_ascii=False,indent=2)+"\n")
    return plan


def score_and_effects(timing, frames):
    total=round(frames/FPS*SR)
    u=np.arange(total,dtype=np.float32)/SR
    a=np.zeros((total,2),dtype=np.float32)
    b=a.copy()
    rng=np.random.default_rng(20221123177)
    pulse=60/128
    chords=[(73.42,87.31,110,146.83),(58.27,73.42,87.31,116.54),
            (65.41,82.41,98,130.81),(55,69.30,87.31,110)]
    quarter=(u/pulse)%1
    gain=np.exp(-quarter*3)*np.clip(quarter*27,0,1)
    for i,chord in enumerate(chords):
        active=np.floor(u/(4*pulse))%4==i
        for j,hz in enumerate(chord):
            pan=.02*min(j,3)
            phase=2*pi*hz*u
            a[:,0]+=active*gain*(.044-pan/3)*(np.sin(phase)+.28*np.sin(phase*3.002))
            a[:,1]+=active*gain*(.044+pan/3)*(np.sin(phase*1.001)+.25*np.sin(phase*2.997))
    for k,start in enumerate(range(0,total,round(SR*pulse))):
        n=min(total-start,round(SR*.19))
        t=np.arange(n)/SR
        kick=.23*np.sin(2*pi*(45*t+43*(1-np.exp(-19*t))/19))*np.exp(-24*t)
        if k%4 in (1,3):
            kick+=.105*rng.normal(0,1,n)*np.exp(-50*t)
        a[start:start+n]+=kick[:,None]
        s=start+round(SR*pulse*.52)
        n=min(total-s,round(.055*SR))
        if n>0:
            hat=.031*np.diff(rng.normal(0,1,n+1))*np.exp(-np.arange(n)/SR*76)
            a[s:s+n]+=hat[:,None]
    for i in (0,3,4,5):
        when=timing["beats"][i]["start"]
        start=round(when*SR)
        count=min(total-start,round(1.11*SR))
        t=np.arange(count)/SR
        noise=rng.normal(0,1,count)
        air=np.convolve(noise,np.ones(28)/28,mode="same")
        kick=.24*np.sin(2*pi*87*t)*np.exp(-64*t)+.088*noise*np.exp(-78*t)
        crowd=.42*air*np.minimum(1,t*13)*np.exp(-3.3*t)
        strike=.051*np.sin(2*pi*(523*t+65*t*t))*np.exp(-8*t)
        b[start:start+count,0]+=kick+crowd+strike
        b[start:start+count,1]+=kick+np.roll(crowd,136)+strike*.8
        if i in (3,4):
            a*=np.where((u>=when-.22)&(u<=when+.1),.29,1)[:,None]
    a*= (np.clip(u/.19,0,1)*np.clip((frames/FPS-u)/.95,0,1))[:,None]
    for title,samples in (("original-score",a),("original-foley",b)):
        with wave.open(str(OUT/f"{title}.wav"),"wb") as file:
            file.setparams((2,2,SR,0,"NONE","not compressed"))
            file.writeframes((np.clip(samples,-1,1)*32767).astype("<i2").tobytes())


def master(plan,timing):
    planfile=FRAMES/"concat.txt"
    planfile.write_text("".join(f"file '{Path(shot['segment']).name}'\n" for shot in plan["shots"]))
    graphic=captions_layer(timing["captions"],plan["frames"])
    target=OUT/"177-master.mp4"
    mix=(
        "[0:v]setpts=N/(24*TB)[main];[main][4:v]overlay=68:1407:shortest=1,format=yuv420p[v];"
        "[1:a]pan=stereo|c0=c0|c1=c0[voice];[2:a]volume=.30[m];[3:a]volume=.31[f];"
        "[voice][m][f]amix=inputs=3:duration=first:normalize=0,"
        "volume=-1.9dB,aresample=48000,alimiter=limit=0.82:level=false[a]"
    )
    ff("-f","concat","-safe","0","-reinit_filter","0","-i",planfile,"-i",OUT/"voice.wav","-i",OUT/"original-score.wav",
       "-i",OUT/"original-foley.wav","-framerate",FPS,"-i",graphic,"-filter_complex",mix,"-map","[v]","-map","[a]",
       "-t",f"{plan['duration']:.6f}","-c:v","libx264","-preset","fast","-threads","5","-crf",19,"-r",24,
       "-fps_mode","cfr","-pix_fmt","yuv420p","-color_range","tv","-c:a","aac","-b:a","176k","-movflags","+faststart",target)
    p=subprocess.check_output(["ffprobe","-v","error","-count_frames","-show_entries",
        "stream=codec_name,codec_type,width,height,pix_fmt,nb_read_frames,r_frame_rate,channels,sample_rate:format=duration,size",
        "-of","json",str(target)])
    data=json.loads(p)
    video,audio=data["streams"]
    assert (video["width"],video["height"],video["r_frame_rate"],video["pix_fmt"])==(1080,1920,"24/1","yuv420p")
    assert video["nb_read_frames"]==str(plan["frames"]) and audio["channels"]==2
    (OUT/"technical-qa.json").write_text(json.dumps(data,indent=2)+"\n")
    print(f"{target.name}: {plan['frames']} frames, {plan['duration']:.3f}s",flush=True)


def main():
    story=json.loads((HERE/"story.json").read_text())
    timing=json.loads((OUT/"voice-timing.json").read_text())
    poster(1)
    poster(2)
    result=render_shots(story,timing)
    score_and_effects(timing,result["frames"])
    master(result,timing)


if __name__=="__main__":
    main()
