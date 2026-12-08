#!/usr/bin/env python3
"""Build the Shanghai school-finals short from original China News Service video."""
from functools import lru_cache
import json
from math import ceil, pi
from pathlib import Path
import runpy
import subprocess
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageOps

HERE=Path(__file__).resolve().parent
PROJECT=HERE.parents[2]
ART, MEDIA, OUT, FRAMES, QA=(HERE/x for x in ("art","media","export","frames","qa"))
BASE=runpy.run_path(str(HERE.parent/"177"/"build.py"))
ff, tx, rect, arrow, logo, image_box, paste_alpha=(BASE[k] for k in ("ff","tx","rect","arrow","logo","image_box","paste_alpha"))
captions_layer=BASE["captions_layer"]
captions_layer.__globals__["FRAMES"]=FRAMES
FPS, W, H, SR=24,1080,1920,44100
PAPER, MINT, DARK, LIGHT, GOLD="#f3f5e9","#98e6cf","#102129","#d0e7e8","#ff9c73"
LIVE_BOX=(44,630,992,558)
SOURCE=MEDIA/"chinanews-shanghai.webm"
STILLS={
    "yamal":("yamal-event.jpg",(550,49,1520,1063),"LAMINE YAMAL","17 AT THE SHANGHAI FINALS"),
    "wang":("wang-event.jpg",(579,434,1296,979),"WANG DALEI","HALF-TIME SAVE"),
    "wang-archive":("wang-archive.jpg",(255,0,1230,1135),"WANG DALEI","ARCHIVE / 19 APR 2025"),
}


@lru_cache(maxsize=2)
def atmosphere(scale):
    raw=ImageOps.fit(Image.open(ART/"arena.png").convert("RGB"),(W*scale,H*scale),Image.Resampling.LANCZOS)
    return Image.blend(raw,Image.new("RGB",raw.size,DARK),.20)


def rule(base,y,scale=1):
    rect(base,(58,y,1020,y+3),LIGHT,scale)
    rect(base,(58,y,260,y+6),MINT,scale)


@lru_cache(maxsize=2)
def still(which):
    file,crop,_,_=STILLS[which]
    photo=ImageOps.exif_transpose(Image.open(MEDIA/file)).convert("RGB")
    return photo.crop(crop) if crop else photo


def portrait(base, which, box, scale=1):
    x,y,w,h=box
    accent=MINT if which=="yamal" else GOLD
    rect(base,(x-3,y-3,x+w+3,y+h+116),accent,scale)
    image_box(base,still(which),box,scale,(.50,.24))
    rect(base,(x,y+h,x+w,y+h+112),DARK,scale)
    tx(base,(x+13,y+h+8),STILLS[which][2],48,PAPER,display=True,scale=scale,width=w-26)
    tx(base,(x+13,y+h+61),STILLS[which][3],25,accent,scale=scale,width=w-26)
    credit="IDONTHAVESKYPE / CC0" if which=="wang-archive" else "CHINA NEWS SERVICE · CC BY 3.0"
    tx(base,(x+13,y+h+88),credit,18,LIGHT,scale=scale,width=w-26)


def pair(base,y,h,scale=1):
    portrait(base,"yamal",(58,y,519,h),scale)
    portrait(base,"wang-archive",(602,y,421,h),scale)


def poster(scale):
    base=atmosphere(scale).copy()
    logo(base,scale,225)
    tx(base,(1015,245),"SHANGHAI  /  9 JULY 2025",33,LIGHT,scale=scale,anchor="rt",width=697)
    rule(base,316,scale)
    tx(base,(55,350),"BARÇA’S STAR.",134,PAPER,display=True,scale=scale)
    tx(base,(56,468),"AT A SCHOOL FINAL.",132,MINT,display=True,scale=scale,width=972)
    pair(base,620,489,scale)
    rect(base,(55,1270,1025,1459),DARK,scale)
    tx(base,(80,1287),"17",115,PAPER,display=True,scale=scale,width=210)
    tx(base,(82,1408),"AGE ON THE DAY",29,GOLD,scale=scale,width=294)
    tx(base,(468,1288),"10,000+",103,MINT,display=True,scale=scale,width=520)
    tx(base,(472,1408),"IN THE SHANGHAI CROWD",29,LIGHT,scale=scale,width=513)
    tx(base,(76,1485),"YUANSHEN SPORTS CENTRE",39,PAPER,display=True,scale=scale,width=935)
    base.save(OUT/f"poster-{W*scale}x{H*scale}.jpg",quality=95,subsampling=0)
    return base


