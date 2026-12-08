import concurrent.futures
import hashlib
from io import BytesIO
from pathlib import Path
import urllib.parse
import urllib.request
from PIL import Image,ImageDraw,ImageOps

files={'314':'52340205260','329':'52340012938','343':'52340204680','363':'52339775316','389':'52340012013','472':'52340011233'}

def get(item):
    n, flickr = item
    name=f'L-22-09-06-A-{n}_({flickr}).jpg'
    digest=hashlib.md5(name.encode()).hexdigest()
    base=f'https://upload.wikimedia.org/wikipedia/commons/'; sub=f'{digest[0]}/{digest[:2]}/{urllib.parse.quote(name)}'
    url=base+'thumb/'+sub+'/960px-'+urllib.parse.quote(name)
    request=urllib.request.Request(url,headers={'User-Agent':'AboutFootball editorial research (official source attribution)'})
    with urllib.request.urlopen(request,timeout=20) as response:
        data = response.read()
        Image.open(BytesIO(data)).verify()
    (Path('qa')/f'dol-{n}-photo.jpg').write_bytes(data)
    return n, base+sub

with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    for i, url in pool.map(get,files.items()): print(i,url)
out=Image.new('RGB',(960,496),'#14202d')
for i,n in enumerate(files):
    x=(i%3)*320;y=(i//3)*248
    out.paste(ImageOps.contain(Image.open(Path('qa')/f'dol-{n}-photo.jpg'),(320,218)),(x,y+22))
    ImageDraw.Draw(out).text((x+6,y+4),n,fill='white')
out.save('qa/dol-signing-contact.jpg')
