#!/usr/bin/env python3
"""About Football v6 assembler: one flagship Short from v6/packs/FNN/pack.json.
  assemble_v6.py F01 [--preview]      (preview = 540x960, fast)
Inputs : pack.json, voice/FNN_<i>.wav (voice_v6.py), art codex/v6/FNN/<slot>.png (missing slot -> animated colour placeholder),
         v6/outro_v6.mp4, v3/music/*.mp3, brand/portrait badge. Output: v6/out/FNN.mp4, FNN.srt, FNN_cover.png, FNN_timeline.json.
Frame-by-frame rendering in Python (PIL) piped into ffmpeg: scene motion (push/pull/pan/whip/shake/colour-morph, distance crops), a->b dissolve,
rolling banners with overshoot enter / slide exit, word-timed subtitles (appear up to 0.3 s before the word), cover frames, outro."""
import json, math, os, re, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageFilter
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, f"{H}/v6")
import typo

FPS = 30; W0, H0 = 1080, 1920; LEAD = 0.35; GAP = 0.55; XF = 0.16
DIST = {"wide": 1.0, "medium": 1.1, "close": 1.24, "extreme-close": 1.45, "insert": 1.0}


def sh(cmd, **k): return subprocess.run(cmd, check=True, capture_output=True, text=True, **k)
def dur(p): return float(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).stdout)
def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def hexrgb(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# ---------------------------------------------------------------- word timing (whisper per line, cached)
def words_for(line_wav, vo, cache):
    if os.path.exists(cache): return json.load(open(cache))
    d = os.path.dirname(cache); os.makedirs(d, exist_ok=True)
    try:
        sh(["whisper", line_wav, "--model", "base.en", "--language", "en", "--word_timestamps", "True", "--output_format", "json", "--output_dir", d, "--fp16", "False"])
        j = json.load(open(f"{d}/{os.path.splitext(os.path.basename(line_wav))[0]}.json"))
        ws = [{"w": w["word"].strip(), "s": w["start"], "e": w["end"]} for s in j["segments"] for w in s.get("words", [])]
        assert ws
    except Exception:
        toks = vo.split(); n = dur(line_wav); tot = sum(len(t) + 2 for t in toks); t = 0.0; ws = []
        for tk in toks: dd = n * (len(tk) + 2) / tot; ws.append({"w": tk, "s": t, "e": t + dd}); t += dd
    json.dump(ws, open(cache, "w")); return ws


def norm(s): return re.sub(r"[^a-z0-9]", "", s.lower())


# ---------------------------------------------------------------- art / placeholders
def placeholder(scene, img, idx, W=W0, Hh=H0):
    a = hexrgb(scene.get("palette_a", "#ffd90f")); b = hexrgb(scene.get("palette_b", "#2a7de1"))
    if idx % 2: a, b = b, a
    yy, xx = np.mgrid[0:Hh // 4, 0:W // 4].astype(np.float32)
    t = np.clip((xx / (W / 4) * 0.45 + yy / (Hh / 4) * 0.75 + 0.1 * np.sin(yy / 9.0 + idx)), 0, 1)[..., None]
    arr = (np.array(a, np.float32) * (1 - t) + np.array(b, np.float32) * t).astype(np.uint8)
    im = Image.fromarray(arr).resize((W, Hh), Image.BICUBIC); d = ImageDraw.Draw(im)
    for y in range(0, Hh, 36):
        for x in range((y // 36 % 2) * 18, W, 36): d.ellipse((x, y, x + 8, y + 8), fill=tuple(min(255, c + 22) for c in a))
    sp = typo.render(img["slot"], "SLAM", 230, seed=idx + 2); im.paste(sp, ((W - sp.width) // 2, 640), sp)
    tg = typo.render(f"{scene['kind']} · {scene.get('distance', '')}".upper(), "TAG", 54, seed=idx); im.paste(tg, ((W - tg.width) // 2, 1000), tg)
    pr = typo.render("PLACEHOLDER - ART PENDING", "CAP", 54, seed=idx); im.paste(pr, ((W - pr.width) // 2, 330), pr)
    return im.convert("RGB")


def load_art(pack, scene, img, idx, art_dir):
    p = f"{art_dir}/{img['slot']}.png"
    if os.path.exists(p):
        im = Image.open(p).convert("RGB")
        return im.resize((W0, H0), Image.LANCZOS) if im.size != (W0, H0) else im, True
    return placeholder(scene, img, idx), False


def cam(im, scale, cx, cy, rot=0.0, out=(W0, H0)):
    """Crop-scale: view centred at (cx,cy) (0..1) with zoom `scale`, optional small rotation."""
    w, h = im.size; vw, vh = w / scale, h / scale
    x0 = min(max(cx * w - vw / 2, 0), w - vw); y0 = min(max(cy * h - vh / 2, 0), h - vh)
    k = vw / out[0]
    if rot:
        c, s = math.cos(rot), math.sin(rot); mx, my = x0 + vw / 2, y0 + vh / 2
        return im.transform(out, Image.AFFINE, (k * c, -k * s, mx - (out[0] / 2) * k * c + (out[1] / 2) * k * s, k * s, k * c, my - (out[0] / 2) * k * s - (out[1] / 2) * k * c), Image.BILINEAR)
    return im.transform(out, Image.AFFINE, (k, 0, x0, 0, k, y0), Image.BILINEAR)


class SceneRender:
    def __init__(self, scene, ims, t0, t1, seed):
        self.s = scene; self.ims = ims; self.t0 = t0; self.t1 = t1; self.d = max(0.1, t1 - t0); self.rng = np.random.default_rng(seed)
        self.pa = hexrgb(scene.get("palette_a", "#ffd90f")); self.pb = hexrgb(scene.get("palette_b", "#2a7de1"))
        self.base = DIST.get(scene.get("distance", "wide"), 1.0); self.mot = scene.get("motion", "push-in")
        self.jit = self.rng.normal(0, 1, (int(self.d * FPS) + 4, 2))

    def frame(self, t):
        u = (t - self.t0) / self.d; e = ease(u); m = self.mot; cx, cy, rot = 0.5, 0.45, 0.0
        sc = self.base
        if m == "push-in": sc *= 1.0 + 0.16 * e
        elif m == "pull-out": sc *= 1.18 - 0.16 * e
        elif m == "pan": sc *= 1.14; cx = 0.44 + 0.12 * e
        elif m == "whip": sc *= 1.08 + 0.1 * (1 - ease(min(1, u * 5))); cx = 0.5 + 0.1 * (1 - ease(min(1, u * 6)))
        elif m == "shake":
            k = min(len(self.jit) - 1, int((t - self.t0) * FPS)); dec = max(0.0, 1 - u * 1.4); sc *= 1.1 + 0.03 * e
            cx += self.jit[k][0] * 0.004 * dec; cy += self.jit[k][1] * 0.004 * dec; rot = self.jit[k][0] * 0.003 * dec
        elif m == "parallax": sc *= 1.1; cx = 0.46 + 0.08 * e; cy = 0.5 - 0.06 * e
        else: sc *= 1.06 + 0.06 * e; cx = 0.48 + 0.04 * e                      # colour-morph
        A = cam(self.ims[0], sc, cx, cy, rot) if len(self.ims) == 1 else None
        k = len(self.ims)
        if k > 1:
            seg = min(0.9999, u) * k; i = int(seg); fr_ = seg - i; mix = ease((fr_ - 0.55) / 0.45) if i < k - 1 else 0.0
            if mix > 0: A = Image.blend(cam(self.ims[i], sc, cx, cy, rot), cam(self.ims[i + 1], sc * 1.02, cx, cy, rot), mix)
            else: A = cam(self.ims[i], sc, cx, cy, rot)
        if m == "colour-morph":
            tint = Image.new("RGB", A.size, tuple(int(self.pa[i] * (1 - e) + self.pb[i] * e) for i in range(3)))
            A = Image.blend(A, ImageChops.multiply(A, tint), 0.38)
        return A


# ---------------------------------------------------------------- banners
BSTYLE = {"SLAM": "SLAM", "NUM": "NUM", "BREAKING": "RED", "COUNTER": "NUM", "VS": "SLAM", "LOWER": "TAG", "QUOTE": "QUOTE"}


def fit(sp, maxw):
    return sp if sp.width <= maxw else sp.resize((maxw, int(sp.height * maxw / sp.width)), Image.LANCZOS)


class Banner:
    def __init__(self, b, t_start, seed, quote_attr=None):
        self.b = b; self.t0 = t_start; self.hold = b.get("hold_s", 1.8); self.t1 = self.t0 + self.hold + 0.45; self.ty = b["type"]
        st = BSTYLE.get(self.ty, "SLAM"); txt = b["text"]
        if self.ty == "QUOTE":
            q = fit(typo.render(txt if txt.startswith("“") else txt, "QUOTE", 70, seed), 960)
            att = quote_attr or b.get("sub")
            if att:
                at = fit(typo.render(att, "TAG", 44, seed + 1), 900); c = Image.new("RGBA", (max(q.width, at.width), q.height + at.height + 14), (0, 0, 0, 0))
                c.paste(q, ((c.width - q.width) // 2, 0), q); c.paste(at, ((c.width - at.width) // 2, q.height + 14), at); q = c
            self.sp = q; self.pos = ((W0 - q.width) // 2, 520); self.side = "up"
        else:
            size = {"SLAM": 150, "NUM": 190, "BREAKING": 130, "COUNTER": 120, "VS": 150, "LOWER": 62}[self.ty]
            sp = fit(typo.render(txt, st, size, seed), 960 if self.ty != "LOWER" else 880)
            if b.get("sub") and self.ty != "LOWER":
                sb = fit(typo.render(b["sub"], "TAG", 46, seed + 7), 900); c = Image.new("RGBA", (max(sp.width, sb.width), sp.height + sb.height + 10), (0, 0, 0, 0))
                c.paste(sp, ((c.width - sp.width) // 2, 0), sp); c.paste(sb, ((c.width - sb.width) // 2, sp.height + 10), sb); sp = c
            elif b.get("sub") and self.ty == "LOWER":
                sb = fit(typo.render(b["sub"], "CAP", 50, seed + 7), 880); c = Image.new("RGBA", (max(sp.width, sb.width), sp.height + sb.height + 6), (0, 0, 0, 0))
                c.paste(sp, (0, 0), sp); c.paste(sb, (0, sp.height + 6), sb); sp = c
            self.sp = sp
            if self.ty == "LOWER": self.pos = (60, 1180); self.side = "left"
            elif self.ty == "COUNTER": self.pos = (W0 - sp.width - 70, 300); self.side = "right"
            elif self.ty == "BREAKING": self.pos = (60, 330); self.side = "left"
            else: self.pos = ((W0 - sp.width) // 2, 560 if self.ty != "NUM" else 600); self.side = "up"

    def draw(self, fr, t):
        if t < self.t0 or t > self.t1: return
        a = t - self.t0; ein = 8 / FPS; eout = 5 / FPS; x, y = self.pos; sp = self.sp; alpha = 1.0
        if a < ein:
            u = a / ein; s = 0.55 + 0.62 * ease(u) if u < 0.75 else 1.17 - 0.17 * ease((u - 0.75) / 0.25)
            alpha = ease(u * 1.6)
            sp = sp.resize((max(2, int(sp.width * s)), max(2, int(sp.height * s))), Image.BICUBIC); x = self.pos[0] + (self.sp.width - sp.width) // 2; y = self.pos[1] + (self.sp.height - sp.height) // 2
            off = (1 - ease(u)) * 160; x += {"left": -off, "right": off}.get(self.side, 0); y += off * 0.4 if self.side == "up" else 0
        elif a > self.t1 - self.t0 - eout:
            u = (a - (self.t1 - self.t0 - eout)) / eout; off = ease(u) * 320; alpha = 1 - ease(u)
            x += {"left": -off, "right": off}.get(self.side, 0); y -= off * 0.5 if self.side == "up" else 0
        if alpha < 0.99: sp = sp.copy(); sp.putalpha(sp.getchannel("A").point(lambda v: int(v * alpha)))
        fr.paste(sp, (int(x), int(y)), sp)


# ---------------------------------------------------------------- subtitles
def chunks(words, maxw=5):
    out = []; cur = []
    for w in words:
        cur.append(w)
        if len(cur) >= maxw or re.search(r"[.,;:?!]$", w["w"]) and len(cur) >= 2: out.append(cur); cur = []
    if cur: out.append(cur)
    return out


def cap_sprite(ws, seed):
    sps = []
    for w in ws:
        txt = w["w"].strip().upper(); acc = bool(re.search(r"\d", txt))
        sps.append(typo.render(txt, "CAPN" if acc else "CAP", 86 if not acc else 92, seed, shadow=False))
    gap = 14; tw = sum(s.width for s in sps) + gap * (len(sps) - 1)
    lines = [sps]
    if tw > 960:
        h = len(sps) // 2 + len(sps) % 2; lines = [sps[:h], sps[h:]]
    rows = []
    for ln in lines:
        w = sum(s.width for s in ln) + gap * (len(ln) - 1); hh = max(s.height for s in ln); r = Image.new("RGBA", (w, hh), (0, 0, 0, 0)); x = 0
        for s in ln: r.paste(s, (x, hh - s.height), s); x += s.width + gap
        rows.append(r)
    wmax = max(r.width for r in rows); hh = sum(r.height for r in rows) + 8 * (len(rows) - 1); out = Image.new("RGBA", (wmax, hh), (0, 0, 0, 0)); y = 0
    for r in rows: out.paste(r, ((wmax - r.width) // 2, y), r); y += r.height + 8
    return fit(out, 1000)


# ---------------------------------------------------------------- audio
def synth_sfx(dst):
    os.makedirs(os.path.dirname(dst["hit"]), exist_ok=True); sr = 44100
    def save(p, a):
        a = a / max(1e-6, np.abs(a).max()) * 0.8; wf = wave.open(p, "wb"); wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr); wf.writeframes((a * 32767).astype("<i2").tobytes()); wf.close()
    t = np.arange(int(0.55 * sr)) / sr; save(dst["hit"], np.sin(2 * np.pi * (140 * np.exp(-t * 7) + 46) * t) * np.exp(-t * 6) + 0.12 * np.sin(2 * np.pi * 523 * t) * np.exp(-t * 14))
    t = np.arange(int(1.3 * sr)) / sr; rng = np.random.default_rng(4); n = rng.normal(0, 1, len(t)); k = np.hanning(240); n = np.convolve(n, k / k.sum(), "same") * np.sin(np.pi * t / 1.3) ** 2
    save(dst["riser"], n * 0.7 + 0.25 * np.sin(2 * np.pi * (220 + 220 * t / 1.3) * t) * np.sin(np.pi * t / 1.3) ** 2)
    t = np.arange(int(0.5 * sr)) / sr; n = rng.normal(0, 1, len(t)); k = np.hanning(120); n = np.convolve(n, k / k.sum(), "same") * np.sin(np.pi * t / 0.5) ** 2
    save(dst["whoosh"], n)


def build_audio(P, F, starts, ends, total, out_wav, tl):
    import tempfile
    sr = 44100; buf = np.zeros(int((total + 1) * sr), np.float32)
    for L in P["lines"]:
        with wave.open(f"{H}/voice/{F}_{L['i']}.wav") as w: a = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float32) / 32768
        s = int(starts[L["i"]] * sr); buf[s:s + len(a)] += a[:len(buf) - s]
    voice = out_wav + ".voice.wav"
    with wave.open(voice, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(buf, -1, 1) * 32767).astype("<i2").tobytes())
    sf = {k: f"{H}/v6/sfx/{k}.wav" for k in ("hit", "riser", "whoosh")}
    if not os.path.exists(sf["hit"]): synth_sfx(sf)
    TR = ["369", "836", "357", "777", "126", "370", "706", "293", "124", "301"]; tr = f"{H}/v3/music/{TR[int(re.sub(r'[^0-9]', '', F)) % 10]}.mp3"
    evs = [(max(0.0, starts[e["line"]] - (0.12 if e["type"] == "riser" else 0.0)), e["type"]) for e in P.get("sfx", [])[:2] if e["line"] in starts]
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", voice, "-ss", "3", "-i", tr]; idx = 2
    for _, ty in evs: cmd += ["-i", sf[ty]]
    fc = ["[0:a]aformat=sample_fmts=fltp:channel_layouts=stereo,asplit=2[va][vs]",
          f"[1:a]aformat=sample_fmts=fltp:channel_layouts=stereo,loudnorm=I=-21:TP=-3:LRA=7,atrim=0:{total:.2f},asetpts=PTS-STARTPTS,volume=eval=frame:volume='0.32+0.6*min(1,t/{total * 0.75:.2f})',afade=t=in:d=0.5,afade=t=out:st={total - 1.0:.2f}:d=1.0[m0]",
          "[m0][vs]sidechaincompress=threshold=0.015:ratio=7:attack=15:release=350:makeup=1[ma]"]; mix = ["[va]", "[ma]"]
    for i, (t, ty) in enumerate(evs):
        fc.append(f"[{2 + i}:a]aformat=sample_fmts=fltp:channel_layouts=stereo,volume=0.45,adelay={int(t * 1000)}|{int(t * 1000)}[e{i}]"); mix.append(f"[e{i}]")
    fc.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=longest,atrim=0:{total:.2f},alimiter=limit=0.8:level=disabled,loudnorm=I=-14.5:TP=-2:LRA=9,aresample=44100[aout]")
    sh(cmd + ["-filter_complex", ";".join(fc), "-map", "[aout]", "-c:a", "pcm_s16le", out_wav]); os.remove(voice); tl["sfx"] = [{"t": round(t, 2), "type": ty} for t, ty in evs]


# ---------------------------------------------------------------- main
def build(F, preview=False):
    D = f"{H}/v6/packs/{F}"; P = json.load(open(f"{D}/pack.json")); art = f"{H}/codex/v6/{F}"; O = f"{H}/v6/out"; os.makedirs(O, exist_ok=True)
    L = P["lines"]; n = len(L); tl = {"id": F}
    # line timing
    starts = {}; ends = {}; t = LEAD; words = []
    for l in L:
        i = l["i"]; w = f"{H}/voice/{F}_{i}.wav"; d = dur(w); starts[i] = t; ends[i] = t + d
        ws = words_for(w, l["vo"], f"{H}/v6/work/{F}/asr/{i}.json")
        for x in ws: words.append({"w": x["w"], "s": t + x["s"], "e": t + x["e"], "line": i})
        t = ends[i] + l.get("pause_after", GAP)
    voice_end = ends[L[-1]["i"]]; outro_d = dur(f"{H}/v6/outro_v6.mp4")
    # CTA line is spoken over the outro card: outro starts with the last line
    outro_start = starts[L[-1]["i"]]; total = max(voice_end + 0.8, outro_start + outro_d)
    tl.update(outro_start=round(outro_start, 2), total=round(total, 2), line_starts={k: round(v, 2) for k, v in starts.items()})
    # scenes -> spans
    sc = {s["id"]: s for s in P["scenes"]}; order = [s["id"] for s in P["scenes"] if s["kind"] != "CTA"]
    first_line = {sid: sc[sid]["lines"][0] for sid in order}; spans = {}
    groups = {}
    for sid in order: groups.setdefault(first_line[sid], []).append(sid)
    keys = sorted(groups); bounds = {}
    for gi, ln in enumerate(keys):
        a = 0.0 if gi == 0 else starts[ln]; b = outro_start if gi == len(keys) - 1 else starts[keys[gi + 1]]
        if gi < len(keys) - 1: b = max(a + 0.3, b)
        g = groups[ln]; wsum = sum(sc[s]["seconds"] for s in g); x = a
        for s in g: dd = (b - a) * sc[s]["seconds"] / wsum; spans[s] = (x, x + dd); x += dd
    # renders
    srs = []; missing = []
    for k, sid in enumerate(order):
        s = sc[sid]; ims = []
        for j, im in enumerate(s["images"]):
            a, ok = load_art(P, s, im, k * 2 + j, art); ims.append(a)
            if not ok: missing.append(im["slot"])
        srs.append(SceneRender(s, ims, spans[sid][0], spans[sid][1], k))
    tl["missing_art"] = missing
    # banners
    banners = []
    for l in L:
        b = l.get("banner")
        if not b: continue
        aw = norm(b.get("anchor_word", "")); cand = [w for w in words if w["line"] == l["i"] and aw and aw in norm(w["w"])]
        t0 = (cand[0]["s"] if cand else starts[l["i"]]) - b.get("lead_s", 0.2)
        attr = None
        if b["type"] == "QUOTE" and P.get("quotes"):
            q = next((q for q in P["quotes"] if q.get("line") == l["i"]), None)
            if q: attr = f"{q['speaker']}, {q['date']}" + (" (translated)" if q.get("translated") else "")
        banners.append(Banner(b, max(0.3, t0), l["i"] + 3, attr))
    # captions
    caps = []; prev_end = 0.0
    for ch in chunks(words):
        a = max(prev_end, ch[0]["s"] - 0.28); b = ch[-1]["e"] + 0.12; caps.append((a, b, cap_sprite(ch, len(caps) + 11), ch)); prev_end = b
    for i in range(len(caps) - 1):
        if caps[i][1] > caps[i + 1][0]: caps[i] = (caps[i][0], caps[i + 1][0], caps[i][2], caps[i][3])
    with open(f"{O}/{F}.srt", "w") as f:
        ts = lambda x: f"{int(x // 3600):02d}:{int(x % 3600 // 60):02d}:{int(x % 60):02d},{int((x % 1) * 1000):03d}"
        for k, (a, b, _, ch) in enumerate(caps, 1): f.write(f"{k}\n{ts(a)} --> {ts(b)}\n{' '.join(w['w'] for w in ch)}\n\n")
    # header + cover
    hdr = typo.render(P.get("header_text") or "ABOUT FOOTBALL", "TAG", 40, 9)
    cover = Image.open(f"{art}/S01a.png").convert("RGB").resize((W0, H0)) if os.path.exists(f"{art}/S01a.png") else srs[0].frame(0.0)
    cv = cover.convert("RGBA")
    hl = P["poster"]["headline"]; sp = fit(typo.render(hl.replace(" ", "\n", 1) if len(hl) > 14 and "\n" not in hl else hl, "SLAM", 210, 21), 980); cv.paste(sp, ((W0 - sp.width) // 2, 420), sp)
    if P["poster"].get("badge"): bd = fit(typo.render(P["poster"]["badge"], "RED", 90, 22), 800); cv.paste(bd, ((W0 - bd.width) // 2, 420 + sp.height + 30), bd)
    bg = f"{H}/brand/portrait/aboutfootball_corner_badge.png"
    if os.path.exists(bg): b_ = Image.open(bg).convert("RGBA"); cv.paste(b_, (60, 1500 - b_.height), b_)
    cover = cv.convert("RGB"); cover.save(f"{O}/{F}_cover.png")
    # audio
    build_audio(P, F, starts, ends, total, f"{O}/{F}.wav", tl)
    # outro frames via ffmpeg pipe-in
    outro = subprocess.Popen(["ffmpeg", "-v", "error", "-i", f"{H}/v6/outro_v6.mp4", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    scale = 0.5 if preview else 1.0; ow, oh = int(W0 * scale), int(H0 * scale); dst = f"{O}/{F}{'_preview' if preview else ''}.mp4"
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{ow}x{oh}", "-r", str(FPS), "-i", "-", "-i", f"{O}/{F}.wav", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-profile:v", "high",
                            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", "-t", f"{total:.3f}", dst], stdin=subprocess.PIPE)
    N = int(total * FPS); fsz = W0 * H0 * 3; oi = 0; last_outro = None
    for fi in range(N):
        t = fi / FPS
        if t >= outro_start:
            raw = outro.stdout.read(fsz)
            if len(raw) == fsz: last_outro = Image.frombytes("RGB", (W0, H0), raw)
            fr = last_outro.copy() if last_outro else srs[-1].frame(t)
        else:
            idx = max(i for i, s in enumerate(srs) if s.t0 <= t + 1e-6) if any(s.t0 <= t + 1e-6 for s in srs) else 0
            cur = srs[idx]; fr = cur.frame(t)
            if idx > 0 and t - cur.t0 < XF and cur.s["kind"] != "BLACK_BEAT":
                m = ease((t - cur.t0) / XF); prv = srs[idx - 1]
                if cur.mot == "whip":
                    off = int((1 - m) * W0); fr2 = Image.new("RGB", (W0, H0)); pv = prv.frame(min(t, prv.t1)); fr2.paste(pv, (-int(m * W0 * 0.3), 0)); fr2.paste(fr, (off, 0)); fr = fr2
                else: fr = Image.blend(prv.frame(min(t, prv.t1)), fr, m)
            fr = fr.convert("RGBA")
            if cur.s["kind"] != "BLACK_BEAT":
                for bn in banners: bn.draw(fr, t)
                for a, b, spr, _ in caps:
                    if a <= t <= b:
                        u = min(1, (t - a) / 0.12); s2 = 0.85 + 0.15 * ease(u)
                        sp = spr if s2 > 0.995 else spr.resize((int(spr.width * s2), int(spr.height * s2)), Image.BICUBIC)
                        fr.paste(sp, ((W0 - sp.width) // 2, 1290 + (spr.height - sp.height) // 2), sp); break
                fr.paste(hdr, (60, 250), hdr)
            fr = fr.convert("RGB")
            if t < 3 / FPS: fr = cover
        if scale != 1.0: fr = fr.resize((ow, oh), Image.BILINEAR)
        enc.stdin.write(fr.tobytes())
    enc.stdin.close(); enc.wait(); outro.stdout.close(); outro.terminate()
    tl.update(file=dst, scenes={k: [round(v[0], 2), round(v[1], 2)] for k, v in spans.items()}, banners=[{"text": b.b["text"], "t": round(b.t0, 2)} for b in banners], captions=len(caps))
    json.dump(tl, open(f"{O}/{F}_timeline.json", "w"), indent=1); print("built", F, dst, f"{total:.1f}s", "missing art:", len(missing), flush=True)


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    for f in a: build(f, "--preview" in sys.argv)
