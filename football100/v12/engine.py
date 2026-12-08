#!/usr/bin/env python3
"""v12 engine: story spec (v12/stories.py) + Kokoro voice (v12/voice/NAME.json) -> neon Short with full-bleed zoomed clips,
WhoScored / Transfermarkt style animated cards, neon bottom captions, a hearable licensed music bed and only 1-2 quiet real SFX.
  python3 v12/engine.py NAME [NAME ...]   ->  v12/out/NAME/NAME-v12.mp4, NAME-v12-upload.mp4, posters"""
import json, os, re, subprocess, sys, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R / "v11")); sys.path.insert(0, str(R / "v12"))
import neo_edit as neo
from neo_edit import W, H, FPS, SR, IMPACT, BLACK, CYAN, PINK, GOLD, WHITE, neon_text, fit_font, font, icon, lerp, sh, chip
from stories import STORIES

ARIAL_B = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
GREEN, RED, AMBER = (46, 204, 113), (235, 64, 52), (255, 170, 30)
MUTED = (170, 180, 210); OUT = R / "v12/out"; MUSIC = R / "v3/music"
STATUS = {"CONFIRMED": GREEN, "OFFICIAL": GREEN, "REPORTED": AMBER, "RUMOUR": AMBER, "UNCONFIRMED": RED, "MARKET": CYAN, "FINAL": CYAN}


# ------------------------------------------------------------------ card drawing
def base(w, h, acc, r=34):
    im = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0)); gl = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(gl).rounded_rectangle([30, 30, w + 30, h + 30], r, outline=acc + (255,), width=7); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(13)))
    d = ImageDraw.Draw(im); d.rounded_rectangle([30, 30, w + 30, h + 30], r, fill=(8, 11, 26, 236), outline=acc + (255,), width=3); return im, d


def rating_color(v): return (0, 200, 120) if v >= 8 else (130, 200, 60) if v >= 7 else AMBER if v >= 6 else RED


def avatar(path, size=240, crop=None):
    im = Image.open(path).convert("RGB")
    if crop: fw, fh = im.size; im = im.crop((crop[0] * fw, crop[1] * fh, (crop[0] + crop[2]) * fw, (crop[1] + crop[3]) * fh))
    else:
        im.thumbnail((1600, 1600)); tmp = f"/tmp/v12_{os.getpid()}_av.png"; im.save(tmp); f = neo.focus_of(neo.vision([tmp])[tmp], *im.size); fw, fh = im.size
        side = min(min(fw, fh), max(.22 * fh, f[2] * fh * 2.4)); cx, cy = f[0] * fw, f[1] * fh; x0 = min(max(cx - side / 2, 0), fw - side); y0 = min(max(cy - side * .45, 0), fh - side); im = im.crop((x0, y0, x0 + side, y0 + side))
    im = im.resize((size, size), Image.LANCZOS).convert("RGBA"); m = Image.new("L", (size, size), 0); ImageDraw.Draw(m).ellipse([0, 0, size - 1, size - 1], fill=255); im.putalpha(m)
    ring = Image.new("RGBA", (size + 12, size + 12), (0, 0, 0, 0)); ImageDraw.Draw(ring).ellipse([2, 2, size + 9, size + 9], outline=(255, 255, 255, 255), width=5); ring.alpha_composite(im, (6, 6)); return ring


def num(v, u, dec=0):
    x = v * min(1, u * 1.25); return f"{x:.{dec}f}" if dec else f"{round(x)}"


