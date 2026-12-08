#!/usr/bin/env python3
"""verify_v7.py [NNN ...] -> v7/out/verify.json. Per export: contract (h264 1080x1920 30fps yuv420p, aac stereo 44.1k, duration==meta), loudness/peak,
frame integrity (decoded frame count, no black/frozen runs beyond the 3 cover frames, no duplicate-frame stutter), every interlude at its timecode (top 200/480 rows, vs off-time controls),
voice gaps (>= n-1 pauses of >= 0.45 s in the voice track), captions present, outro present, music+SFX not clipping."""
import glob, json, os, re, subprocess, sys
import numpy as np
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def ff(*a): return subprocess.run(["ffmpeg", "-v", "error", *a], capture_output=True)
def frame(p, t, w=270, h=480):
    r = ff("-ss", f"{max(0, t):.3f}", "-i", p, "-frames:v", "1", "-vf", f"scale={w}:{h}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-").stdout
    return np.frombuffer(r, np.uint8).reshape(h, w, 3).astype(np.float32) if len(r) == w * h * 3 else None
def loud(p):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", p, "-af", "ebur128=peak=true", "-vn", "-f", "null", "-"], capture_output=True, text=True).stderr
    try: return float(r.split("I:")[-1].split("LUFS")[0]), float(r.split("Peak:")[-1].split("dBFS")[0])
    except Exception: return None, None

