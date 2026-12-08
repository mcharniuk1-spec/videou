"""Use Soudi's continuous real match footage in place of the two prior stills."""

from pathlib import Path
import runpy

from PIL import Image, ImageDraw, ImageOps

HERE = Path(__file__).resolve().parent
EPISODE = HERE.parents[1]
previous = runpy.run_path(str(HERE.parent / 'render.py'))


def save_poster():
    with Image.open(EPISODE / 'media/soto-grado-match.jpg') as photo:
        referee = photo.convert('RGB').crop((176, 771, 362, 1071))
    badge_path = EPISODE.parents[2] / 'brand/portrait/aboutfootball_corner_badge.png'
    with Image.open(badge_path) as source:
        brand = source.convert('RGBA')
    art = previous['artwork']
    for scale, name in ((1, 'poster.jpg'), (2, 'poster-4k.jpg')):
        canvas = previous['portrait'](scale).copy()
        size = (227 * scale, 304 * scale)
        panel = ImageOps.fit(referee, size, centering=(.5, .15))
        border = 5 * scale
        panel = ImageOps.expand(panel, border=border, fill='#ffda65')
        mask = Image.new('L', panel.size)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, panel.width-1, panel.height-1),
                                              radius=17 * scale, fill=255)
        canvas.paste(panel, (72 * scale, 775 * scale), mask)
        art(canvas, 'A PENALTY?', 1170, scale, point_size=124)
        art(canvas, 'THEN RED.', 1305, scale, colour='#ff5a47', point_size=148)
        art(canvas, '88′', 1490, scale, colour='#ffdb63', point_size=122)
        brand_scaled = ImageOps.contain(brand, (260 * scale, 90 * scale))
        canvas.paste(brand_scaled, ((canvas.width - brand_scaled.width) // 2, 1665 * scale), brand_scaled)
        canvas.save(HERE / name, quality=94, subsampling=0)


def render():
    shots = list(previous['SHOTS'])
    shots[0] = ('motion', 1.71, 57.10)
    shots[-2] = ('motion', 26.95, 48.20)
    previous['main'](HERE, shots, ((491, 528, 'cel-cards.png'),))
    save_poster()
    runpy.run_path(str(HERE / 'mix.py'))['main']()


if __name__ == '__main__':
    render()