def card_score(p, u):
    w = 960; sc = p.get("scorers", []); h = 300 + max([sum(1 for q in sc if q[0] == 'home'), sum(1 for q in sc if q[0] == 'away'), 0]) * 60 + (14 if sc else 0); acc = tuple(p.get("accent", CYAN)); im, d = base(w, h, acc); o = 30
    d.text((o + 34, o + 24), p.get("label", "FULL TIME"), font=font(ARIAL_B, 32), fill=acc); d.text((o + w - 34, o + 24), p.get("comp", ""), font=font(ARIAL_B, 28), fill=MUTED, anchor="ra")
    for side in (0, 1):
        name = p["home" if side == 0 else "away"]; col = tuple(p["hc" if side == 0 else "ac"]); f = fit_font(IMPACT, name, 285, 70); x = o + 34 if side == 0 else o + w - 34
        d.rounded_rectangle([x - (0 if side == 0 else 12), o + 96, x + (12 if side == 0 else 0), o + 226], 5, fill=col)
        d.text((x + 32 if side == 0 else x - 32, o + 160), name, font=f, fill=WHITE, anchor="lm" if side == 0 else "rm")
    hs, as_ = p["score"]; sf = font(IMPACT, 130); cx = o + w // 2
    d.text((cx - 62, o + 164), num(hs, u), font=sf, fill=WHITE, anchor="mm"); d.text((cx, o + 160), "-", font=font(IMPACT, 90), fill=MUTED, anchor="mm"); d.text((cx + 62, o + 164), num(as_, u), font=sf, fill=WHITE, anchor="mm")
    cnt = {"home": 0, "away": 0}
    for i, (sd, tx) in enumerate(sc):
        x = o + 34 + (0 if sd == "home" else 470); y = o + 250 + cnt[sd] * 60; cnt[sd] += 1
        ic = icon("ball", 38, (255, 255, 255, 255)); im.alpha_composite(ic, (x, y)); d.text((x + 52, y + 19), tx, font=font(ARIAL_B, 32), fill=WHITE, anchor="lm")
    return im


def card_player(p, u):
    w, h = 960, 440; acc = tuple(p.get("accent", GOLD)); im, d = base(w, h, acc); o = 30; rt = p.get("rating")
    if p.get("avatar"): im.alpha_composite(avatar(p["avatar"], 230, p.get("crop")), (o + 28, o + 28))
    mw = 430 if rt else 600; d.text((o + 296, o + 40), p["name"], font=fit_font(IMPACT, p["name"], mw, 86), fill=WHITE)
    d.text((o + 296, o + 146), p.get("sub", ""), font=fit_font(ARIAL_B, p.get("sub", ""), mw if rt else 620, 32), fill=MUTED)
    if rt:
        bc = rating_color(rt); bx = o + w - 200; d.rounded_rectangle([bx, o + 30, bx + 168, o + 168], 22, fill=bc); d.text((bx + 84, o + 88), num(rt, u, 1), font=font(IMPACT, 96), fill=(255, 255, 255), anchor="mm")
        d.text((bx + 84, o + 190), p.get("rating_label", "RATING"), font=font(ARIAL_B, 24), fill=MUTED, anchor="mm")
    st = p.get("stats", []); n = max(1, len(st)); bw = (w - 60 - (n - 1) * 16) // n
    for i, (val, lab) in enumerate(st):
        x = o + 30 + i * (bw + 16); y = o + h - 188; d.rounded_rectangle([x, y, x + bw, y + 160], 20, fill=(24, 30, 58, 255), outline=(70, 80, 130, 255), width=2)
        vs = str(val); isn = re.fullmatch(r"\d+", vs); shown = num(int(vs), u) if isn else vs
        d.text((x + bw / 2, y + 68), shown, font=fit_font(IMPACT, shown, bw - 20, 84), fill=acc if i % 2 == 0 else WHITE, anchor="mm"); d.text((x + bw / 2, y + 128), lab, font=fit_font(ARIAL_B, lab, bw - 16, 26), fill=MUTED, anchor="mm")
    return im


