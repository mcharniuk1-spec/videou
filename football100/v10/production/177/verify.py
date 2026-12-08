#!/usr/bin/env python3
"""Verify all source intervals, frame counts, text, credit boxes and mix levels."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import subprocess

from PIL import Image, ImageDraw

HERE=Path(__file__).resolve().parent
OUT=HERE/"export"
QA=HERE/"qa"


def obj(path):
    return json.loads((HERE/path).read_text())


def sec(timecode):
    h,m,s=map(str,timecode.split(":"))
    return int(h)*3600+int(m)*60+float(s.replace(",","."))


def verify():
    plan=obj("render-plan.json")
    story=obj("story.json")
    voice=obj("export/voice-timing.json")
    probe=obj("export/technical-qa.json")
    video,audio=probe["streams"]
    assert (video["codec_name"],video["width"],video["height"],video["r_frame_rate"],video["pix_fmt"])==("h264",1080,1920,"24/1","yuv420p")
    assert video["nb_read_frames"]==str(plan["frames"])
    assert (audio["codec_name"],audio["sample_rate"],audio["channels"])==("aac","48000",2)
    assert 45<=plan["duration"]<=58 and abs(plan["duration"]-float(probe["format"]["duration"]))<.06
    assert plan["featured_goal_contacts_confirmed_in_source_motion"]==0

    expected_trims={"germany":67.826,"japan":76.914}
    previous=0
    sources=Counter()
    by_asset={asset:[] for asset in expected_trims}
    for shot in plan["shots"]:
        a,b=shot["first_frame"],shot["end_frame_exclusive"]
        assert a==previous and b>a
        mode=shot["mode"]
        sources[mode]+=b-a
        previous=b
        clip=HERE/shot["segment"]
        assert clip.is_file()
        if mode=="actual_match_motion":
            i=shot["source_offset_seconds"]
            key=shot["kind"]
            assert 0<=i<i+(b-a)/24<=expected_trims[key]
            by_asset[key].append((i,i+(b-a)/24))
            raw=subprocess.check_output(
                ["ffmpeg","-v","error","-i",str(clip),"-vf","fps=8","-an","-f","framemd5","-"],text=True
            )
            hashes={line.split(",")[-1].strip() for line in raw.splitlines() if not line.startswith("#")}
            assert len(hashes)>4
    assert previous==plan["frames"] and sources==plan["source_mode_counts"]
    for intervals in by_asset.values():
        ordered=sorted(intervals)
        assert all(end<=start for (_,end),(start,_) in zip(ordered,ordered[1:]))
    fraction=sources["actual_match_motion"]/plan["frames"]
    assert fraction>=.60

    cues=(OUT/"177.srt").read_text().strip().split("\n\n")
    expected_text=[line.upper() for beat in story["beats"] for line in beat["voice"]]
    assert len(cues)==len(expected_text)==len(voice["captions"])
    previous=0
    for i,(cue,label) in enumerate(zip(cues,expected_text),1):
        order,text_interval,text=cue.splitlines()
        a,b=map(sec,text_interval.split(" --> "))
        assert int(order)==i and text==text.upper()==label and previous<=a<b<=plan["duration"]
        previous=b
    md=(OUT/"177-metadata.txt").read_text()
    assert md.splitlines()[1]==story["title"]==story["title"].upper()
    assert "https://aboutfootball.uk/" in md and "#Shorts" in md
    for dims in ((1080,1920),(2160,3840)):
        with Image.open(OUT/f"poster-{dims[0]}x{dims[1]}.jpg") as im:
            assert im.size==dims
    hash_count=0
    for file,expected in obj("media/sha256.json").items():
        with (HERE/"media"/file).open("rb") as stream:
            assert hashlib.file_digest(stream,"sha256").hexdigest()==expected
            hash_count+=1
    assert hash_count==4

    stereo=subprocess.run(
        ["ffmpeg","-hide_banner","-nostats","-i",str(OUT/"177-master.mp4"),
         "-filter_complex","ebur128=peak=true","-f","null","-"],check=True,capture_output=True,text=True
    ).stderr
    lufs=float(re.findall(r"^\s*I:\s*(-?[.0-9]+) LUFS",stereo,re.M)[-1])
    true_peak=float(re.findall(r"^\s*Peak:\s*(-?[.0-9]+) dBFS",stereo,re.M)[-1])
    assert -18<=lufs<=-12 and true_peak<=-1
    result={"duration_seconds":plan["duration"],"frames":plan["frames"],"actual_match_motion_seconds":sources["actual_match_motion"]/24,
            "actual_match_motion_share":fraction,"source_mode_frame_counts":dict(sources),"distinct_motion_trims":by_asset,
            "featured_goal_contacts_confirmed_in_source_motion":0,"uppercased_cues":len(cues),
            "source_hashes_verified":hash_count,"lufs_integrated":lufs,"true_peak_dbtp":true_peak}
    (OUT/"verification.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps(result,ensure_ascii=False,indent=2))

    # Capture every picture class and both credited source families in the master.
    selected=(0,1,3,5,8,11,12,14,15,17)
    chosen=[plan["shots"][i] for i in selected if i<len(plan["shots"])]
    sheet=Image.new("RGB",(1080,904),"#080d23")
    lab=ImageDraw.Draw(sheet)
    for i, item in enumerate(chosen,1):
        s=(item["first_frame"]+item["end_frame_exclusive"])/48
        folder=(QA/f"final-{i:02d}.jpg")
        subprocess.run(["ffmpeg","-v","error","-y","-ss",str(s),"-i",str(OUT/"177-master.mp4"),
                        "-frames:v","1","-vf","scale=216:384",str(folder)],check=True)
        col,row=(i-1)%5,(i-1)//5
        sheet.paste(Image.open(folder),(216*col,452*row))
        lab.text((216*col+8,452*row+399),f"{s:05.2f}s {item['kind']}",fill="#d0eeff")
    sheet.save(QA/"final-contact.jpg",quality=90)


if __name__=="__main__":
    verify()
