#!/usr/bin/env python3
"""v11 neon re-edit. python3 v11/neo_edit.py NNN [NNN ...]
Re-cuts a v10 story from its own EDL and source clips: full-bleed zoom on the hero (Apple Vision face/person/saliency focus),
neon captions and key-metric chips, glitch/flash/punch transitions, a poster opening, an original synthesized bed
(synthwave or trap) plus money/goal/whistle/riser effects. Narration is the existing voice track (swap in your own later).
Writes v11/out/NNN/NNN.mp4 (+ upload copy under 10 MB, poster png, texting) and never touches v10."""
import json, os, re, subprocess, sys, wave, random
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

R = Path(__file__).resolve().parents[1]; V10 = R / "v10/production"; OUT = R / "v11/out"; HERO = R / "v11/tools/hero"
W, H, FPS, SR = 1080, 1920, 24, 44100
IMPACT = "/System/Library/Fonts/Supplemental/Impact.ttf"; BLACK = "/System/Library/Fonts/Supplemental/Arial Black.ttf"
CYAN, PINK, GOLD, WHITE = (40, 235, 255), (255, 60, 190), (255, 214, 40), (255, 255, 255)
sys.path.insert(0, str(Path(__file__).parent)); from specs import SPECS
CUR = {}
NATIVE = {"h": 1080}


def sh(*a, **k): return subprocess.run(list(map(str, a)), capture_output=True, check=True, **k).stdout
def font(p, s): return ImageFont.truetype(p, s)


# ---------------- neon drawing helpers ----------------
def glow(img, draw_fn, color, radius=14, strength=1.6):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0)); draw_fn(ImageDraw.Draw(layer), color + (255,))
    g = layer.filter(ImageFilter.GaussianBlur(radius)); g2 = layer.filter(ImageFilter.GaussianBlur(radius / 3))
    for _ in range(int(round(strength))): img.alpha_composite(g)
    img.alpha_composite(g2); return layer


def neon_text(size, text, fnt, color, fill=WHITE, stroke=6, rad=16):
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1))); b = d.textbbox((0, 0), text, font=fnt, stroke_width=stroke)
    pad = rad * 3; im = Image.new("RGBA", (b[2] - b[0] + pad * 2, b[3] - b[1] + pad * 2), (0, 0, 0, 0))
    glow(im, lambda dr, c: dr.text((pad - b[0], pad - b[1]), text, font=fnt, fill=c, stroke_width=stroke, stroke_fill=c), color, rad)
    ImageDraw.Draw(im).text((pad - b[0], pad - b[1]), text, font=fnt, fill=fill + (255,), stroke_width=2, stroke_fill=color + (255,))
    return im


def fit_font(path, text, maxw, start):
    s = start
    while s > 24 and ImageDraw.Draw(Image.new("L", (1, 1))).textlength(text, font=font(path, s)) > maxw: s -= 4
    return font(path, s)


