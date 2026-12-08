# Архітектура пайплайну

Пайплайн складається з дев'яти етапів. Кожен етап читає файли попереднього й пише власні; стан живе у файлах і SQLite, а не в пам'яті агента. Тому будь-який етап можна перезапустити окремо.

```mermaid
flowchart TB
  subgraph Data[Дані]
    N1[news/lane_*.json<br/>агенти-лейни] --> N2[news/dedupe.py → clusters.json, news_dedup.json]
    N2 --> DB[(db/f100.sqlite<br/>FTS5 + zstd)]
    Y1[research/collect.py, yt_scan.py<br/>corpus_harvest.py] --> Y2[corpus/*.jsonl, subs/]
    Y2 --> DB
    Y2 --> PAT[research/REPORT_frame_by_frame.md<br/>v10/report/VIRAL_PATTERNS.md]
  end
  subgraph Write[Сценарій]
    DB --> S1[assign.py → scripts/NNN.json]
    PAT --> S1
    S1 --> S2[check_scripts.py<br/>ліміти, CTA, заборонені теми]
  end
  subgraph Produce[Виробництво]
    S2 --> V1[voice_kokoro.py / voice13.py<br/>dl_el.py]
    V1 --> V2[faster-whisper → таймінги слів]
    F1[fetch_footage.py / v13/tools/prep_clip.py<br/>yt-dlp, Wikimedia] --> ED
    A1[codex/ промпти → кадри PNG<br/>v2/remotion, gfx_dot] --> ED
    V2 --> ED[Збірка: v2/assemble.py … v13/build13.py<br/>або Palmier Pro MCP]
  end
  subgraph Ship[Випуск]
    ED --> Q1[verify*.py, check_art.py,<br/>check_motion_coverage.py, контакт-шити]
    Q1 --> C1[cover_frame.py → перші кадри = обкладинка]
    C1 --> P1[publish/: метадані, upload copies ≤ 9,4 МБ]
    P1 --> P2[YouTube Studio через браузер<br/>published_*.json]
    P2 --> R1[report/ → football100_report.xlsx<br/>CHANNEL_AUDIT.xlsx]
  end
  R1 -.зворотний зв'язок.-> S1
```

## Етапи

| # | Етап | Вхід | Вихід | Інструменти |
|---|---|---|---|---|
| 1 | Збір новин | RSS/сайти, агенти-лейни | `news/lane_*.json`, `v10/research/news/ARTICLES.jsonl` | WebSearch, RSS, Python |
| 2 | Дедуплікація | сирі новини | `clusters.json`, `news_dedup.json`, `EVENTS.jsonl` | `news/dedupe.py`, `fdb.py ingest-news` |
| 3 | Корпус YouTube | пошукові запити, канали | `corpus/*.jsonl`, `subs/*.vtt`, `research/*.json` | `yt-dlp` (лише метадані й субтитри), `corpus_harvest.py`, `research/collect.py` |
| 4 | Аналіз патернів | корпус, кадри | `REPORT_frame_by_frame.md`, `football_shorts.db`, `VIRAL_PATTERNS.md`, `BALLBLITZ_STYLE.md` | ffmpeg-вибірка кадрів, описи кадрів моделлю, перегляд у браузері |
| 5 | Сценарій | БД, патерни, правила | `scripts/NNN.json`, `v13/stories/<id>.json`, `facts.md` | `assign.py`, `check_scripts.py`, `v9/check_story.py` |
| 6 | Голос | текст | `voice/*.wav` + таймінги слів | Kokoro `bm_george`, ElevenLabs Flash, faster-whisper |
| 7 | Візуал | сценарій, таймінги | футаж-кліпи, анімаційні кадри, HUD-оверлей | yt-dlp, Apple Vision трекінг, Codex, Remotion, HyperFrames, PIL |
| 8 | Збірка й QC | усе вище | master, upload copy, `.srt`, обкладинка | ffmpeg, Palmier Pro, `verify*.py`, `loudnorm` |
| 9 | Публікація й аналітика | файли, метадані | `published_*.json`, xlsx-звіти | Claude у браузері (YouTube Studio), `report/*.py` |

## Ключові рішення

- **SQLite замість MySQL** для бази знань: один файл, без сервера, FTS5 вбудовано; довгі тексти стиснуто zstd. База 1,6 МБ замість ~61 МБ кадрів. Агенти читають короткі рядки через `fdb.py q/get`, а не цілі JSON.
- **ffmpeg як резервний рушій.** Palmier Pro зручний для таймлайну, але не завжди стабільний; кожна редакція має ffmpeg-збирач.
- **Ключові кадри + програмне доповнення** замість десятків тисяч незалежних генерацій зображень (план v2: 32 646 кадрів).
- **Таймінг від виміряного голосу**, не від плану: усі субтитри й HUD перераховуються з таймінгів faster-whisper.
- **Обкладинка = перші кадри відео**, бо власні мініатюри Shorts обмежені (~7/день).
- **Upload copy ≤ 9,4 МБ**, бо інструмент завантаження в браузері має ліміт ~10 МБ.

## Загальний відеостек (`video-operations/`)

Окремий аудит стеку від 19.11.2026: FFmpeg + HyperFrames (HTML → MP4), Remotion (React), CapCut, Palmier Pro (MCP, 58 схем), DaVinci Resolve (scripting bridge не активний), fal.ai (каталог 30 endpoints, баланс вичерпано). Див. `video-operations/README.md`, `workflow.md`, `editors-and-motion.md`, `fal-routing.md`, `fal-parameters.md`, `catalog/`.

## Апарат

Apple M4 Pro, 14 ядер, 48 ГБ, macOS 26; ffmpeg 8.1, Node 22, Python 3.12, Swift 6.3 + Apple Vision. Важкі задачі обмежено семафором `v13/tools/slot.sh heavy 3`.
