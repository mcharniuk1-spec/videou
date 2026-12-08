"""Write a middle-frame contact sheet for shots rendered or promoted."""
from pathlib import Path
from PIL import Image, ImageDraw
import json

SRC = Path(__file__).parent
ART = SRC.parents[1] / '072'
PLAN = json.loads((ART.parents[1] / 'plan.json').read_text())['072']


def main():
    shots = [x for s in PLAN['scenes'] for x in s['shots']]
    out = Image.new('RGB', (1020, ((len(shots)+5)//6)*322), '#182335')
    label = ImageDraw.Draw(out)
    for i, shot in enumerate(shots):
        tag = shot['id']
        mid = f"f{shot['frames']//2+1:04d}.png"
        f = ART / tag / mid
        if not f.exists():
            f = SRC / tag / 'frames' / mid
        if not f.exists():
            continue
        x,y = i%6*170,i//6*322
        with Image.open(f) as im:
            im.thumbnail((165,293));out.paste(im,(x,y))
        label.text((x+4,y+297),f'{tag}  {shot["frames"]} frames',fill='white')
    out.save(ART / 'contact.png')


if __name__ == '__main__':
    main()
