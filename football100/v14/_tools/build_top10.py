#!/usr/bin/env python3
"""Build v14 stories/t14_XX.json, TOP10_SCENARIOS.md and design_system/SFX_LIBRARY.md tables.
Run from anywhere: python3 v14/_tools/build_top10.py. Validates word budget, duration, quiz count, SFX ids/limits."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); V14 = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from stories_data import STORIES, MUSIC
from sfx_data import SFX
SFXD = {s[0]: s for s in SFX}
WPS = 2.75          # bm_george @1.15 measured ~2.7-2.8 words/s in v13
LEAD, GAP, QGAP, THINK, END = 0.08, 0.14, 0.9, 2.5, 1.2
STYLE_FILE = {'ember': '#FF5620', 'ice': '#5CE1FF', 'magenta': '#FF3EA5', 'volt': '#D4FF3A', 'champagne': '#E8C77A', 'amber': '#FFAA1E', 'chrome': '#D9DEE5', 'ember-on-paper': '#FF5620', 'ember-block': '#FF5620'}

def words(t): return len(re.findall(r"[A-Za-zÀ-ÿ0-9'’-]+", t))

errors, rows = [], []
for st in STORIES:
    t = 0.0; tl = []
    for ln in st['lines']:
        w = words(ln['vo'])
        if ln['role'] == 'think': dur = THINK
        else: dur = LEAD + w / WPS + (QGAP if ln['role'] == 'quiz_q' else GAP)
        if ln['role'] == 'closer': dur += END
        tl.append((round(t, 2), round(t + dur, 2), w)); t += dur
    total = round(t, 2); vo_words = sum(x[2] for x in tl)
    st['_tl'], st['_total'], st['_words'] = tl, total, vo_words
    if not 115 <= vo_words <= 135: errors.append(f"{st['id']}: words {vo_words}")
    if not 48 <= total <= 58: errors.append(f"{st['id']}: duration {total}")
    # sfx validation
    cues = [(c, ln) for ln in st['lines'] for c in ln['sfx']]
    if len(cues) > 7: errors.append(f"{st['id']}: {len(cues)} sfx cues (>7)")
    cnt = {}
    for (tm, sid, why), ln in cues:
        if sid not in SFXD: errors.append(f"{st['id']}: unknown sfx {sid}")
        cnt[sid] = cnt.get(sid, 0) + 1
    for sid, n in cnt.items():
        if sid in SFXD and n > max(SFXD[sid][5], 1) and sid not in ('ui_tick', 'split_flap', 'stamp_thud', 'mech_roll'):
            errors.append(f"{st['id']}: {sid} used {n}x > max {SFXD[sid][5]}")
    if st['quiz'] and not st['quiz_block']: errors.append(f"{st['id']}: quiz without block")
quiz_n = sum(s['quiz'] for s in STORIES)
if quiz_n < 4: errors.append(f'quiz count {quiz_n}')
letters = [s['quiz_block']['correct'] for s in STORIES if s['quiz']]
if errors:
    print('\n'.join(errors)); sys.exit(1)

# ---------- JSON (v13 SCHEMA + v14 extensions)
os.makedirs(f'{V14}/stories', exist_ok=True)
for st in STORIES:
    trk, start, cue = st['music']; m = MUSIC[trk]
    lines = []
    for ln, (a, b, w) in zip(st['lines'], st['_tl']):
        j = {'role': ln['role'] if ln['role'] != 'hook' else 'claim', 'beat': ln['beat'], 'vo': ln['vo'], 'lead_s': LEAD,
             'gap_s': QGAP if ln['role'] == 'quiz_q' else GAP,
             'shots': [{'clip': s['clip'], 'plan': {'source': s['source'], 'moment': s['moment'], 'tc': s['tc']}} for s in ln['shots']],
             'v14_timing_est': {'t0': a, 't1': b, 'words': w}, 'v14_text': ln['text']}
        if ln['role'] == 'think': j.update({'vo': '', 'hold_s': THINK})
        if ln['transition_in']: j['transition_in'] = {'kind': ln['transition_in']}
        tx = ln['text']
        if 'hero' in tx and 'kicker' in tx:
            j['hero'] = {'kicker': tx['kicker'], 'word': tx['hero'], 'sub': tx.get('sub', ''), 'dot': 'period', 'pos': 'upper', 'len': 2.4}
        if ln['sfx']:
            j['sfx'] = [{'name': sid, 'when': tm, 'purpose': why, 'gain': SFXD[sid][6]} for tm, sid, why in ln['sfx']]
        lines.append(j)
    q = st['quiz_block']
    quiz = None
    if q:
        quiz = {'type': q['type'], 'question': q['question'], 'question_short': q['short'],
                'options': [{'key': k, 'text': o} for k, o in zip('ABC', q['options'])], 'correct': q['correct'],
                'answer_text': q['answer'], 'answer_source': q['source'], 'trigger_words': {'A': 'A', 'B': 'B', 'C': 'C'},
                'think_s': THINK, 'kicker': 'ABOUT FOOTBALL · QUIZ'}
    out = {'id': st['id'], 'title': st['publish']['title'], 'topic': st['topic'],
           'hook': {'text': st['hook'], 'source': st['sources'][0][1], 'date': st['sources'][0][3]},
           'status': {'tag': st['status'], 'color': {'CONFIRMED': '#2ECC71', 'REPORTED': '#FFAA1E', 'RUMOUR': '#FF5620'}[st['status']]},
           'news_date': st['news_date'], 'voice': {'name': 'bm_george', 'speed': 1.15},
           'music': {'track': trk, 'start_s': start, 'level': 0},
           'style': {'renderer': 'lux14', 'variant': st['style'], 'accent': st['accent'], 'accent_hex': STYLE_FILE[st['accent']], 'drift': 0.03},
           'quiz': quiz, 'lines': lines,
           'sources': [{'claim': nid, 'name': n, 'url': u, 'date': d, 'show': i < 2} for i, (nid, n, u, d) in enumerate(st['sources'])],
           'footage_credits': sorted({s['source'] for ln in st['lines'] for s in ln['shots']}),
           'v14': {'logline': st['logline'], 'why_now': st['why_now'], 'heroes': st['heroes'], 'format': st['format'],
                   'distinct_element': st['distinct'], 'reference_videos': [{'url': u, 'label': l, 'what': w, 'ours': o} for u, l, w, o in st['refs']],
                   'music_cue': {'track': trk, **{k: m[k] for k in ('title', 'artist', 'bpm', 'link', 'file', 'licence', 'mood')}, 'start_s': start, 'plan': cue},
                   'publish': st['publish'], 'rights_notes': st['rights'], 'est_duration_s': st['_total'], 'vo_words': st['_words'],
                   'schema_note': 'v13 SCHEMA + v14 fields (role hook→claim, shots[].plan, v14_text, sfx[].when, style.variant). build13 validator caps SFX at 2 — v14 raises to <=7 cues (see MONTAGE_ARCHITECTURE.md §6).'}}
    json.dump(out, open(f"{V14}/stories/{st['id']}.json", 'w'), ensure_ascii=False, indent=1)

# ---------- TOP10_SCENARIOS.md
def fmt(t): return f"{t:05.2f}"
M = ["# v14 · TOP-10 сценарії", "",
     "Джерело правди — `_tools/stories_data.py`; цей файл і `stories/t14_XX.json` згенеровано `_tools/build_top10.py` (перевіряє бюджет слів 115–135, тривалість 48–58 с, ≥ 4 quiz, ліміти SFX). VO, заголовки й текст на екрані — англійською; опис — українською.", "",
     "**Таймкоди — оцінка** (2.75 слова/с, bm_george @1.15, як у v13); точні часи дає Whisper після озвучки. Числа у VO записані словами (чесний підрахунок слів). Ефекти референсів описано за метаданими/жанром — **перед збиранням переглянути референс покадрово** (`MONTAGE_ARCHITECTURE.md §4`).", "",
     "## Зведення", "", "| # | ID | Заголовок | Формат | Стиль (відмінний елемент) | Quiz | Слова | Тривалість |", "|---|---|---|---|---|---|---|---|"]
for st in STORIES:
    q = f"так ({st['quiz_block']['correct']})" if st['quiz'] else '—'
    M.append(f"| {st['no']} | `{st['id']}` | {st['publish']['title']} | {st['format']} | **{st['style']}** — {st['distinct'].split(':')[0].split(';')[0]} | {q} | {st['_words']} | {st['_total']:.1f} с |")
M += ["", f"Quiz: {quiz_n} із 10, правильні літери: {', '.join(letters)} (без шаблону). Музика: 10 різних треків. Акценти: ember, ember-mono, chrome, ice, magenta, paper, volt, champagne, ember-block, amber.", ""]
for st in STORIES:
    trk, start, cue = st['music']; m = MUSIC[trk]
    M += [f"---", "", f"## {st['no']}. `{st['id']}` — {st['publish']['title']}", "",
          f"- **Logline:** {st['logline']}", f"- **Чому зараз:** {st['why_now']}", f"- **Герої:** {st['heroes']}",
          f"- **Формат:** {st['format']} · **Статус:** {st['status']} · **Дата новини:** {st['news_date']}",
          f"- **Стиль:** {st['style']} (акцент `{st['accent']}` {STYLE_FILE[st['accent']]}). **Відмінний елемент:** {st['distinct']}", "",
          "### Референси для відтворення", "", "| Референс | Що там (інтерпретація) | Що копіюємо і як робимо своїм |", "|---|---|---|"]
    for u, l, w, o in st['refs']: M.append(f"| [{l}]({u}) | {w} | {o} |")
    M += ["", f"### Структура (8 бітів) і VO — {st['_words']} слів, ≈ {st['_total']:.1f} с", "",
          "| Біт | Роль | Таймкод (оцінка) | VO (англ.) | Перехід |", "|---|---|---|---|---|"]
    for ln, (a, b, w) in zip(st['lines'], st['_tl']):
        vo = ln['vo'] or '*(2.5 с тиші — think: голос мовчить, музика на гап-рівні, без SFX і субтитрів)*'
        M.append(f"| {ln['beat']} | {ln['role']} | {fmt(a)}–{fmt(b)} | {vo} | {ln['transition_in'] or 'cut / dissolve 4–6 fr'} |")
    M += ["", "**Повний VO-скрипт:**", "", "> " + " ".join(l['vo'] for l in st['lines'] if l['vo']), "",
          "### Шот-лист (реальні кадри першими)", "", "| Біт | Кліп | Джерело | Момент | TC / хвилина |", "|---|---|---|---|---|"]
    for ln in st['lines']:
        for s in ln['shots']: M.append(f"| {ln['beat']} ({ln['role']}) | {s['clip']} | {s['source']} | {s['moment']} | {s['tc']} |")
    M += ["", "### Текст на екрані", "", "| Біт | Hero / кікер / sub (джерело + дата) |", "|---|---|"]
    for ln in st['lines']:
        if ln['text']: M.append(f"| {ln['beat']} ({ln['role']}) | " + ' · '.join(f"**{k}:** {v}" for k, v in ln['text'].items()) + " |")
    if st['quiz']:
        q = st['quiz_block']
        M += ["", "### Quiz", "", f"- Питання (картка): **{q['question']}** · пігулка: `{q['short']}`",
              f"- A: {q['options'][0]} · B: {q['options'][1]} · C: {q['options'][2]} → **правильна {q['correct']} ({q['answer']})**",
              f"- Джерело відповіді: {q['source']}", "- Перевірка: відповідь не звучить і не показується до reveal; у день публікації перевірити ще раз."]
    M += ["", "### SFX cue sheet", "", "| Біт | Коли | SFX | Рівень vs VO | Навіщо |", "|---|---|---|---|---|"]
    for ln, (a, b, w) in zip(st['lines'], st['_tl']):
        for tm, sid, why in ln['sfx']:
            M.append(f"| {ln['beat']} ({fmt(a)}–{fmt(b)}) | {tm} | `{sid}` — {SFXD[sid][1]} | {SFXD[sid][6]} dB | {why or SFXD[sid][2]} |")
    M += ["", "### Музика", "", f"- **{m['title']}** — {m['artist']} ({m['lib']}), {m['bpm']} BPM, настрій: {m['mood']}. Локально: `{m['file']}`. Посилання: {m['link']}. Ліцензія: {m['licence']}.",
          f"- Старт у треку: {start} с. План: {cue}", "- Мікс: VO −16 LUFS (стем), музика під VO −14 dB відносно VO (≈ 20 % гучності), у паузах/think +6 dB (гап-рівень −8 dB vs VO), sidechain-ducking (`design_system/MUSIC.md §3`).", "",
          "### Публікація (не публікуємо в цій задачі)", "", f"- **Title:** {st['publish']['title']}", f"- **Description:**", "", "```", st['publish']['description'], "```",
          f"- **Tags:** {', '.join(st['publish']['tags'])}", f"- **Pinned comment:** {st['publish']['pinned']}", "",
          f"### Унікальність і права", "", f"- **Унікальність:** {st['distinct']}", f"- **Права на кадри:** {st['rights']}", "",
          "### Джерела", ""] + [f"- {nid}: [{n}]({u}) — {d}" for nid, n, u, d in st['sources']] + [""]
M += ["---", "", "## GAP і що перевірити перед збиранням", "",
      "- Ефекти референсів — INTERPRETATION за метаданими; переглянути покадрово (`MONTAGE_ARCHITECTURE.md §4`).",
      "- Таймкоди — оцінка 2.75 слова/с; реальні — після Kokoro + Whisper.",
      "- Треки й SFX не прослухані; SFX без локального шляху мають лише посилання на пошук бібліотеки.",
      "- Факти перевірити в день збирання: T03 (лічильник голів Роналду, спірний №982), T07 (оцінки вартості — вторинне джерело Transfermarkt), T08 (гонорар Руні — лише преса), T05/T06 (цитати — звірити з першоджерелом інтерв'ю).",
      "- BBC/Guardian блокували автоматичне читання; The Best / Globe Soccer / MLS Cup у вікні не знайдено.",
      "- Instagram/Threads референси без постійних посилань; утримання (retention) відео v13 не читалося.", ""]
open(f'{V14}/TOP10_SCENARIOS.md', 'w').write('\n'.join(M))

# ---------- SFX usage map for SFX_LIBRARY.md
use = {}
for st in STORIES:
    for ln, (a, b, w) in zip(st['lines'], st['_tl']):
        for tm, sid, why in ln['sfx']:
            use.setdefault(sid, []).append(f"{st['id']} b{ln['beat']} @{a:.1f}s")
json.dump(use, open(f'{V14}/design_system/_src/sfx_usage.json', 'w'), indent=1)
for st in STORIES:
    print(st['id'], st['_words'], st['_total'], 'quiz' if st['quiz'] else '', len([1 for l in st['lines'] for c in l['sfx']]), 'sfx')
print('quiz', quiz_n, letters)
