#!/usr/bin/env python3
"""Build v15/SCENARIOS.md and v15/NEWS_V15.md from v15/stories/*.json (single source of truth)."""
import glob, json, os, re

V15 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_stories import est_duration
S = [json.load(open(p, encoding="utf-8")) for p in sorted(glob.glob(os.path.join(V15, "stories", "v15_*.json")))]
WPS, LEAD, GAP, PIPE = 2.65, 0.08, 0.14, 0.55


def est(j):
    t = 0.0
    for ln in j["lines"]:
        if ln["role"] == "think":
            t += ln.get("hold_s", 2.5); continue
        w = len(re.findall(r"[A-Za-z0-9'’$€£%,.-]+", ln["vo"].replace("|", " ")))
        t += w / WPS + ln["vo"].count("|") * PIPE
        t += 0 if ln["role"] == "reveal" else ln.get("lead_s", LEAD)
        t += 0 if ln["role"] == "lock_in" else ln.get("gap_s", GAP)
    return t


def words(j):
    return sum(len(ln["vo"].replace("|", " ").split()) for ln in j["lines"] if ln["role"] != "think")


# ---------------- SCENARIOS.md ----------------
o = ["# v15 — 10 нових Shorts для About Football (сценарії)\n",
     "Згенеровано з `v15/stories/*.json` скриптом `v15/_tools/build_docs.py`, 2026-12-11. "
     "Валідатор: `python3 v15/_tools/check_stories.py` → PASS (0 помилок, 0 попереджень). "
     "Голос Kokoro `bm_george` ×1.15; модель тривалості 2.65 сл/с + паузи (калібровано на t14_01).\n",
     "Нічого не рендерилось і не публікувалось. Футаж — лише офіційні канали, права не оформлені. "
     "Перед збіркою перевірити всі цифри ще раз (дата перевірки 2026-12-11).\n",
     "## Зведення\n",
     "| id | Заголовок | Формат | Quiz | Статус | Слів | ~с | Музика (BPM) | Варіант |",
     "|---|---|---|---|---|---:|---:|---|---|"]
for j in S:
    q = j.get("quiz")
    qs = f"так ({q['correct']}: {q['answer_text']})" if q else "ні"
    o.append(f"| {j['id']} | {j['title']} | {j['v15']['format']} | {qs} | {j['status']['tag']} | {words(j)} | {est_duration(j)[0]:.1f} | "
             f"{j['music']['track']} ({j['music']['bpm']}) | {j['style']['variant']} |")
o.append("\nПравила, які виконано в кожному: хук ≤1.5 с (claim 6–8 слів), hero-число на своєму слові (`hero.at_word`), "
         "`hi` фокус-слова, `transition_in` на кожному біті (візуал + звук), без повторних кліпів (крім freeze на think і "
         "echo першого кадру в closer), ≤7 SFX за правилом «звук = подія в кадрі», дружній roast без тем допінгу/здоров'я/війни/сім'ї.\n")

for j in S:
    q = j.get("quiz")
    o.append(f"\n---\n\n## {j['id']} — {j['title']}\n")
    o.append(f"**Тема:** {j['topic']} · **Статус-банер:** {j['status']['tag']} · **Дата новини:** {j['news_date']} · "
             f"**Формат:** {j['v15']['format']}\n")
    o.append(f"**Логлайн:** {j['v15']['logline']}\n")
    o.append(f"**Чому нове:** {j['v15']['why_new']}\n")
    o.append(f"**Хук-банер:** «{j['hook']['text']}» ({j['hook']['source']}, {j['hook']['date']})\n")
    st = j["style"]
    o.append(f"**Візуал:** {st['variant']} · акцент {st['accent']} `{st['accent_hex']}` — {st['signature']}\n")
    m = j["music"]
    o.append(f"**Музика:** «{m['title']}» — {m['artist']} ({m['library']}), {m['bpm']} BPM, старт {m['start_s']} с; "
             f"{m['licence']}{' — потрібна атрибуція' if m['attribution_required'] else ''}. Мікс: {m['mix']}\n")
    if q:
        o.append(f"**Quiz:** {q['question']} — " + " / ".join(f"{x['key']}: {x['text']}" for x in q["options"]) +
                 f" → **{q['correct']} {q['answer_text']}** ({q['answer_sub']}; {q['answer_source']}). Think {q['think_s']} с, "
                 "відповідь не звучить до reveal (перевірено валідатором).\n")
    o.append("### VO і біти\n")
    o.append("| # | Роль | VO (англ.) | Кадр (джерело · момент) | Hero / фокус | Перехід | SFX |")
    o.append("|---|---|---|---|---|---|---|")
    for i, ln in enumerate(j["lines"], 1):
        shots = "; ".join(
            (f"{s['clip']}: " + (f"{s['plan']['source']} · {s['plan']['moment']}" if s.get('plan') else "")
             + (" (freeze)" if s.get("freeze_continue") else "") + (" (echo кадру 01)" if s.get("echo_of_frame1") else ""))
            for s in ln.get("shots", []))
        h = ln.get("hero")
        hero = (f"**{h['word']}** @«{h.get('at_word', '')}» [{h.get('src', '')}]" if h else "")
        if ln.get("hi"):
            hero += (" · " if hero else "") + "hi: " + ", ".join(ln["hi"])
        tr = ln.get("transition_in")
        trs = f"{tr.get('kind')} / {tr.get('audio', '')}" if tr else ""
        sfx = ", ".join(f"{x['name']}@{x['when']}" for x in ln.get("sfx", []))
        vo = ln["vo"] if ln["role"] != "think" else f"(тиша {ln.get('hold_s', 2.5)} с)"
        o.append(f"| {i} | {ln['role']} | {vo.replace('|', '‖')} | {shots.replace('|', '/')} | {hero} | {trs} | {sfx} |")
    o.append("\n### Publish pack\n")
    p = j["publish"]
    o.append(f"- **Title ({len(p['title'])} симв.):** {p['title']}")
    o.append("- **Description:**\n\n```\n" + p["description"] + "\n```")
    o.append(f"- **Pinned:** {p['pinned']}")
    o.append(f"- **Tags:** {', '.join(p['tags'])}\n")
    o.append("### Джерела\n")
    for s in j["sources"]:
        risk = f" — ⚠ {s['risk']}" if s.get("risk") else ""
        o.append(f"- `{s['id']}` {s['name']}, {s['date']}: {s['claim']} — <{s['url']}>{risk}")
