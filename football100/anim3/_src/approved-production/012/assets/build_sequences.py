from pathlib import Path
from PIL import Image, ImageOps, ImageEnhance
import math

ROOT = Path(__file__).resolve().parent
SIZE = (1080, 1920)

def build(asset, seq, count, seed):
    source = Image.open(ROOT / asset).convert('RGB')
    base = ImageOps.fit(source, SIZE, method=Image.Resampling.LANCZOS, centering=(.5, .5))
    folder = ROOT.parent / seq
    for i in range(count):
        t = i / max(1, count - 1)
        # Smooth push with a small, unique handheld drift on every frame.
        zoom = .94 + .10 * t + .008 * math.sin(i * .57 + seed)
        w, h = int(SIZE[0] / zoom), int(SIZE[1] / zoom)
        frame = base.resize((w, h), Image.Resampling.LANCZOS)
        dx = int((w-SIZE[0]) * (.50 + .10 * math.sin(i * .31 + seed)))
        dy = int((h-SIZE[1]) * (.50 + .08 * math.cos(i * .27 + seed)))
        frame = frame.crop((dx, dy, dx+SIZE[0], dy+SIZE[1]))
        # A brief graphic hit at the start and end; preserve the illustrated scene.
        if i < 4:
            hit = [0.88, 1.04, 0.96, 1.02][i]
            frame = ImageOps.fit(frame, SIZE, method=Image.Resampling.LANCZOS, centering=(.5, .5))
            if hit != 1:
                nw, nh = int(SIZE[0]*hit), int(SIZE[1]*hit)
                z = frame.resize((nw, nh), Image.Resampling.LANCZOS)
                if hit < 1:
                    canvas = Image.new('RGB', SIZE, (243, 225, 179))
                    canvas.paste(z, ((SIZE[0]-nw)//2, (SIZE[1]-nh)//2))
                    frame = canvas
                else:
                    frame = z.crop(((nw-SIZE[0])//2, (nh-SIZE[1])//2, (nw+SIZE[0])//2, (nh+SIZE[1])//2))
        frame = ImageEnhance.Brightness(frame).enhance(0.985 + 0.0004 * (i % 20))
        frame.save(folder / f'f{i+1:04d}.png', format='PNG', optimize=True)

build('s01-hook-illustration.png', 's01', 36, 1.2)
build('s04-news-illustration.png', 's04', 42, 3.8)