def icon(kind, s, color):
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); w = max(3, s // 14)
    if kind == "ball":
        d.ellipse([w, w, s - w, s - w], outline=color, width=w); c = s / 2; r = s * .18
        d.polygon([(c + r * np.cos(a), c + r * np.sin(a)) for a in np.linspace(-np.pi / 2, 3 * np.pi / 2, 6)[:-1]], fill=color)
        for a in np.linspace(-np.pi / 2, 3 * np.pi / 2, 6)[:-1]: d.line([(c + r * np.cos(a), c + r * np.sin(a)), (c + s * .43 * np.cos(a), c + s * .43 * np.sin(a))], fill=color, width=w)
    elif kind == "coin":
        d.ellipse([w, w, s - w, s - w], outline=color, width=w); d.text((s / 2, s / 2), "$", font=font(BLACK, int(s * .62)), fill=color, anchor="mm")
    elif kind == "trophy":
        d.polygon([(s * .25, s * .12), (s * .75, s * .12), (s * .68, s * .5), (s * .32, s * .5)], outline=color, width=w)
        d.arc([s * .08, s * .14, s * .32, s * .4], 90, 270, fill=color, width=w); d.arc([s * .68, s * .14, s * .92, s * .4], -90, 90, fill=color, width=w)
        d.line([(s * .5, s * .5), (s * .5, s * .78)], fill=color, width=w); d.rectangle([s * .3, s * .78, s * .7, s * .88], outline=color, width=w)
    elif kind == "clock":
        d.ellipse([w, w, s - w, s - w], outline=color, width=w); d.line([(s / 2, s / 2), (s / 2, s * .2)], fill=color, width=w); d.line([(s / 2, s / 2), (s * .72, s / 2)], fill=color, width=w)
    elif kind == "whistle":
        d.ellipse([s * .1, s * .35, s * .6, s * .85], outline=color, width=w); d.rectangle([s * .5, s * .35, s * .95, s * .55], outline=color, width=w)
    elif kind == "bolt":
        d.polygon([(s * .55, s * .05), (s * .2, s * .55), (s * .48, s * .55), (s * .4, s * .95), (s * .8, s * .4), (s * .52, s * .4)], outline=color, width=w)
    else:  # star
        c = s / 2; pts = []
        for i in range(10): a = -np.pi / 2 + i * np.pi / 5; r = s * (.45 if i % 2 == 0 else .2); pts.append((c + r * np.cos(a), c + r * np.sin(a)))
        d.polygon(pts, outline=color, width=w)
    return im


def chip(text, sub, kind, color):
    big = fit_font(IMPACT, text, 520, 150); small = font(BLACK, 34)
    t = neon_text(None, text, big, color, rad=12); s = neon_text(None, sub, small, WHITE, fill=WHITE, stroke=0, rad=6)
    ic = icon(kind, 120, color + (255,)); icg = Image.new("RGBA", (180, 180), (0, 0, 0, 0)); glow(icg, lambda dr, c: dr.bitmap((30, 30), ic.split()[3].point(lambda v: 255 if v > 40 else 0), fill=c), color, 8)
    icg.alpha_composite(ic, (30, 30))
    w = 180 + max(t.width, s.width) + 30; h = max(190, t.height + s.height + 6)
    box = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
    d.rounded_rectangle([30, 30, w + 30, h + 30], 36, fill=(8, 8, 28, 190), outline=color + (255,), width=5)
    box = Image.alpha_composite(box.filter(ImageFilter.GaussianBlur(0)), Image.new("RGBA", box.size, (0, 0, 0, 0)))
    gl = Image.new("RGBA", box.size, (0, 0, 0, 0)); glow(gl, lambda dr, c: dr.rounded_rectangle([30, 30, w + 30, h + 30], 36, outline=c, width=6), color, 14); gl.alpha_composite(box); box = gl
    box.alpha_composite(icg, (22, (box.height - 180) // 2)); box.alpha_composite(t, (200, 24)); box.alpha_composite(s, (210, 24 + t.height - 14))
    return box


# ---------------- focus + framing ----------------
def vision(paths):
    out = {}
    for l in sh(HERO, "focus", *paths).decode().splitlines():
        j = json.loads(l); out[j["path"]] = j
    return out


def focus_of(j, fw, fh):
    """-> (cx, cy, hero_frac_height) in normalised frame units"""
    if j.get("face"): x, y, w, h = j["face"]; return x + w / 2, y + h / 2, h * 1.0, "face"
    if j.get("human"): x, y, w, h = j["human"]; return x + w / 2, y + h * .3, h, "human"
    if j.get("sal"): x, y, w, h = j["sal"]; return x + w / 2, y + h / 2, h, "sal"
    return .5, .5, .5, "none"


def window(f, fw, fh, k=0.0, extra=1.0):
    cx, cy, hh, kind = f
    ch = {"face": .17 / max(hh, 1e-3) * hh / .17 * 1.0}.get(kind)  # placeholder, replaced below
    if kind == "face": ch = min(1.0, max(1 / 1.9, hh / .13))            # face about 13% of the vertical frame
    elif kind == "human": ch = min(1.0, max(1 / 1.9, hh / .62))         # whole person about 62% of the frame
    else: ch = 1 / 1.25
    ch = max(ch, min(1.0, 720 / NATIVE["h"])); ch /= extra; cwf = ch * fh * 9 / 16 / fw
    if cwf > 1: ch = fw / (fh * 9 / 16) * 1.0; cwf = 1.0; ch = min(ch, 1.0)
    x0 = min(max(cx - cwf / 2, 0), 1 - cwf); y0 = min(max(cy - ch * .42, 0), 1 - ch)
    return x0, y0, cwf, ch


def probe(p):
    j = json.loads(sh("ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "json", p))["streams"][0]
    return j["width"], j["height"]


def shot_frames(media, shot, n):
    cam = media / CUR.get("sources", {}).get(shot["camera"], shot["camera"]); band = CUR.get("band"); crop = f"crop={band[2]}:{band[3]}:{band[0]}:{band[1]}," if band else ""
    still = cam.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")
    if still:
        im = Image.open(cam).convert("RGB"); im.thumbnail((2400, 2400)); fw, fh = im.size
        tmp = f"/tmp/neo_{os.getpid()}_s.png"; im.save(tmp); f = [focus_of(vision([tmp])[tmp], fw, fh)] * 2; return (im for _ in range(n)), f, (fw, fh)
    sw, sh_ = (band[2], band[3]) if band else probe(cam); NATIVE["h"] = sh_; hh = min(sh_, 1440); ww = int(round(sw * hh / sh_ / 2)) * 2
    dur = max(shot["source_out"] - shot["source_in"], .04); speed = (n / FPS) / dur
    samples = []
    for i, frac in enumerate((.1, .5, .9)):
        p = f"/tmp/neo_{os.getpid()}_{i}.png"; t = shot["source_in"] + dur * frac
        sh("ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", cam, "-frames:v", 1, "-vf", crop + "scale=960:-2", p); samples.append(p)
    v = vision(samples); foc = [focus_of(v[p], ww, hh) for p in samples]
    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{shot['source_in']:.3f}", "-t", f"{dur + .3:.3f}", "-i", str(cam), "-vf",
                             crop + f"scale={ww}:{hh},setpts=(PTS-STARTPTS)*{speed:.5f},fps={FPS}", "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)

    def gen():
        last = None
        for _ in range(n):
            b = proc.stdout.read(ww * hh * 3)
            if len(b) == ww * hh * 3: last = Image.frombytes("RGB", (ww, hh), b)
            yield last if last is not None else Image.new("RGB", (ww, hh))
        proc.stdout.close(); proc.kill()
    return gen(), foc, (ww, hh)


def lerp(a, b, t): return a + (b - a) * t


# ---------------- poster ----------------
def poster(spec, frame_img, foc):
    fw, fh = frame_img.size; x0, y0, cw, ch = window(foc, fw, fh, extra=0.72 if foc[3] == "face" else 1.0)
    crop = frame_img.crop((x0 * fw, y0 * fh, (x0 + cw) * fw, (y0 + ch) * fh)).resize((W, H), Image.LANCZOS)
    tmp = f"/tmp/neo_{os.getpid()}_hero.png"; crop.save(tmp)
    bg = crop.filter(ImageFilter.GaussianBlur(34)).convert("RGB"); bg = Image.eval(bg, lambda v: v * 48 // 100).convert("RGBA")
    tint = Image.new("RGBA", (W, H)); td = ImageDraw.Draw(tint)
    for y in range(H): a = y / H; td.line([(0, y), (W, y)], fill=(int(lerp(255, 30, a)), int(lerp(40, 60, a)), int(lerp(190, 255, a)), 85))
    bg.alpha_composite(tint); rnd = random.Random(int(spec["number"])); bok = Image.new("RGBA", (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(bok)
    for _ in range(26): x, y, r = rnd.randint(0, W), rnd.randint(300, H - 200), rnd.randint(26, 90); bd.ellipse([x - r, y - r, x + r, y + r], fill=rnd.choice([CYAN, PINK, GOLD]) + (rnd.randint(30, 70),))
    bg.alpha_composite(bok.filter(ImageFilter.GaussianBlur(10)))
    ok = sh(HERO, "cutout", tmp, tmp + ".cut.png").decode().strip() == "ok" if os.path.exists(HERO) else False
    if ok:
        cut = Image.open(tmp + ".cut.png").convert("RGBA"); a = cut.split()[3]
        rim = a.filter(ImageFilter.MaxFilter(21)).filter(ImageFilter.GaussianBlur(18)); rl = Image.new("RGBA", (W, H), CYAN + (0,)); rl.putalpha(rim.point(lambda v: min(255, v * 2))); bg.alpha_composite(rl); bg.alpha_composite(cut)
    else: bg.alpha_composite(crop.convert("RGBA"))
    d = ImageDraw.Draw(bg)
    for i, line in enumerate(spec["poster"]["head"]):
        col = (PINK if i % 2 else CYAN) if i == spec["poster"].get("hot", 1) else WHITE
        f = fit_font(IMPACT, line, 960, 230); t = neon_text(None, line, f, col if col != WHITE else CYAN, fill=WHITE, stroke=8, rad=20)
        if col != WHITE: t = neon_text(None, line, f, col, fill=GOLD if col == PINK else WHITE, stroke=8, rad=20)
        bg.alpha_composite(t, ((W - t.width) // 2, 70 + i * 235 - 20))
    y = 1330
    for i, (big, sub, kind) in enumerate(spec["poster"]["chips"][:2]):
        c = chip(big, sub, kind, [GOLD, CYAN][i]); sc = min(1, 500 / c.width); c = c.resize((int(c.width * sc), int(c.height * sc)), Image.LANCZOS)
        bg.alpha_composite(c, (60 if i == 0 else W - c.width - 60, y + i * 40 - 20))
    k = neon_text(None, spec["poster"]["kicker"], fit_font(BLACK, spec["poster"]["kicker"], 940, 58), PINK, stroke=0, rad=10); bg.alpha_composite(k, ((W - k.width) // 2, 1590))
    b = neon_text(None, "aboutfootball.uk", font(BLACK, 40), CYAN, stroke=0, rad=8); bg.alpha_composite(b, ((W - b.width) // 2, 1740))
    return bg.convert("RGB")


# ---------------- audio ----------------
def env(n, a=.002, d=.12): t = np.arange(n) / SR; return np.minimum(t / a, 1) * np.exp(-t / d)
def tone(f, dur, sh_=0.0, kind="sine"):
    t = np.arange(int(dur * SR)) / SR; ph = 2 * np.pi * np.cumsum(f * (1 + sh_ * (1 - t / dur)) if np.ndim(f) == 0 else f) / SR
    return np.sin(ph) if kind == "sine" else (2 * ((ph / (2 * np.pi)) % 1) - 1) if kind == "saw" else np.sign(np.sin(ph))
def noise(n, seed=0): return np.random.default_rng(seed).standard_normal(n)
def lp(x, a):
    from scipy.signal import lfilter
    return lfilter([a], [1, -(1 - a)], x)


def load(p, dur=None, start=0.0):
    p = Path(p)
    if not p.exists(): return np.zeros(100)
    args = ["ffmpeg", "-v", "error"] + (["-ss", start] if start else []) + (["-t", dur] if dur else []) + ["-i", p, "-f", "f32le", "-ac", "1", "-ar", SR, "-"]
    return np.frombuffer(sh(*args), np.float32).astype(float)


def fade(x, a=.01, b=.2):
    x = x.copy(); n = len(x); i = min(n, int(a * SR)); j = min(n, int(b * SR))
    if i: x[:i] *= np.linspace(0, 1, i)
    if j: x[-j:] *= np.linspace(1, 0, j)
    return x


def norm(x, peak=.9): return x / max(1e-6, np.abs(x).max()) * peak


def sfx_bank():
    """Only real recordings: football (kick, post, net, whistle, crowd, applause) and money (coins, cash). No synthesized tones."""
    S9 = R / "v9/sfx"; S11 = R / "v11/sfx"; B = {}
    roar = load(S9 / "crowd_roar.mp3"); app = load(S9 / "applause.mp3"); kick = load(S9 / "ball_kick.mp3"); post = load(S9 / "post_hit.mp3"); net = load(S9 / "net_swish.mp3")
    wh = load(S9 / "whistle_short.mp3"); whf = load(S9 / "whistle_full_time.mp3"); chant = load(S9 / "crowd_chant.mp3")
    B["kick"] = norm(fade(kick[:int(1.0 * SR)], .001, .25)) * .9; B["post"] = norm(fade(post, .001, .3)) * .9; B["net"] = norm(fade(net, .001, .15)) * .8
    B["whistle"] = norm(fade(wh, .005, .25)) * .8; B["whistle_long"] = norm(fade(whf, .005, .3)) * .8
    cr = norm(fade(roar[:int(2.8 * SR)], .25, .9)); B["cheer"] = cr * .75
    B["crowd"] = cr * .8
    B["goal"] = cr.copy(); w = B["whistle"][:int(.9 * SR)] * .5; B["goal"][:len(w)] += w
    B["goal"] = norm(B["goal"]) * .9
    B["applause"] = norm(fade(app[:int(2.2 * SR)], .05, .8)) * .75
    B["swell"] = norm(fade(roar[:int(1.5 * SR)][::-1].copy(), .6, .02)) * .6          # reversed crowd roar = natural riser
    B["chant"] = norm(fade(chant[:int(2.5 * SR)], .15, .8)) * .55
    for k, f in (("coins_clink", "coins_clink"), ("coins_handling", "coins_handling"), ("money_bag", "money_bag"), ("coins_pour", "coins_pour")): B[k] = norm(fade(load(S11 / f"{f}.mp3"), .001, .15)) * .9
    B["money"] = B["coins_clink"]
    return B


def bed(dur, m):
    """Stadium atmosphere from real crowd recordings (CC0), never musical tones. m['off'] picks a different stretch per video."""
    n = int((dur + 1) * SR); src = load(R.parent / "video_build/sfx/goal_crowd.mp3", dur=dur + 6, start=m.get("off", m.get("bpm", 0) % 40))
    if len(src) < n: src = np.concatenate([src, src[::-1]])
    x = src[:n].copy()
    from scipy.signal import butter, sosfilt
    x = sosfilt(butter(2, [120, 7000], "band", fs=SR, output="sos"), x)
    r = np.sqrt(np.mean(x ** 2)) + 1e-9; return x / r * .06


def build_audio(spec, voice, dur, cues, B):
    n = int(dur * SR) + SR; mix = np.zeros(n); vo = np.zeros(n); vo[:min(n, len(voice))] = voice[:n]
    env_v = np.convolve(np.abs(vo), np.ones(int(.12 * SR)) / int(.12 * SR), "same"); duck = 1 - .62 * np.clip(env_v / .03, 0, 1)
    b = bed(dur, spec["music"]); b = np.concatenate([np.zeros(0), b])[:n]; b = np.pad(b, (0, n - len(b)))
    b = b * (duck * .7 + .3) * 1.0; b[-int(2.2 * SR):] *= np.linspace(1, 0, int(2.2 * SR)); b[:int(.4 * SR)] *= np.linspace(0, 1, int(.4 * SR))
    mix += b + vo * 1.0
    for t, k, g in cues:
        x = B.get(k);
        if x is None: continue
        i = int(max(0, t) * SR); j = min(n, i + len(x)); mix[i:j] += x[:j - i] * g
    mix = mix[:int(dur * SR)]; return mix / max(1.0, np.abs(mix).max() / .95)



CAP_COLORS = [PINK, CYAN, (255, 120, 40), (150, 90, 255)]


def neon_caption(text, base, key, level=1.0):
    """Bottom caption as a neon tube sign: hot white core, thick coloured tube, wide multi-radius glow, glowing bar, dark soft plate.
    Numbers and the strongest word are drawn in the key colour. level 0..1 scales the glow (used for the on-flicker)."""
    words = text.split(); fnt = fit_font(IMPACT, text, 960, 132)
    if fnt.size < 96 and len(words) > 2:                       # long line: two balanced lines
        best = min(range(1, len(words)), key=lambda i: abs(len(" ".join(words[:i])) - len(" ".join(words[i:])))); lines = [words[:best], words[best:]]
        longest = max(lines, key=lambda l: len(" ".join(l))); fnt = fit_font(IMPACT, " ".join(longest), 960, 124)
    else: lines = [words]
    dm = ImageDraw.Draw(Image.new("L", (1, 1))); sp = dm.textlength(" ", font=fnt) * 1.7; lh = int(fnt.size * 1.08)
    strong = max(words, key=lambda w: (any(c.isdigit() for c in w), len(w)))
    def colour(w): return key if (any(c.isdigit() for c in w) or w == strong) else base
    sizes = [[dm.textlength(w, font=fnt) for w in ln] for ln in lines]; widths = [sum(z) + sp * (len(z) - 1) for z in sizes]
    pad = 90; Wc = int(max(widths)) + pad * 2; Hc = lh * len(lines) + pad * 2 + 40
    col = {}; core = Image.new("RGBA", (Wc, Hc), (0, 0, 0, 0)); dcore = ImageDraw.Draw(core)
    tube = {}; 
    for ci in {colour(w) for w in words}: tube[ci] = Image.new("RGBA", (Wc, Hc), (0, 0, 0, 0))
    for li, ln in enumerate(lines):
        x = (Wc - widths[li]) / 2; y = pad + li * lh
        for w, z in zip(ln, sizes[li]):
            c = colour(w); ImageDraw.Draw(tube[c]).text((x, y), w, font=fnt, fill=c + (255,), stroke_width=8, stroke_fill=c + (255,))
            dcore.text((x, y), w, font=fnt, fill=(255, 252, 255, 255), stroke_width=2, stroke_fill=(255, 255, 255, 255)); x += z + sp
    out = Image.new("RGBA", (Wc, Hc), (0, 0, 0, 0))
    plate = Image.new("RGBA", (Wc, Hc), (0, 0, 0, 0)); ImageDraw.Draw(plate).rounded_rectangle([pad - 30, pad - 8, Wc - pad + 30, Hc - pad + 4], 40, fill=(5, 4, 20, int(150 * (0.5 + .5 * level)))); out.alpha_composite(plate.filter(ImageFilter.GaussianBlur(18)))
    bar = Image.new("RGBA", (Wc, Hc), (0, 0, 0, 0)); bw = int(max(widths) * .55); by = Hc - pad + 4; ImageDraw.Draw(bar).rounded_rectangle([(Wc - bw) // 2, by, (Wc + bw) // 2, by + 8], 4, fill=base + (255,))
    for lay in list(tube.values()) + [bar]:
        for rad, k in ((46, .9), (24, 1.0), (10, 1.0)):
            g = lay.filter(ImageFilter.GaussianBlur(rad)); a = g.split()[3].point(lambda v, k=k: min(255, int(v * 1.7 * k * level))); g.putalpha(a); out.alpha_composite(g)
        t2 = lay.copy(); t2.putalpha(lay.split()[3].point(lambda v: int(v * (.65 + .35 * level)))); out.alpha_composite(t2)
    core.putalpha(core.split()[3].point(lambda v: int(v * (.6 + .4 * level)))); out.alpha_composite(core)
    return out

# ---------------- main ----------------
def srt(path):
    cues = []
    for blk in re.split(r"\n\s*\n", open(path, encoding="utf-8-sig").read().strip()):
        ln = blk.splitlines()
        if len(ln) < 3: continue
        m = re.match(r"(\d\d):(\d\d):(\d\d),(\d+) --> (\d\d):(\d\d):(\d\d),(\d+)", ln[1])
        if not m: continue
        g = list(map(int, m.groups())); cues.append((g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000, g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000, " ".join(ln[2:]).upper()))
    return cues


def build(n):
    spec = SPECS[n]; spec["number"] = n; CUR.clear(); CUR.update(spec); d = Path(spec["dir"]); d = V10 / d; media = d / "media"; out = OUT / n; out.mkdir(parents=True, exist_ok=True)
    edl = json.load(open(next(iter(sorted(d.glob("*edl*.json")))))); shots = sorted(edl["shots"], key=lambda s: s["first"]); total = max(s["end"] for s in shots)
    vf = next(iter(list(d.glob("voice-dry.wav")) + list(d.glob(f"{n}-voice.wav")))); voice = np.frombuffer(sh("ffmpeg", "-v", "error", "-i", vf, "-f", "f32le", "-ac", "1", "-ar", SR, "-"), np.float32).astype(float)
    tim = json.load(open(next(iter(list(d.glob("voice-beat-timing.json")) + list(d.glob(f"{n}-voice-timing.json")))))); beats = tim["beats"]
    cues = srt(V10 / spec["srt"]); dur = total / FPS
    # chips + cues for sound
    chips = []; sfx = [(0.0, "swell", .9), (.5, "kick", 1.0), (.6, "post", .7)]
    COIN = ["coins_clink", "coins_handling", "money_bag", "coins_pour"]; ICON_SFX = {"ball": ["net", "cheer"], "trophy": ["applause", "cheer"], "clock": ["whistle"], "whistle": ["whistle"], "bolt": ["cheer"], "star": ["applause"], "coin": ["coins_clink", "coins_handling"]}
    for ci, c in enumerate(spec["chips"]):
        t = beats[c["beat"]]["start"] + c.get("off", .45); chips.append((t, t + c.get("len", 2.3), c)); k = c.get("sfx", "ding")
        if k == "money": sfx += [(t, COIN[ci % 4], .9), (t + .12, COIN[(ci + 1) % 4], .6)]
        elif k == "goal": sfx.append((t, "goal", .9))
        elif k == "whistle": sfx.append((t, "whistle", .8))
        else:
            for j, kk in enumerate(ICON_SFX.get(c.get("icon", "star"), ["cheer"])): sfx.append((t + .08 * j, kk, .8))
    for t, k in spec.get("sfx", []): sfx.append((t, k, .8))
    vign = np.ones((H, W, 1), np.float32); yy = np.linspace(0, 1, H)[:, None, None]; vign = np.clip(0.55 + 0.45 * np.minimum(1, np.minimum(yy / .12, (1 - yy) / .22)), .55, 1.0).astype(np.float32) * np.ones((1, W, 1), np.float32)
    capc = {}
    def cap_img(text, ci_, level):
        key = (text, ci_, round(level, 1))
        if key not in capc:
            base = CAP_COLORS[ci_ % len(CAP_COLORS)]; keyc = GOLD if base != GOLD else CYAN
            capc[key] = neon_caption(text, base, keyc, level)
        return capc[key]
    chipc = {}
    # poster (first 14 frames)
    first = next(s for s in shots if s["camera"]); g0, f0, sz0 = shot_frames(media, first, 1); hero_frame = next(g0)
    if spec.get("hero"): hp = media / spec["hero"]; hi = Image.open(hp).convert("RGB"); hi.thumbnail((2400, 2400)); tmp = f"/tmp/neo_{os.getpid()}_h.png"; hi.save(tmp); f0 = [focus_of(vision([tmp])[tmp], *hi.size)]; hero_frame = hi
    pimg = poster(spec, hero_frame, f0[0] if isinstance(f0, list) else f0); pimg.save(out / f"{n}-poster-1080x1920.png"); pimg.resize((2160, 3840), Image.LANCZOS).convert("RGB").save(out / f"{n}-poster-2160x3840.jpg", quality=92)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", str(out / "silent.mp4")], stdin=subprocess.PIPE)
    brand = neon_text(None, "aboutfootball.uk", font(BLACK, 34), CYAN, stroke=0, rad=7)
    credit = neon_text(None, "FOOTAGE CREDITS IN DESCRIPTION", font(BLACK, 20), WHITE, stroke=0, rad=3)
    fn = 0; cuts = []
    for si, s in enumerate(shots):
        nfr = s["end"] - s["first"]
        if nfr <= 0: continue
        if not s["camera"]: gen = (pimg for _ in range(nfr)); foc = None
        else: gen, foc, (fw, fh) = shot_frames(media, s, nfr)
        cuts.append(s["first"] / FPS)
        for k in range(nfr):
            t = fn / FPS; fr = next(gen)
            if foc is None: base = fr
            else:
                u = k / max(1, nfr - 1); a, b_ = (foc[0], foc[1]) if u < .5 else (foc[1], foc[2] if len(foc) > 2 else foc[1]); uu = u * 2 if u < .5 else (u - .5) * 2
                f = tuple(lerp(a[i], b_[i], uu) for i in range(3)) + (a[3],); extra = 1.0 + .07 * u + .14 * max(0, 1 - k / 5)
                x0, y0, cw, chh = window(f, fr.width, fr.height, extra=extra)
                base = fr.crop((x0 * fr.width, y0 * fr.height, (x0 + cw) * fr.width, (y0 + chh) * fr.height)).resize((W, H), Image.BICUBIC)
            if fn < 14: base = pimg
            arr = np.asarray(base, np.float32) * vign
            if s["camera"] and fn >= 14 and k < 3: arr = arr * (1 - (.7, .4, .18)[k]) + 255 * (.7, .4, .18)[k]
            if s["camera"] and fn >= 14 and si % 3 == 0 and k < 4:
                sh_ = (16, 10, 6, 3)[k]; arr[:, :, 0] = np.roll(arr[:, :, 0], sh_, 1); arr[:, :, 2] = np.roll(arr[:, :, 2], -sh_, 1)
            im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
            if fn >= 14:
                im.alpha_composite(brand, (40, 40)); im.alpha_composite(credit, (44, 118))
                for (a_, b_, c) in chips:
                    if a_ <= t < b_:
                        key = id(c)
                        if key not in chipc: chipc[key] = chip(c["text"], c["sub"], c.get("icon", "star"), {"cyan": CYAN, "pink": PINK, "gold": GOLD}[c.get("color", "cyan")])
                        ch_ = chipc[key]; p = min(1, (t - a_) / .22); off = int((1 - (1 - (1 - p) ** 3)) * 700) if False else int((1 - p) ** 3 * 800); q = min(1, (b_ - t) / .2); off2 = int((1 - q) ** 2 * -800)
                        im.alpha_composite(ch_, (max(0, (W - ch_.width) // 2) + off + off2, 230))
                for ci_, (a_, b_, txt) in enumerate(cues):
                    if a_ <= t < b_ + .08:
                        age = t - a_; level = (.35, 1.0, .55, 1.0, .8)[int(age * FPS)] if age * FPS < 5 else 1.0
                        ci = cap_img(txt, ci_, level); pop = max(0, 1 - age / .14); sc = 1 + .22 * pop; ci2 = ci.resize((int(ci.width * sc), int(ci.height * sc)), Image.BILINEAR) if pop > 0 else ci
                        im.alpha_composite(ci2, ((W - ci2.width) // 2, 1290 - ci2.height // 2)); break
            enc.stdin.write(im.convert("RGB").tobytes()); fn += 1
    enc.stdin.close(); enc.wait()
    for i, t in enumerate(cuts[1:]): sfx.append((t - .02, ("kick", "net", "post", "kick")[i % 4], .42 if i % 2 else .55))
    for i, t in enumerate(cuts[1:]):
        if i % 5 == 3: sfx.append((t, "cheer", .35))
    audio = build_audio(spec, voice, dur, sfx, sfx_bank()); wav = out / "mix.wav"
    with wave.open(str(wav), "wb") as w_: w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(SR); w_.writeframes((audio * 32767).astype(np.int16).tobytes())
    final = out / f"{n}-neo.mp4"
    m = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(wav), "-af", "loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    mj = json.loads(m[m.rfind("{"):m.rfind("}") + 1])
    ln = f"loudnorm=I=-14:TP=-1.5:LRA=9:measured_I={mj['input_i']}:measured_TP={mj['input_tp']}:measured_LRA={mj['input_lra']}:measured_thresh={mj['input_thresh']}:offset={mj['target_offset']}:linear=true,aresample=44100"
    sh("ffmpeg", "-v", "error", "-y", "-i", out / "silent.mp4", "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", ln, "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", final)
    vb = int((9.0e6 * 8 / dur - 128000) / 1000)
    sh("ffmpeg", "-v", "error", "-y", "-i", final, "-c:v", "libx264", "-preset", "slow", "-b:v", f"{vb}k", "-maxrate", f"{vb * 13 // 10}k", "-bufsize", f"{vb * 2}k", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-ar", 44100, "-movflags", "+faststart", out / f"{n}-neo-upload.mp4")
    (out / "silent.mp4").unlink(); wav.unlink()
    print(n, f"{dur:.1f}s", f"{final.stat().st_size / 1e6:.1f}MB", "cuts", len(cuts), flush=True)


if __name__ == "__main__":
    for a in sys.argv[1:]: build(a)
