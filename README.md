# videou — фабрика футбольних YouTube Shorts: дані, методології, автоматизація

**Українською нижче · [English summary](#english-summary)**

Цей репозиторій — повний текстовий архів проєкту **About Football**: як агенти (Claude Code, Codex, субагенти) зібрали новини й корпус YouTube, написали сценарії, озвучили, змонтували та опублікували понад сто вертикальних футбольних Shorts англійською для британської аудиторії. Тут є код пайплайну, датасети, промпти, стильові специфікації кожного типу відео, журнали агентів, рішення власника, QA-звіти та каталог опублікованих відео.

> **Медіафайлів (MP4, WAV, PNG-кадрів, музики) тут немає.** Вони займають ~375 ГБ і містять сторонні кадри без ліцензії. Скрипти відтворюють їх із джерел. Готові відео — на YouTube, посилання в [каталозі](catalog/YOUTUBE_PUBLISHED.md).

## Коротко в цифрах

| Що | Обсяг | Де |
|---|---|---|
| Опубліковані Shorts | **123 унікальні ID** у 9 редакціях стилю | [catalog/](catalog/YOUTUBE_PUBLISHED.md) |
| Сценарії першої програми | 100 сюжетів (+4 службові) | `football100/scripts/NNN.json` |
| Новини, раунд 1 | 1 104 сирі → 800 дедуплікованих | `football100/news/`, `football100/db/f100.sqlite` |
| Новини, раунд 2 (v10) | 2 118 статей → 2 042 події | `football100/v10/research/news/` |
| Корпус YouTube, раунд 1 | 220 відео, 193 профілі Shorts, 35 каналів, 4 942 описані кадри | `research/` |
| Корпус YouTube, раунд 2 | 2 227 відео (1 000 Shorts + 1 227 довгих), пул 31 245 кандидатів, 1 639 субтитрів | `football100/corpus/` |
| Корпус YouTube, раунд 3 (v10) | 2 335 перевірених записів, 2 627 лістингів | `football100/v10/research/youtube/` |
| Пакети володарів «Золотого м'яча» | 15 гравців | `football100/bo/` |
| Аналітична книга | ознаки хука, теми, структури, голосу для 100 відео | `football100/FINAL_100/football100_report.xlsx` |

Точні схеми й походження кожного набору — у [docs/DATASET.md](docs/DATASET.md).

## Карта репозиторію

```
videou/
├── README.md                  ← ви тут
├── catalog/                   ← каталог опублікованих Shorts (CSV + Markdown)
├── docs/
│   ├── ARCHITECTURE.md        ← пайплайн, потоки даних, інструменти
│   ├── METHODOLOGY.md         ← як писати, монтувати, перевіряти, публікувати
│   ├── VIDEO_TYPES.md         ← 13 редакцій: методологія, стиль, файли, уроки
│   ├── DATASET.md             ← усі дані: схеми, кількості, як запитувати
│   ├── AGENTS_AND_ROLES.md    ← агентна робота, ролі, координація, логи
│   ├── OWNER_RULES.md         ← правила власника каналу (зведено)
│   ├── RIGHTS_AND_LIMITS.md   ← права, що не опубліковано і чому
│   └── legacy_news_on_sport/  ← документи першої публікації (репо news_on_sport)
├── football100/               ← основний проєкт (код, дані, промпти, журнали)
│   ├── news/ db/ corpus/ bo/  ← дані
│   ├── scripts/               ← 100 сценаріїв
│   ├── v2 … v13/              ← кожна редакція стилю окремо
│   ├── codex/                 ← промпти та плани покадрової анімації для Codex
│   ├── report/                ← аналітика й таксономія міток
│   ├── publish/               ← метадані YouTube, журнали публікацій, аудит каналу
│   ├── runs/ logs/            ← записи прогонів
│   └── .agent-communication/  ← реєстр агентів, нотиси, хендофи
├── agents/                    ← агентна робота Claude Code
│   ├── workflows/scripts/     ← 43 скрипти багатоагентних воркфлоу (ролі, фази, промпти)
│   ├── workflows/runs_index.json ← 49 запусків, 768 агентів: дата, статус, підсумок
│   └── memory/                ← пам'ять проєкту: рішення, уроки, стан
├── research/                  ← перший раунд дослідження YouTube + перші три відео (video_build)
├── video-operations/          ← загальний стек відеовиробництва (FFmpeg, HyperFrames,
│                                Remotion, Palmier, CapCut, Resolve, fal), каталоги моделей
└── tools/                     ← export_repo.py (як зібрано репо), build_catalog.py
```

Шлях `<VIDEO_OPS>` у файлах означає корінь робочої папки автора (`Video Operations`), `<MAXITO>` — зовнішній диск. Особисті абсолютні шляхи замінено на ці позначки.

## Як це працювало (конвеєр)

```mermaid
flowchart LR
  A[Збір новин<br/>RSS, агенти-лейни] --> B[Дедуплікація<br/>кластери, SQLite+FTS5]
  Y[Корпус YouTube<br/>yt-dlp метадані, субтитри, кадри] --> P[Аналіз патернів<br/>хуки, темп, теми]
  B --> S[Сценарій<br/>8 бітів, факт-чек]
  P --> S
  S --> V[Голос<br/>Kokoro bm_george / ElevenLabs]
  V --> T[Таймінги слів<br/>faster-whisper]
  T --> E[Монтаж<br/>ffmpeg / Palmier / Remotion / HyperFrames]
  C[Арт і анімація<br/>Codex кадри, PIL, Remotion] --> E
  F[Футаж<br/>yt-dlp, Wikimedia] --> E
  E --> Q[QC<br/>кадри, гучність, факти, права]
  Q --> U[Публікація<br/>YouTube Studio через браузер]
  U --> L[Аналітика<br/>xlsx, PERFORMANCE_LOG]
  L --> S
```

Детально — у [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md). Кожна редакція (v1 … v13) змінювала окремі етапи; що саме і чому — у [docs/VIDEO_TYPES.md](docs/VIDEO_TYPES.md).

## Типи відео, які ми робили

| Редакція | Тип | Ключова ідея | Опубліковано |
|---|---|---|---|
| v1 (video_build) | Нарізка реального футажу | Kokoro-голос, HyperFrames-картки, флипбук Codex | 9 |
| v2–v5 | 100 Shorts з анімованими інтерлюдіями | Remotion-бібліотека, karaoke-субтитри, м'які SFX | 9 (v4) |
| v6 | Флагмани з цитатами | рвана екструдована типографіка, без беттінгу | — |
| v7 | Повний ре-експорт 100 | нова кінцева картка, Kokoro для всіх | 10 |
| v8 → v9 | Покадровий комікс «жовтий ситком» | біт-кати, Codex-арт, згодом + реальні вставки | 20 |
| v10 | Comic realism / neo-synthwave | нові дані 1000×3, реальні кадри як основа | 45 |
| v11 | Неон | неонові субтитри, лише реальні футбольні звуки | 10 |
| v12 | BallBlitz-подібний | повноекранні кліпи, stat-картки, коефіцієнти | 10 |
| v13 | DOT quiz | червона точка, A/B/C-квіз у хуку, Impact-субтитри | 10 |

## Як використати цей репозиторій

### 1. Як датасет

```bash
git clone https://github.com/mcharniuk1-spec/videou.git && cd videou
python3 football100/fdb.py stats                      # огляд бази знань
python3 football100/fdb.py q "Ballon d'Or Dembele" --t news -n 5
sqlite3 research/football_shorts.db "select title, views from videos order by views desc limit 10;"
python3 -c "import pandas as pd; print(pd.read_excel('football100/FINAL_100/football100_report.xlsx').head())"
```

`fdb.py` потребує `zstandard` (`pip install zstandard`). Інші набори — JSON/JSONL/CSV, їх читає будь-який інструмент. Схеми та обмеження кожного набору — у [docs/DATASET.md](docs/DATASET.md).

Ідеї для аналізу: зв'язок типу хука з переглядами (`report/`, `catalog/`); темп монтажу конкурентів (`research/REPORT_frame_by_frame.md`, `v12/research/BALLBLITZ_STYLE.md`); які теми дають охоплення (`publish/CHANNEL_AUDIT.xlsx`, `v10/research/`).

### 2. Як методологію

Почніть із [docs/METHODOLOGY.md](docs/METHODOLOGY.md), потім найновіший пакет правил:

1. `football100/v13/BRIEF.md` — загальний бриф і контракти даних між лейнами.
2. `football100/v13/STORY_CRAFT.md` — як будувати історію.
3. `football100/v13/QUIZ_HOOK.md` — формат A/B/C-квізу.
4. `football100/v13/PLAYBOOK.md` — усе вивчене: сценарій, монтаж, звук, субтитри, копірайтинг, QC, публікація, цикл зворотного зв'язку.
5. `football100/v13/DOT_STYLE.md` — візуальна мова.

### 3. Щоб відтворити або згенерувати нові відео

Потрібно: macOS або Linux, `ffmpeg` ≥ 6, Python 3.12, Node 22, `yt-dlp`. Для голосу — Kokoro (`pip install kokoro soundfile`) і `faster-whisper`. Для HUD — Remotion або HyperFrames. Palmier Pro — опційно (лише безкоштовні інструменти).

Мінімальний шлях для одного відео у стилі v13:

```bash
cd football100/v13
# 1) історія: скопіюйте stories/_example.json → stories/<id>.json, заповніть за SCHEMA.md
# 2) голос і таймінги слів
python3 voice13.py <id>
# 3) футаж: кліпи в work/<id>/clips/NN.mp4 + sidecar NN.json (контракт у BRIEF.md)
# 4) збірка: оверлей gfx_dot, субтитри, музика, гучність, .srt, publish.json
python3 build13.py <id>
```

Ключі API (ElevenLabs, fal, YouTube) **не зберігаються в репозиторії**. Передавайте їх змінними середовища.

### 4. Щоб покращити методологію

- **Один змінний чинник за раз**, щонайменше 8 відео на варіант, результати < 1 000 переглядів вважати шумом (`v13/PLAYBOOK.md` §11).
- Після публікації ведіть `v13/PERFORMANCE_LOG.md` (його ще не створено; колонки описано в `PLAYBOOK.md` §11) за 48 год і 7 днів, потім оновлюйте плейбук. Правила, які не підтвердились, видаляйте.
- Додайте нову редакцію як папку `football100/vNN/` з власними `BRIEF.md`, рушієм і журналом публікацій. Додайте ledger у `tools/build_catalog.py`.
- Числовий чекер не бачить візуальних дефектів: перед публікацією дивіться контакт-шит кожного шоту (урок v9).

## Чого тут немає і чому

- Медіа: розмір і права на сторонній футаж. Див. [docs/RIGHTS_AND_LIMITS.md](docs/RIGHTS_AND_LIMITS.md).
- Сирі дампи `yt-dlp *.info.json` і логи завантажень: містять підписані URL з IP-адресою.
- Ключі, токени, cookies, `utube.yml`.
- Архів сторонніх скілів (`skill-archive/`): у них власні ліцензії. Перелік — у `video-operations/skills-audit.md`.
- Резервні копії `*.bak*`, віртуальні середовища, `node_modules`.

Як саме збиралося репо — `tools/export_repo.py` (фільтри, заміна шляхів, відсів підписаних URL).

## Пов'язані репозиторії

- [news_on_sport](https://github.com/mcharniuk1-spec/news_on_sport) — перша публікація (стан на 23.11.2026, v2). Її документи скопійовано в `docs/legacy_news_on_sport/`.

---

## English summary

**videou** is the complete text archive of the *About Football* YouTube Shorts project: an agent-driven pipeline (Claude Code, Codex, subagents) that harvested football news and a YouTube corpus, wrote fact-checked scripts, voiced them with Kokoro/ElevenLabs, edited them with ffmpeg/Palmier Pro/Remotion/HyperFrames and published **123 Shorts across 9 style editions**. The repo holds pipeline code, datasets (news, YouTube metadata/subtitles, frame notes, SQLite knowledge base, analytics workbook), prompts, per-edition style specs, agent logs and a catalogue of published videos. **No media files** are included (≈375 GB, uncleared third-party footage); scripts rebuild them.

Start with [docs/METHODOLOGY.md](docs/METHODOLOGY.md), [docs/VIDEO_TYPES.md](docs/VIDEO_TYPES.md) and [docs/DATASET.md](docs/DATASET.md). The most current rule set is `football100/v13/PLAYBOOK.md`.
