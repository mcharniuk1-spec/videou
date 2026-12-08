from pathlib import Path
import math
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).parent
ASSETS = ROOT / "assets"
W, H = 1080, 1920
INK = (24, 24, 27)
CREAM = (255, 245, 210)
FONT = "/System/Library/Fonts/Supplemental/Verdana Bold.ttf"

def cover(name):
    im = Image.open(ASSETS / name).convert("RGB")
    scale = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * scale), round(im.height * scale)), Image.Resampling.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2
    return im.crop((x, y, x + W, y + H))

def camera(base, i, n, strength=0.045, pan=(0, 0)):
    t = i / max(1, n - 1)
    z = 1.0 + strength * t + 0.006 * math.sin(i * 0.43)
    dw, dh = round(W * z), round(H * z)
    im = base.resize((dw, dh), Image.Resampling.LANCZOS)
    dx = round((dw - W) / 2 + pan[0] * math.sin(i * 0.17) + i)
    dy = round((dh - H) / 2 + pan[1] * math.cos(i * 0.15))
    out = Image.new("RGB", (W, H), (15, 35, 92))
    out.paste(im, (-dx, -dy))
    return out

def save(folder, i, im, n):
    # Brief cream flash as the OUT transition, matching the other staged sequences.
    if i == n - 1:
        im = Image.new("RGB", (W, H), (255, 246, 222))
    dest = ROOT / folder / f"f{i + 1:04d}.png"
    dest.parent.mkdir(parents=True, exist_ok=True)
    im.save(dest, format="PNG", optimize=False, compress_level=1)

def s04():
    base, n = cover("s04-interview.png"), 42
    for i in range(n):
        im = camera(base, i, n, 0.035, (5, 4))
        if 30 <= i < 37:
            d = ImageDraw.Draw(im)
            d.ellipse((595, 640, 970, 1050), outline=(255, 221, 75), width=9)
        save("s04", i, im, n)

def s05():
    base, n = cover("s05-poll.png"), 36
    for i in range(n):
        im = camera(base, i, n, 0.052, (4, 3))
        # Pulse the split vote bars with a moving highlight, while retaining generated art.
        if 7 <= i < 31:
            d = ImageDraw.Draw(im)
            x = 170 + ((i * 29) % 610)
            d.line((x, 1100, x + 56, 1100), fill=(255, 255, 245), width=7)
        save("s05", i, im, n)

def s06():
    base, n = cover("s06-comic2.png"), 48
    for i in range(n):
        im = camera(base, i, n, 0.055, (7, 5))
        d = ImageDraw.Draw(im)
        # Highlight the paired boots during the matching-pair reveal.
        if 13 <= i < 33:
            pulse = round(6 + 2 * math.sin(i * 0.8))
            d.ellipse((425 - pulse, 720 - pulse, 1015 + pulse, 1030 + pulse), outline=(255, 219, 68), width=7)
        if 35 <= i < 43:
            f = ImageFont.truetype(FONT, 46)
            label = "Back-to-back Golden Boot"
            box = d.textbbox((0, 0), label, font=f)
            x = (W - (box[2] - box[0])) // 2
            d.rounded_rectangle((x - 23, 1565, x + box[2] - box[0] + 23, 1643), radius=18, fill=CREAM, outline=INK, width=6)
            d.text((x, 1575), label, font=f, fill=INK)
        save("s06", i, im, n)

def s07():
    base, n = cover("s07-stats.png"), 36
    for i in range(n):
        # Pan from the upper boot + 2 to the lower trophy + 1.
        if i < 18:
            region = base.crop((0, 0, W, 1120)).resize((W, H), Image.Resampling.LANCZOS)
            local_i, local_n = i, 18
        else:
            region = base.crop((0, 800, W, H)).resize((W, H), Image.Resampling.LANCZOS)
            local_i, local_n = i - 18, 18
        im = camera(region, local_i, local_n, 0.035, (2, 2))
        save("s07", i, im, n)

if __name__ == "__main__":
    for render in (s04, s05, s06, s07):
        render()
