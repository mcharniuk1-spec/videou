#!/usr/bin/env python3
"""Reels-style edit of a V9 master. python3 v9/art/_src/reels.py NNN [...]
Slows narration by F. Real footage is the main full-screen picture (own captions); the cartoon master appears only as short
b-roll between plot points, at the CTA and end card. Slide in, punch zoom, flash;
adds a CC0 phonk bed (video_build/music, see sources.json) ducked under the voice plus synthesized whooshes/impacts.
Writes exports/reels/NNN.mp4 and exports/upload_full/NNN.mp4. Does not touch the master."""
import json, subprocess, sys, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ART = Path(__file__).resolve().parents[1]; H = ART.parents[1]; MUSIC = H.parent / "video_build/music/phonk_song.mp3"
F, FPS, W, HT, SR = 1.18, 24, 1080, 1920, 44100
TOP, CH, FGH = 0, 1920, 1290             # full-screen footage; sharp picture max height
BIG = "/System/Library/Fonts/Supplemental/Arial Black.ttf"
FONT = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
CUTS = {   # line -> [(source, start, end)] ; a range is time-mapped onto its slot (slow motion allowed)
 "028": {1: [("c4",1.2,3.2),("c0",2.2,4.9)], 2: [("c2",10.4,12.6),("c2",6.4,8.2)], 3: [("c2",.5,3.2),("c2",3.6,6.0),("c2",7.8,10.2)],
         4: [("c4",4.4,6.8),("c4",8.8,11.0),("c1",1.6,4.2)], 5: [("w02",0,0)], 6: [("w01",0,0)], 7: [("c0",.3,2.0),("c4",1.2,3.2),("c1",0,1.8)]},
 "059": {1: [("c1",4.0,6.8),("c1",10.4,13.8)], 2: [("c2",4.0,7.0),("c1",0,1.8),("c2",8.0,11.0)], 3: [("c0",2.4,6.0)],
         4: [("c1",8.8,11.4),("c4",1.0,5.0)], 5: [("c3",9.4,13.6)], 6: [("c2",0,3.2),("c3",11.0,13.8)], 7: [("c4",6.0,10.0),("c1",11.4,13.9)]},
 "010": {1: [("c1",6.4,9.0),("c3",12.4,13.9)], 2: [("w04",0,0)], 3: [("c1",8.4,11.4),("c0",.3,5.0)], 4: [("c2",1.4,4.4),("c3",7.6,11.0)],
         5: [("c4",1.0,4.0),("c4",6.2,8.6)], 6: [("w03",0,0)], 7: [("c1",12.4,13.9),("c3",12.4,13.9)]},
 "091": {},   # no verified footage of the player: new pace and sound only
}


def ff(*a, **k):
    return subprocess.run(["ffmpeg", "-v", "error", *map(str, a)], check=True, capture_output=True, **k).stdout


def audio(path, *flt):
    af = ["-af", ",".join(flt)] if flt else []
    return np.frombuffer(ff("-i", path, *af, "-f", "f32le", "-ac", "2", "-ar", SR, "-"), np.float32).reshape(-1, 2).copy()


def whoosh(d=.32):
    n = int(d * SR); t = np.linspace(0, 1, n); x = np.random.default_rng(1).standard_normal(n)
    y = np.empty(n); s = 0.0
    for i in range(n):                       # rising one-pole low-pass sweep
        a = .02 + .5 * t[i] ** 2; s += a * (x[i] - s); y[i] = s
    y *= np.sin(np.pi * t) ** 2; return (y / np.abs(y).max() * .35)[:, None].repeat(2, 1)


def boom(d=.45):
    t = np.arange(int(d * SR)) / SR; y = np.sin(2 * np.pi * (95 * t - 70 * t * t)) * np.exp(-t * 9)
    return (y * .45)[:, None].repeat(2, 1)


def put(mix, x, at):
    i = max(0, int(at * SR)); j = min(len(mix), i + len(x)); mix[i:j] += x[:j - i]


def load_cut(n, key, a, b, frames, dl):
    if key[0] == "w":
        m = dl[(n, key)]; im = Image.open(ART / "inserts" / m["file"]).convert("RGB")
        return [im] * frames, f"Photo: {m['author']} / {m['license']}"
    speed = (b - a) / (frames / FPS)
    sh = 912                                 # 1080x730 band scaled by 1.25
    raw = ff("-ss", a, "-t", b - a + .2, "-i", H / f"footage/{n}/{key}.mp4", "-vf",
             f"crop=1080:730:0:595,setpts=(PTS-STARTPTS)/{speed:.5f},fps={FPS},scale=1350:{sh},crop=1080:{sh}",
             "-frames:v", frames, "-f", "rawvideo", "-pix_fmt", "rgb24", "-")
    k = len(raw) // (1080 * sh * 3)
    ims = [Image.frombytes("RGB", (1080, sh), raw[i * 1080 * sh * 3:(i + 1) * 1080 * sh * 3]) for i in range(k)]
    return ims + [ims[-1]] * (frames - k), "Footage: rights holders"


