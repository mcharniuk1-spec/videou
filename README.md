# videou — фабрика футбольних YouTube Shorts: дані, методології, автоматизація

**Українською нижче · [English summary](#english-summary)**

Цей репозиторій — повний текстовий архів проєкту **About Football**: як агенти (Claude Code, Codex, субагенти) зібрали новини й корпус YouTube, написали сценарії, озвучили, змонтували та опублікували понад сто вертикальних футбольних Shorts англійською для британської аудиторії. Тут є код пайплайну, датасети, промпти, стильові специфікації кожного типу відео, журнали агентів, рішення власника, QA-звіти та каталог опублікованих відео.

> **Медіафайлів (MP4, WAV, PNG-кадрів, музики) тут немає.** Вони займають ~375 ГБ і містять сторонні кадри без ліцензії. Скрипти відтворюють їх із джерел. Готові відео — на YouTube, посилання в [каталозі](catalog/YOUTUBE_PUBLISHED.md).

## Результати каналу (знімок 2026-12-11)

Канал **About Football** (`UCn0Kt7EZUh9RTzPsO_qpo4g`). Дані — публічні лічильники YouTube, зібрані `tools/fetch_channel_snapshot.sh`. Повні таблиці: [catalog/PERFORMANCE.md](catalog/PERFORMANCE.md) · сирі рядки: [catalog/performance.csv](catalog/performance.csv).

| Показник | Значення |
|---|---|
| Публічних Shorts на каналі | **122** (каталог має 124 ID; 2 відео v10 зараз не видно на каналі) |
| Перегляди | **39 742** · лайки **584** · коментарі **12** |
| Медіана / середнє / максимум | **98,5** / **326** / **1 598** |
| Відео ≥ 1 000 переглядів | **11** (ще 4 — 985–999) |
| Період публікацій | 23.11 – 07.12.2026, 9 днів публікацій |

![Median views by edition](catalog/charts/by_edition.svg)

| Редакція | Відео | Перегляди | Медіана | Макс |
|---|---|---|---|---|
| v4 інтерлюдії | 10 | 7 737 | 842 | 1 531 |
| v11 neon | 10 | 7 333 | 806 | 999 |
| v7 ре-експорт | 10 | 5 406 | 422 | 985 |
| **v13 DOT quiz** | 10 | 1 973 | 132 | **839 (Vinícius)** |
| v9 комікс (short / full) | 20 | 1 639 | 79 / 50 | 263 |
| v10 comic realism | 43 | 12 312 | 58 | **1 598** |
| v1 cut-edit | 9 | 3 060 | 36 | 1 242 |
| v12 BallBlitz | 10 | 282 | 21 | 79 |

**Як читати:** медіана редакції сильно залежить від дня публікації. Чесне порівняння — лише відео одного дня:

| День | Порівняння | Медіана |
|---|---|---|
| 05.12 | v11 neon (реальний футаж, історії) vs v12 BallBlitz (коефіцієнти, ринки) | **806** vs **21** |
| 07.12 | **v13 DOT quiz** vs v10 (той самий день, 35 відео разом) | **132** vs **26** |

### Головні висновки

1. **Найкращий формат — v13 квіз із великим текстом.** Vinícius (p05, «90 days without a Madrid goal. Then he tied a legend») — 839 переглядів у день, коли 34 інших відео мали медіану 29. Це базовий формат для наступних відео.
2. **Зірка в заголовку — головний драйвер.** Messi / Ronaldo / Yamal / Mbappé / Dembélé / Vinícius: медіана 416 проти 61 без них.
3. **Число в заголовку допомагає:** медіана 145 з цифрою проти 62 без.
4. **Реальний футаж обов'язковий.** Комікс без футажу (v9) і ринково-коефіцієнтний формат (v12) — найслабші.
5. **Не викладати бекліг одним днем.** 35 відео 07.12 → медіана 29; 10 відео 02.12 → медіана 1 028 (той самий стиль v10).
6. **Коментарі з'являються лише з квіз-питанням** (10 із 12 — на v13).

Обмеження: без даних утримання, CTR і трафіку зі Studio; вибірка мала; свіжі відео ще ростуть. Для статей і контенту ці висновки розписані в [docs/FOR_ARTICLE_WRITERS.md](docs/FOR_ARTICLE_WRITERS.md).

## v15 — 10 нових Shorts (опубліковано 12.12.2026)

- [Звіт v15](football100/v15/REPORT_V15.md): 10 відео (5 квізів, 5 новин), посилання, перевірки, відомі слабкі місця.
- Стиль: розмиття фону в текст, удари слів, переходи whip/iris/streak зі звуком, паузи перед відповіддю квізу, англійські SRT-субтитри; без білих спалахів.
- Сценарії `football100/v15/stories/`, рушій `football100/v15/build15.py` + `football100/v14/gfx_lux/` (Remotion), реєстр `football100/v15/publish/published_v15.json`.

## Наступний крок: v14 і неопубліковані відео

- `football100/v14/` — план наступної партії (документи, без рендерів):
  - [README](football100/v14/README.md): що змінилося порівняно з v13;
  - [аналіз каналу й конкурентів](football100/v14/CHANNEL_ANALYSIS.md) і [свіжі новини](football100/v14/NEWS_FRESH.md) (65 датованих подій);
  - [100 ідей із референсами](football100/v14/RESEARCH_100.md);
  - [10 детальних сценаріїв](football100/v14/TOP10_SCENARIOS.md) у 10 різних стилях, 5 із квізом;
  - дизайн-система luxury-neon: [DESIGN_SYSTEM](football100/v14/design_system/DESIGN_SYSTEM.md), [SFX_LIBRARY](football100/v14/design_system/SFX_LIBRARY.md) (30 типів звуків), [MUSIC](football100/v14/design_system/MUSIC.md) (музика лише назвою й посиланням; мікс ≈ 20 % від голосу з ducking);
  - [архітектура монтажу](football100/v14/MONTAGE_ARCHITECTURE.md): Palmier через MCP, Remotion, ffmpeg.
- [football100/UNPUBLISHED_INVENTORY.md](football100/UNPUBLISHED_INVENTORY.md) — 165 готових неопублікованих рендерів (116 справжніх кандидатів): стиль, теги, актуальність, ідея адаптації, топ-10. Самі відео не викладаємо.

## Що зроблено (обсяги даних)

| Що | Обсяг | Де |
|---|---|---|
| Опубліковані Shorts | **134 ID** у 10 редакціях стилю (v15 додано 12.12.2026) | [catalog/](catalog/YOUTUBE_PUBLISHED.md) |
| Сценарії першої програми | 100 сюжетів (+4 службові) | `football100/scripts/NNN.json` |
| Новини, раунд 1 | 1 104 сирі → 800 дедуплікованих | `football100/news/`, `football100/db/f100.sqlite` |
| Новини, раунд 2 (v10) | 2 118 статей → 2 042 події | `football100/v10/research/news/` |
| Корпус YouTube, раунд 1 | 220 відео, 193 профілі Shorts, 35 каналів, 4 942 описані кадри | `research/` |
| Корпус YouTube, раунд 2 | 2 227 відео (1 000 Shorts + 1 227 довгих), пул 31 245 кандидатів, 1 639 субтитрів | `football100/corpus/` |
| Корпус YouTube, раунд 3 (v10) | 2 335 перевірених записів, 2 627 лістингів | `football100/v10/research/youtube/` |
| Пакети володарів «Золотого м'яча» | 15 гравців | `football100/bo/` |
| Аналітична книга | ознаки хука, теми, структури, голосу для 100 відео | `football100/FINAL_100/football100_report.xlsx` |

Точні схеми й походження кожного набору — у [docs/DATASET.md](docs/DATASET.md).

## Для команди статей: з чого почати

1. [docs/FOR_ARTICLE_WRITERS.md](docs/FOR_ARTICLE_WRITERS.md) — як ми аналізуємо дані, як пишемо, висновки, де дані.
2. [catalog/PERFORMANCE.md](catalog/PERFORMANCE.md) — усі таблиці перформансу.
3. `football100/v13/STORY_CRAFT.md` + `QUIZ_HOOK.md` — правила тексту.
4. `football100/fdb.py` — пошук по новинах, корпусу й сценаріях.

## Карта репозиторію

```
videou/
├── README.md                  ← ви тут
├── catalog/                   ← каталог Shorts, PERFORMANCE.md, performance.csv, charts/
├── data/                      ← знімки публічних лічильників каналу (JSONL)
├── docs/
│   ├── ARCHITECTURE.md        ← пайплайн, потоки даних, інструменти
│   ├── FOR_ARTICLE_WRITERS.md ← гайд для інтеграції в статті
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
└── tools/                     ← export_repo.py, build_catalog.py, channel_stats.py,
                                 fetch_channel_snapshot.sh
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
  U --> L[Аналітика<br/>channel_stats.py, PERFORMANCE.md]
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
| v13 | DOT quiz | червона точка, A/B/C-квіз у хуку, Impact-субтитри, великий текст | 10 — **найкращий формат** |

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
- Після публікації знімайте статистику через 48 год і 7 днів (`tools/fetch_channel_snapshot.sh` + `tools/channel_stats.py`), потім оновлюйте плейбук. Правила, які не підтвердились, видаляйте.
- Додайте нову редакцію як папку `football100/vNN/` з власними `BRIEF.md`, рушієм і журналом публікацій. Додайте ledger у `tools/build_catalog.py`.
- Числовий чекер не бачить візуальних дефектів: перед публікацією дивіться контакт-шит кожного шоту (урок v9).

## Чого тут немає і чому

- Медіа: розмір і права на сторонній футаж. Див. [docs/RIGHTS_AND_LIMITS.md](docs/RIGHTS_AND_LIMITS.md).
- Сирі дампи `yt-dlp *.info.json` і логи завантажень: містять підписані URL з IP-адресою.
- Ключі, токени, cookies, `utube.yml`.
- Архів сторонніх скілів (`skill-archive/`): у них власні ліцензії. Перелік — у `video-operations/skills-audit.md`.
- Резервні копії `*.bak*`, віртуальні середовища, `node_modules`.

Як саме збиралося репо — `tools/export_repo.py` (фільтри, заміна шляхів, відсів підписаних URL).

## Ліцензія

Код — [MIT](LICENSE). Власні тексти, методології, сценарії й аналітика — [CC BY 4.0](LICENSE-CONTENT.md). Сторонні субтитри, новини, музика (лише назва + посилання) і футаж ліцензією не покриваються. Деталі — [docs/RIGHTS_AND_LIMITS.md](docs/RIGHTS_AND_LIMITS.md).

## Пов'язані репозиторії

- [news_on_sport](https://github.com/mcharniuk1-spec/news_on_sport) — перша публікація (стан на 23.11.2026, v2). Її документи скопійовано в `docs/legacy_news_on_sport/`.

---

## English summary

**videou** is the complete text archive of the *About Football* YouTube Shorts project: an agent-driven pipeline (Claude Code, Codex, subagents) that harvested football news and a YouTube corpus, wrote fact-checked scripts, voiced them with Kokoro/ElevenLabs, edited them with ffmpeg/Palmier Pro/Remotion/HyperFrames and published **124 Shorts across 9 style editions** (122 public on 2026-12-11: 39,742 views, median 98.5, best 1,598). Best format: the v13 DOT quiz (big text + A/B/C question); see [catalog/PERFORMANCE.md](catalog/PERFORMANCE.md) and [docs/FOR_ARTICLE_WRITERS.md](docs/FOR_ARTICLE_WRITERS.md). The repo holds pipeline code, datasets (news, YouTube metadata/subtitles, frame notes, SQLite knowledge base, analytics workbook), prompts, per-edition style specs, agent logs and a catalogue of published videos. **No media files** are included (≈375 GB, uncleared third-party footage); scripts rebuild them.

Start with [docs/METHODOLOGY.md](docs/METHODOLOGY.md), [docs/VIDEO_TYPES.md](docs/VIDEO_TYPES.md) and [docs/DATASET.md](docs/DATASET.md). The most current rule set is `football100/v13/PLAYBOOK.md`.
