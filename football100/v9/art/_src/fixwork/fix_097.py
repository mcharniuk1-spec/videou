"""097/s6k2: cut the pose sheet at its real panel frames and drop the black frame lines.
Runs a modified copy of ../097/render.py; writes only to fixwork/097/s6k2."""
import sys
sys.dont_write_bytecode = True
from pathlib import Path
from PIL import Image
H = Path(__file__).resolve().parents[1]
src = (H / '097/render.py').read_text()
old = "target = folder / 'review-frames'\n    target.mkdir(exist_ok=True)"
assert src.count(old) == 1
src = src.replace(old, f"target = Path({str(H / 'fixwork/097')!r}) / sid\n    target.mkdir(parents=True, exist_ok=True)")
g = {'__name__': 'patched', '__file__': str(H / '097/render.py')}
exec(compile(src, 'patched_render', 'exec'), g)

def split(im, count, sid):
    assert sid == 's6k2' and count == 5 and im.size == (2172, 724)
    # interiors between the sheet's frame lines (x 3-6, 468-471, 865-868, 1179-1182, 1654-1657, 2164-2167)
    for left, right in ((7, 468), (472, 865), (869, 1179), (1183, 1654), (1658, 2164)):
        c = im.crop((left + 3, 11, right - 3, 711))
        c.putalpha(c.getchannel('A').point(lambda a: min(255, max(0, round((a - 132) * 255 / 123)))))
        x0, _, x1, _ = c.getbbox()
        # keep the old full-sheet-height canvas (rows 5-717) so figure size and footing do not change
        canvas = Image.new('RGBA', (x1 - x0, 712))
        canvas.alpha_composite(c.crop((x0, 0, x1, c.height)), (0, 6))
        yield canvas

g['split'] = split
g['render']('s6k2')
