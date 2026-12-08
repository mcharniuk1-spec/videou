"""Composite Pat's drawn actions and the descending tape at 24 fps."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps

SRC = Path(__file__).parent

LANCZOS = Image.Resampling.LANCZOS


def main():
    plate = ImageOps.fit(Image.open(SRC / 'plate-wide.png').convert('RGBA'), (1080, 1920), LANCZOS)
    strip = Image.open(SRC / 'poses.png').convert('RGBA')
    edges = [round(strip.width * x) for x in (0, .254, .491, .729, 1)]
    cels = []
    for left, right in zip(edges, edges[1:]):
        cel = strip.crop((left, 0, right, strip.height))
        cel = cel.crop(cel.getchannel('A').point(lambda a: 255 if a > 140 else 0).getbbox())
        h = 620
        cels.append(cel.resize((round(cel.width * h / cel.height), h), LANCZOS))
    destination = SRC / 'review-frames'
    destination.mkdir(exist_ok=True)
    for f in range(1, 45):
        phase = sum(f >= i for i in (12, 23, 34))
        local_frame = f - (1, 12, 23, 34)[phase]
        cel = cels[phase].rotate(2.2 - .43 * local_frame, Image.Resampling.BICUBIC,
                                 expand=True)
        im = plate.copy()
        x = 675 - cel.width // 2
        y = 1105 - cel.height + 2 * local_frame
        if phase:
            anchor = (x + round(cel.width * .86), y + round(cel.height * .51))
            end = (anchor[0] + (f - 12) // 3, min(1430, anchor[1] + 30 + 18 * (f - 12)))
            draw = ImageDraw.Draw(im)
            draw.line((anchor, end), fill='#252438', width=8)
            draw.line((anchor, end), fill='#ffcb5c', width=4)
            draw.ellipse((end[0] - 6, end[1] - 6, end[0] + 6, end[1] + 6),
                         fill='#ffcb5c', outline='#252438', width=2)
        im.alpha_composite(cel, (x, y))
        im.convert('RGB').save(destination / f'f{f:04d}.png', compress_level=2)


if __name__ == '__main__':
    main()
