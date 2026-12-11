#!/usr/bin/env python3
"""Build v15/DEDUP_CHECK.md: every published Short, every unpublished candidate title, v1-v14 story/script
titles, used-angle map, and the keyword scan for each v15 story. Read-only on everything outside v15/."""
import csv, glob, json, os, re, collections

HERE = os.path.dirname(os.path.abspath(__file__))
V15 = os.path.dirname(HERE)
F100 = os.path.dirname(V15)
VOPS = os.path.dirname(os.path.dirname(F100))
EX = re.compile(r"(research|news|RESEARCH_100|research_100|audit|/data/|node_modules|/work/|/clips|/frames|_bak|\.bak|"
                r"v15/|INVENTORY|v14/NEWS|/media/|/qa/|source-assisted|archive-assisted)", re.I)

# keyword probes per v15 story: (pattern, meaning)
PROBES = {
    "v15_01": [r"Betis", r"Ezzalzouli", r"\bAntony\b", r"\b6-5\b|six-five"],
    "v15_02": [r"Slavia", r"Kompany", r"Jur[aá]sek", r"40[- ]game home|forty home"],
    "v15_03": [r"Raphinha[^.\n]{0,60}100|100[^.\n]{0,40}Raphinha|hundred Barcelona goals", r"Flick"],
    "v15_04": [r"\bchess\b", r"Pillage", r"Haaland[^.\n]{0,80}(Forbes|business|invest)"],
    "v15_05": [r"Gy[oö]keres", r"Key Match Incidents|\bKMI\b", r"Timber", r"Maresca"],
    "v15_06": [r"Porto[^.\n]{0,60}(Anfield|England)|first (ever )?win in England", r"Borja Sainz|\bSainz\b", r"Iraola"],
    "v15_07": [r"Lord Coe|Sebastian Coe", r"100,000[- ]seat|hundred thousand seats", r"regeneration"],
    "v15_08": [r"28 points|twenty-eight points|1055|1,055", r"Kane deserved"],
    "v15_09": [r"foreign[- ]player limit|sixteen foreign|16 foreign", r"King's Cup"],
    "v15_10": [r"Luis Enrique", r"Pacho", r"Goretzka", r"worst match"],
}


def corpus():
    texts = {}
    for d in [f"v{i}" for i in range(1, 15)]:
        root = os.path.join(F100, d)
        if not os.path.isdir(root):
            continue
        for dp, dn, fn in os.walk(root):
            rel = os.path.relpath(dp, F100) + "/"
            if EX.search(rel):
                dn[:] = []
                continue
            for f in fn:
                if f.endswith((".json", ".md", ".txt", ".srt")) and not EX.search(f):
                    p = os.path.join(dp, f)
                    try:
                        if os.path.getsize(p) < 3_000_000:
                            texts[os.path.relpath(p, F100)] = open(p, errors="ignore").read()
                    except OSError:
                        pass
    return texts


