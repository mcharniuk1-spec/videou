"""Read zero full video data. Visual investigation of public sprite thumbnails only."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json,subprocess,urllib.request
YTDLP='~/.local/bin/yt-dlp'
VIDEO=('OO8pLlxGx9Q','bkST1y3MR9c','UgUefaVajL8','Zp_uezDB0T8','7B7mCcGHYM8','upXALk4eADM')

def thumbnails(slug):
 raw = subprocess.check_output([YTDLP,'--ignore-config','--no-warnings','--skip-download','--dump-single-json',f'https://www.youtube.com/watch?v={slug}'])
 data=json.loads(raw); sprites=[f for f in data['formats'] if f.get('protocol')=='mhtml']
 if not sprites: return slug,[]
 f=max(sprites,key=lambda x:x.get('width',0)*x.get('height',0)); found=[]
 for i,fr in enumerate(f.get('fragments',[])):
  if i >= 32: break
  if not fr.get('url'): continue
  path=Path(f'scout/sprite-{slug}-{i:02}.jpg')
  with urllib.request.urlopen(fr['url'], timeout=10) as stream: path.write_bytes(stream.read())
  found.append((path.name,fr.get('duration')))
 return slug,[dict(files=found,width=f.get('width'),height=f.get('height'),rows=f.get('rows'),columns=f.get('columns'),fps=f.get('fps'))]

with ThreadPoolExecutor(4) as executor:
 out=dict(executor.map(thumbnails, VIDEO))
Path('scout/storyboards.json').write_text(json.dumps(out,indent=2)+'\n')
print({k:len(v[0]['files']) if v else 0 for k,v in out.items()})
