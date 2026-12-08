#!/usr/bin/env python3
"""prep_clip.py - raw broadcast moment -> premium 9:16 clip (subject tracking, smooth crop/zoom, background blur, slow-mo).

Typical use (after choosing the player with peek.py):

  python3 v13/tools/prep_clip.py --src SRC.mp4 --in 12.0 --out 17.5 \
      --subject-t 14.2 --subject-box 0.5328,0.2611,0.1487,0.7005 \
      --event-t 15.4 --zoom-base 1.0 --zoom-punch 1.35 --slowmo 15.1:15.9:0.5 \
      --blur 1.0 --grade subtle --out-file v13/work/ID/clips/01.mp4 --json v13/work/ID/clips/01.json

Pipeline: Swift/Vision tracker (forward + backward from --subject-t, detector re-seeding, hold fallback)
-> outlier filter + zero-phase smoothing of the camera path -> eased punch-in zoom -> Swift/CoreImage render
(single Lanczos resample from the source pixels, person-instance matte + depth-ish lens blur, grade) -> ffmpeg x264.
See TRACKER.md.
"""
import argparse, json, math, os, shutil, subprocess, sys, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from vt import ensure_binary  # noqa: E402

OUT_W, OUT_H, OUT_FPS = 1080, 1920, 30


def sh(cmd, **kw):
    return subprocess.run(cmd, check=True, **kw)


def probe(src):
    j = json.loads(subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
         "stream=width,height,r_frame_rate,avg_frame_rate,codec_name,start_time,nb_frames:format=duration,start_time",
         "-of", "json", src], capture_output=True, text=True, check=True).stdout)
    s = j["streams"][0]
    num, den = s["r_frame_rate"].split("/")
    fps = float(num) / float(den)
    st = float(s.get("start_time") or j["format"].get("start_time") or 0)
    return dict(w=int(s["width"]), h=int(s["height"]), fps=fps, codec=s["codec_name"], start=st,
                dur=float(j["format"]["duration"]))


def smoothstep(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def gauss_smooth(y, sigma_frames):
    """zero-phase gaussian smoothing, edge-replicated."""
    if sigma_frames < 0.3:
        return y.copy()
    r = int(math.ceil(sigma_frames * 3.5))
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma_frames) ** 2)
    k /= k.sum()
    pad = np.pad(y, (r, r), mode="edge")
    return np.convolve(pad, k, mode="valid")


def hampel(y, win=5, nsig=3.5):
    y = y.copy()
    n = len(y)
    for i in range(n):
        a, b = max(0, i - win), min(n, i + win + 1)
        w = y[a:b]
        med = np.median(w)
        mad = np.median(np.abs(w - med)) * 1.4826 + 1e-6
        if abs(y[i] - med) > nsig * mad and abs(y[i] - med) > 0.004:
            y[i] = med
    return y


