from pathlib import Path
import math

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "illustrated-review" / "011-keyframe.png"
OUT = Path(__file__).resolve().parent
W, H = 1080, 1920
ART_W = W
ART_H = round(1448 * ART_W / 1086)
ART_Y = (H - ART_H) // 2

FONT = "/System/Library/Fonts/Supplemental/Verdana Bold.ttf"
title_font = ImageFont.truetype(FONT, 82)
name_font = ImageFont.truetype(FONT, 29)

source = Image.open(SOURCE).convert("RGB").resize((ART_W, ART_H), Image.Resampling.LANCZOS)


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def make_background():
    strip = Image.new("RGB", (1, H))
    pix = strip.load()
    for y in range(H):
        t = y / (H - 1)
        pix[0, y] = tuple(round(a * (1 - t) + b * t) for a, b in zip((46, 172, 252), (57, 185, 250)))
    return strip.resize((W, H))


BACKGROUND = make_background()


def centered_text(draw, xy, text, font, fill, stroke=0, stroke_fill=(0, 0, 0)):
    draw.text(xy, text, font=font, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=stroke_fill)


def rounded_card(draw, box, fill, outline, width=7, radius=26):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def frame(i):
    f = i + 1
    t = (f - 1) / 35
    base = BACKGROUND.copy()

    # Camera moves across the full supplied illustration. No character redraw or rig is used.
    if f <= 6:
        reveal = ease((f - 1) / 5)
        scale = 0.94 + 0.06 * reveal
        dx = round(10 * (1 - reveal))
        dy = round(28 * (1 - reveal))
    elif f <= 30:
        pulse = math.sin((f - 7) / 23 * math.pi)
        scale = 1.0 + 0.045 * ease((f - 13) / 17)
        dx = round(-5 * pulse)
        dy = round(-8 * ease((f - 13) / 17))
    else:
        hit = (f - 30) / 6
        scale = 1.045 + 0.10 * ease(hit)
        dx = round(20 * math.sin(hit * math.pi * 2))
        dy = round(-12 * hit)

    art = source.resize((round(ART_W * scale), round(ART_H * scale)), Image.Resampling.LANCZOS)
    x = (W - art.width) // 2 + dx
    y = ART_Y + (ART_H - art.height) // 2 + dy
    base.paste(art, (x, y))

    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)

    # Question card arrives with an elastic slam, then holds for phone readability.
    if f <= 6:
        card_t = 0.0
    elif f <= 12:
        card_t = ease((f - 7) / 5)
    else:
        card_t = 1.0
    card_y = round(-205 + 420 * card_t)
    if f > 12 and f <= 30:
        card_y += round(3 * math.sin((f - 12) * 0.5))
    if f > 30:
        card_y = 215 - round(30 * ease((f - 30) / 6))

    if f >= 5:
        rounded_card(d, (66, card_y, 1014, card_y + 198), (255, 220, 0, 255), (28, 30, 39, 255), width=9, radius=34)
        centered_text(d, (540, card_y + 66), "Staff job for", title_font, (255, 255, 255, 255), stroke=7, stroke_fill=(28, 30, 39, 255))
        centered_text(d, (540, card_y + 145), "Messi?", title_font, (255, 255, 255, 255), stroke=7, stroke_fill=(28, 30, 39, 255))

    # Small identity label clarifies the generic caricature, within the seven-word limit.
    if f >= 7:
        d.rounded_rectangle((64, 1715, 375, 1770), radius=18, fill=(28, 30, 39, 235), outline=(255, 220, 0, 255), width=4)
        centered_text(d, (219, 1742), "Lionel Messi", name_font, (255, 255, 255, 255))

    # Accent rays punctuate entry and the final hard graphic hit.
    if 7 <= f <= 12 or f >= 31:
        strength = 1.0 if f <= 12 else (f - 30) / 6
        ray_alpha = round(185 * strength)
        for n in range(12):
            if n in (3, 9):  # Keep vertical rays clear of the headline and identity tag.
                continue
            ang = 2 * math.pi * n / 12 + (f % 3) * 0.025
            r1, r2 = 610, 765
            p1 = (540 + math.cos(ang) * r1, 930 + math.sin(ang) * r1)
            p2 = (540 + math.cos(ang) * r2, 930 + math.sin(ang) * r2)
            d.line((p1, p2), fill=(255, 255, 255, ray_alpha), width=9)

    composed = Image.alpha_composite(base.convert("RGBA"), overlay).convert("RGB")
    # A brief white impact flash lands above the finished graphics, so the question stays readable.
    if f == 36:
        composed = Image.blend(composed, Image.new("RGB", (W, H), (255, 255, 255)), 0.14)
    return composed


OUT.mkdir(parents=True, exist_ok=True)
for n in range(36):
    frame(n).save(OUT / f"f{n + 1:04d}.png", format="PNG", optimize=True)

