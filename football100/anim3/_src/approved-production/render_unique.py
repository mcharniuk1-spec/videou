"""Render planned review sequences from approved full-illustration key art."""
import hashlib, json, math, sys, subprocess
from pathlib import Path
from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[3]
PLAN = json.loads((ROOT / 'codex/v3/plan_v3.json').read_text())
DEST = Path(__file__).resolve().parent

def render(vid, sid):
    spec = next(s for s in PLAN[vid]['sequences'] if s['id'] == sid)
    n = spec['frames']
    asset = DEST / vid / 'art' / f'{sid}.png'
    out = DEST / vid / sid
    out.mkdir(exist_ok=True)
    guard = 4 if spec['origin'] == 'v3' else 6
    end = n - 1
    phase = (int(sid[1:]) % 5) * .43
    z = f'1.011+0.052*sin(PI*on/({end}*1.72)+{phase})^2'
    x = f'iw/2-iw/zoom/2+12*sin(on*0.16+{phase})'
    y = f'ih/2-ih/zoom/2+14*cos(on*0.14+{phase})'
    filters = ('scale=2160:3840:force_original_aspect_ratio=increase:flags=lanczos,crop=2160:3840,'
               f"zoompan=z='{z}':x='{x}':y='{y}':d={n}:s=1080x1920:fps=24,"
               f'fade=t=in:s=0:n={guard}:color=0x202844,'
               f'fade=t=out:s={end-guard}:n={guard+1}:color=0x202844,setsar=1,format=rgb24')
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',str(asset),'-vf',filters,'-frames:v',str(n),
                    '-compression_level','2',str(out/'f%04d.png')],check=True)
    frames=sorted(out.glob('f*.png'))
    assert [f.name for f in frames]==[f'f{i:04}.png' for i in range(1,n+1)]
    assert len({hashlib.sha256(f.read_bytes()).digest() for f in frames}) == n, (vid, sid, "duplicate")
    thumbs=[]
    for f in frames:
        with Image.open(f) as im:
            assert im.format=='PNG' and im.mode=='RGB' and im.size==(1080,1920),f
            thumbs.append(im.convert('L').resize((54,96)))
    assert all(ImageChops.difference(a,b).getbbox() for a,b in zip(thumbs,thumbs[1:])),(vid,sid)
    print(f'{vid}/{sid}: {n} distinct 1080x1920 RGB PNGs',flush=True)

if __name__=='__main__':
    for s in sys.argv[2:]:render(sys.argv[1],s)
