"""096/s6k1: cut fan/walker cels by connected drawing (no stray boot/hand) and keep the fan clear of 'Hull'.
Runs a modified copy of ../096/compose.py; writes only to fixwork/096/s6k1."""
import sys, json
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
H = Path(__file__).resolve().parents[1]
src = (H / '096/compose.py').read_text()
old = "out = folder / 'frames'\n    out.mkdir(exist_ok=True)"
assert src.count(old) == 1
src = src.replace(old, f"out = Path({str(H / 'fixwork/096')!r}) / shot\n    out.mkdir(parents=True, exist_ok=True)")
old = "spec = json.loads((folder / 'motion.json').read_text())"
assert src.count(old) == 1
src = src.replace(old, "spec = retime(json.loads((folder / 'motion.json').read_text()))")

def retime(spec):
    walker, fan = spec['tracks']
    # smaller by about 9 percent, same foot line, fan's left edge stays right of the sign (x<=396)
    walker['height'] = 654
    walker['x'] = [[1, 945], [12, 912], [23, 905], [35, 895], [45, 892]]
    walker['y'] = [[f, y + 33] for f, y in walker['y']]
    fan['height'] = 595
    fan['x'] = [[1, 575], [9, 575], [10, 575], [19, 580], [20, 640], [30, 660], [31, 690], [45, 705]]
    fan['y'] = [[f, y + 29] for f, y in fan['y']]
    return spec

def load_strip(source, count, height, gutters=None, boxes=None, matte=None, heights=None):
    image = Image.open(source).convert('RGBA')
    rgba = np.asarray(image)
    labels, n = ndimage.label(rgba[..., 3] > 20, structure=np.ones((3, 3)))
    slices = ndimage.find_objects(labels)
    sizes = np.bincount(labels.ravel())
    main = sorted(sorted(range(1, n + 1), key=lambda i: -sizes[i])[:count], key=lambda i: slices[i-1][1].start)
    centres = [(slices[i-1][1].start + slices[i-1][1].stop) / 2 for i in main]
    groups = [[i] for i in main]
    for i in range(1, n + 1):
        if i not in main and sizes[i] > 20:
            ys, xs = slices[i-1]
            # marks beside a pose go to the pose whose drawing is horizontally nearest
            gap = [max(slices[m-1][1].start - xs.stop, xs.start - slices[m-1][1].stop, 0) for m in main]
            groups[int(np.argmin(gap))].append(i)
    result = []
    for group in groups:
        pix = rgba.copy()
        pix[~np.isin(labels, group), 3] = 0
        cel = Image.fromarray(pix)
        cel = cel.crop(cel.getbbox())
        result.append(g['shade_cel'](cel, height, matte))
    assert len(result) == count
    return result

g = {'__name__': 'patched', '__file__': str(H / '096/compose.py')}
exec(compile(src, 'patched_compose', 'exec'), g)
g['load_strip'] = load_strip
g['retime'] = retime
sys.argv = ['x', 's6k1']
g['main']()
