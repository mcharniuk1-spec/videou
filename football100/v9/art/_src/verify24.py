#!/usr/bin/env python3
"""Verify V9 exports against their EDLs. python3 v9/art/_src/verify24.py [NNN ...]
Checks container/stream fields, decoded frame count, every animation frame against its source PNG (centre band free of
overlays), loudness / true peak, caption and narration bounds; writes exports/verify.json and contact sheets."""
import json, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).parent))
from assemble24 import art

H = Path(__file__).resolve().parents[3]
OUT = H / "v9/art/exports"
ORDER = "079 097 091 096 010 021 028 059 061 067 069 070 072 074".split()
CROP, W_, H_ = "crop=1000:700:40:660", 100, 70


def frames(args, vf):
    r = subprocess.run(["ffmpeg", "-v", "error", *args, "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.uint8).reshape(-1, H_, W_, 3).astype(np.int16)


def check(job):
    n, kind = job
    e = json.load(open(OUT / "edl" / f"{n}_{kind}.json"))
    f = H / e["file"]
    r = dict(video=n, kind=kind, file=e["file"], problems=[])
    bad = r["problems"].append
    pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-show_streams", "-show_format", "-of", "json", str(f)], capture_output=True, text=True, check=True).stdout)
    v = next(s for s in pr["streams"] if s["codec_type"] == "video")
    a = next(s for s in pr["streams"] if s["codec_type"] == "audio")
    got = dict(codec=v["codec_name"], size=f"{v['width']}x{v['height']}", sar=v.get("sample_aspect_ratio"), rfr=v["r_frame_rate"], afr=v["avg_frame_rate"], pix=v["pix_fmt"],
               acodec=a["codec_name"], rate=a["sample_rate"], ch=a["channels"])
    want = dict(codec="h264", size="1080x1920", sar="1:1", rfr="24/1", afr="24/1", pix="yuv420p", acodec="aac", rate="44100", ch=2)
    for k in want:
        if got[k] != want[k]:
            bad(f"{k}={got[k]}")
    r.update(decoded_frames=int(v["nb_read_frames"]), planned_frames=e["total_frames"], animation_frames=e["animation_frames"],
             endcard_frames=e["endcard_frames"], video_s=float(v["duration"]), audio_s=float(a["duration"]))
    if r["decoded_frames"] != e["total_frames"]:
        bad("frame count")
    if abs(r["video_s"] - r["audio_s"]) > 0.06:
        bad("A/V duration mismatch")
    if kind == "short" and not 240 <= r["decoded_frames"] <= 720:
        bad("short length")
    head = f.read_bytes()
    if not 0 < head.find(b"moov") < head.find(b"mdat"):
        bad("no faststart")
    # picture order
    srcs = [art(n, x["shot"], i) for x in e["shots"] for i in range(x["src_first"], x["src_last"] + 1)]
    if kind == "master":
        if len(srcs) != len(set(srcs)) or len(srcs) != len(list((H / f"v9/art/{n}").glob("s*k*/f*.png"))):
            bad("master does not use each PNG exactly once")
    with tempfile.TemporaryDirectory() as d:
        for i, s in enumerate(srcs):
            os.symlink(s, f"{d}/{i:05d}.png")
        src = frames(["-framerate", "24", "-i", f"{d}/%05d.png"], f"{CROP},scale={W_}:{H_}:flags=area,format=rgb24")
    dec = frames(["-i", str(f)], f"{CROP},scale={W_}:{H_}:flags=area:in_color_matrix=bt709:in_range=tv,format=rgb24")
    k = e["intro_cover_frames"]
    part = dec[k:k + len(srcs)]
    if len(part) != len(src):
        bad("animation length")
    else:
        mae = np.abs(part - src).mean(axis=(1, 2, 3))
        r.update(picture_mae_mean=round(float(mae.mean()), 2), picture_mae_max=round(float(mae.max()), 2))
        if mae.max() > 12:
            bad(f"picture mismatch at output frames {(np.where(mae > 12)[0][:8] + k).tolist()}")
        # off-by-one test where neighbouring sources differ enough to tell apart
        step = np.abs(np.diff(src, axis=0)).mean(axis=(1, 2, 3))
        off = [i for i in range(1, len(src) - 1) if step[i - 1] > 8 and step[i] > 8 and mae[i] > min(np.abs(part[i] - src[i - 1]).mean(), np.abs(part[i] - src[i + 1]).mean())]
        r["frame_order_swaps"] = len(off)
        if off:
            bad(f"neighbour matches better at {off[:8]}")
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(f), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    tail = err[err.rfind("Summary:"):]
    r["lufs"] = float(re.search(r"I:\s+(-?[\d.]+) LUFS", tail).group(1))
    r["true_peak_db"] = float(re.search(r"Peak:\s+(-?[\d.]+) dBFS", tail).group(1))
    if not -16 <= r["lufs"] <= -13:
        bad("loudness")
    if r["true_peak_db"] > -0.5:
        bad("true peak")
    dur = e["total_frames"] / 24
    c = e["captions"]
    if any(x["e"] > dur or x["s"] < 0 for x in c):
        bad("caption outside video")
    ve = e["voice_edits"]
    for p, q in zip(ve, ve[1:]):
        if p["out"] + (p["src1"] - p["src0"]) > q["out"] + 0.12:
            bad(f"narration overlap before {q['out']}")
    if ve[-1]["out"] + (ve[-1]["src1"] - ve[-1]["src0"]) > dur + 0.02:
        bad("narration cut at end")
    r["caption_words"] = len(c)
    r["max_narration_lag_s"] = max(x.get("lag_s", 0) for x in ve)
    if r["max_narration_lag_s"] > 0.6:
        bad("narration lags picture")
    # contact sheet: every shot middle frame + both sides of every join, from the export itself
    pick = []
    for x in e["shots"]:
        pick.append((x["out_first"] + (x["src_last"] - x["src_first"]) // 2, x["shot"]))
    for j in e["joins"]:
        pick += [(j["output_frame"] - 1, "join-"), (j["output_frame"], "join+")]
    pick += [(0, "cover"), (e["total_frames"] - e["endcard_frames"] // 2, "endcard")]
    pick.sort()
    r2 = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-vf", "select='" + "+".join(f"eq(n,{i})" for i, _ in pick) + "',scale=270:480:in_color_matrix=bt709:in_range=tv,format=rgb24", "-fps_mode", "passthrough", "-f", "rawvideo", "-"], capture_output=True, check=True)
    ims = np.frombuffer(r2.stdout, np.uint8).reshape(-1, 480, 270, 3)
    uniq = sorted({i for i, _ in pick})
    cols = 7
    sheet = Image.new("RGB", (cols * 270, ((len(uniq) - 1) // cols + 1) * 500), "black")
    g = ImageDraw.Draw(sheet)
    for k2, (n_, im) in enumerate(zip(uniq, ims)):
        x, y = k2 % cols * 270, k2 // cols * 500
        sheet.paste(Image.fromarray(im), (x, y))
        g.text((x + 4, y + 484), f"{n_} " + " ".join(l for i, l in pick if i == n_), fill="white")
    (OUT / "review").mkdir(exist_ok=True)
    sheet.save(OUT / "review" / f"{n}_{kind}.jpg", quality=88)
    print(n, kind, r["decoded_frames"], r.get("picture_mae_max"), r["lufs"], r["true_peak_db"], r["problems"] or "OK", flush=True)
    return r


if __name__ == "__main__":
    ids = sys.argv[1:] or ORDER
    jobs = [(n, k) for n in ids for k in ("master", "short") if (OUT / "edl" / f"{n}_{k}.json").exists()]
    with ThreadPoolExecutor(max_workers=4) as ex:
        rows = list(ex.map(check, jobs))
    old = json.load(open(OUT / "verify.json")) if (OUT / "verify.json").exists() else []
    keys = {(x["video"], x["kind"]) for x in rows}
    rows = sorted([x for x in old if (x["video"], x["kind"]) not in keys] + rows, key=lambda x: (ORDER.index(x["video"]), x["kind"]))
    json.dump(rows, open(OUT / "verify.json", "w"), indent=1)
    print("videos checked", len(rows), "with problems", sum(bool(x["problems"]) for x in rows))
