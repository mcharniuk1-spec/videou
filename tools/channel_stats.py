#!/usr/bin/env python3
"""Performance analysis of the About Football Shorts from a channel snapshot.

Usage (repo root):
  python3 tools/channel_stats.py [data/channel_snapshot_YYYYMMDD.jsonl]
Refresh the snapshot first with tools/fetch_channel_snapshot.sh.
Writes catalog/PERFORMANCE.md, catalog/performance.csv and catalog/charts/*.svg.
All numbers are public counts at snapshot time; no retention/CTR data.
"""
import csv, glob, json, os, re, statistics as st, sys, datetime as dt
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
snap = sys.argv[1] if len(sys.argv) > 1 else sorted(glob.glob(os.path.join(ROOT, "data/channel_snapshot_*.jsonl")))[-1]
SNAP_DATE = dt.datetime.strptime(re.search(r"(\d{8})", snap).group(1), "%Y%m%d").date()
rows = [json.loads(l) for l in open(snap) if l.strip()]
cat = {r["youtube_id"]: r for r in csv.DictReader(open(os.path.join(ROOT, "catalog/youtube_published.csv")))}

STARS = ["Messi", "Ronaldo", "Yamal", "Mbapp", "Vin[ií]cius", "Haaland", "Dembele|Dembélé", "Kane", "Salah",
         "Bellingham", "Modric|Modrić", "Shevchenko", "Benzema", "Owen", "Figo", "Kak[aá]", "Ronaldinho",
         "Raphinha", "Wirtz", "Olise", "Isak", "Arsenal", "Real Madrid|Madrid", "Barcelona|Barca|Barça",
         "Man(chester)? (Utd|United)|United", "Liverpool", "Chelsea", "PSG|Paris"]
TOP5 = re.compile(r"Messi|Ronaldo|Yamal|Mbapp|Dembele|Dembélé|Vin[ií]cius", re.I)


def star_of(t):
    for s in STARS:
        if re.search(s, t, re.I):
            return re.split(r"\|", s)[0].replace("[ií]", "i").replace("[aá]", "a").replace("(chester)? (Utd|United)", " United")
    return "other"


def edition_of(i):
    return cat.get(i, {}).get("edition", "unknown")


recs = []
for r in rows:
    t = r["title"] or ""
    up = dt.datetime.strptime(r["upload_date"], "%Y%m%d").date()
    age = max((SNAP_DATE - up).days, 1)
    v = r["view_count"] or 0
    recs.append({
        "id": r["id"], "title": t, "upload_date": up.isoformat(), "age_days": age,
        "duration": r["duration"], "views": v, "likes": r["like_count"] or 0,
        "comments": r["comment_count"] or 0, "views_per_day": round(v / age, 1),
        "edition": edition_of(r["id"]), "story": cat.get(r["id"], {}).get("story", ""),
        "star": star_of(t), "top5_name": bool(TOP5.search(t)),
        "has_number": bool(re.search(r"\d", t)), "question": "?" in t,
        "emoji": bool(re.search(r"[\U0001F300-\U0001FAFF☀-➿]", t)),
        "all_caps": t.upper() == t, "title_len": len(t),
        "url": f"https://www.youtube.com/shorts/{r['id']}",
    })