def card_prob(p, u):
    rows = p["rows"]; w = 960; h = 150 + len(rows) * 104 + (46 if p.get("source") else 0); acc = tuple(p.get("accent", CYAN)); im, d = base(w, h, acc); o = 30
    d.text((o + 34, o + 24), p["title"], font=fit_font(IMPACT, p["title"], 700, 58), fill=WHITE)
    if p.get("pill"): pc = STATUS.get(p["pill"].split()[0], CYAN); d.rounded_rectangle([o + w - 270, o + 28, o + w - 28, o + 82], 27, fill=pc); d.text((o + w - 149, o + 55), p["pill"], font=font(ARIAL_B, 26), fill=(10, 12, 24), anchor="mm")
    for i, (lab, pct, col) in enumerate(rows):
        y = o + 120 + i * 104; col = tuple(col); d.text((o + 34, y + 38), lab, font=fit_font(ARIAL_B, lab, 250, 36), fill=WHITE, anchor="lm")
        bx0, bx1 = o + 300, o + w - (160 if p.get('unit', '%') == '%' else 270); d.rounded_rectangle([bx0, y + 10, bx1, y + 66], 28, fill=(28, 34, 62, 255)); fw = max(0, int((bx1 - bx0) * pct / p.get('max', 100) * min(1, u * 1.1)))
        if fw > 40: d.rounded_rectangle([bx0, y + 10, bx0 + fw, y + 66], 28, fill=col)
        d.text((o + w - 34, y + 38), f"{num(pct, u, 1 if pct % 1 else 0)}{p.get('unit', '%')}", font=font(IMPACT, 62), fill=col, anchor="rm")
    if p.get("source"): d.text((o + 34, o + h - 36), p["source"], font=fit_font(ARIAL_B, p["source"], w - 70, 24), fill=MUTED, anchor="lm")
    return im


def card_transfer(p, u):
    w, h = 960, 430; st = p.get("status", "REPORTED"); sc = STATUS.get(st.split()[0], AMBER); im, d = base(w, h, sc); o = 30
    d.text((o + 34, o + 24), p.get("label", "TRANSFER WATCH"), font=font(ARIAL_B, 32), fill=MUTED); d.rounded_rectangle([o + w - 290, o + 20, o + w - 28, o + 74], 27, fill=sc); d.text((o + w - 159, o + 47), st, font=font(ARIAL_B, 26), fill=(10, 12, 24), anchor="mm")
    d.text((o + 34, o + 84), p["player"], font=fit_font(IMPACT, p["player"], 890, 92), fill=WHITE)
    for side, (nm, col) in enumerate((p["from"], p["to"])):
        x0 = o + 34 + side * 520; bw = 372; d.rounded_rectangle([x0, o + 206, x0 + bw, o + 296], 20, fill=tuple(col)); d.text((x0 + bw / 2, o + 251), nm, font=fit_font(IMPACT, nm, bw - 30, 50), fill=WHITE, anchor="mm")
    ax = o + 34 + 372 + 74; d.polygon([(ax - 50, o + 236), (ax + 24, o + 236), (ax + 24, o + 214), (ax + 66, o + 251), (ax + 24, o + 288), (ax + 24, o + 266), (ax - 50, o + 266)], fill=(255, 255, 255, int(255 * min(1, u * 2))))
    d.text((o + 34, o + 336), p.get("fee", ""), font=fit_font(IMPACT, p.get("fee", ""), 892, 58), fill=GOLD, anchor="lm"); d.text((o + 34, o + 394), p.get("src", ""), font=fit_font(ARIAL_B, p.get("src", ""), 892, 26), fill=MUTED, anchor="lm")
    return im


def card_events(p, u):
    rows = p["rows"]; w = 960; h = 110 + len(rows) * 74; acc = tuple(p.get("accent", PINK)); im, d = base(w, h, acc); o = 30
    d.text((o + 34, o + 22), p.get("title", "KEY MOMENTS"), font=font(ARIAL_B, 32), fill=acc)
    for i, (mn, kind, tx) in enumerate(rows):
        if i / max(1, len(rows)) > u * 1.3: break
        y = o + 86 + i * 74; d.text((o + 40, y + 30), mn, font=font(IMPACT, 50), fill=GOLD, anchor="lm")
        im.alpha_composite(icon({"goal": "ball", "card": "whistle", "money": "coin", "star": "star", "trophy": "trophy", "time": "clock"}.get(kind, "star"), 46, (255, 255, 255, 255)), (o + 170, y + 8)); d.text((o + 240, y + 30), tx, font=fit_font(ARIAL_B, tx, 680, 40), fill=WHITE, anchor="lm")
    return im


