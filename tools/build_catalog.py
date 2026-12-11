#!/usr/bin/env python3
"""Merge every publish ledger into one catalogue of the published YouTube Shorts.

Run from the repo root:  python3 tools/build_catalog.py
Writes catalog/youtube_published.csv and catalog/YOUTUBE_PUBLISHED.md.
Source ledgers stay untouched; each row keeps the ledger it came from.
"""
import csv, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(ROOT, "football100")

# ledger -> (edition label, style)
LEDGERS = [
    ("publish/published.json", "v1 cut-edit", "real-footage cut edit, Kokoro voice, HyperFrames cards"),
    ("publish/published_v4.json", "v4", "soft SFX, rising music, comic interludes"),
    ("publish/published_v7.json", "v7", "full re-export, no-betting end card, footage"),
    ("publish/published_v9.json", "v9 cartoon short", "yellow-sitcom comic, beat cuts"),
    ("publish/published_v9_full.json", "v9 full", "comic + real-footage inserts, ~45 s"),
    ("publish/published_v10.json", "v10", "comic realism / neo-synthwave + real footage"),
    ("publish/published_v10_batch2.json", "v10", "comic realism / neo-synthwave + real footage"),
    ("publish/published_v10_batch3.json", "v10", "comic realism / neo-synthwave + real footage"),
    ("publish/published_v11_neon.json", "v11 neon", "neon tube captions, crowd/coin SFX"),
    ("v12/publish/published_v12.json", "v12 BallBlitz", "full-screen zoomed clips, stat cards, odds"),
    ("publish/published_v13_dot.json", "v13 DOT quiz", "red-dot design, A/B/C quiz hook, Impact captions"),
    ("v15/publish/published_v15.json", "v15 grand quiz", "blur-to-text, word slams, whip/iris transitions, quiz beats, SRT captions"),
]
ID_RE = re.compile(r"(?:shorts/|v=|youtu\.be/)([A-Za-z0-9_-]{11})")


def load_titles():
    """Best-effort titles from the metadata folders and youtube_metadata.json."""
    titles = {}
    for sub in ("publish/metadata_v7", "publish/metadata_v3", "publish/metadata_v2"):
        d = os.path.join(F, sub)
        if not os.path.isdir(d):
            continue
        for fn in os.listdir(d):
            if fn.endswith(".json"):
                try:
                    j = json.load(open(os.path.join(d, fn)))
                    titles.setdefault(fn[:-5], j.get("title", ""))
                except Exception:
                    pass
    return titles


def rows_from(path, edition, style, titles):
    full = os.path.join(F, path)
    if not os.path.exists(full):
        return []
    d = json.load(open(full))
    out = []

    def add(key, v):
        if isinstance(v, str):
            m = ID_RE.search(v)
            vid, title, date, vis = (m.group(1) if m else ""), "", "", "public"
        else:
            vid = v.get("youtube_id") or v.get("video_id") or v.get("id") or ""
            if len(vid) != 11:
                m = ID_RE.search(v.get("url", ""))
                vid = m.group(1) if m else vid
            title = v.get("title", "")
            date = v.get("date") or v.get("published") or v.get("published_at") or ""
            vis = str(v.get("visibility") or v.get("status") or "public").lower()
            key = v.get("number") or key
        if not vid or len(vid) != 11:
            return
        out.append({"story": key, "edition": edition, "youtube_id": vid,
                    "url": f"https://www.youtube.com/shorts/{vid}",
                    "title": title or titles.get(str(key), ""), "date": date,
                    "visibility": vis, "style": style, "ledger": path})

    if isinstance(d, list):
        for v in d:
            add(v.get("number", ""), v)
    elif "items" in d:
        for v in d["items"]:
            add(v.get("id", ""), v)
    else:
        for k, v in d.items():
            add(k, v)
    return out


def main():
    titles = load_titles()
    rows, seen = [], set()
    # 020 was logged without an ID in published_v4.json; ID recovered from the live channel 2026-12-11.
    rows.append({"story": "020", "edition": "v4", "youtube_id": "hjoYEpe96V4",
                 "url": "https://www.youtube.com/shorts/hjoYEpe96V4",
                 "title": "DEMBELE COST 105M, SOLD FOR 50.4M. WORTH IT? 🤔", "date": "2026-11-24",
                 "visibility": "public", "style": "soft SFX, rising music, comic interludes",
                 "ledger": "live channel (missing from publish/published_v4.json)"})
    seen.add("hjoYEpe96V4")
    for path, ed, style in LEDGERS:
        for r in rows_from(path, ed, style, titles):
            if r["youtube_id"] in seen:
                continue
            seen.add(r["youtube_id"])
            rows.append(r)
    os.makedirs(os.path.join(ROOT, "catalog"), exist_ok=True)
    cols = ["story", "edition", "youtube_id", "url", "title", "date", "visibility", "style", "ledger"]
    with open(os.path.join(ROOT, "catalog/youtube_published.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    by_ed = {}
    for r in rows:
        by_ed.setdefault(r["edition"], []).append(r)
    md = ["# Published YouTube Shorts — catalogue", "",
          f"Generated by `tools/build_catalog.py` from {len(LEDGERS)} local publish ledgers. "
          f"**{len(rows)} unique video IDs.** Visibility is the value recorded at publish time; "
          "check the live channel before relying on it. Some ledgers have no titles.", "",
          "| Edition | Videos | Style |", "|---|---|---|"]
    for ed, rs in by_ed.items():
        md.append(f"| {ed} | {len(rs)} | {rs[0]['style']} |")
    for ed, rs in by_ed.items():
        md += ["", f"## {ed}", "", "| Story | Date | Title | Link |", "|---|---|---|---|"]
        for r in rs:
            t = (r["title"] or "—").replace("|", "/")
            md.append(f"| {r['story']} | {r['date'] or '—'} | {t} | [{r['youtube_id']}]({r['url']}) |")
    open(os.path.join(ROOT, "catalog/YOUTUBE_PUBLISHED.md"), "w").write("\n".join(md) + "\n")
    print(len(rows), {k: len(v) for k, v in by_ed.items()})


main()
