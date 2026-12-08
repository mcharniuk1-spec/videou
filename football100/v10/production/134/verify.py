#!/usr/bin/env python3
"""Verify the master, distinct source ranges, captions, poster and source attribution."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import subprocess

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
    assert (audio["codec_name"],audio["sample_rate"],audio["channels"])==("aac","48000",2)
    assert 45<=plan["duration"]<=58 and abs(plan["duration"]-float(technical["format"]["duration"]))<.08
    assert plan["keeper_save_verified"]
    assert plan["field_of_view"].startswith("Complete 1920 × 1080 CNS image")

    continuity=0
    sources=Counter()
    intervals=[]
    for cut in plan["shots"]:
        a,b=cut["first_frame"],cut["end_frame_exclusive"]
        assert a==continuity and b>a
        mode=cut["mode"]
        sources[mode]+=b-a
        continuity=b
        clip=HERE/cut["segment"]
        assert clip.is_file()
        if mode=="actual_finals_motion":
            i=cut["source_offset_seconds"]
            assert 0<=i<i+(b-a)/24<162.028
            intervals.append((i,i+(b-a)/24))
            raw=subprocess.check_output(
                ["ffmpeg","-v","error","-i",str(clip),"-vf","fps=12","-an","-f","framemd5","-"],text=True
            )
            hashes={line.split(",")[-1].strip() for line in raw.splitlines() if not line.startswith("#")}
            assert len(hashes)>4
    assert continuity==plan["frames"] and sources==plan["source_mode_counts"]
    assert any(i<=92 and j>=94.4 for i,j in intervals)
    ordered=sorted(intervals)
    assert all(end<=start for (_,end),(start,_) in zip(ordered,ordered[1:]))
    fraction=sources["actual_finals_motion"]/plan["frames"]
    assert fraction>=.60

    cues=(OUT/"134.srt").read_text().strip().split("\n\n")
    expected_text=[line.upper() for beat in story["beats"] for line in beat["voice"]]
    assert len(cues)==len(expected_text)==len(voice["captions"])
    previous=0
    for i,(cue,label) in enumerate(zip(cues,expected_text),1):
        order,text_interval,text=cue.splitlines()
        a,b=map(sec,text_interval.split(" --> "))
        assert int(order)==i and text==text.upper()==label and previous<=a<b<=plan["duration"]
        previous=b
    md=(OUT/"134-metadata.txt").read_text()
    assert md.splitlines()[1]==story["title"]==story["title"].upper()
    assert "https://aboutfootball.uk/" in md and "#Shorts" in md
    for dims in ((1080,1920),(2160,3840)):
        with Image.open(OUT/f"poster-{dims[0]}x{dims[1]}.jpg") as im:
            assert im.size==dims
    hashes=obj("media/used-sha256.json")
    assert len(hashes)==4
    for file,expected in hashes.items():
        with (HERE/"media"/file).open("rb") as stream:
            assert hashlib.file_digest(stream,"sha256").hexdigest()==expected

    stereo=subprocess.run(
        ["ffmpeg","-hide_banner","-nostats","-i",str(OUT/"134-master.mp4"),
         "-filter_complex","ebur128=peak=true","-f","null","-"],check=True,capture_output=True,text=True
    ).stderr
    lufs=float(re.findall(r"^\s*I:\s*(-?[.0-9]+) LUFS",stereo,re.M)[-1])
    true_peak=float(re.findall(r"^\s*Peak:\s*(-?[.0-9]+) dBFS",stereo,re.M)[-1])
    assert -18<=lufs<=-12 and true_peak<=-1
    result={"duration_seconds":plan["duration"],"frames":plan["frames"],
            "actual_finals_motion_seconds":sources["actual_finals_motion"]/24,"actual_finals_motion_share":fraction,
            "source_mode_frame_counts":dict(sources),"distinct_motion_trims":intervals,"keeper_save_verified":True,
            "uppercased_cues":len(cues),"source_hashes_verified":len(hashes),"lufs_integrated":lufs,"true_peak_dbtp":true_peak}
    (OUT/"verification.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps(result,ensure_ascii=False,indent=2))
    with (OUT/"134-master.mp4").open("rb") as stream:
        digest=hashlib.file_digest(stream,"sha256").hexdigest()
    (OUT/"134-master.sha256").write_text(digest+"  134-master.mp4\n")
    print("master sha256",digest)

    selected=(0,1,4,5,8,10,11,13,16,17)
    chosen=[plan["shots"][i] for i in selected if i<len(plan["shots"])]
    sheet=Image.new("RGB",(1080,904),"#120c21")
    label=ImageDraw.Draw(sheet)
    for i,cut in enumerate(chosen,1):
        s=(cut["first_frame"]+cut["end_frame_exclusive"])/48
        folder=(QA/f"final-{i:02d}.jpg")
        subprocess.run(["ffmpeg","-v","error","-y","-ss",str(s),"-i",str(OUT/"134-master.mp4"),
                        "-frames:v","1","-vf","scale=216:384",str(folder)],check=True)
        col,row=(i-1)%5,(i-1)//5
        sheet.paste(Image.open(folder),(216*col,452*row))
        label.text((216*col+8,452*row+399),f"{s:05.2f}s {cut['kind']}",fill="#ffe4ed")
    sheet.save(QA/"final-contact.jpg",quality=90)


if __name__=="__main__":
    main()
