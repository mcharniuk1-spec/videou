import concurrent.futures
import io
from pathlib import Path
import re
import urllib.request

from PIL import Image, ImageDraw

html = Path('qa/fsgc-album.html').read_text()
pattern = r'(?:https:)?(//live.staticflickr.com/[0-9]+/(\d{10,12})_[a-f0-9]{10}(?:_[a-z])?\.jpg)'
links = dict((photo, 'https:' + link) for link, photo in re.findall(pattern, html))

def get(link):
    try:
        with urllib.request.urlopen(link, timeout=10) as response:
            return Image.open(io.BytesIO(response.read())).convert('RGB')
    except OSError:
        return Image.new('RGB', (214, 136), '#373a44')

sheet = Image.new('RGB', (1100, 780), '#111822')
draw = ImageDraw.Draw(sheet)
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
    for i, (photo, image) in enumerate(zip(links, pool.map(get, links.values()))):
        x,y=i%5*220,i//5*156
        image.thumbnail((214,136))
        sheet.paste(image,(x,y+17))
        draw.text((x+3,y+1),photo,fill='white')
sheet.save('qa/fsgc-contact.jpg',quality=92)
Path('qa/fsgc-public-photo-links.txt').write_text(''.join(f'{photo}\t{href}\n' for photo,href in links.items()))