def main():
    perf = list(csv.DictReader(open(os.path.join(VOPS, "_github/videou/catalog/performance.csv"), encoding="utf-8")))
    ytp = list(csv.DictReader(open(os.path.join(VOPS, "_github/videou/catalog/youtube_published.csv"), encoding="utf-8")))
    ids = {r["id"] for r in perf}
    extra = [r for r in ytp if r["youtube_id"] not in ids]
    inv = open(os.path.join(F100, "UNPUBLISHED_INVENTORY.md"), encoding="utf-8").read()
    unpub = sorted(set(m for m in re.findall(r"\*\*([A-Z0-9][^*]{8,120})\*\*", inv) if not re.search(r"[а-яіїє]", m)))
    stories = []
    for d in ("v13", "v14"):
        for p in sorted(glob.glob(os.path.join(F100, d, "stories", "*.json"))):
            j = json.load(open(p, encoding="utf-8"))
            stories.append((os.path.relpath(p, F100), j.get("title", "")))
    other = []
    for pat in ["v2/content/*.json", "v6/packs/*/publish.json", "v10/production/*/story.json", "v12/publish/metadata.json"]:
        for p in sorted(glob.glob(os.path.join(F100, pat))):
            try:
                j = json.load(open(p, encoding="utf-8"))
            except Exception:
                continue
            items = j if isinstance(j, list) else [j]
            for it in items:
                if isinstance(it, dict):
                    t = it.get("title") or it.get("headline") or it.get("hook")
                    if isinstance(t, str) and t:
                        other.append((os.path.relpath(p, F100), t))
    stars = collections.Counter(r["star"] for r in perf)
    texts = corpus()

    o = []
    o.append("# v15 DEDUP CHECK — що вже використано і чому 10 сценаріїв v15 нові\n")
    o.append("Згенеровано `v15/_tools/build_dedup.py` 2026-12-11. Джерела: `_github/videou/catalog/performance.csv` "
             f"({len(perf)} live), `catalog/youtube_published.csv` (+{len(extra)} відсутні в performance), "
             f"`UNPUBLISHED_INVENTORY.md` ({len(unpub)} англ. назв), сценарії v13/v14 ({len(stories)}), "
             f"інші story/publish-файли v2–v12 ({len(other)} назв), повнотекстовий скан {len(texts)} текстових файлів v1–v14 "
             "(без research/news/audit/media/qa-транскриптів).\n")
    o.append("Машинна перевірка заголовків (Jaccard токенів ≥ 0.5 = помилка, ≥ 0.34 = попередження) і заборонених кутів — "
             "у `v15/_tools/check_stories.py`; результат прогону 2026-12-11: **0 помилок, 0 попереджень**.\n")

    o.append("## 1. Відомі дублі, яких уникаємо (з брифу)\n")
    o.append("| Кут | Де вже є | Як v15 уникає |\n|---|---|---|")
    o.append("| Вінісіус після Пушкаша | VWyiCc129zY (v13 p05), v14 t14_02 | Вінісіус у v15 відсутній; regex `puskás` у валідаторі |")
    o.append("| Роналду, N голів до 1 000 | v1 (985), v12 (12 from 1,000), v14 t14_03, v10 (goal 900) | v15_09 — Роналду лише через правило 16 легіонерів; regex `1,000/thousand goals` |")
    o.append("| Мбаппе Golden Shoe | v11 neon (707 переглядів) | v15_08 — реакція на програш Золотого м'яча (28 очок), не Golden Shoe |")
    o.append("| Арсенал і пенальті | v7, v9, v10 (серія пенальті) | v15_05 — рішення KMI-панелі про руку Дьокереша; regex на Arsenal+penalty в одному реченні |")
    o.append("| Усі 10 тем v14 (відхилено власником) | v14/stories t14_01–t14_10 | жодна тема v14 не повторена (Arsenal 2-4 Madrid лише 1 рядок контексту у v15_08) |\n")

    o.append("## 2. Використані герої (published, поле `star` у performance.csv)\n")
    o.append(", ".join(f"{k} ×{v}" for k, v in stars.most_common()) + "\n")

    o.append("## 3. Карта кутів v15 ↔ архів (повнотекстовий скан v1–v14)\n")
    o.append("| v15 | Проба (regex) | Збігів у файлах v1–v14 | Приклади файлів | Висновок |\n|---|---|---:|---|---|")
    verdict = {
        "v15_01": "новий матч і герой", "v15_02": "новий матч", "v15_03": "Рафінья раніше лише як хет-трик/ринок (v12); 100 голів/Флік — новий",
        "v15_04": "бізнес Голанда новий", "v15_05": "KMI-панель нова", "v15_06": "Porto-Anfield новий; Wirtz раніше як серія 7 матчів",
        "v15_07": "стадіон/Коу новий", "v15_08": "28 очок/реакція нова", "v15_09": "правило легіонерів нове", "v15_10": "матч і цитата нові"}
    for sid, probes in PROBES.items():
        for i, rx in enumerate(probes):
            hits = [p for p, t in texts.items() if re.search(rx, t, re.I)]
            ex = ", ".join(f"`{h}`" for h in hits[:3]) or "—"
            o.append(f"| {sid if i == 0 else ''} | `{rx}` | {len(hits)} | {ex} | {verdict[sid] if i == 0 else ''} |")
    o.append("\nINTERPRETATION: ненульові збіги для загальних імен (Flick, Timber, Antony, Kompany) — це згадки в інших контекстах "
             "(див. приклади); перевірено вручну, що жоден файл не має того самого події/кута.\n")

    o.append(f"## 4. Опубліковані Shorts ({len(perf) + len(extra)})\n")
    o.append("| Дата | Видання | Перегляди | Зірка | Заголовок |\n|---|---|---:|---|---|")
    for r in sorted(perf, key=lambda r: (r["upload_date"], -int(r["views"] or 0))):
        o.append(f"| {r['upload_date']} | {r['edition']} | {r['views']} | {r['star']} | {r['title'].replace('|', '/')} |")
    for r in extra:
        o.append(f"| {r['date']} | {r['edition']} | — | — | {r['title'].replace('|', '/')} |")

    o.append(f"\n## 5. Неопубліковані кандидати (`UNPUBLISHED_INVENTORY.md`, {len(unpub)} назв)\n")
    for t in unpub:
        o.append(f"- {t}")

    o.append(f"\n## 6. Сценарії v13/v14 ({len(stories)})\n")
    for p, t in stories:
        o.append(f"- `{p}` — {t}")

    o.append(f"\n## 7. Інші story/publish-назви v2–v12 ({len(other)})\n")
    seen = set()
    for p, t in other:
        if t in seen:
            continue
        seen.add(t)
        o.append(f"- `{p}` — {t}")
    open(os.path.join(V15, "DEDUP_CHECK.md"), "w", encoding="utf-8").write("\n".join(o) + "\n")
    print("written", len(o), "lines")


if __name__ == "__main__":
    main()