def header(beat):
    base=atmosphere(1).copy()
    logo(base)
    tx(base,(1017,240),"SHANGHAI  /  9 JULY 2025",33,LIGHT,anchor="rt",width=667)
    rule(base,306)
    tx(base,(57,349),beat["overlay"],128,PAPER,display=True,width=970)
    rect(base,(53,491,1026,573),DARK)
    rect(base,(53,491,60,573),MINT)
    tx(base,(70,509),beat["detail"],42,MINT,width=948)
    tx(base,(63,1572),"AboutFootball.uk",35,MINT)
    return base


def finals_mask(beat):
    base=header(beat).convert("RGBA")
    x,y,w,h=LIVE_BOX
    rect(base,(x-4,y-4,x+w+4,y+h+4),MINT)
    rect(base,(x,y,x+w-1,y+h-1),(0,0,0,0))
    rect(base,(44,1195,1037,1378),DARK)
    tx(base,(61,1210),"CHINA’S SCHOOL FOOTBALL FINALS",45,PAPER,display=True,width=950)
    tx(base,(61,1268),"9 JUL 2025  /  SHANGHAI, YUANSHEN SPORTS CENTRE",32,MINT,width=955)
    tx(base,(61,1322),"VIDEO  /  CHINA NEWS SERVICE · CC BY 3.0",27,LIGHT,width=950)
    return base


def portrait_screen(beat,kind):
    base=header(beat)
    if kind=="pair":
        pair(base,621,582)
    else:
        portrait(base,kind,(198,612,684,620))
    return base


def art_layers():
    paths=(ART/"scene-keys.png",ART/"action-cels.png")
    kinds=("red-shirt","pink-shirt","ball","gloves","cones","keeper")
    recovered=[]
    for path in paths:
        sheet=Image.open(path)
        alpha=sheet.mode=="RGBA"
        w,h=sheet.size
        parts=[]
        for i in range(6):
            x,y=i%3,i//3
            pad=0 if alpha else 5
            left,right=round(w*x/3)+pad,round(w*(x+1)/3)-pad
            part=sheet.crop((left,round(h*y/2)+pad,right,round(h*(y+1)/2)-pad))
            if alpha:
                bounds=part.getchannel("A").point(lambda x:255 if x>16 else 0).getbbox()
                if not bounds:
                    raise ValueError(f"No separate alpha subject in part {i}")
                part=part.crop(bounds)
                name=f"cel-{kinds[i]}.png"
            else:
                name=f"key-{i+1:02}.png"
            part.save(ART/name)
            parts.append(part)
        recovered.append(parts)
    return recovered


def animation(base, kind, i, count, keys, cels):
    stage=base.copy()
    t=i/(count-1)
    curve=t*t*(3-2*t)
    rect(stage,(44,622,1037,1300),MINT)
    if kind=="ledger":
        rect(stage,(48,626,1033,1284),DARK)
        paste_alpha(stage,cels[1],(127,739),(214,287))
        paste_alpha(stage,cels[2],(386+round(150*curve),1051-round(59*curve)),(81,81))
        paste_alpha(stage,cels[3],(796,956),(177,194))
        tx(stage,(437,697),"100",205,MINT,display=True,width=474)
        tx(stage,(444,913),"BARÇA GAMES",53,PAPER,display=True,width=433)
        tx(stage,(130,1087),"DEBUT AT 15",39,GOLD,display=True,width=298)
        tx(stage,(461,1087),"100 AT 17",39,GOLD,display=True,width=342)
    else:
        index=min(2,int(t*3))+(0 if kind=="shirt" else 3)
        image_box(stage,keys[index],(48,626,985,595),focus=(.50,.47))
        if i<9:
            icon=cels[0] if kind=="shirt" else cels[4]
            paste_alpha(stage,icon,(76+i*7,985-i*7),(121,155))
    rect(stage,(48,1219,1033,1330),DARK)
    label="ILLUSTRATION  /  SHANGHAI FINALS" if kind!="ledger" else "FOOTBALL RECORD  /  FC BARCELONA"
    tx(stage,(60,1247),label,32,LIGHT,width=952)
    return stage


