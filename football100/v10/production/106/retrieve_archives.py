#!/usr/bin/env python3
"""Retrieve three verified originals from the Commons asset pages."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen

ARCHIVE = Path(__file__).resolve().parent / "archive"
FILES = (
    ("mbappe-juventus.webm", "Kylian_Mbappe_at_Real_Madrid's_UEFA_Champions_League_game_versus_Juventus_Turin_on_22_October_2025_(video).webm", "SdHb", "2025-10-22", "Real Madrid v Juventus"),
    ("mbappe-juventus.jpeg", "Kylian_Mbappe_at_Real_Madrid's_game_versus_Juventus_Turin_on_22_October_2025.jpeg", "SdHb", "2025-10-22", "Real Madrid v Juventus"),
    ("bellingham-ghana.jpg", "Jude_Bellingham_England_v_Ghana_23_June_2026-028.jpg", "Bryan Berlin / WikiPortraits", "2026-06-23", "England v Ghana"),
)


def download(entry):
    filename, title, credit, date, setting = entry
    hashed = hashlib.md5(title.encode(), usedforsecurity=False).hexdigest()
    encoded = quote(title)
    url = f"https://upload.wikimedia.org/wikipedia/commons/{hashed[0]}/{hashed[:2]}/{encoded}"
    dest = ARCHIVE / filename
    if not dest.is_file():
        request = Request(url, headers={"User-Agent": "About Football (aboutfootball.uk) editorial archive 1.0"})
        with urlopen(request, timeout=22) as response:
            payload = response.read(24 * 1024 * 1024 + 1)
            mime = response.headers.get_content_type()
        if mime not in ("image/jpeg", "video/webm") or not 0 < len(payload) <= 24 * 1024 * 1024:
            raise ValueError(f"{filename} has unexpected media type or size {mime}, {len(payload)}")
        dest.write_bytes(payload)
    print(filename, dest.stat().st_size, flush=True)
    return {
        "filename": filename, "credit": credit, "date": date, "setting": setting,
        "licence": "CC BY-SA 4.0", "source": f"https://commons.wikimedia.org/wiki/File:{encoded}",
        "original_url": url, "sha256": hashlib.sha256(dest.read_bytes()).hexdigest(),
    }


if __name__ == "__main__":
    ARCHIVE.mkdir(exist_ok=True)
    with ThreadPoolExecutor(max_workers=3) as pool:
        ledger = list(pool.map(download, FILES))
    (ARCHIVE / "credits.json").write_text(json.dumps(ledger, indent=2, ensure_ascii=False) + "\n")
