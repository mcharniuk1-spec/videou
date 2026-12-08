"""Generate midpoint contact from canonical or staged shots for internal review."""
from PIL import Image,ImageDraw
from pathlib import Path
import json

root = Path(__file__).parent
plan=json.loads((root.parents[2]/'plan.json').read_text())['028']
ls=[(a['id'],a['frames']) for s in plan['scenes'] for a in s['shots']]
out=Image.new('RGB',(1260,1230),'#232b40')
d=ImageDraw.Draw(out)
for i,(sid,n) in enumerate(ls):
 x,y=i%8*157,i//8*410
 paths=(root/sid/'review-frames',root.parents[1]/'028'/sid)
 p=next((x/f'f{n//2:04}.png' for x in paths if (x/f'f{n//2:04}.png').is_file()),None)
 if p is not None:
  s=Image.open(p).convert('RGB');s.thumbnail((156,350));out.paste(s,(x,y))
 d.text((x+4,y+354),f'{sid} [{n}]',fill='white')
out.save(root/'review-contact.png')