def render_shots(story,timing):
    frames=ceil(timing["duration"]*FPS)
    starts=[0]+[round(y["start"]*FPS) for y in timing["beats"][1:]]+[frames]
    keys,cels=art_layers()
    shots=[]
    for i,beat in enumerate(story["beats"]):
        start,end=starts[i:i+2]
        fixed=sum(x.get("frames",0) for x in beat["shots"])
        assert len([x for x in beat["shots"] if "frames" not in x])==1
        for shot in beat["shots"]:
            kind=shot["kind"]
            count=shot.get("frames",end-starts[i]-fixed)
            assert count>=12,(i,shot,count)
            target=FRAMES/f"shot-{len(shots):02d}.mp4"
            mode="illustration"
            encode=["-frames:v",count,"-an","-c:v","libx264","-preset","veryfast","-crf",20,"-pix_fmt","yuv420p","-color_range","tv",target]
            if kind=="cns":
                mode="actual_finals_motion"
                image=FRAMES/f"live-mask-{len(shots):02d}.png"
                finals_mask(beat).save(image)
                x,y,w,h=LIVE_BOX
                graph=(f"[0:v]fps=24,scale={w}:{h},setsar=1[clip];[clip]pad=1080:1920:{x}:{y}:color=#102129[frame];"
                       "[frame][1:v]overlay=0:0:shortest=1,scale=in_range=auto:out_range=tv,format=yuv420p,setsar=1")
                ff("-ss",shot["in"],"-i",SOURCE,"-loop",1,"-framerate",FPS,"-i",image,"-filter_complex",graph,*encode)
            elif kind in ("poster","pair","yamal","wang"):
                mode="real_finals_photo"
                image=OUT/"poster-1080x1920.jpg"
                if kind!="poster":
                    image=FRAMES/f"still-{len(shots):02d}.jpg"
                    portrait_screen(beat,kind).save(image,quality=95,subsampling=0)
                ff("-loop",1,"-framerate",FPS,"-i",image,"-vf","scale=in_range=auto:out_range=tv,setsar=1,format=yuv420p",*encode)
            else:
                base=header(beat)
                images=FRAMES/f"action-{kind}"
                images.mkdir(exist_ok=True)
                for j in range(count):
                    animation(base,kind,j,count,keys,cels).save(images/f"{j:04d}.png",compress_level=2)
                ff("-framerate",FPS,"-i",images/"%04d.png","-vf",
                   "scale=in_range=auto:out_range=tv,setsar=1,format=yuv420p",*encode)
            shots.append({
                "beat":i+1,"kind":kind,"mode":mode,"scene_role":beat["role"],"first_frame":start,
                "end_frame_exclusive":start+count,"source_offset_seconds":shot.get("in"),
                "segment":str(target.relative_to(HERE)),
                "visible_credit":"China News Service / 9 July 2025 / CC BY 3.0" if mode=="actual_finals_motion" else None,
            })
            start+=count
        assert start==end
    counts={mode:sum(x["end_frame_exclusive"]-x["first_frame"] for x in shots if x["mode"]==mode)
            for mode in ("actual_finals_motion","real_finals_photo","illustration")}
    assert counts["actual_finals_motion"]>frames*.60
    result={"id":"134","event_key":story["event_key"],"duration":frames/FPS,"frames":frames,"fps":FPS,
             "source_mode_counts":counts,"shots":shots,"keeper_save_verified":True,
            "original_source_offset_seconds":0,"field_of_view":"Complete 1920 × 1080 CNS image including source marks"}
    (HERE/"render-plan.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    return result


def soundtrack(timing,frames):
    n=round(frames/FPS*SR)
    u=np.arange(n,dtype=np.float32)/SR
    bed=np.zeros((n,2),dtype=np.float32)
    foley=bed.copy()
    rng=np.random.default_rng(20250709134)
    tick=60/123
    phase=(u/tick)%1
    amp=np.minimum(1,phase*18)*np.exp(-2.2*phase)
    triads=((58.27,69.30,87.31,116.54),(49.,58.27,73.42,98.),(51.91,65.41,77.78,103.83),(43.65,58.27,65.41,87.31))
    for k,chord in enumerate(triads):
        chosen=(np.floor(u/(tick*4))%4)==k
        for j,hz in enumerate(chord):
            depth=.073 if not j else .036
            angle=u*2*pi*hz
            bed[:,0]+=chosen*amp*depth*(np.sin(angle)+.35*np.sin(2.003*angle))
            bed[:,1]+=chosen*amp*depth*(np.sin(1.002*angle)+.27*np.sin(1.997*angle))
    for k,a in enumerate(range(0,n,round(tick*SR))):
        length=min(n-a,round(.16*SR))
        dt=np.arange(length)/SR
        drum=.22*np.sin(2*pi*(45*dt+32*(1-np.exp(-26*dt))/26))*np.exp(-27*dt)
        if k%4==2:
            drum+=.077*rng.standard_normal(length)*np.exp(-52*dt)
        bed[a:a+length]+=drum[:,None]
    for beat in (0,2,3,4,5):
        when=timing["beats"][beat]["start"]
        a=round(when*SR)
        count=min(n-a,round(.92*SR))
        t=np.arange(count)/SR
        noise=rng.standard_normal(count)
        crowd=np.convolve(noise,np.ones(24)/24,mode="same")
        hit=.19*np.sin(2*pi*97*t)*np.exp(-59*t)+.08*noise*np.exp(-78*t)
        cue=.05*np.sin(2*pi*(392*t+55*t*t))*np.exp(-7*t)
        tail=.23*crowd*np.clip(t*16,0,1)*np.exp(-3.1*t)
        foley[a:a+count,0]+=hit+cue+tail
        foley[a:a+count,1]+=hit+cue*.79+np.roll(tail,98)
        if beat in (3,4):
            bed*=np.where((u>=when-.25)&(u<=when+.1),.31,1)[:,None]
    bed*= (np.clip(u/.22,0,1)*np.clip((frames/FPS-u)/.85,0,1))[:,None]
    for name,payload in (("original-score",bed),("original-foley",foley)):
        with wave.open(str(OUT/f"{name}.wav"),"wb") as file:
            file.setparams((2,2,SR,0,"NONE","not compressed"))
            file.writeframes((np.clip(payload,-1,1)*32767).astype("<i2").tobytes())


def master(plan,timing):
    concat=FRAMES/"concat.txt"
    concat.write_text("".join(f"file '{Path(shot['segment']).name}'\n" for shot in plan["shots"]))
    graphic=captions_layer(timing["captions"],plan["frames"])
    target=OUT/"134-master.mp4"
    mix=(
        "[0:v]setpts=N/(24*TB)[main];[main][4:v]overlay=68:1407:shortest=1,format=yuv420p[v];"
        "[1:a]pan=stereo|c0=c0|c1=c0[voice];[2:a]volume=.30[m];[3:a]volume=.31[f];"
        "[voice][m][f]amix=inputs=3:duration=first:normalize=0,"
        "volume=-1.9dB,aresample=48000,alimiter=limit=0.82:level=false[a]"
    )
    ff("-f","concat","-safe","0","-reinit_filter","0","-i",concat,"-i",OUT/"voice.wav","-i",OUT/"original-score.wav",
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
    soundtrack(timing,result["frames"])
    master(result,timing)


if __name__=="__main__":
    main()
