#!/usr/bin/env python3
"""v9 assembler: full-comic Short. python3 v9/assemble.py NNN ... [--draft]
Picture: every shot's 24 fps frames in plan order (hard cuts on music beats) + end card + burned captions + cover on the first 3 frames.
Audio: Kokoro voice, plan music track (ducked), football sound effects at plan times only (nothing on cuts as such), -14.5 LUFS.
--draft: placeholder cards where art is missing (timing/audio test only; output goes to v9/draft)."""
import json, os, re, shutil, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, f"{H}/v2/tools")
import captions as CAP
sys.path.insert(0, f"{H}/v9"); import brand as BR
VO = 0.1; FPS = 24; P = json.load(open(f"{H}/v9/plan.json"))
GAIN = {"whistle_short": 0.35, "whistle_full_time": 0.35, "ball_kick": 0.55, "net_swish": 0.5, "post_hit": 0.45, "crowd_roar": 0.3, "crowd_groan": 0.55, "crowd_chant": 0.2, "applause": 0.25, "boot_steps_tunnel": 0.45}
LEN = {"crowd_roar": 2.2, "crowd_groan": 2.0, "crowd_chant": 2.4, "applause": 2.0, "boot_steps_tunnel": 1.6}
def run(c, log):
    r = subprocess.run(c, capture_output=True, text=True)
    if r.returncode: open(log, "w").write(r.stderr); raise SystemExit(f"ffmpeg failed, see {log}\n{r.stderr[-800:]}")