def card_form(p, u):
    seq = p["seq"]; w = 960; h = 250; acc = tuple(p.get("accent", CYAN)); im, d = base(w, h, acc); o = 30
    d.text((o + 34, o + 24), p.get("title", "LAST 5"), font=font(ARIAL_B, 34), fill=acc); d.text((o + w - 34, o + 24), p.get("sub", ""), font=font(ARIAL_B, 28), fill=MUTED, anchor="ra")
    for i, r in enumerate(seq):
        if i / len(seq) > u * 1.2: break
        x = o + 34 + i * 180; col = {"W": GREEN, "D": (150, 155, 170), "L": RED}[r]; d.rounded_rectangle([x, o + 90, x + 150, o + 210], 22, fill=col); d.text((x + 75, o + 152), r, font=font(IMPACT, 84), fill=(255, 255, 255), anchor="mm")
    return im


def card_stat(p, u):
    return chip(p["text"], p["sub"], p.get("icon", "star"), {"cyan": CYAN, "pink": PINK, "gold": GOLD}[p.get("color", "cyan")])


CARDS = {"score": card_score, "player": card_player, "prob": card_prob, "transfer": card_transfer, "events": card_events, "form": card_form, "stat": card_stat}


def ease_back(x): c1 = 1.70158; c3 = c1 + 1; return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


