"""067 s4k1: split the 4-cel strip correctly so Kane and the steward share the shot.
Usage: fix_067.py repro|fix"""
import sys, math
sys.dont_write_bytecode = True
from pathlib import Path
from PIL import Image, ImageOps

FIX = Path(__file__).resolve().parent
SRC = FIX.parent / '067'
source = (SRC / 'render_067.py').read_text()
repro = sys.argv[1] == 'repro'
OUT = FIX / '067' / ('repro_s4k1' if repro else 's4k1')

def replace(old, new):
    global source
    assert source.count(old) == 1, old
    source = source.replace(old, new)

replace("dest=SRC/sid/'review-frames'", "dest=OUT")
if not repro:
    replace("keyframes(corrected if (SRC/corrected).exists() else sid+'/poses.png')",
            "keyframes(sid+'/poses.png',4)")
    replace("""        if poses:
            x,y=pose_position""", """        if poses:
            cast(im,poses,f,q,u)
        if False:
            x,y=pose_position""")

# strip order: 0 Kane lowering, 1 steward stop sign + point, 2 Kane seated, 3 steward hands on hips
SCALE = 1.04          # screen px per strip px, shared by all four cels
FOUR, FIVE = 430, 746 # chair centres on the plate

def ease(a, b, f):
    t = min(1, max(0, (f - a) / (b - a)))
    return .5 - .5 * math.cos(math.pi * t)

def cast(im, cels, f, q, u):
    def put(cel, x, foot, angle=0, k=SCALE):
        add(im, cel, x + 4*q, foot + 4*q, h=round(cel.height*k + 5*q + 6*u), angle=angle + 1.1*q)
    # steward stands screen-left and steers toward chair five (pointing cel mirrored)
    if f >= 12:
        if f < 26:
            put(ImageOps.mirror(cels[1]), 235 + 14*ease(12, 24, f), 1455, k=.97)
        else:
            put(cels[3], 235 - 20*ease(26, 36, f), 1455)
    if f < 26:   # crouch over chair four, then side-step to chair five
        t = ease(17, 25, f)
        put(cels[0], FOUR + (FIVE-FOUR)*t, 1330 - 70*math.sin(math.pi*t))
    else:        # drop onto chair five, small settle bounce on the beat
        drop = 1 - ease(26, 31, f)
        bounce = 16*math.sin(math.pi*min(1, max(0, (f-31)/8)))
        put(cels[2], FIVE + 2, 1306 - 75*drop - bounce)

ns = {'__file__': str(SRC / 'render_067.py'), '__name__': 'patched', 'OUT': OUT, 'cast': None}
exec(compile(source, 'render_067_patched', 'exec'), ns)
ns['cast'] = cast
add = ns['add']
OUT.mkdir(parents=True, exist_ok=True)
ns['render']('s4k1')