def card(im, zoom, label):
    bg = im.resize((90, 160), Image.BILINEAR, box=_cover(im, W / CH)).filter(ImageFilter.GaussianBlur(4)).resize((W, CH))
    bg = Image.eval(bg, lambda v: v * 50 // 100)
    s = min(W * 1.08 / im.width, FGH / im.height) * zoom
    fg = im.resize((round(im.width * s), round(im.height * s)), Image.BILINEAR)
    y = 850 - fg.height // 2
    bg.paste(fg, ((W - fg.width) // 2, y))
    g = ImageDraw.Draw(bg, "RGBA")
    g.text((24, min(1425, y + fg.height + 18)), label, font=ImageFont.truetype(FONT, 24), fill=(255, 255, 255, 190), anchor="lm")
    g.text((W // 2, 95), "aboutfootball.uk", font=ImageFont.truetype(BIG, 40), fill="white", anchor="mm", stroke_width=4, stroke_fill="black")
    return bg


def chunks(words, shift):
    """caption groups of up to three words, never across narration lines; times already in output seconds."""
    out, cur = [], []
    for w in words:
        if cur and (w["line"] != cur[-1]["line"] or len(cur) == 3 or len(" ".join(x["w"] for x in cur + [w])) > 20):
            out.append(cur); cur = []
        cur.append(w)
    out.append(cur)
    return [[(x["w"].upper(), (x["s"] + shift) * F, (x["e"] + shift) * F) for x in c] for c in out]


def caption(img, groups, t):
    live = None
    for i, c in enumerate(groups):
        end = min(c[-1][2] + .35, groups[i + 1][0][1] if i + 1 < len(groups) else 1e9)
        if c[0][1] <= t < end:
            live = c
    if not live:
        return
    g = ImageDraw.Draw(img); size = 70; text = " ".join(x[0] for x in live)
    while g.textlength(text, font=ImageFont.truetype(BIG, size)) > W - 90:
        size -= 2
    font = ImageFont.truetype(BIG, size); x = (W - g.textlength(text, font=font)) / 2
    for word, s, _ in live:
        now = s <= t and not any(s2 <= t and s2 > s for _, s2, _ in live)
        g.text((x, 1560), word, font=font, fill=(255, 196, 40) if now else "white", anchor="lm", stroke_width=7, stroke_fill="black")
        x += g.textlength(word + " ", font=font)


def _cover(im, ar):
    w, h = im.size
    if w / h > ar:
        d = (w - h * ar) / 2; return (d, 0, w - d, h)
    d = (h - w / ar) / 2; return (0, d, w, h - d)


def build(n):
    master = next((ART / "exports/master").glob(f"{n}_*.mp4"))
    edl = json.load(open(ART / "exports/edl" / f"{n}_master.json")); v = json.load(open(H / f"v9/voice/{n}.json"))
    e0 = edl["voice_edits"][0]; shift = e0["out"] - e0["src0"]
    total_m = edl["total_frames"]; total = round(total_m * F); dur = total / FPS
    dl = {(m["no"], f"w{m['i']:02d}"): m for m in json.load(open(ART / "inserts/downloaded.json")) if m.get("ok")}
    segs, entries, cuts_at, labels = [], [], [], set()
    for line, lst in CUTS[n].items():
        a = 0 if line == 1 else round((v["line_starts"][line - 1] + shift + .30) * F * FPS)     # open on footage (hook)
        b = round((v["line_ends"][line - 1] + shift - .40) * F * FPS)                           # then cartoon b-roll
        edges = [a + round((b - a) * k / len(lst)) for k in range(len(lst) + 1)]
        for k, (key, s, e) in enumerate(lst):
            ims, label = load_cut(n, key, s, e, edges[k + 1] - edges[k], dl)
            segs.append((edges[k], edges[k + 1], ims, label, k == 0, k == len(lst) - 1))
            (entries if k == 0 else cuts_at).append(edges[k] / FPS)
            if key[0] == "w":
                labels.add(f"{label} - {dl[(n, key)]['source']}")
    # picture
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(master), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    out = ART / "exports/reels"; out.mkdir(parents=True, exist_ok=True); silent = out / f"{n}_v.mp4"
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HT}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", str(silent)], stdin=subprocess.PIPE)
    mi, frame = -1, None
    groups = chunks(v["words"], shift)
    for t in range(total):
        want = min(total_m - 1, int(t / F))
        while mi < want:
            frame = dec.stdout.read(W * HT * 3); mi += 1
        canvas = Image.frombytes("RGB", (W, HT), frame)
        for a, b, ims, label, first, last in segs:
            if a <= t < b:
                k = t - a
                punch = 1.0 + .16 * max(0, 1 - k / 6) + .05 * k / max(1, b - a)
                c = card(ims[k], punch, label)
                x = 0
                if first and a and k < 6:
                    x = round(W * (1 - k / 6) ** 2)
                if last and b - t <= 5:
                    x = -round(W * (1 - (b - t) / 6) ** 2)
                if not first and k < 3:
                    c = Image.blend(c, Image.new("RGB", c.size, "white"), (.75, .45, .2)[k])
                shot = c.copy(); caption(shot, groups, t / FPS)
                canvas.paste(shot, (x, TOP))
        enc.stdin.write(canvas.tobytes())
    enc.stdin.close(); assert enc.wait() == 0; dec.kill()
    # sound
    mix = np.zeros((int(dur * SR) + SR, 2))
    voice = audio(H / f"v9/voice/{n}.wav", f"atempo={1 / F:.5f}")
    put(mix, voice, shift * F)
    env = np.convolve(np.abs(mix[:, 0]), np.ones(int(.12 * SR)) / int(.12 * SR), "same")
    duck = 1 - .68 * np.clip(env / .03, 0, 1)
    bed = audio(MUSIC, "atrim=48.04:81,asetpts=PTS-STARTPTS", "loudnorm=I=-15:TP=-2:LRA=7", f"aresample={SR}")
    bed = np.tile(bed, (int(len(mix) / len(bed)) + 1, 1))[:len(mix)]
    bed[-int(2.0 * SR):] *= np.linspace(1, 0, int(2.0 * SR))[:, None]
    mix += bed * duck[:, None] * .8
    w, bm = whoosh(), boom()
    for at in entries:
        put(mix, w, at - .12); put(mix, bm, at + .18)
    for at in cuts_at:
        put(mix, w * .6, at - .16)
    mix = mix[:int(dur * SR)]; mix *= min(1, .98 / np.abs(mix).max())
    wav = out / f"{n}.wav"
    with wave.open(str(wav), "wb") as f:
        f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mix * 32767).astype(np.int16).tobytes())
    final = out / f"{n}.mp4"
    ff("-y", "-i", silent, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", f"loudnorm=I=-14:TP=-1.5:LRA=9,aresample={SR}",
       "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", final)
    silent.unlink(); wav.unlink()
    vb = int((9.0e6 * 8 / dur - 128000) / 1000)
    up = ART / "exports/upload_full" / f"{n}.mp4"
    ff("-y", "-i", final, "-c:v", "libx264", "-preset", "slow", "-b:v", f"{vb}k", "-maxrate", f"{vb * 13 // 10}k", "-bufsize", f"{vb * 2}k",
       "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-ar", SR, "-movflags", "+faststart", up)
    # description credits
    txt = up.with_suffix(".txt"); head, tags = txt.read_text().split("\n\nTAGS:\n")
    for mark in ("Images and footage:", "Short match/news excerpts", "Music:"):
        i = head.find(mark)
        if i >= 0:
            head = head[:i].rstrip()
    extra = "Music: Phonk Song by Seth_Makes_Sounds (CC0)."
    if labels:
        extra += "\n\nImages:\n" + "\n".join(sorted(labels)) + "\nCropped and resized."
    if any(k[0] == "c" for lst in CUTS[n].values() for k, *_ in lst):
        extra += "\nShort match/news excerpts are used for commentary; rights remain with their owners."
    else:
        head = head.replace("Cartoon re-enactment with short real-footage excerpts.", "Cartoon re-enactment.")
    txt.write_text(head + "\n\n" + extra + "\n\nTAGS:\n" + tags)
    covered = sum(b - a for a, b, *_ in segs) / total
    print(n, f"{dur:.1f}s cuts={len(segs)} footage={covered:.0%} size={up.stat().st_size / 1e6:.2f}MB", flush=True)


for n in sys.argv[1:]:
    build(n)