def build(n, draft):
    p = P[n]; W = f"{H}/v9/work/{n}"; os.makedirs(W, exist_ok=True); total = round(p["total"] * 30) / 30; endc = round(p["endcard_start"] * FPS) / FPS
    lst = []; missing = []
    for s in p["scenes"]:
        for sh in s["shots"]:
            d = f"{H}/v9/art/{n}/{sh['id']}"; fr = [f"{d}/f{i:04d}.png" for i in range(1, sh["frames"] + 1)]
            if not all(map(os.path.exists, fr)):
                missing.append(sh["id"])
                if not draft: continue
                ph = f"{W}/ph_{sh['id']}.png"; im = Image.new("RGB", (1080, 1920), ((s["s"] * 47) % 200, 90, (sh["k"] * 61) % 200)); g = ImageDraw.Draw(im)
                f = ImageFont.truetype(CAP.FONT, 120); g.text((90, 700), f"{n} {sh['id']}\nPLACEHOLDER\n{sh['framing']}", font=f, fill="white"); im.save(ph); fr = [ph] * sh["frames"]
            lst += fr
    if missing and not draft: raise SystemExit(f"{n}: art missing for {missing}")
    cl = f"{W}/frames.txt"; open(cl, "w").write("".join(f"file '{x}'\nduration {1 / FPS:.8f}\n" for x in lst))
    open(cl, "a").write(f"file '{lst[-1]}'\n")   # concat demuxer ignores the last duration; -t below trims
    comic = f"{W}/comic.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", cl, "-vf", f"fps=30,scale=1080:1920:flags=lanczos,format=yuv420p,setsar=1", "-t", f"{endc:.4f}", "-c:v", "libx264", "-crf", "15", "-preset", "veryfast", comic], f"{W}/comic.log")
    od = total - endc; nfr = int((od + 0.2) * 30) + 2; outro = f"{W}/outro.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", f"{H}/v8/brand/outro_v8.png", "-vf", f"zoompan=z='1+0.07*on/{nfr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={nfr}:s=1080x1920:fps=30,format=yuv420p,setsar=1", "-frames:v", str(nfr), "-c:v", "libx264", "-crf", "15", "-preset", "veryfast", outro], f"{W}/outro.log")
    V = json.load(open(f"{H}/v9/voice/{n}.json")); shutil.rmtree(f"{W}/cap", ignore_errors=True); cap, ncap = CAP.caption_track(V["words"], VO, round(endc + 0.4, 3), f"{W}/cap")
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", comic, "-i", outro, "-f", "concat", "-safe", "0", "-i", cap]
    fc = ["[0:v][1:v]concat=n=2:v=1:a=0[bs]", "[2:v]fps=30,format=rgba[cp]", f"[bs][cp]overlay=x=0:y={CAP.CAP_Y}:eof_action=pass:repeatlast=0[cc]"]; idx = 3; cur = "cc"
    # brand frame + logo for the whole story, hook -> post-hook -> question/CTA text; all start after the 3 cover frames
    BL = BR.layers(n, f"{W}/brand"); ov = [("frame", 0.1, endc), ("hook", 0.1, 2.6), ("post", 2.6, 5.4), ("question", endc - 3.5, endc)]
    for key, a, b in ov:
        if key not in BL: continue
        cmd += ["-loop", "1", "-framerate", "30", "-t", f"{total:.3f}", "-i", BL[key]]
        y = "0" if key == "frame" else f"'if(lt(t,{a + 0.18:.3f}),-60*(1-(t-{a:.3f})/0.18),0)'"
        fc += [f"[{idx}:v]format=rgba[b{idx}]", f"[{cur}][b{idx}]overlay=x=0:y={y}:enable='gte(t,{a:.3f})*lt(t,{b:.3f})':eof_action=pass[o{idx}]"]; cur = f"o{idx}"; idx += 1
    cover = f"{H}/v9/art/{n}/cover.png"
    if os.path.exists(cover):
        cmd += ["-loop", "1", "-framerate", "30", "-t", "0.5", "-i", cover]
        fc += [f"[{idx}:v]scale=1080:1920,format=yuv420p,setsar=1[cv]", f"[{cur}][cv]overlay=enable='lt(n,3)':eof_action=pass:repeatlast=0[cvo]"]; cur = "cvo"; idx += 1
    fc.append(f"[{cur}]format=yuv420p[vout]")
    AF = "aformat=sample_fmts=fltp:sample_rates=44100:channel_layouts=stereo"
    cmd += ["-i", f"{H}/v9/voice/{n}.wav"]; vi = idx; idx += 1
    cmd += ["-ss", f"{p['music_ss']:.3f}", "-i", f"{H}/v8/music/{p['track']}.mp3"]; mi = idx; idx += 1
    A = [f"[{vi}:a]{AF},adelay={int(VO * 1000)}|{int(VO * 1000)},asplit=2[va][vsc]",
         f"[{mi}:a]{AF},loudnorm=I=-17.5:TP=-2:LRA=7,{AF},atrim=0:{total:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.05,afade=t=out:st={total - 0.8:.3f}:d=0.8[m0]",
         "[m0][vsc]sidechaincompress=threshold=0.02:ratio=5:attack=10:release=220:makeup=1[ma]"]
    mix = ["[va]", "[ma]"]; sfx = [x for s in p["scenes"] for x in s["sfx"]]
    for i, x in enumerate(sfx):
        cmd += ["-i", f"{H}/v9/sfx/{x['name']}.mp3"]; L = LEN.get(x["name"], 1.4)
        A.append(f"[{idx}:a]{AF},atrim=0:{L},afade=t=in:d=0.03,afade=t=out:st={L - 0.4:.2f}:d=0.4,volume={GAIN[x['name']]},adelay={int(x['t'] * 1000)}|{int(x['t'] * 1000)}[x{i}]"); mix.append(f"[x{i}]"); idx += 1
    A.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=longest,atrim=0:{total:.3f},apad=whole_dur={total:.3f},alimiter=limit=0.8:level=disabled,loudnorm=I=-14.5:TP=-2:LRA=9,aresample=44100[aout]")
    slug = re.sub(r"[^a-z0-9]+", "_", p["title"].lower())[:36].strip("_"); outd = f"{H}/v9/{'draft' if draft else 'stage'}"; os.makedirs(outd, exist_ok=True); dst = f"{outd}/{n}_{slug}.mp4"
    cmd += ["-filter_complex", ";".join(fc + A), "-map", "[vout]", "-map", "[aout]", "-t", f"{total:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-maxrate", "4M", "-bufsize", "8M", "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", "30", "-g", "60", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-movflags", "+faststart", dst]
    run(cmd, f"{W}/final.log"); print("built", n, dst, f"{total:.2f}s shots_missing={len(missing)} sfx={len(sfx)} captions={ncap} cover={os.path.exists(cover)} brand={sorted(BL)}", flush=True)
if __name__ == "__main__":
    for n in [x for x in sys.argv[1:] if x.isdigit()]: build(n, "--draft" in sys.argv)
