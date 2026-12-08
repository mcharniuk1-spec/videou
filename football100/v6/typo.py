#!/usr/bin/env python3
"""About Football v6 type system: chunky, extruded, slightly torn (ragged) comic lettering built from the system
Impact / Arial Black fonts (no downloads). render(text, style) -> RGBA sprite.
Styles: SLAM (yellow headline), NUM (white big number), TAG (black on torn cream paper), QUOTE (quote card), RED (alert/news burst), CAP (subtitle, thin extrude)."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

IMPACT = "/System/Library/Fonts/Supplemental/Impact.ttf"
BLACK = "/System/Library/Fonts/Supplemental/Arial Black.ttf"
INK = (27, 27, 27)

STYLES = {
    "SLAM": dict(font=IMPACT, face=(255, 217, 15), ext=(214, 70, 28), ext2=(120, 28, 14), depth=14, direction=(1, 1), outline=7, rag=0.34, skew=-0.10, hl=(255, 248, 190)),
    "NUM": dict(font=IMPACT, face=(255, 255, 255), ext=(34, 122, 214), ext2=(14, 44, 110), depth=16, direction=(1, 1), outline=8, rag=0.30, skew=-0.08, hl=(220, 240, 255)),
    "RED": dict(font=IMPACT, face=(255, 255, 255), ext=(222, 36, 48), ext2=(110, 12, 20), depth=12, direction=(1, 1), outline=7, rag=0.36, skew=-0.12, hl=(255, 214, 214)),
    "TAG": dict(font=BLACK, face=(27, 27, 27), ext=None, ext2=None, depth=0, direction=(1, 1), outline=0, rag=0.0, skew=0.0, hl=None, paper=(250, 240, 214)),
    "QUOTE": dict(font=IMPACT, face=(27, 27, 27), ext=None, ext2=None, depth=0, direction=(1, 1), outline=0, rag=0.0, skew=0.0, hl=None, paper=(255, 244, 214), accent=(222, 36, 48)),
    "CAPN": dict(font=IMPACT, face=(255, 217, 15), ext=(20, 20, 20), ext2=(0, 0, 0), depth=5, direction=(1, 2), outline=5, rag=0.0, skew=0.0, hl=None),
    "CAP": dict(font=IMPACT, face=(255, 255, 255), ext=(20, 20, 20), ext2=(0, 0, 0), depth=5, direction=(1, 2), outline=5, rag=0.0, skew=0.0, hl=None),
}


def _noise(shape, seed, scales=(5, 11, 23)):
    rng = np.random.default_rng(seed)
    h, w = shape
    acc = np.zeros(shape, np.float32)
    for i, s in enumerate(scales):
        g = rng.random((max(2, h // s + 2), max(2, w // s + 2))).astype(np.float32)
        im = Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        acc += np.asarray(im, np.float32) / 255.0 / (i + 1)
    acc -= acc.min(); acc /= max(acc.max(), 1e-6)
    return acc


def _rag(mask, amp, seed):
    if amp <= 0: return mask
    a = np.asarray(mask.filter(ImageFilter.GaussianBlur(1.6)), np.float32) / 255.0
    n = _noise(a.shape, seed)
    r = a + (n - 0.5) * amp * 1.6
    return Image.fromarray(((r > 0.5) * 255).astype(np.uint8))


def _dilate(mask, r):
    if r <= 0: return mask
    m = mask.filter(ImageFilter.GaussianBlur(r * 0.7))
    return m.point(lambda v: 255 if v > 40 else 0)


def _shift(mask, dx, dy):
    return ImageChops.offset(mask, dx, dy)


def _text_mask(text, font_path, size, pad, line_gap=0.92):
    font = ImageFont.truetype(font_path, size)
    lines = text.split("\n")
    ws = [font.getbbox(l)[2] - font.getbbox(l)[0] for l in lines]
    lh = int(size * line_gap)
    W = max(ws) + pad * 2; H = lh * len(lines) + pad * 2 + int(size * 0.25)
    im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        x = (W - ws[i]) // 2 - font.getbbox(l)[0]
        d.text((x, pad + i * lh), l, font=font, fill=255)
    return im


def render(text, style="SLAM", size=160, seed=3, shadow=True):
    s = STYLES[style]
    if s.get("paper"): return _paper(text, style, size, seed)
    pad = int(s["depth"] + s["outline"] + size * 0.18)
    M = _text_mask(text.upper(), s["font"], size, pad)
    face = _rag(M, s["rag"] * min(1.0, size / 170.0), seed)
    W, H = face.size
    ring = _dilate(face, s["outline"])
    dx, dy = s["direction"]
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if shadow:
        sh = _shift(_dilate(face, s["outline"] + s["depth"] // 2), s["depth"] + 8, s["depth"] + 12).filter(ImageFilter.GaussianBlur(9))
        sh = sh.point(lambda v: int(v * 0.55))
        out.paste(Image.new("RGBA", (W, H), (0, 0, 0, 255)), (0, 0), sh)
    if s["depth"] > 0:
        sil = Image.new("L", (W, H), 0)
        for i in range(0, s["depth"] + 1):
            sil = ImageChops.lighter(sil, _shift(ring, dx * i, dy * i))
        out.paste(Image.new("RGBA", (W, H), INK + (255,)), (0, 0), sil)
        for i in range(s["depth"], 0, -1):
            t = i / s["depth"]
            col = tuple(int(s["ext"][k] * (1 - t) + s["ext2"][k] * t) for k in range(3))
            out.paste(Image.new("RGBA", (W, H), col + (255,)), (0, 0), _shift(face, dx * i, dy * i))
    out.paste(Image.new("RGBA", (W, H), INK + (255,)), (0, 0), ring)
    out.paste(Image.new("RGBA", (W, H), s["face"] + (255,)), (0, 0), face)
    if s["hl"]:
        hl = ImageChops.subtract(face, _shift(face, 3, 4)).filter(ImageFilter.GaussianBlur(0.6))
        out.paste(Image.new("RGBA", (W, H), s["hl"] + (255,)), (0, 0), hl.point(lambda v: min(255, v * 2)))
    if s["skew"]:
        k = s["skew"]
        out = out.transform((int(W + abs(k) * H), H), Image.AFFINE, (1, k, -k * H if k > 0 else 0, 0, 1, 0), Image.BICUBIC)
    bb = out.getbbox()
    return out.crop(bb) if bb else out


def _torn_rect(w, h, seed, amp=7):
    rng = np.random.default_rng(seed)
    m = np.zeros((h, w), np.uint8); m[amp:h - amp, amp:w - amp] = 255
    im = Image.fromarray(m)
    return _rag(im, 0.0, seed) if False else Image.fromarray(((np.asarray(im.filter(ImageFilter.GaussianBlur(3)), np.float32) / 255 + (_noise((h, w), seed, (4, 9, 17)) - 0.5) * 0.9) > 0.5).astype(np.uint8) * 255)


def _paper(text, style, size, seed):
    s = STYLES[style]
    font = ImageFont.truetype(s["font"], size)
    lines = text.upper().split("\n") if style == "TAG" else text.split("\n")
    ws = [font.getbbox(l)[2] - font.getbbox(l)[0] for l in lines]
    lh = int(size * 1.05)
    padx, pady = int(size * 0.55), int(size * 0.35)
    extra = int(size * 0.8) if style == "QUOTE" else 0
    W = max(ws) + padx * 2 + extra; H = lh * len(lines) + pady * 2
    big = Image.new("RGBA", (W + 40, H + 40), (0, 0, 0, 0))
    rect = _torn_rect(W, H, seed)
    shadow = _shift(rect, 8, 10).filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * 0.5))
    big.paste(Image.new("RGBA", (W, H), (0, 0, 0, 255)), (14, 14), shadow)
    edge = _dilate(rect, 4)
    big.paste(Image.new("RGBA", (W, H), INK + (255,)), (10, 10), edge)
    big.paste(Image.new("RGBA", (W, H), s["paper"] + (255,)), (10, 10), rect)
    d = ImageDraw.Draw(big)
    for i, l in enumerate(lines):
        x = 10 + extra + (W - extra - ws[i]) // 2 - font.getbbox(l)[0]
        d.text((x, 10 + pady + i * lh), l, font=font, fill=s["face"] + (255,))
    if style == "QUOTE":
        qf = ImageFont.truetype(IMPACT, int(size * 2.2))
        d.text((10 + 14, 10 - int(size * 0.35)), "“", font=qf, fill=s["accent"] + (255,))
    bb = big.getbbox()
    return big.crop(bb) if bb else big


if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "specimen.png"
    bg = Image.new("RGB", (1080, 1920), (60, 130, 200))
    d = ImageDraw.Draw(bg)
    for y in range(0, 1920, 40):
        d.rectangle((0, y, 1080, y + 20), fill=(56, 122, 190))
    rows = [("SLAM", "985 GOALS.\nSTILL RESTED?", 150), ("NUM", "19 IN 13", 200), ("RED", "BREAKING", 150), ("TAG", "Harry Kane, 32", 70), ("QUOTE", "I am not finished yet.", 64), ("CAP", "NO SHOTS, LOTS OF BOOS", 90)]
    y = 40
    for i, (st, tx, sz) in enumerate(rows):
        sp = render(tx, st, sz, seed=i + 3)
        if sp.width > 1000: sp = sp.resize((1000, int(sp.height * 1000 / sp.width)))
        bg.paste(sp, ((1080 - sp.width) // 2, y), sp)
        d.text((30, y), st, fill=(255, 255, 255))
        y += sp.height + 60
    bg.save(out); print(out)
