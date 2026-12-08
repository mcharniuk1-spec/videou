# Датасет

Кількості нижче пораховано скриптом по файлах цього репозиторію 08.12.2026 (не з пам'яті). Перерахувати можна так само: JSON — `len()`, JSONL — непорожні рядки, SQLite — `count(*)`.

## 1. Новини

| Набір | Записів | Поля / формат | Період |
|---|---|---|---|
| `football100/news/lane_*.json` | 1 104 сирих (40 файлів-лейнів) | `headline, date, source_domain, url, …` | жовтень–листопад 2026 |
| `football100/news/news_dedup.json` | 800 | `id, headline, date, date_first, date_last, angle(s), entities, facts, background, sensitive, confidence, footage_terms, source_domain(s), sources, n_sources, n_domains, n_items_merged, lanes, member_headlines` | — |
| `football100/news/clusters.json` | 800 кластерів | мапа кластер → члени | — |
| `football100/v10/research/news/ARTICLES.jsonl` | 2 118 | `source, url, canonical_url, title, date, …` | до 01.12.2026 |
| `football100/v10/research/news/EVENTS.jsonl` | 2 042 | `event_id, headline, date, source_count, source_names, article_count, entities, keywords, articles[]` | — |
| `football100/v10/research/news/PROGRAMME_80.tsv` | 80 відібраних тем | TSV | — |
| `football100/v12/research/news_dossier_20261205.json` | досьє v12 | JSON | 05.12.2026 |
| `football100/bo/*.json` | 15 володарів «Золотого м'яча» | `name, years, recent_news, now, quick_context, roast_past, roast_now, praise, no_joke_topics, viral_moments, footage_terms, flipbook_ideas, claims, verification, …` | — |

Новини — це заголовки, короткі резюме й посилання на публічні матеріали, не повні тексти статей.

## 2. Корпус YouTube

| Набір | Записів | Що всередині |
|---|---|---|
| `research/videos.json` | 220 | метадані відео першого раунду |
| `research/transcripts.json` | 220 | транскрипти (за ID) |
| `research/shorts_profiles.json` | 193 | профілі Shorts: хук, темп, субтитри |
| `research/channel_stats.json` / `.csv` | 60 | статистика каналів |
| `research/analysis/*.json` | 220 | покадровий аналіз на відео |
| `research/subs/` | 256 файлів | субтитри першого раунду |
| `research/REPORT_frame_by_frame.md` | ~0,9 МБ | звіт про кадри, переходи, хуки |
| `football100/corpus/corpus_all.json` | 2 227 | `id, kind, title, channel, channel_id, subs, duration, views, likes, comments, upload_date, tags, description` |
| `football100/corpus/shorts_meta.jsonl` | 1 000 Shorts (100 авторів × 10) | те саме |
| `football100/corpus/long_meta.jsonl` | 1 227 довгих | те саме |
| `football100/corpus/long_pool.jsonl` | 31 245 кандидатів | пул до відбору |
| `football100/corpus/subs/` | 1 639 файлів VTT | автосубтитри з таймінгами слів |
| `football100/corpus/search_log.jsonl`, `longchan_log.jsonl` | — | журнали пошуку |
| `football100/v10/research/youtube/corpus_verified.jsonl` | 2 335 | `id, kind, title, channel, url, source_url, format_evidence, …` |
| `football100/v10/research/youtube/listings.jsonl` | 2 627 | лістинги каналів |
| `football100/v10/research/youtube/visual_*.jsonl` | — | спостереження за кадрами вступів (браузер) |
| `football100/v12/research/BALLBLITZ_STYLE.md` | 26 Shorts | ручний стильовий розбір |

## 3. Бази SQLite

**`football100/db/f100.sqlite`** — робоча база знань (1,6 МБ). Таблиці: `news` (800), `bo` (15), `frames` (220), `vids`, `scripts`, `tr`, `kv` (порожні в цьому знімку), FTS5-індекси. Довгі тексти — zstd-блоби. Інструмент:

```bash
pip install zstandard
python3 football100/fdb.py stats
python3 football100/fdb.py q "Yamal injury" --t news -n 8
python3 football100/fdb.py get news 34
```

**`research/football_shorts.db`** — перший раунд: `channels` (35), `videos` (220; хук, стиль субтитрів, переходи, нотатки звуку, транскрипт), `frames` (4 942; тип, опис, текст на екрані, перехід), `reuse_segments` (293).

## 4. Сценарії, плани, метадані

| Набір | Обсяг |
|---|---|
| `football100/scripts/NNN.json` + `assign.json` | 100 сценаріїв першої програми (`lines[] = {vo, card, sfx, footage}`) |
| `football100/scripts.bak_el/`, `scripts.bak_cta/`, `scripts.bak_inserts/` | попередні версії тексту (історія правок) |
| `football100/v9/voice/NNN.json`, `v9/story/` | фінальна озвучка v9 (актуальніша за `scripts/`) |
| `football100/v6/packs/FNN/` | 10 флагманських пакетів з факт-чеком |
| `football100/v10/production/NNN/` | 103 папки випусків: план, QA, джерела |
| `football100/v12/stories.py` | 10 історій v12 |
| `football100/v13/stories/*.json` | 10 історій v13 + приклад, схема `v13/SCHEMA.md` |
| `football100/codex/v2/plan/NNN.md`, `plan.json` | 100 планів анімації (761 послідовність) |
| `football100/publish/metadata_v2/`, `metadata_v3/`, `metadata_v7/` | заголовки, описи, теги для YouTube |
| `football100/publish/youtube_metadata.{csv,json}` | метадані каналу |

## 5. Аналітика

- `football100/FINAL_100/football100_report.xlsx` / `.csv` — 100 відео × ознаки: хук (тип, основа, сила), тема, масштаб, своєчасність, релевантність для UK, голос, структура, постер. Мітки від двох сліпих анотаторів + арбітр + QA-критик (`report/annot/`, `report/final/`, `CORRECTIONS.json`). Бали — прогнози, формули не перераховано рушієм таблиць.
- `football100/publish/CHANNEL_AUDIT.xlsx`, `SLATE.xlsx`, `STATUS_100.md` — аудит каналу й стан 100 сюжетів.
- `football100/v10/report/VIRAL_PATTERNS.md` — патерни вірусності раунду v10.
- [catalog/youtube_published.csv](../catalog/youtube_published.csv) — 123 опубліковані Shorts (зібрано `tools/build_catalog.py`).

## 6. Обмеження

- Транскрипти й субтитри належать авторам відео. Використовуйте для дослідження, не для перепублікації.
- Перегляди — сирі числа на дату збору, без нормалізації за віком і без утримання.
- Коефіцієнти в історіях — датовані знімки, не прогнози.
- Видимість у каталозі — стан на момент публікації; живий канал міг змінитися.
- Сирі дампи `yt-dlp *.info.json` і логи завантажень виключено (підписані URL з IP).