def check(no):
    k = f"{no:03d}"; R = {"no": no, "errors": [], "warn": []}; E = R["errors"]; Wn = R["warn"]
    mp = f"{H}/v7/out/{k}_meta.json"
    if not os.path.exists(mp): E.append("no meta"); return R
    M = json.load(open(mp)); f = M["file"]; R["file"] = f
    if not os.path.exists(f): E.append("file missing"); return R
    P = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate,pix_fmt,sample_rate,channels,nb_frames:format=duration,size", "-of", "json", f], capture_output=True, text=True).stdout)
    v = [s for s in P["streams"] if s["codec_type"] == "video"]; a = [s for s in P["streams"] if s["codec_type"] == "audio"]
    if not v or not a: E.append("missing stream"); return R
    v, a = v[0], a[0]; d = float(P["format"]["duration"]); R["dur"] = round(d, 2); R["size_mb"] = round(int(P["format"]["size"]) / 1e6, 1)
    if (v["codec_name"], v["width"], v["height"], v["r_frame_rate"], v["pix_fmt"]) != ("h264", 1080, 1920, "30/1", "yuv420p"): E.append(f"video format {v}")
    if (a["codec_name"], a["channels"], a["sample_rate"]) != ("aac", 2, "44100"): E.append(f"audio format {a}")
    if abs(d - M["total"]) > 0.15: E.append(f"duration {d} != meta {M['total']}")
    if not (15 <= d <= 60): E.append(f"duration {d} outside 15-60 s")
    lu, pk = loud(f); R["lufs"], R["peak"] = lu, pk
    if lu is None or not (-16.0 <= lu <= -13.0): E.append(f"loudness {lu}")
    if pk is not None and pk > -0.9: E.append(f"peak {pk}")
    # ---- frame integrity on 108x192 gray thumbs
    raw = ff("-i", f, "-vf", "scale=108:192,format=gray", "-f", "rawvideo", "-").stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, 192, 108).astype(np.float32); n = len(fr); R["frames"] = n
    exp = round(d * 30)
    if abs(n - exp) > 2: E.append(f"decoded {n} frames, expected ~{exp}")
    dif = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2)); same = [int(i) for i in np.where(dif < 0.02)[0] if i > 3]
    # runs of identical frames (stutter/freeze): >3 consecutive after the cover frames
    runs = 0; run = 0
    for x in dif[3:]:
        run = run + 1 if x < 0.02 else 0; runs = max(runs, run)
    R["max_identical_run"] = runs
    if runs >= 4: E.append(f"frozen run of {runs} identical frames")
    m = fr.mean(axis=(1, 2)); blk = [int(i) for i in np.where((m < 6) | (m > 250))[0]]
    R["dark_frames"] = len(blk)
    if len(blk) > 12: E.append(f"{len(blk)} black/white frames, first at {blk[:3]}")
    elif blk: Wn.append(f"{len(blk)} very dark/bright frames (source footage) from frame {blk[0]}")
    R["dup_neighbours"] = len(same)
    # ---- interludes at timecode
    ok = 0
    for s in M["seq"]:
        good = 0
        for frc in (0.4, 0.5, 0.6):
            c = frame(s["clip"], (s["end"] - s["start"]) * frc); t = s["start"] + (s["end"] - s["start"]) * frc
            if c is None: continue
            cand = [(float(np.abs(c[:200] - e[:200]).mean()), kk) for kk in range(-3, 4) if (e := frame(f, t + kk / 30)) is not None]
            off = [float(np.abs(c[:200] - e[:200]).mean()) for kk in (-60, -45, 45, 60) if (e := frame(f, t + kk / 30)) is not None]
            if cand and off and min(cand)[0] < 12 and min(cand)[0] < 0.6 * min(off): good += 1
        if good >= 2: ok += 1
        else: E.append(f"interlude {s['id']} not at {s['start']:.2f}-{s['end']:.2f}")
    R["interludes"] = f"{ok}/{len(M['seq'])}"
    if M["missing"]: E.append(f"missing {M['missing']}")
    # ---- voice pauses
    vg = f"{H}/v7/work/{k}/voice_gap.wav"
    if os.path.exists(vg):
        r = subprocess.run(["ffmpeg", "-hide_banner", "-i", vg, "-af", "silencedetect=n=-42dB:d=0.45", "-f", "null", "-"], capture_output=True, text=True).stderr
        sil = len(re.findall("silence_end", r)); n_lines = len(json.load(open(f"{H}/scripts/{k}.json"))["lines"]); R["voice_pauses"] = f"{sil}/{n_lines - 1}"
        if sil < n_lines - 1: E.append(f"only {sil} pauses for {n_lines - 1} line gaps")
    # ---- captions present in bottom band at 12 spoken times; outro at the end
    T = json.load(open(f"{H}/v2/timing/{k}.json")); words = T["words"]; hit = 0; tested = 0
    B = T["line_starts"][1:]; Sh = lambda t: t + 0.55 * sum(1 for b in B if b <= t + 1e-6) + 0.1     # same gap shift as assemble_v7
    for w in words[:: max(1, len(words) // 20)][:20]:
        e = frame(f, (Sh(w["s"]) + Sh(w["e"])) / 2)
        if e is None: continue
        tested += 1; band = e[int(480 * 0.76):int(480 * 0.92)]; wh = ((band > 235).all(axis=2)).mean(); ye = ((band[:, :, 0] > 220) & (band[:, :, 1] > 180) & (band[:, :, 2] < 90)).mean()
        if wh + ye > 0.004: hit += 1
    R["captions"] = f"{hit}/{tested}"
    if tested and hit < tested * 0.7: E.append(f"captions seen {hit}/{tested}")
    ef = frame(f, d - 1.0)
    if ef is None or ef.std() < 8: E.append("outro frame flat/missing")
    R["ok"] = not E
    return R

if __name__ == "__main__":
    nos = [int(x) for x in sys.argv[1:]] or sorted(int(re.search(r"(\d+)_meta", p).group(1)) for p in glob.glob(f"{H}/v7/out/*_meta.json"))
    with ThreadPoolExecutor(3) as ex: res = list(ex.map(check, nos))
    for r in res: print("OK  " if r["ok"] else "FAIL", f"{r['no']:03d}", r.get("dur"), "s", r.get("size_mb"), "MB", r.get("lufs"), "LUFS", "seq", r.get("interludes"), "cap", r.get("captions"), "pauses", r.get("voice_pauses"), "dup", r.get("dup_neighbours"), "" if r["ok"] else r["errors"], flush=True)
    json.dump({f"{r['no']:03d}": r for r in res}, open(f"{H}/v7/out/verify.json", "w"), indent=1, default=str)
    bad = [f"{r['no']:03d}" for r in res if not r["ok"]]; print(f"{len(res) - len(bad)}/{len(res)} verified; failed: {bad}")
