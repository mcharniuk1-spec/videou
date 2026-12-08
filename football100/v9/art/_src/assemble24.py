#!/usr/bin/env python3
"""V9 delivery assembler, constant 24 fps. python3 v9/art/_src/assemble24.py [master|short|all] [NNN ...]
Picture = existing shot PNGs only (never modified). Output = 3 cover frames + animation + About Football end card.
Master keeps every planned PNG once, in order. Short keeps whole narration scenes; six-frame transition halves are
trimmed (hard cut) only at joins the original never had, and only where narration still fits."""
import csv, json, math, os, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

H = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(H / "v2/tools"), str(H / "v9")]
import captions as CAP, brand as BR
from assemble import GAIN, LEN

FPS, INTRO, VO = 24, 3, 0.1
ORDER = "079 097 091 096 010 021 028 059 061 067 069 070 072 074".split()
SHORT = {"079": [1, 2, 3, 5, 7], "097": [1, 3, 4, 6, 7], "091": [1, 4, 5, 6], "096": [1, 3, 5, 6], "010": [1, 5, 6, 7],
         "021": [1, 5, 6, 7], "028": [1, 2, 4, 7], "059": [1, 2, 5, 6], "061": [1, 3, 4, 7], "067": [1, 2, 4, 7],
         "069": [1, 2, 5, 7], "070": [1, 3, 5, 7], "072": [1, 4, 5, 6], "074": [1, 4, 5, 6]}
DROP_WORDS = {("010", 5): 1}          # leading connective that needs a removed scene ("Next,")
QUESTION_ENDS_AT = {"010": "s7k3", "074": "s6k3"}
P = json.load(open(H / "v9/plan.json"))
OUT = H / "v9/art/exports"
AF = "aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=stereo"
COL = "scale=1080:1920:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1,fps=24"


def run(cmd, log):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        Path(log).write_text(r.stderr)
        raise RuntimeError(f"ffmpeg failed ({log}): {r.stderr[-900:]}")


def art(n, shot, f):
    """patched frame (v9/art/_src/patch) when a lettering fix exists, else the original PNG."""
    p = H / f"v9/art/_src/patch/{n}/{shot}/f{f:04d}.png"
    return p if p.exists() else H / f"v9/art/{n}/{shot}/f{f:04d}.png"


def slug(n):
    return re.sub(r"[^a-z0-9]+", "_", P[n]["title"].lower())[:36].strip("_")


def scene_info(n):
    V = json.load(open(H / f"v9/voice/{n}.json"))
    out, pos = [], 0
    for i, s in enumerate(P[n]["scenes"]):
        frames = sum(x["frames"] for x in s["shots"])
        assert abs(pos / FPS - s["start"]) < 0.06, (n, s["s"], pos / FPS, s["start"])
        words = [w for w in V["words"] if w["line"] == i]
        out.append(dict(s=s["s"], i=i, start=pos, frames=frames, shots=s["shots"], sfx=s["sfx"], words=words,
                        v0=V["line_starts"][i], v1=V["line_ends"][i]))
        pos += frames
    return V, out, pos


def timeline_master(n):
    V, sc, N = scene_info(n)
    p = P[n]
    E = round(p["total"] * FPS) - N
    shots, audio, words, sfx = [], [], [], []
    for s in sc:
        at = s["start"]
        for sh in s["shots"]:
            shots.append(dict(shot=sh["id"], src_first=1, src_last=sh["frames"], out_first=INTRO + at))
            at += sh["frames"]
        sfx += [dict(name=x["name"], t=x["t"] + INTRO / FPS) for x in s["sfx"]]
    shift = INTRO / FPS + VO
    audio.append(dict(src0=0.0, src1=V["dur"], out=shift))
    words = [dict(w, s=w["s"] + shift, e=w["e"] + shift) for w in V["words"]]
    return dict(shots=shots, audio=audio, words=words, sfx=sfx, anim=N, end=E, joins=[])


