"""059 s4k3: stand the actors lower so Arteta's head clears the whole "Arteta: eight minutes" sign.
Same plate, cels, keys and punch-out; usage: python3 -B fix_059_s4k3.py"""
from common import SRC, patch_dir, load
import json

DROP, TRAVEL = 140, 0.35      # px lower; less rightward drift so Haughey stays inside the frame
OUT = patch_dir('059', 's4k3')
ns = load(SRC / '059/compose.py', [
    ("out = folder / 'frames'", "out = OUT"),
    ("spec = json.loads((folder / 'motion.json').read_text())", "spec = adjust(json.loads((folder / 'motion.json').read_text()))"),
])

def adjust(spec):
    track = spec['tracks'][0]
    track['y'] = [[f, y + DROP] for f, y in track['y']]
    track['travel_dx'] = TRAVEL
    return spec

ns.update(OUT=OUT, adjust=adjust)
# drop slivers of the neighbouring cel: keep only alpha blobs above 4% of the biggest one
import numpy as np
from PIL import Image
from scipy import ndimage
_strip = ns['load_strip']
def clean_strip(*a, **k):
    out = []
    for cel in _strip(*a, **k):
        al = np.array(cel.getchannel('A'))
        lab, n = ndimage.label(al > 20, structure=np.ones((3, 3)))
        sizes = ndimage.sum(np.ones_like(al), lab, range(1, n + 1))
        keep = np.isin(lab, 1 + np.where(sizes > .04 * sizes.max())[0])
        grown = ndimage.binary_dilation(keep, iterations=3)
        cel.putalpha(Image.fromarray(np.where(grown, al, 0).astype('uint8')))
        out.append(cel)
    return out
ns['load_strip'] = clean_strip
import sys
sys.argv = ['x', 's4k3']
ns['main']()
