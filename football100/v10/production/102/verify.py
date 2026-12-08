#!/usr/bin/env python3
"""Verify the master, distinct source ranges, captions, poster and source attribution."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import subprocess

import numpy as np
from PIL import Image,ImageDraw

HERE=Path(__file__).resolve().parent
OUT=HERE/"export"
QA=HERE/"qa"


def obj(path):
    return json.loads((HERE/path).read_text())


def sec(timecode):
    h,m,s=timecode.split(":")
    return int(h)*3600+int(m)*60+float(s.replace(",","."))


def main():
    plan=obj("render-plan.json")
    story=obj("story.json")
    voice=obj("export/voice-timing.json")
    technical=obj("export/technical-qa.json")
    video,audio=technical["streams"]
    assert (video["codec_name"],video["width"],video["height"],video["r_frame_rate"],video["pix_fmt"])==("h264",1080,1920,"24/1","yuv420p")
    assert video["nb_read_frames"]==str(plan["frames"])
    assert (audio["codec_name"],audio["sample_rate"],audio["channels"])==("aac","44100",2)
    assert 45<=plan["duration"]<=58 and abs(plan["duration"]-float(technical["format"]["duration"]))<.08
    assert plan["in_stadium_replay_excluded"]==[32,45]
    assert plan["field_of_view"].startswith("Complete 720 × 1280 original phone image")

    continuity=0
    sources=Counter()
    intervals=[]
    graphic_cuts=[]
    for cut in plan["shots"]:
        a,b=cut["first_frame"],cut["end_frame_exclusive"]
        assert a==continuity and b>a
        mode=cut["mode"]
        sources[mode]+=b-a
        continuity=b
        clip=HERE/cut["segment"]
        assert clip.is_file()
        if mode=="actual_review_motion":
            i=cut["source_offset_seconds"]
            assert 0<=i<i+(b-a)/24<=68.6
            assert i+(b-a)/24<=32 or i>=45
            intervals.append((i,i+(b-a)/24))
            split=cut["graphic_cut_frame"]
            lengths=[(split-a)/24,(b-split)/24]
            assert min(lengths)>=1.8 and max(lengths)<=3.5
            first,second=cut["graphic_cards"]
            assert first!=second
            graphic_cuts.append({"frame":split,"at_seconds":split/24,"window_seconds":lengths,"from":first,"to":second})
            raw=subprocess.check_output(
                ["ffmpeg","-v","error","-i",str(clip),"-vf","fps=12","-an","-f","framemd5","-"],text=True
            )
            hashes={line.split(",")[-1].strip() for line in raw.splitlines() if not line.startswith("#")}
            assert len(hashes)>4
    assert continuity==plan["frames"] and sources==plan["source_mode_counts"]
    assert any(i<=10.25 and j>=16 for i,j in intervals)
    assert any(i<=55.5 and j>=58.4 for i,j in intervals)
    ordered=sorted(intervals)
    assert all(end<=start for (_,end),(start,_) in zip(ordered,ordered[1:]))
    fraction=sources["actual_review_motion"]/plan["frames"]
    assert fraction>=.60
    assert len(graphic_cuts)==7
    selected_frames=[f for cut in graphic_cuts for f in (cut["frame"]-2,cut["frame"]+2)]
    expression="+".join(f"eq(n,{n})" for n in selected_frames)
    samples=subprocess.check_output(
        ["ffmpeg","-v","error","-i",str(OUT/"102-master.mp4"),
         "-vf",f"select='{expression}',crop=238:224:784:676,scale=119:112",
         "-fps_mode","passthrough","-f","rawvideo","-pix_fmt","rgb24","-"]
    )
    rails=np.frombuffer(samples,dtype=np.uint8).reshape((14,112,119,3)).astype(np.int16)
    for i,cut in enumerate(graphic_cuts):
        distance=float(np.abs(rails[i*2]-rails[i*2+1]).mean())
        assert distance>2,(cut["frame"],distance)
        cut["decoded_rail_difference"]=round(distance,3)


    cues=(OUT/"102.srt").read_text().strip().split("\n\n")
    expected_text=[line.upper() for beat in story["beats"] for line in beat["voice"]]
    assert len(cues)==len(expected_text)==len(voice["captions"])
    previous=0
    for i,(cue,label) in enumerate(zip(cues,expected_text),1):
        order,text_interval,text=cue.splitlines()
        a,b=map(sec,text_interval.split(" --> "))
        assert int(order)==i and text==text.upper()==label and previous<=a<b<=plan["duration"]
        previous=b
    md=(OUT/"102-metadata.txt").read_text()
    assert md.splitlines()[1]==story["title"]==story["title"].upper()
    assert "https://aboutfootball.uk/" in md and "#Shorts" in md
    for dims in ((1080,1920),(2160,3840)):
        with Image.open(OUT/f"poster-{dims[0]}x{dims[1]}.jpg") as im:
            assert im.size==dims
    hashes=obj("media/used-sha256.json")
    assert len(hashes)==3
    for file,expected in hashes.items():
        with (HERE/"media"/file).open("rb") as stream:
            assert hashlib.file_digest(stream,"sha256").hexdigest()==expected

    stereo=subprocess.run(
        ["ffmpeg","-hide_banner","-nostats","-i",str(OUT/"102-master.mp4"),
         "-filter_complex","ebur128=peak=true","-f","null","-"],check=True,capture_output=True,text=True
    ).stderr
    lufs=float(re.findall(r"^\s*I:\s*(-?[.0-9]+) LUFS",stereo,re.M)[-1])
    true_peak=float(re.findall(r"^\s*Peak:\s*(-?[.0-9]+) dBFS",stereo,re.M)[-1])
    assert -18<=lufs<=-12 and true_peak<=-1
    result={"duration_seconds":plan["duration"],"frames":plan["frames"],
            "actual_review_motion_seconds":sources["actual_review_motion"]/24,"actual_review_motion_share":fraction,
            "source_mode_frame_counts":dict(sources),"distinct_motion_trims":intervals,"in_stadium_replay_excluded":[32,45],
            "audio_sample_rate_hz":int(audio["sample_rate"]),"graphic_cuts_verified":graphic_cuts,"uppercased_cues":len(cues),"source_hashes_verified":len(hashes),"lufs_integrated":lufs,"true_peak_dbtp":true_peak}
    (OUT/"verification.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps(result,ensure_ascii=False,indent=2))
    with (OUT/"102-master.mp4").open("rb") as stream:
        digest=hashlib.file_digest(stream,"sha256").hexdigest()
    (OUT/"102-master.sha256").write_text(digest+"  102-master.mp4\n")
    print("master sha256",digest)

    selected=(0,1,3,5,6,8,9,10,12,14)
    chosen=[plan["shots"][i] for i in selected if i<len(plan["shots"])]
    sheet=Image.new("RGB",(1080,904),"#120c21")
    label=ImageDraw.Draw(sheet)
    for i,cut in enumerate(chosen,1):
        s=(cut["first_frame"]+cut["end_frame_exclusive"])/48
        folder=(QA/f"final-{i:02d}.jpg")
        subprocess.run(["ffmpeg","-v","error","-y","-ss",str(s),"-i",str(OUT/"102-master.mp4"),
                        "-frames:v","1","-vf","scale=216:384",str(folder)],check=True)
        col,row=(i-1)%5,(i-1)//5
        sheet.paste(Image.open(folder),(216*col,452*row))
        label.text((216*col+8,452*row+399),f"{s:05.2f}s {cut['kind']}",fill="#ffe4ed")
    sheet.save(QA/"final-contact.jpg",quality=90)


if __name__=="__main__":
    main()