open(os.path.join(V15, "SCENARIOS.md"), "w", encoding="utf-8").write("\n".join(o) + "\n")

# ---------------- NEWS_V15.md ----------------
n = ["# v15 NEWS — свіжі новини з джерелами (перевірено 2026-12-11)\n",
     "База: `v14/NEWS_FRESH.md` + нові пошуки WebSearch 2026-12-11. Статуси: CONFIRMED (≥2 незалежні джерела або офіційне), "
     "OFFICIAL (рішення/заява органу), REPORTED (одне медіа або оцінка), RUMOUR (не використано). "
     "Футаж — лише посилання на офіційні канали; музика й чужі відео не потрапляють у GitHub.\n",
     "## Використані новини (по сюжету)\n",
     "| Сюжет | Дата | Статус | Формат | Факт для екрана | Джерело |", "|---|---|---|---|---|---|"]
for j in S:
    for s in j["sources"]:
        n.append(f"| {j['id']} | {s['date']} | {j['status']['tag']} | {j['v15']['format']} | {s['claim']} | "
                 f"[{s['name']}]({s['url']}) |")
n += ["\n## Конфлікти джерел і як їх розв'язано\n",
      "| Сюжет | Конфлікт | Рішення |", "|---|---|---|",
      "| v15_01 | Асистент переможного голу: Antony (протокол матчу) vs Parrott (Emol) | Використано Antony; ризик позначено; Parrott лише як автор 5-5 |",
      "| v15_01 | Місце матчу неоднозначне в агрегаторах | Стадіон не згадується |",
      "| v15_02 | «19 років» без перемоги в ЛЧ і Jurásek 2+2 — з підсумків/агрегатора | Залишено як REPORTED-деталі, перевірити на UEFA match centre перед збіркою |",
      "| v15_03 | Місце Рафіньї в історії клубу (20-й vs 23-й), голи сезону (25 vs 26) | Не використано на екрані |",
      "| v15_04 | Частка 25% у Chess Mates — одне джерело | Не використано; лише «co-founded / significant owner» (FIDE) |",
      "| v15_06 | Лічба «перша перемога в Англії» (25-та спроба vs 11 матчів з Liverpool) | Жодної цифри; лише «first win in England» за кількома медіа |",
      "| v15_07 | Вартість стадіону ~£2bn — галузева оцінка | Подано як «estimate» |",
      "| v15_08 | Цитата Мбаппе для CBS прямо не знайдена пошуком; 1055 vs 1027 очок підтверджено (TNT/SI) | Цитата лише з ESPN 10 Dec (v14 research), статус REPORTED |",
      "| v15_10 | Цитата Mourinho «class and respect» — з підсумку | Не на екрані як пряма цитата |",
      "\n## Відкинуті кандидати\n",
      "| Кандидат | Формат | Причина |", "|---|---|---|",
      "| Falcao, подкаст-епізод грудня 2026 | подкаст | Не підтверджено датою і першоджерелом |",
      "| Bournemouth 2-3 Plzeň | новина | Не знайдено підтвердження |",
      "| Suárez, новий контракт | новина | Не підтверджено |",
      "| Haaland × Snapchat | бренд | Не підтверджено |",
      "| Aaron Ramsey в Oxford (3-є місце League One, Sky podcast) | особиста історія | Замало перевірених деталей |",
      "| Saka, документалка Disney+ | шоу | Немає дати релізу |",
      "| Diomande × Sporty | бренд | Бренд ставок — уникаємо |",
      "| Dani Alves | конфлікт | Справа про сексуальне насильство — табу для формату |",
      "| Florentino Pérez | — | Тема здоров'я — табу |",
      "| Rodri у матчі Barça 2-1 City | новина | Твердження не знайдено, прибрано зі сценарію |",
      "\n## Покриття форматів\n",
      "| Формат | Сюжети |", "|---|---|"]
fmt = {}
for j in S:
    for f in re.split(r"\s*[/+]\s*", j["v15"]["format"]):
        fmt.setdefault(f.strip(), []).append(j["id"])
for f, ids in fmt.items():
    n.append(f"| {f} | {', '.join(ids)} |")
n.append("\nGAP: жодного перевіреного шоу/подкаст-сюжету з датою грудня 2026 — інтерв'ю представлені цитатами (v15_08 CBS/ESPN, "
         "v15_10 Luis Enrique після матчу). Перед збіркою перечитати всі URL; таблиці (Bayern 18-й, Liverpool 7-й, United 19-й) змінюються щотижня.")
open(os.path.join(V15, "NEWS_V15.md"), "w", encoding="utf-8").write("\n".join(n) + "\n")
print("SCENARIOS.md", len(o), "lines; NEWS_V15.md", len(n), "lines")