def timeline_short(n):
    V, sc, _ = scene_info(n)
    p, keep = P[n], [x - 1 for x in SHORT[n]]
    beat = p["beat_period_s"] * FPS
    trims = {i: [0, 0] for i in keep}
    drop = {i: DROP_WORDS.get((n, i + 1), 0) for i in keep}
    pos, joins = 0, []
    # new joins: remove both foreign six-frame transition halves (hard cut), landing as near a beat as possible
    for k, i in enumerate(keep):
        if k + 1 < len(keep) and keep[k + 1] != i + 1:
            j = keep[k + 1]
            best = min(((abs(b - round(b / beat) * beat), t + h, t, h) for t in range(6, 11) for h in range(6, 9)
                        for b in [pos + sc[i]["frames"] - trims[i][0] - t]))
            trims[i][1], trims[j][0] = best[2], best[3]
            joins.append(dict(after_scene=i + 1, next_scene=j + 1, trim_tail=best[2], trim_head=best[3], type="hard cut"))
        pos += sc[i]["frames"] - sum(trims[i])
    shots, audio, words, sfx, at, spoken = [], [], [], [], 0, 0.0

    def say(i, first, last, want, scene_words):
        nonlocal spoken
        start = max(want, spoken + 0.04)      # narration may cross a picture cut, never another line
        audio.append(dict(scene=i + 1, src0=round(max(0, first - 0.02), 3), src1=round(last, 3), out=round(start - 0.02, 3), lag_s=round(start - want, 3)))
        words.extend(dict(w, s=start + w["s"] - first, e=start + w["e"] - first) for w in scene_words)
        spoken = start + (min(last, V["dur"]) - first)

    for i in keep:
        s, (h, t) = sc[i], trims[i]
        lo, hi, local = h, s["frames"] - t, 0
        for sh in s["shots"]:
            a, b = max(lo, local), min(hi, local + sh["frames"])
            if b > a:
                shots.append(dict(shot=sh["id"], src_first=a - local + 1, src_last=b - local, out_first=INTRO + at + a - lo))
            local += sh["frames"]
        base = (INTRO + at) / FPS
        first = s["words"][drop[i]]["s"] if drop[i] else s["v0"]
        lead = first + VO - s["start"] / FPS
        off = max(1 / FPS if (h or drop[i]) else lead, lead - h / FPS)
        say(i, first, s["v1"] + 0.03, base + off, s["words"][drop[i]:])
        for x in s["sfx"]:
            rel = x["t"] - s["start"] / FPS - h / FPS
            if rel < (hi - lo) / FPS - 0.2:
                sfx.append(dict(name=x["name"], t=round(base + max(0.0, rel), 3)))
        at += hi - lo
    # CTA line over the end card
    cta0, cta1 = V["line_starts"][7], V["line_ends"][7]
    card = (INTRO + at) / FPS
    start = max(card + 0.2, spoken + 0.1)
    E = math.ceil((start - card + cta1 - cta0 + 0.4) * FPS)
    say(7, cta0, V["dur"], start, [w for w in V["words"] if w["line"] == 7])
    for j in joins:
        cut = next(x for x in shots if x["shot"].startswith(f"s{j['next_scene']}k"))["out_first"] - INTRO
        j["output_frame"] = cut + INTRO
        j["offset_to_beat_frames"] = round(cut - round(cut / beat) * beat, 1)
    total = INTRO + at + E
    assert 240 <= total <= 720, (n, total)
    return dict(shots=shots, audio=audio, words=words, sfx=sfx, anim=at, end=E, joins=joins)