# ------------------------------------------------------------------ helpers
def vdur(p):
    return float(sh("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p).decode().strip())


def chunks(vo, wlist):
    """script tokens with timings spread by character count across the spoken span; grouped into <=4 word neon caption chunks."""
    toks = vo.replace("aboutfootball.uk", "ABOUTFOOTBALL.UK").split(); t0 = wlist[0][1] if wlist else 0.0; t1 = wlist[-1][2] if wlist else 2.0
    wt = [max(2, len(t)) + (3 if re.search(r"[.,?!;:]$", t) else 0) for t in toks]; tot = sum(wt); acc = 0; times = []
    for t, wv in zip(toks, wt): times.append((t0 + (t1 - t0) * acc / tot, t0 + (t1 - t0) * (acc + wv) / tot, t)); acc += wv
    out = []; cur = []
    for tm in times:
        cur.append(tm)
        if len(cur) >= 4 or re.search(r"[.?!;:,—-]$", tm[2]) and len(cur) >= 2: out.append(cur); cur = []
    if cur:
        if out and len(cur) == 1: out[-1] += cur
        else: out.append(cur)
    return [(c[0][0], c[-1][1], re.sub(r"[,.;:]+$", "", " ".join(x[2] for x in c)).upper()) for c in out]


def pos_img(ts, base_img, k):
    return base_img


# ------------------------------------------------------------------ audio
def music_bed(track, start, dur):
    from scipy.signal import butter, sosfilt
    x = neo.load(MUSIC / f"{track}.mp3", dur=dur + 4, start=start); n = int((dur + 1) * SR)
    if len(x) < n: x = np.concatenate([x, x[::-1]])
    x = x[:n]; x = sosfilt(butter(2, [60, 12000], "band", fs=SR, output="sos"), x); return x / (np.sqrt(np.mean(x ** 2)) + 1e-9)


def mix_audio(S, voice, dur, cues, B):
    n = int(dur * SR) + SR; vo = np.zeros(n); vo[:min(n, len(voice))] = voice[:n]; act = np.abs(vo)
    vrms = np.sqrt(np.mean(vo[act > .02] ** 2)) if (act > .02).any() else .1
    env_v = np.convolve(act, np.ones(int(.18 * SR)) / int(.18 * SR), "same"); speak = np.clip(env_v / (vrms * .35), 0, 1); speak = np.convolve(speak, np.ones(int(.25 * SR)) / int(.25 * SR), "same")
    m = S["music"]; bed = music_bed(m["track"], m.get("start", 0), dur); bed = np.pad(bed, (0, max(0, n - len(bed))))[:n]
    gain = vrms * m.get("lvl", .52) * (1.0 - .42 * speak)            # speech: about -11 dB under voice; pauses: about -6 dB under voice
    bed = bed * gain; bed[:int(.5 * SR)] *= np.linspace(0, 1, int(.5 * SR)); bed[-int(2 * SR):] *= np.linspace(1, 0, int(2 * SR))
    mix = bed + vo * 1.0
    for t, k, g in cues:
        x = B.get(k)
        if x is None: continue
        i = int(max(0, t) * SR); j = min(n, i + len(x)); mix[i:j] += x[:j - i] * g * vrms * 1.3
    mix = mix[:int(dur * SR)]; return mix / max(1.0, np.abs(mix).max() / .95)


# ------------------------------------------------------------------ build
def frame_crop(fr, foc, k, nfr, zoom):
    u = k / max(1, nfr - 1); a, b = (foc[0], foc[1]) if u < .5 else (foc[1], foc[2] if len(foc) > 2 else foc[1]); uu = u * 2 if u < .5 else (u - .5) * 2
    f = tuple(lerp(a[i], b[i], uu) for i in range(3)) + (a[3],); extra = zoom * (1.0 + .09 * u + .12 * max(0, 1 - k / 5))
    x0, y0, cw, chh = neo.window(f, fr.width, fr.height, extra=extra)
    return fr.crop((x0 * fr.width, y0 * fr.height, (x0 + cw) * fr.width, (y0 + chh) * fr.height)).resize((W, H), Image.BICUBIC)


def hero_frame(S):
    hs = S["hero"]
    if isinstance(hs, str): im = Image.open(hs).convert("RGB"); im.thumbnail((2400, 2400)); return im
    tmp = f"/tmp/v12_{os.getpid()}_hf.png"; sh("ffmpeg", "-v", "error", "-y", "-ss", f"{hs['t']:.2f}", "-i", hs["src"], "-frames:v", 1, tmp); im = Image.open(tmp).convert("RGB"); return im


def build(name):
    S = STORIES[name]; OUTD = OUT / name; OUTD.mkdir(parents=True, exist_ok=True); Vj = json.load(open(R / f"v12/voice/{name}.json")); durs = Vj["durs"]; words = Vj["words"]
    neo.CUR.clear(); lead, FRAMES_POSTER = .12, 14; scenes = []; fcur = 0
    for i, ln in enumerate(S["lines"]):
        n = max(8, round((lead + durs[i] + ln.get("gap", .16)) * FPS)); scenes.append((fcur, n, i)); fcur += n
    total = fcur + int(.45 * FPS); dur = total / FPS
    voice = np.zeros(int((dur + 2) * SR)); caps = []
    for f0, n, i in scenes:
        vs = f0 / FPS + lead; w = neo.load(R / f"v12/voice/{name}_{i + 1}.wav"); a = int(vs * SR); voice[a:a + len(w)] += w[:len(voice) - a]
        for c0, c1, tx in chunks(S["lines"][i].get("show", S["lines"][i]["vo"]), words[i]): caps.append((vs + c0, vs + c1, tx))
    caps.sort(); spec = {"number": S["num"], "poster": S["poster"]}
    hf = hero_frame(S); tmp = f"/tmp/v12_{os.getpid()}_hero.png"; hf.save(tmp); hfoc = neo.focus_of(neo.vision([tmp])[tmp], *hf.size); neo.NATIVE["h"] = hf.height
    pimg = neo.poster(spec, hf, hfoc); pimg.save(OUTD / f"{name}-poster-1080x1920.png"); pimg.resize((2160, 3840), Image.LANCZOS).save(OUTD / f"{name}-poster-2160x3840.jpg", quality=92)
    gfx = []; sfx = []
    endspec = {"number": S["num"], "poster": dict(S["poster"], chips=[], kicker="FOLLOW FOR MORE")}; eimg = neo.poster(endspec, hf, hfoc)
    for f0, n, i in scenes:
        ln = S["lines"][i]; vs = f0 / FPS + lead
        for g in ln.get("gfx", []): gfx.append((vs + g["t"], vs + g["t"] + g.get("len", 2.4), g))
        for k, off, gn in ln.get("sfx", []): sfx.append((vs + off, k, gn))
    tag, tagc = S.get("tag", ("REPORTED", "amber")); tcol = STATUS.get(tag.split()[0], AMBER)
    vign = np.clip(0.6 + 0.4 * np.minimum(1, np.minimum(np.linspace(0, 1, H)[:, None, None] / .12, (1 - np.linspace(0, 1, H)[:, None, None]) / .22)), .6, 1.0).astype(np.float32) * np.ones((1, W, 1), np.float32)
    brand = neon_text(None, "aboutfootball.uk", font(BLACK, 34), CYAN, stroke=0, rad=7); credit = neon_text(None, "ARCHIVE FOOTAGE · CREDITS IN DESCRIPTION", font(BLACK, 20), WHITE, stroke=0, rad=3)
    pill = Image.new("RGBA", (420, 64), (0, 0, 0, 0)); pd = ImageDraw.Draw(pill); pd.rounded_rectangle([2, 2, 417, 61], 30, fill=tcol + (255,)); pd.text((210, 33), tag, font=font(ARIAL_B, 30), fill=(10, 12, 24), anchor="mm")
    capc, cardc = {}, {}
    def cap_img(text, ci_, level):
        key = (text, ci_, round(level, 1))
        if key not in capc: base_ = neo.CAP_COLORS[ci_ % len(neo.CAP_COLORS)]; capc[key] = neo.neon_caption(text, base_, GOLD if base_ != GOLD else CYAN, level)
        return capc[key]
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", str(OUTD / "silent.mp4")], stdin=subprocess.PIPE)
    fn = 0; prev = None; cuts = []
    for f0, n, i in scenes:
        ln = S["lines"][i]; shots = ln.get("shots", []); nsh = max(1, len(shots)); per = [n // nsh + (1 if j < n % nsh else 0) for j in range(nsh)]; gens = []
        for j, sd in enumerate(shots):
            nf = per[j]; neo.CUR.pop("band", None)
            if sd.get("band") or sd["src"].startswith("footage/"): neo.CUR["band"] = sd.get("band", [0, 656, 1080, 608])
            src = sd["src"] if os.path.isabs(sd["src"]) else str(R / sd["src"]); still = Path(src).suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")
            if still: gen, foc, _ = neo.shot_frames(Path("/"), {"camera": src, "source_in": 0, "source_out": 1}, nf)
            else:
                full = vdur(src); need = nf / FPS; sin = max(0.0, min(sd.get("in", 0.0), full - need - .05)); gen, foc, _ = neo.shot_frames(Path("/"), {"camera": src, "source_in": sin, "source_out": sin + need}, nf)
            gens.append((gen, foc, nf, sd.get("zoom", 1.22)))
        if not gens: gens = [((eimg for _ in range(n)), None, n, 1.0)]
        for gen, foc, nf, zoom in gens:
            cuts.append(fn / FPS)
            for k in range(nf):
                t = fn / FPS; fr = next(gen); base = fr if foc is None else frame_crop(fr, foc, k, nf, zoom)
                if fn < FRAMES_POSTER: base = pimg
                arr = np.asarray(base, np.float32) * (vign if foc is not None else 1.0)
                if prev is not None and foc is not None and k < 4 and fn >= FRAMES_POSTER: a_ = (.55, .35, .18, .07)[k]; arr = arr * (1 - a_) + prev * a_
                prev = arr if k == nf - 1 else prev
                im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
                if fn >= FRAMES_POSTER:
                    im.alpha_composite(brand, (40, 40)); im.alpha_composite(credit, (44, 112)); im.alpha_composite(pill, (W - 460, 40))
                    for (a0, b0, g) in gfx:
                        if a0 <= t < b0:
                            age = t - a0; u = min(1, age / g.get("count", .8)); key = (id(g), round(u, 2))
                            if key not in cardc: cardc[key] = CARDS[g["type"]](g, u)
                            c = cardc[key]; inn = min(1, age / .4); out_ = min(1, (b0 - t) / .22); dx = int((1 - ease_back(inn)) * -W) if g.get("from", "left") == "left" else int((1 - ease_back(inn)) * W)
                            dy = int((1 - out_) * -90); sc = min(1, 940 / (c.width - 60)); cc = c if sc >= 1 else c.resize((int(c.width * sc), int(c.height * sc)), Image.LANCZOS)
                            if out_ < 1: cc = cc.copy(); cc.putalpha(cc.split()[3].point(lambda v, o_=out_: int(v * o_)))
                            im.alpha_composite(cc, ((W - cc.width) // 2 + dx, g.get("y", 330) + dy))
                    for ci_, (a0, b0, tx) in enumerate(caps):
                        nxt = caps[ci_ + 1][0] if ci_ + 1 < len(caps) else 1e9
                        if a0 <= t < min(b0 + .35, nxt):
                            age = t - a0; level = (.35, 1.0, .6, 1.0, .85)[int(age * FPS)] if age * FPS < 5 else 1.0; ci = cap_img(tx, ci_, level); pop = max(0, 1 - age / .12); s2 = 1 + .07 * pop
                            ci2 = ci.resize((int(ci.width * s2), int(ci.height * s2)), Image.BILINEAR) if pop > 0 else ci; im.alpha_composite(ci2, ((W - ci2.width) // 2, 1330 - ci2.height // 2)); break
                enc.stdin.write(im.convert("RGB").tobytes()); fn += 1
    enc.stdin.close(); enc.wait()
    B = neo.sfx_bank(); audio = mix_audio(S, voice, dur, sfx[:2], B); wav = OUTD / "mix.wav"
    with wave.open(str(wav), "wb") as w_: w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(SR); w_.writeframes((audio * 32767).astype(np.int16).tobytes())
    final = OUTD / f"{name}-v12.mp4"
    m = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(wav), "-af", "loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr; mj = json.loads(m[m.rfind("{"):m.rfind("}") + 1])
    ln_ = f"loudnorm=I=-14:TP=-1.5:LRA=9:measured_I={mj['input_i']}:measured_TP={mj['input_tp']}:measured_LRA={mj['input_lra']}:measured_thresh={mj['input_thresh']}:offset={mj['target_offset']}:linear=true,aresample=44100"
    sh("ffmpeg", "-v", "error", "-y", "-i", OUTD / "silent.mp4", "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", ln_, "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", final)
    vb = int((9.0e6 * 8 / dur - 128000) / 1000)
    sh("ffmpeg", "-v", "error", "-y", "-i", final, "-c:v", "libx264", "-preset", "slow", "-b:v", f"{vb}k", "-maxrate", f"{vb * 13 // 10}k", "-bufsize", f"{vb * 2}k", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-ar", 44100, "-movflags", "+faststart", OUTD / f"{name}-v12-upload.mp4")
    (OUTD / "silent.mp4").unlink(); wav.unlink()
    print(name, f"{dur:.1f}s", f"{final.stat().st_size / 1e6:.1f}MB", "cuts", len(cuts), "sfx", len(sfx[:2]), flush=True)


if __name__ == "__main__":
    for a in sys.argv[1:]: build(a)
