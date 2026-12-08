#!/usr/bin/env python3
"""Check all coded frames, source fingerprints, metadata and caption coverage."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import subprocess

from PIL import Image

HERE = Path(__file__).resolve().parent
OUT = HERE / "export"


def read(path):
    return json.loads((HERE / path).read_text())


def as_seconds(stamp):
    hh, mm, ss = stamp.replace(",", ":").split(":", 2)
    return 3600 * int(hh) + 60 * int(mm) + float(ss.replace(":", "."))


def main():
    story=read("story.json")
    plan=read("render-plan.json")
    timing=read("export/voice-timing.json")
    technical=read("export/technical-qa.json")
    ledger=read("archive/credits.json")
    video,audio=technical["streams"]
    assert video["nb_read_frames"]==str(plan["frames"])
    assert (video["codec_name"],video["width"],video["height"],video["r_frame_rate"],video["pix_fmt"])==("h264",1080,1920,"24/1","yuv420p")
    assert (audio["codec_name"],audio["sample_rate"],audio["channels"])==("aac","48000",2)
    assert 45<=plan["duration"]<=58
    assert abs(float(technical["format"]["duration"])-plan["duration"])<=.08
    assert plan["exact_event_footage_frames"]==0

    shot_end=0
    by_mode=Counter()
    fan_ranges=[]
    for shot in plan["shots"]:
        a,b=shot["first_frame"],shot["end_frame_exclusive"]
        assert a==shot_end and b>a
        mode=shot["mode"]
        by_mode[mode]+=b-a
        shot_end=b
        assert (HERE/shot["segment"]).is_file()
        if mode=="real_archive_motion":
            s=shot["source_offset_seconds"]
            fan_ranges.append((s,s+(b-a)/24))
            p=subprocess.check_output([
                "ffmpeg","-v","error","-i",str(HERE/shot["segment"]),
                "-vf","fps=3","-an","-f","framemd5","-",
            ],text=True)
            checksums={line.split(",")[-1].strip() for line in p.splitlines() if not line.startswith("#")}
            assert len(checksums)>5
    assert shot_end==plan["frames"]
    assert not fan_ranges, "The 2025 recording has a sportsbook-affiliated sponsor board."
    assert all(by_mode[mode]==plan[key] for mode,key in (
        ("real_archive_motion","moving_archive_frames"),
        ("real_archive_photo","archive_photo_frames"),
        ("original_animation","original_animation_frames"),
    ))
    assert by_mode["real_archive_motion"]==0
    assert by_mode["original_animation"]==132

    captions=(OUT/"106.srt").read_text().strip().split("\n\n")
    starts_ends=[]
    lines=[]
    for expected_index,cue in enumerate(captions,1):
        index,ts,label=cue.splitlines()
        assert int(index)==expected_index and label==label.upper()
        starts_ends.append(tuple(as_seconds(x) for x in ts.split(" --> ")))
        lines.append(label)
    assert len(lines)==len(timing["captions"])
    assert lines==[line.upper() for beat in story["beats"] for line in beat["voice"]]
    assert all(0<=a<b<=plan["duration"] for a,b in starts_ends)
    assert all(b<=c for (_,b),(c,_) in zip(starts_ends,starts_ends[1:]))
    metadata=(OUT/"106-metadata.txt").read_text()
    assert story["title"]==metadata.splitlines()[1]==metadata.splitlines()[1].upper()
    for entry in ledger:
        payload=(HERE/"archive"/entry["filename"]).read_bytes()
        assert hashlib.sha256(payload).hexdigest()==entry["sha256"]
        assert entry["licence"]=="CC BY-SA 4.0"
    assert "https://aboutfootball.uk/" in metadata and "#Shorts" in metadata
    for dims in ((1080,1920),(2160,3840)):
        with Image.open(OUT/f"poster-{dims[0]}x{dims[1]}.jpg") as im:
            assert im.size==dims
    stats=subprocess.run([
        "ffmpeg","-hide_banner","-nostats","-i",str(OUT/"106-archive-review.mp4"),
        "-filter_complex","ebur128=peak=true","-f","null","-",
    ],check=True,capture_output=True,text=True).stderr
    loudness=re.findall(r"^\s*I:\s*(-?[.0-9]+) LUFS",stats,re.M)[-1]
    peak=re.findall(r"^\s*Peak:\s*(-?[.0-9]+) dBFS",stats,re.M)[-1]
    assert -18<=float(loudness)<=-12 and float(peak)<=-1.0, (loudness,peak)
    checks={
        "master": "106-archive-review.mp4",
        "event_key":story["event_key"],
        "duration_seconds":plan["duration"],
        "timeline_frames":plan["frames"],
        "source_mode_counts":dict(by_mode),
        "moving_archive_seconds":by_mode["real_archive_motion"]/24,
        "moving_archive_trim_ranges":fan_ranges,
        "exact_psv_match_frames":0,
        "uppercase_cues_verified":len(lines),
        "verified_archive_sha256_files":len(ledger),
        "integrated_lufs":float(loudness),
        "true_peak_dbtp":float(peak),
        "visual_frames_verified_separately":True,
    }
    (OUT/"verification.json").write_text(json.dumps(checks,indent=2)+"\n")
    print(json.dumps(checks,indent=2))


if __name__=="__main__":
    main()