def build_time_map(t_in, t_out, slow, ramp):
    """output frame k -> source time ts_k, rate_k with eased speed ramps. slow=(ta,tb,rate) or None."""
    def rate_at(ts):
        if not slow:
            return 1.0
        ta, tb, r = slow
        rr = min(ramp, (tb - ta) / 2)
        up = smoothstep((ts - ta) / rr) if rr > 0 else 1.0
        dn = 1 - smoothstep((ts - (tb - rr)) / rr) if rr > 0 else 1.0
        if ts < ta or ts > tb:
            return 1.0
        return 1 - (1 - r) * min(up, dn)
    dt = 1.0 / OUT_FPS
    ts, ts_l, rt = t_in, [], []
    while ts < t_out - 1e-6:
        r1 = rate_at(ts)
        r2 = rate_at(ts + 0.5 * dt * r1)
        ts_l.append(ts); rt.append(r1)
        ts += dt * r2
    return np.array(ts_l), np.array(rt)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--src", required=True)
    ap.add_argument("--in", dest="t_in", type=float, required=True, help="source in (s)")
    ap.add_argument("--out", dest="t_out", type=float, required=True, help="source out (s)")
    ap.add_argument("--subject-t", type=float, required=True, help="source time of the subject box")
    ap.add_argument("--subject-box", required=True, help="x,y,w,h normalized in SOURCE frame (top-left origin)")
    ap.add_argument("--event-t", type=float, help="source time of strike/goal/key action")
    ap.add_argument("--event-kind", default="strike", help="strike|goal|celebration|save|card|talk")
    ap.add_argument("--extra-events", default="", help='"t:kind,t:kind" more events (source seconds)')
    ap.add_argument("--zoom-base", type=float, default=1.0, help="1.0 = full source-height 9:16 crop")
    ap.add_argument("--zoom-punch", type=float, default=None, help="zoom at the event (e.g. 1.35)")
    ap.add_argument("--punch-lead", type=float, default=1.0, help="s of ramp-in before the event (source s)")
    ap.add_argument("--punch-hold", type=float, default=0.5, help="s held after the event")
    ap.add_argument("--punch-release", type=float, default=1.0, help="s to ease back to base; 0 = stay punched")
    ap.add_argument("--slowmo", help='"t_a:t_b:rate" in source seconds, e.g. 15.1:15.9:0.5')
    ap.add_argument("--slowmo-method", default="auto", choices=["auto", "real", "blend", "interp", "vt", "nearest"],
                    help="auto: real frames if fps>=49 else Apple VT ML interpolation; interp = ffmpeg minterpolate; blend = frame blend")
    ap.add_argument("--fps-conv", default="nearest", choices=["nearest", "vt"], help="25/24 -> 30 fps conversion outside slow-mo: nearest frame (judder, no artefacts) or vt (ML interpolation, smoother pans)")
    ap.add_argument("--ramp", type=float, default=0.14, help="speed-ramp duration at each slow-mo edge (source s)")
    ap.add_argument("--blur", type=float, default=1.0, help="background blur strength (0 disables)")
    ap.add_argument("--blur-mode", default="auto", choices=["auto", "mask", "ellipse"])
    ap.add_argument("--grade", default="subtle", choices=["subtle", "none"])
    ap.add_argument("--vignette", type=float, default=None)
    ap.add_argument("--grain", type=float, default=None)
    ap.add_argument("--smooth", type=float, default=0.32, help="camera path smoothing sigma (s)")
    ap.add_argument("--anchor-y", type=float, default=0.40, help="where the subject's upper body sits (fraction of crop height) in close-ups")
    ap.add_argument("--waypoints", default="", help='extra manual anchors "t:x,y,w,h;t:x,y,w,h" (source s, normalized source-frame box). The track is run per anchor and stitched at the midpoints; use after an occlusion/identity swap')
    ap.add_argument("--track-width", type=int, default=1920, help="decode width used for tracking (small subjects: use full source width)")
    ap.add_argument("--track-json", help="reuse an existing track.json (skip tracking)")
    ap.add_argument("--out-file", required=True)
    ap.add_argument("--json", help="sidecar path (default: <out-file>.json)")
    ap.add_argument("--src-url", default="")
    ap.add_argument("--notes", default="")
    ap.add_argument("--crf", type=int, default=13)
    ap.add_argument("--work", help="work dir (default: <out-file dir>/_work_<name>)")
    ap.add_argument("--keep", action="store_true")
    ap.add_argument("--png-dir", help="debug: write frames as PNG instead of a video")
    ap.add_argument("--png-stride", type=int, default=15)
    ap.add_argument("--no-slot", action="store_true", help="do not wait on the heavy-job semaphore")
    a = ap.parse_args()

    # ---- heavy-job semaphore (re-exec under slot.sh) ----
    if not a.no_slot and os.environ.get("PREP_SLOT") != "1":
        env = dict(os.environ, PREP_SLOT="1")
        os.execvpe("bash", ["bash", os.path.join(HERE, "slot.sh"), "heavy", "3", "--", sys.executable,
                            os.path.abspath(__file__)] + sys.argv[1:], env)

    T0 = time.time()
    src = os.path.abspath(a.src)
    info = probe(src)
    srcW, srcH, srcFPS = info["w"], info["h"], info["fps"]
    out_file = os.path.abspath(a.out_file)
    os.makedirs(os.path.dirname(out_file), exist_ok=True)
    side_path = os.path.abspath(a.json) if a.json else os.path.splitext(out_file)[0] + ".json"
    work = os.path.abspath(a.work) if a.work else os.path.join(os.path.dirname(out_file), "_work_" + os.path.splitext(os.path.basename(out_file))[0])
    os.makedirs(work, exist_ok=True)
    exe = ensure_binary()
    box = [float(v) for v in a.subject_box.split(",")]
    assert len(box) == 4

    slow = None
    if a.slowmo:
        ta, tb, r = [float(v) for v in a.slowmo.split(":")]
        assert a.t_in <= ta < tb <= a.t_out and 0.05 <= r < 1.0, "slowmo must lie inside --in/--out, rate in 0.05..1"
        slow = (ta, tb, r)

    # ---- decodable source for AVFoundation ----
    shift = 0.0
    avsrc = src
    if info["codec"] not in ("h264", "hevc", "prores", "mpeg4"):
        s0 = max(0.0, a.t_in - 2.0)
        avsrc = os.path.join(work, "src_h264.mp4")
        print(f"[prep] transcoding {info['codec']} source for AVFoundation ...", flush=True)
        sh(["ffmpeg", "-v", "error", "-y", "-ss", f"{s0:.3f}", "-t", f"{a.t_out - s0 + 2.5:.3f}", "-i", src, "-an",
            "-c:v", "libx264", "-crf", "8", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-vsync", "passthrough", avsrc])
        shift = s0

    # ---- 1. tracking ----
    track_json = a.track_json or os.path.join(work, "track.json")
    if not a.track_json:
        print("[prep] tracking ...", flush=True)
        t1 = time.time()
        gstart, gend = max(0.0, a.t_in - 0.6 - shift), a.t_out + 0.6 - shift
        anchors = [(a.subject_t - shift, a.subject_box)]
        for wp in [w for w in a.waypoints.split(";") if w.strip()]:
            wt, wb = wp.split(":", 1)
            assert len(wb.split(",")) == 4, "waypoint box must be x,y,w,h"
            anchors.append((float(wt) - shift, wb))
        anchors.sort(key=lambda z: z[0])
        parts = []
        for k, (ta_, bx_) in enumerate(anchors):
            s0 = gstart if k == 0 else 0.5 * (anchors[k - 1][0] + ta_)
            e0 = gend if k == len(anchors) - 1 else 0.5 * (ta_ + anchors[k + 1][0])
            pj = track_json if len(anchors) == 1 else os.path.join(work, f"track_{k}.json")
            sh([exe, "track", "--src", avsrc, "--start", f"{s0:.3f}", "--end", f"{e0:.3f}",
                "--t0", f"{ta_:.4f}", "--box", bx_, "--track-width", str(a.track_width), "--out", pj])
            parts.append((s0, e0, pj))
        if len(parts) > 1:
            merged = None
            for k, (s0, e0, pj) in enumerate(parts):
                tj = json.load(open(pj))
                fr = [f for f in tj["frames"] if (f["t"] >= s0 - 1e-6) and (f["t"] < e0 or k == len(parts) - 1)]
                if merged is None:
                    merged = tj; merged["frames"] = []
                merged["frames"] += fr
            merged["frames"].sort(key=lambda f: f["t"])
            json.dump(merged, open(track_json, "w"))
        print(f"[prep] tracking took {time.time() - t1:.1f}s", flush=True)
    tr = json.load(open(track_json))
    F = tr["frames"]
    tt = np.array([f["t"] for f in F]) + shift
    tx = np.array([f["x"] + f["w"] / 2 for f in F]); ty = np.array([f["y"] + f["h"] / 2 for f in F])
    tw_ = np.array([f["w"] for f in F]); th_ = np.array([f["h"] for f in F])
    tconf = np.array([f["conf"] for f in F])
    # outlier rejection (per source frame), light smoothing of the box size
    tx, ty, th_, tw_ = hampel(tx), hampel(ty), hampel(th_), hampel(tw_)

    # ---- 2. output timeline ----
    ts, rate = build_time_map(a.t_in, a.t_out, slow, a.ramp)
    N = len(ts)
    t_out_s = np.arange(N) / OUT_FPS
    print(f"[prep] output {N} frames = {N / OUT_FPS:.2f}s (source {a.t_out - a.t_in:.2f}s)", flush=True)

    def at(arr):
        return np.interp(ts, tt, arr)
    cx, cy, bw, bh = at(tx), at(ty), at(tw_), at(th_)
    sig = a.smooth * OUT_FPS
    # box for subject_track / matte selection: lightly smoothed
    bcx, bcy = gauss_smooth(cx, 0.06 * OUT_FPS), gauss_smooth(cy, 0.06 * OUT_FPS)
    bbw, bbh = gauss_smooth(bw, 0.10 * OUT_FPS), gauss_smooth(bh, 0.10 * OUT_FPS)

    # ---- 3. zoom path (output time) ----
    zb = max(1.0, a.zoom_base)
    z = np.full(N, zb)
    ev_out = None
    if a.event_t is not None:
        ev_out = float(np.interp(a.event_t, ts, t_out_s)) if ts[0] <= a.event_t <= ts[-1] else None
    if a.zoom_punch and ev_out is not None and a.zoom_punch > zb:
        lead = a.punch_lead / max(0.5, float(np.mean(rate[(ts > a.event_t - a.punch_lead) & (ts < a.event_t)] if np.any((ts > a.event_t - a.punch_lead) & (ts < a.event_t)) else 1.0)))
        # ramp in output seconds; if slow-mo is active the lead stretches with it
        up = smoothstep((t_out_s - (ev_out - lead)) / lead)
        hold_end = ev_out + a.punch_hold
        if a.punch_release > 0:
            dn = smoothstep((t_out_s - hold_end) / a.punch_release)
        else:
            dn = np.zeros(N)
        lz = np.log(zb) + (np.log(a.zoom_punch) - np.log(zb)) * np.clip(up - dn, 0, 1)
        z = np.exp(lz)
    z = np.exp(gauss_smooth(np.log(z), 0.06 * OUT_FPS))
    base_h = min(srcH, srcW * 16 / 9)
    crop_h = base_h / z
    crop_w = crop_h * 9 / 16

    # ---- 4. camera focus point (px) & smoothing ----
    box_h_px = bh * srcH
    closeness = np.clip((box_h_px / crop_h - 0.25) / 0.35, 0, 1)
    ay = 0.5 + (a.anchor_y - 0.5) * closeness
    fy_raw = cy * srcH * (1 - closeness) + ((cy - bh / 2) * srcH + 0.30 * box_h_px) * closeness
    fx = gauss_smooth(cx * srcW, sig)
    fy = gauss_smooth(fy_raw, sig)
    ay = gauss_smooth(ay, 0.25 * OUT_FPS)
    cxp = fx - crop_w / 2
    cyp = fy - crop_h * ay
    cxp = np.clip(cxp, 0, srcW - crop_w)
    cyp = np.clip(cyp, 0, srcH - crop_h)
    # clamping can create kinks: very light final smoothing (zero-phase)
    cxp = np.clip(gauss_smooth(cxp, 0.05 * OUT_FPS), 0, srcW - crop_w)
    cyp = np.clip(gauss_smooth(cyp, 0.05 * OUT_FPS), 0, srcH - crop_h)
    upscale = OUT_H / crop_h

    # subject box in OUTPUT frame
    sx0 = ((bcx - bbw / 2) * srcW - cxp) / crop_w
    sx1 = ((bcx + bbw / 2) * srcW - cxp) / crop_w
    sy0 = ((bcy - bbh / 2) * srcH - cyp) / crop_h
    sy1 = ((bcy + bbh / 2) * srcH - cyp) / crop_h
    sx0c, sx1c, sy0c, sy1c = [np.clip(v, 0, 1) for v in (sx0, sx1, sy0, sy1)]

    # ---- 5. slow-mo frame source ----
    method = a.slowmo_method
    interp = None
    need_interp = slow is not None and srcFPS < 49.0
    if method == "auto":
        method = ("vt" if need_interp else "real") if slow else "nearest"
    if method == "real":
        method = "nearest" if srcFPS >= 49 else "vt"
    mode = {"nearest": "nearest", "interp": "nearest", "blend": "blend", "vt": "vt"}[method]
    if a.fps_conv == "vt" and srcFPS < 49.0 and abs(srcFPS - OUT_FPS) > 0.05:
        mode = "vt"
    if slow and method == "interp":
        ta, tb, r = slow
        pad = 0.3
        st = 0.0 if shift else info["start"]
        w0 = max(a.t_in, ta - pad)
        w0 = st + round((w0 - st) * srcFPS) / srcFPS          # snap to a source frame
        w1 = min(a.t_out, tb + pad)
        target = int(math.ceil(OUT_FPS / r / 5.0) * 5)          # interpolated fps (>= 30 / rate)
        ipath = os.path.join(work, "interp.mp4")
        # crop the interpolation window to the union of the crop windows (+margin): minterpolate is slow at 4K
        sel = (ts >= ta - 1e-6) & (ts <= tb + 1e-6)
        mg = 24
        ux0 = max(0, int(math.floor(cxp[sel].min())) - mg) & ~1
        uy0 = max(0, int(math.floor(cyp[sel].min())) - mg) & ~1
        ux1 = min(srcW, int(math.ceil((cxp[sel] + crop_w[sel]).max())) + mg)
        uy1 = min(srcH, int(math.ceil((cyp[sel] + crop_h[sel]).max())) + mg)
        uw, uh = (ux1 - ux0) & ~1, (uy1 - uy0) & ~1
        print(f"[prep] slow-mo: minterpolate {srcFPS:g} -> {target} fps on {w1 - w0:.2f}s, region {uw}x{uh}@{ux0},{uy0} ...", flush=True)
        t1 = time.time()
        sh(["ffmpeg", "-v", "error", "-y", "-ss", f"{w0 - shift - 0.5 / srcFPS:.4f}", "-t", f"{w1 - w0 + 1.0 / srcFPS:.4f}", "-i", avsrc, "-an",
            "-vf", f"crop={uw}:{uh}:{ux0}:{uy0},minterpolate=fps={target}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none",
            "-c:v", "libx264", "-crf", "9", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-bf", "0", ipath])
        print(f"[prep] minterpolate took {time.time() - t1:.1f}s", flush=True)
        interp = dict(file=ipath, t0=w0 - shift, tStart=ta - 1e-6 - shift, tEnd=tb + 1e-6 - shift,
                      cropX=ux0, cropY=uy0, cropW=uw, cropH=uh)

    # ---- 6. plan ----
    blur_on = a.blur > 0
    vign = a.vignette if a.vignette is not None else (0.22 if a.grade == "subtle" else 0.0)
    grain = a.grain if a.grain is not None else (0.018 if a.grade == "subtle" else 0.0)
    plan = dict(src=avsrc, srcW=srcW, srcH=srcH, outW=OUT_W, outH=OUT_H, blur=a.blur, grade=(a.grade == "subtle"),
                vignette=vign, grain=grain, mode=mode, matteLag=0.3,
                frames=[dict(ts=float(ts[k] - shift), x=float(cxp[k]), y=float(cyp[k]), w=float(crop_w[k]), h=float(crop_h[k]),
                             bx=float(sx0c[k]), by=float(sy0c[k]), bw=float(max(0.001, sx1c[k] - sx0c[k])), bh=float(max(0.001, sy1c[k] - sy0c[k])))
                        for k in range(N)])
    if a.blur_mode == "mask":
        plan["maskLo"], plan["maskHi"] = 0.0, 0.001
    elif a.blur_mode == "ellipse":
        plan["maskLo"], plan["maskHi"] = 9.0, 10.0
    if interp:
        plan["interp"] = interp
    if a.png_dir:
        os.makedirs(a.png_dir, exist_ok=True)
        plan["pngDir"] = a.png_dir; plan["pngStride"] = a.png_stride
    plan_path = os.path.join(work, "plan.json")
    json.dump(plan, open(plan_path, "w"))

    # ---- 7. render + encode ----
    t1 = time.time()
    if a.png_dir:
        sh([exe, "render", "--plan", plan_path])
    else:
        tmp_out = out_file + ".part.mp4"
        sw = subprocess.Popen([exe, "render", "--plan", plan_path], stdout=subprocess.PIPE)
        ff = subprocess.Popen(
            ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{OUT_W}x{OUT_H}", "-r", str(OUT_FPS), "-i", "-",
             "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p",
             "-c:v", "libx264", "-preset", "slow", "-crf", str(a.crf), "-pix_fmt", "yuv420p", "-profile:v", "high",
             "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
             "-r", str(OUT_FPS), "-movflags", "+faststart", "-an", "-f", "mp4", tmp_out], stdin=sw.stdout)
        sw.stdout.close()
        ff.wait(); sw.wait()
        if sw.returncode != 0 or ff.returncode != 0:
            raise SystemExit(f"render failed (swift {sw.returncode}, ffmpeg {ff.returncode})")
        os.replace(tmp_out, out_file)
    render_s = time.time() - t1

    # ---- 8. sidecar ----
    events = []
    def add_ev(t_src, kind):
        if ts[0] <= t_src <= ts[-1] + 1.0 / srcFPS:
            events.append(dict(t=round(float(np.interp(t_src, ts, t_out_s)), 3), kind=kind))
    if a.event_t is not None:
        add_ev(a.event_t, a.event_kind)
    for part in [p for p in a.extra_events.split(",") if p.strip()]:
        t_s, k = part.split(":"); add_ev(float(t_s), k)
    nodes = [(a.t_in, 1.0)]
    if slow:
        ta, tb, r = slow; rr = min(a.ramp, (tb - ta) / 2)
        nodes += [(ta, 1.0), (ta + rr, r), (tb - rr, r), (tb, 1.0)]
    nodes.append((a.t_out, 1.0))
    speed_map = []
    for t_src, rt in nodes:
        t_o = float(np.interp(t_src, ts, t_out_s)) if t_src <= ts[-1] else float(N / OUT_FPS)
        if speed_map and abs(speed_map[-1][0] - t_o) < 1e-3 and speed_map[-1][1] == rt:
            continue
        speed_map.append([round(t_o, 3), round(rt, 3)])
    track_out = [dict(t=round(k / OUT_FPS, 4), cx=round(float((sx0[k] + sx1[k]) / 2), 4), cy=round(float((sy0[k] + sy1[k]) / 2), 4),
                      w=round(float(sx1[k] - sx0[k]), 4), h=round(float(sy1[k] - sy0[k]), 4)) for k in range(N)]
    # tracker quality
    inwin = (tt >= a.t_in - 0.01) & (tt <= a.t_out + 0.01)
    srcs = [f["src"] for f, m in zip(F, inwin) if m]
    side = dict(
        src_url=a.src_url, src_file=src, src_in=a.t_in, src_out=a.t_out, src_fps=srcFPS, src_res=[srcW, srcH],
        speed_map=speed_map, subject_track=track_out, events=events,
        notes=(a.notes + " " if a.notes else "") + (f"upscaled x{float(upscale.mean()):.2f} (max x{float(upscale.max()):.2f}) from {srcW}x{srcH} source; " if upscale.max() > 1.0 else "downscaled from source; ")
              + f"slow-mo method: {method if slow else 'none'}; blur {a.blur}",
        prep=dict(tool="prep_clip.py", out_size=[OUT_W, OUT_H], out_fps=OUT_FPS, frames=N, duration=round(N / OUT_FPS, 3),
                  zoom_base=zb, zoom_punch=a.zoom_punch, event_t_src=a.event_t, subject_t=a.subject_t, subject_box=box,
                  upscale_mean=round(float(upscale.mean()), 3), upscale_max=round(float(upscale.max()), 3), upscale_min=round(float(upscale.min()), 3),
                  crop_px_h=[round(float(crop_h.min()), 1), round(float(crop_h.max()), 1)],
                  tracker=dict(frames=len(srcs), hold_frac=round(srcs.count("hold") / max(1, len(srcs)), 3),
                               det_frac=round(srcs.count("det") / max(1, len(srcs)), 3), mean_conf=round(float(tconf[inwin].mean()) if inwin.any() else 0, 3)),
                  blur=a.blur, blur_mode=a.blur_mode, grade=a.grade, smooth_s=a.smooth, slowmo=a.slowmo, slowmo_method=method if slow else None,
                  render_seconds=round(render_s, 1), total_seconds=round(time.time() - T0, 1),
                  sec_per_out_sec=round((time.time() - T0) / (N / OUT_FPS), 2)))
    json.dump(side, open(side_path, "w"), indent=1)
    if not a.keep and not a.png_dir:
        shutil.rmtree(work, ignore_errors=True)
    print(f"[prep] done: {out_file}  ({N / OUT_FPS:.2f}s, {time.time() - T0:.1f}s total, {(time.time() - T0) / (N / OUT_FPS):.1f} s/out-s, upscale x{upscale.mean():.2f})")


if __name__ == "__main__":
    main()
