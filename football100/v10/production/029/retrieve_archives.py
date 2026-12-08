#!/usr/bin/env python3
"""Retrieve only the hand-verified freely licensed archive originals for 029."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
ARCHIVE = HERE / 'archive'
FILES = (
    ('kane-ghana.jpg', 'Harry_Kane_England_v_Ghana_23_June_2026-207.jpg', 'Bryan Berlin / WikiPortraits', 'CC BY-SA 4.0', '2026-06-23', 'England v Ghana'),
    ('shilton-derby.png', 'Peter_Shilton.png', 'Nicholas Graham Hodder / Joebloggsy', 'CC BY-SA 3.0', '2008-12-20', 'Pride Park, Derby'),
    ('wembley.jpg', 'All_In_2024_at_Wembley_Stadium.jpg', 'McPhail', 'CC0 1.0', '2024-08-25', 'Wembley exterior, archive'),
    ('rogers-ghana.jpg', 'Morgan_Rogers_England_v_Ghana_23_June_2026-034_(cropped).jpg', 'Bryan Berlin / WikiPortraits', 'CC BY-SA 4.0', '2026-06-23', 'England v Ghana'),
    ('sucic-portugal.jpg', 'Petar_Sucic_Croatia_v_Portugal_2_July_2026-089.jpg', 'Bryan Berlin / WikiPortraits', 'CC BY-SA 4.0', '2026-07-02', 'Croatia v Portugal'),
    ('kane-panama-a.jpg', 'Harry_Kane_England_v_Panama_27_June_26-184.jpg', 'Bryan Berlin / WikiPortraits', 'CC BY-SA 4.0', '2026-06-27', 'England v Panama'),
    ('kane-panama-b.jpg', 'Harry_Kane_England_v_Panama_27_June_26-141.jpg', 'Bryan Berlin / WikiPortraits', 'CC BY-SA 4.0', '2026-06-27', 'England v Panama'),
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--existing-only', action='store_true')
    args = parser.parse_args()
    ARCHIVE.mkdir(exist_ok=True)
    ledger = []
    for name, title, photographer, licence, date, setting in FILES:
        part = quote(title)
        folder = hashlib.md5(title.encode(), usedforsecurity=False).hexdigest()
        original = f'https://upload.wikimedia.org/wikipedia/commons/{folder[0]}/{folder[:2]}/{part}'
        path = ARCHIVE / name
        if not path.is_file():
            if args.existing_only:
                continue
            request = Request(original, headers={'User-Agent':'AboutFootball editorial archive 1.0 (aboutfootball.uk)'})
            with urlopen(request, timeout=16) as response:
                assert response.headers.get_content_type().startswith('image/'), original
                data = response.read(30 * 1024 * 1024 + 1)
            if len(data) > 30 * 1024 * 1024:
                raise ValueError(f'Unexpected file size: {name}')
            path.write_bytes(data)
        ledger.append({'filename': f'archive/{name}', 'original_url': original, 'description_page': f'https://commons.wikimedia.org/wiki/File:{part}', 'author': photographer, 'licence': licence, 'date': date, 'setting': setting, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()})
        print(name, path.stat().st_size, flush=True)
    (ARCHIVE / 'credits.json').write_text(json.dumps(ledger, ensure_ascii=False, indent=2)+'\n')


if __name__ == '__main__':
    main()