def build(n, kind):
    p = P[n]
    T = timeline_master(n) if kind == "master" else timeline_short(n)
    N, E = T["anim"], T["end"]
    total, endc = INTRO + N + E, INTRO + N
    W = H / f"v9/art/_src/work24/{n}_{kind}"
    shutil.rmtree(W, ignore_errors=True)
    (W / "seq").mkdir(parents=True)
    (W / "cap").mkdir()
    srcs = []
    for x in T["shots"]:
        for f in range(x["src_first"], x["src_last"] + 1):
            src = art(n, x["shot"], f)
            assert src.exists(), src
            srcs.append(src)
    assert len(srcs) == N
    for i, src in enumerate(srcs):
        os.symlink(src, W / f"seq/{i:05d}.png")
    # captions: one sprite per output frame
    cl, ncap = CAP.caption_track(T["words"], 0.0, round(total / FPS, 4), str(W / "sprites"))
    segs, t, cur = [], 0.0, None
    for line in open(cl):
        if line.startswith("file "):
            cur = line.split("'")[1]
        elif line.startswith("duration"):
            d = float(line.split()[1])
            segs.append((t, t + d, cur))
            t += d
    k = 0
    for i in range(total):
        c = (i + 0.5) / FPS
        while k < len(segs) - 1 and c >= segs[k][1]:
            k += 1
        os.symlink(segs[k][2] if i >= INTRO and c < segs[k][1] else f"{W}/sprites/blank.png", W / f"cap/{i:05d}.png")
    layers = BR.layers(n, str(W / "brand"))
    cover = H / f"v9/art/{n}/cover.png"
    cmd = ["ffmpeg", "-v", "error", "-y",
           "-loop", "1", "-framerate", "24", "-i", str(cover),
           "-framerate", "24", "-i", str(W / "seq/%05d.png"),
           "-i", str(H / "v8/brand/outro_v8.png"),
           "-framerate", "24", "-i", str(W / "cap/%05d.png")]
    fc = [f"[0:v]{COL},trim=end_frame={INTRO},setpts=PTS-STARTPTS[a]",
          f"[1:v]{COL},setpts=PTS-STARTPTS[b]",
          f"[2:v]zoompan=z='1+0.07*on/{E}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={E + 3}:s=1080x1920:fps=24,{COL},trim=end_frame={E},setpts=PTS-STARTPTS[c]",
          "[a][b][c]concat=n=3:v=1:a=0[base]"]
    cur, idx = "base", 4
    sec = lambda f: f / FPS
    # a lettered label in the art sits where the question card goes: end the card before that shot
    qend = next((x["out_first"] for x in T["shots"] if x["shot"] == QUESTION_ENDS_AT.get(n)), endc)
    windows = [("frame", INTRO, endc), ("hook", INTRO, INTRO + 60), ("post", INTRO + 60, INTRO + 127), ("question", qend - 84 if qend == endc else qend - 60, qend)]
    for key, a, b in windows:
        cmd += ["-loop", "1", "-framerate", "24", "-t", f"{sec(total) + 1:.3f}", "-i", layers[key]]
        y = "0" if key == "frame" else f"'if(lt(t,{sec(a) + 0.18:.4f}),-60*(1-(t-{sec(a):.4f})/0.18),0)'"
        fc.append(f"[{idx}:v]format=rgba[l{idx}]")
        fc.append(f"[{cur}][l{idx}]overlay=x=0:y={y}:enable='between(n,{a},{b - 1})':eof_action=pass[o{idx}]")
        cur = f"o{idx}"
        idx += 1
    fc.append("[3:v]format=rgba[cp]")
    fc.append(f"[{cur}][cp]overlay=x=0:y={CAP.CAP_Y}:eof_action=pass[cc]")
    fc.append("[cc]format=yuv420p[vout]")
    # audio
    voice, mix = [], []
    for k, a in enumerate(T["audio"]):
        cmd += ["-i", str(H / f"v9/voice/{n}.wav")]
        ms = max(0, round(a["out"] * 1000))
        fc.append(f"[{idx}:a]atrim={max(0, a['src0']):.3f}:{a['src1']:.3f},asetpts=PTS-STARTPTS,{AF},adelay={ms}|{ms}[v{k}]")
        voice.append(f"[v{k}]")
        idx += 1
    joined = "".join(voice) + (f"amix=inputs={len(voice)}:normalize=0:duration=longest," if len(voice) > 1 else "")
    fc.append(f"{joined}{AF},asplit=2[va][vsc]")
    dur = total / FPS
    cmd += ["-ss", f"{p['music_ss'] - INTRO / FPS:.4f}", "-i", str(H / f"v8/music/{p['track']}.mp3")]
    fc.append(f"[{idx}:a]{AF},loudnorm=I=-17.5:TP=-2:LRA=7,{AF},atrim=0:{dur:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.05,afade=t=out:st={dur - 0.8:.3f}:d=0.8[m0]")
    idx += 1
    fc.append("[m0][vsc]sidechaincompress=threshold=0.02:ratio=5:attack=10:release=220:makeup=1[ma]")
    mix = ["[va]", "[ma]"]
    for k, x in enumerate(T["sfx"]):
        cmd += ["-i", str(H / f"v9/sfx/{x['name']}.mp3")]
        L, ms = LEN.get(x["name"], 1.4), round(x["t"] * 1000)
        fc.append(f"[{idx}:a]{AF},atrim=0:{L},afade=t=in:d=0.03,afade=t=out:st={L - 0.4:.2f}:d=0.4,volume={GAIN[x['name']]},adelay={ms}|{ms}[x{k}]")
        mix.append(f"[x{k}]")
        idx += 1
    fc.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=longest,atrim=0:{dur:.4f},apad=whole_dur={dur:.4f},alimiter=limit=0.8:level=disabled,loudnorm=I=-14.5:TP=-2:LRA=9,aresample=44100,atrim=0:{dur:.4f}[aout]")
    (OUT / kind).mkdir(parents=True, exist_ok=True)
    dst = OUT / kind / f"{n}_{slug(n)}_{kind}.mp4"
    cmd += ["-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "[aout]", "-frames:v", str(total), "-t", f"{dur:.6f}",
            "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-maxrate", "8M", "-bufsize", "16M", "-profile:v", "high",
            "-pix_fmt", "yuv420p", "-r", "24", "-fps_mode", "cfr", "-g", "48",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
            "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2", "-movflags", "+faststart", str(dst)]
    run(cmd, W / "ffmpeg.log")
    (OUT / "edl").mkdir(exist_ok=True)
    (OUT / "thumb").mkdir(exist_ok=True)
    shutil.copy(cover, OUT / "thumb" / f"{n}_cover.png")
    patched = sorted({x.parent.name for x in srcs if "_src/patch" in str(x)})
    edl = dict(patched_shots=patched, video=n, kind=kind, file=str(dst.relative_to(H)), fps=FPS, intro_cover_frames=INTRO, animation_frames=N,
               endcard_frames=E, total_frames=total, duration_s=round(total / FPS, 4), scenes=SHORT[n] if kind == "short" else list(range(1, 8)),
               shots=T["shots"], joins=T["joins"], voice_edits=T["audio"], sfx=T["sfx"], music=dict(track=p["track"], source_start_s=round(p["music_ss"] - INTRO / FPS, 4)),
               captions=[dict(w=w["w"], s=round(w["s"], 3), e=round(w["e"], 3), line=w["line"]) for w in T["words"]])
    json.dump(edl, open(OUT / "edl" / f"{n}_{kind}.json", "w"), indent=1)
    with open(OUT / "edl" / f"{n}_{kind}.csv", "w", newline="") as f:
        c = csv.DictWriter(f, ["shot", "src_first", "src_last", "out_first"])
        c.writeheader()
        c.writerows(T["shots"])
    shutil.rmtree(W / "seq")
    shutil.rmtree(W / "cap")
    print(f"built {n} {kind}: anim={N} end={E} total={total} ({total / FPS:.2f}s) sfx={len(T['sfx'])} captions={ncap}", flush=True)


if __name__ == "__main__":
    args = sys.argv[1:]
    kinds = ["master", "short"] if not args or args[0] == "all" else [args[0]]
    ids = args[1:] or ORDER
    jobs = [(n, k) for k in kinds for n in ids]
    failed = []

    def one(j):
        try:
            build(*j)
        except Exception as e:  # keep other videos going, report at the end
            failed.append((j, repr(e)[:700]))
            print("FAILED", j, repr(e)[:700], flush=True)

    with ThreadPoolExecutor(max_workers=3) as ex:
        list(ex.map(one, jobs))
    print("DONE", len(jobs) - len(failed), "ok,", len(failed), "failed")
    sys.exit(1 if failed else 0)