os.makedirs(os.path.join(ROOT, "catalog/charts"), exist_ok=True)
with open(os.path.join(ROOT, "catalog/performance.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(recs[0].keys()))
    w.writeheader()
    w.writerows(sorted(recs, key=lambda x: -x["views"]))


def agg(key):
    g = defaultdict(list)
    for x in recs:
        g[key(x)].append(x)
    out = []
    for k, xs in g.items():
        vs = [x["views"] for x in xs]
        out.append((k, len(xs), sum(vs), round(st.median(vs)), round(st.mean(vs)),
                    max(vs), sum(x["likes"] for x in xs), sum(x["comments"] for x in xs)))
    return sorted(out, key=lambda r: -r[3])


def table(rowsx, head):
    s = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for r in rowsx:
        s.append("| " + " | ".join(str(c) for c in r) + " |")
    return "\n".join(s)


H = ["Група", "Відео", "Перегляди", "Медіана", "Середнє", "Макс", "Лайки", "Коментарі"]
total_v = sum(x["views"] for x in recs)
vs = sorted(x["views"] for x in recs)
ed = agg(lambda x: x["edition"])
star = [r for r in agg(lambda x: x["star"]) if r[1] >= 2]
day = sorted(agg(lambda x: x["upload_date"]), key=lambda r: r[0])
top5 = agg(lambda x: "топ-5 ім'я в заголовку" if x["top5_name"] else "без топ-5 імені")
q = agg(lambda x: "питання в заголовку" if x["question"] else "твердження")
emo = agg(lambda x: "з емодзі" if x["emoji"] else "без емодзі")
caps = agg(lambda x: "ALL CAPS" if x["all_caps"] else "Sentence case")
dur = agg(lambda x: "< 30 с" if (x["duration"] or 0) < 30 else ("30–45 с" if x["duration"] < 45 else ("45–55 с" if x["duration"] < 55 else "≥ 55 с")))
# same-day controls: 2026-12-05 (v11 vs v12) and 2026-12-07 (v13 vs v10)
ctl = []
for d in ("2026-12-05", "2026-12-07"):
    for e, xs in sorted({e: [x for x in recs if x["upload_date"] == d and x["edition"] == e] for e in set(x["edition"] for x in recs)}.items()):
        if xs:
            v2 = [x["views"] for x in xs]
            ctl.append((d, e, len(xs), sum(v2), round(st.median(v2)), max(v2)))


def bar_svg(name, items, title, unit="median views"):
    W, bh, pad = 760, 26, 220
    mx = max(v for _, v in items) or 1
    h = 50 + bh * len(items)
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" font-family="Helvetica,Arial,sans-serif" font-size="13">',
         '<style>.t{fill:#111}.b{fill:#FF5620}.g{fill:#888}@media (prefers-color-scheme:dark){.t{fill:#eee}}</style>',
         f'<text x="10" y="24" class="t" font-size="15" font-weight="bold">{title}</text>']
    for i, (k, v) in enumerate(items):
        y = 40 + i * bh
        wv = (W - pad - 80) * v / mx
        p.append(f'<text x="{pad-8}" y="{y+17}" text-anchor="end" class="t">{k}</text>')
        p.append(f'<rect x="{pad}" y="{y+4}" width="{wv:.1f}" height="{bh-8}" class="b" rx="3"/>')
        p.append(f'<text x="{pad+wv+6:.1f}" y="{y+17}" class="g">{v}</text>')
    p.append(f'<text x="{W-10}" y="{h-6}" text-anchor="end" class="g" font-size="11">{unit} · snapshot {SNAP_DATE}</text></svg>')
    open(os.path.join(ROOT, "catalog/charts", name), "w").write("\n".join(p))


bar_svg("by_edition.svg", [(r[0], r[3]) for r in ed], "Median views per Short, by edition")
bar_svg("by_star.svg", [(r[0], r[3]) for r in star[:14]], "Median views by subject (≥ 2 videos)")
bar_svg("by_day.svg", [(r[0][5:], r[2]) for r in day], "Total views by upload day", "total views")
bar_svg("top15.svg", [(x["title"][:30] + "…", x["views"]) for x in sorted(recs, key=lambda x: -x["views"])[:15]],
        "Top 15 Shorts by views", "views")

top = sorted(recs, key=lambda x: -x["views"])
md = [f"# Перформанс каналу About Football", "",
      f"Знімок публічних лічильників YouTube на **{SNAP_DATE}** (`{os.path.relpath(snap, ROOT)}`), згенеровано `tools/channel_stats.py`. "
      "Утримання, CTR, джерела трафіку й підписки зі Studio не зчитувались (GAP). Свіжі відео (вік 4–6 днів) ще набирають перегляди.", "",
      "## Підсумок", "",
      f"- **{len(recs)}** публічних Shorts, **{total_v:,}** переглядів, **{sum(x['likes'] for x in recs)}** лайків, **{sum(x['comments'] for x in recs)}** коментарів.".replace(",", " "),
      f"- Медіана **{st.median(vs)}**, середнє **{round(st.mean(vs))}**, максимум **{vs[-1]}**. ≥ 1 000 переглядів: **{sum(v >= 1000 for v in vs)}** відео; < 50: **{sum(v < 50 for v in vs)}**.",
      f"- Найкраще відео: [{top[0]['title']}]({top[0]['url']}) — {top[0]['views']} ({top[0]['edition']}).", "",
      "![by edition](charts/by_edition.svg)", "",
      "## За редакціями", "", table(ed, ["Редакція"] + H[1:]), "",
      "## Контроль за днем публікації", "",
      "Відео одного дня мають однаковий вік, тому їх порівняння чесніше.", "",
      table(ctl, ["День", "Редакція", "Відео", "Перегляди", "Медіана", "Макс"]), "",
      "## За героєм або клубом (≥ 2 відео)", "", "![by star](charts/by_star.svg)", "", table(star, ["Герой"] + H[1:]), "",
      "## Ознаки заголовка й тривалість", "",
      table(top5 + q + emo + caps, ["Ознака"] + H[1:]), "", table(dur, ["Тривалість"] + H[1:]), "",
      "## За днем публікації", "", "![by day](charts/by_day.svg)", "", table(day, ["День"] + H[1:]), "",
      "## Топ-25", "", "![top15](charts/top15.svg)", "",
      table([(i + 1, x["views"], x["likes"], x["upload_date"], x["edition"], f"[{x['title'][:70]}]({x['url']})") for i, x in enumerate(top[:25])],
            ["#", "Перегляди", "Лайки", "Дата", "Редакція", "Заголовок"]), "",
      "## Найслабші 15", "",
      table([(x["views"], x["upload_date"], x["edition"], f"[{x['title'][:70]}]({x['url']})") for x in top[-15:]],
            ["Перегляди", "Дата", "Редакція", "Заголовок"]), "",
      "Повна таблиця: [performance.csv](performance.csv)."]
open(os.path.join(ROOT, "catalog/PERFORMANCE.md"), "w").write("\n".join(md) + "\n")
print("ok", len(recs), total_v)
for r in ed: print(r)
for r in ctl: print(r)
for r in top5 + q + emo + caps + dur: print(r)
for r in star: print(r)
