# v14 · MONTAGE ARCHITECTURE — як зібрати 10 відео

Дата: 2026-12-11. Принцип: **Palmier-first** для редагованого таймлайну (через MCP `http://127.0.0.1:19789/mcp`), **Remotion** для графіки, що залежить від даних (HUD, quiz-картка, дата-картки, лічильники), **ffmpeg** для conform/мікс-мастерингу/QC. HyperFrames — опційно для HTML-motion. На 2026-12-11 Palmier MCP **не запущено** (ECONNREFUSED) — у цій задачі не викликався; нижче план.

## 1. Інструмент на задачу

| Задача | Інструмент | Чому | Fallback |
|---|---|---|---|
| Таймлайн: кліпи, склейки, переходи, доріжки звуку | **Palmier Pro (MCP)** | редагований проєкт, людина може правити | ffmpeg-збірка як у v13 (`build13`) |
| Quiz-картка, пігулка, think-кільце, hero-слова, банери, lower-thirds, end card | **Remotion** (ProRes 4444 з альфою або PNG-секвенції) | дані з `stories/t14_XX.json`, точний кадр | PIL-рендер як у v13 `gfx_dot` |
| Сигнатури S3 одометр, S4 split-flap, S7 лідерборд, S10 таймер | Remotion | числові анімації за кадрами | HyperFrames (HTML timeline) |
| Неон, ignite | Remotion CSS `drop-shadow` | рецепт `DESIGN_SYSTEM.md §6` | PIL blur-шари |
| VO | Kokoro `bm_george` @1.15 (як v13) | британський голос, правило власника #6 | — |
| Таймкоди слів | Whisper (word timestamps) | `at_word`/`trigger_word` → кадри | — |
| Субтитри Impact | Remotion або ASS → ffmpeg burn | правило v13 | — |
| Conform, мікс, loudnorm, QC | **ffmpeg/ffprobe** | відтворюваність | — |

## 2. Пайплайн (по кожному відео)

1. **Факти:** перечитати джерела з `stories/t14_XX.json.sources` у день збирання; якщо змінилися — правити `_tools/stories_data.py` → `python3 _tools/build_top10.py`.
2. **VO:** Kokoro по рядках `lines[].vo` → `work/t14_XX/vo/line_NN.wav` → Whisper → `vo_words.json`.
3. **Таймінг:** замінити `v14_timing_est` реальними часами; перевірити 48–58 с.
4. **Кадри:** зібрати кліпи за шот-листом (`shots[].plan`) у `work/t14_XX/clips/NN.mp4`, 1080×1920 30 fps, ≥ 2.5 с на вставку (правило власника #4).
5. **Графіка (Remotion):** `props = stories/t14_XX.json` → композиції `Hook`, `Hero`, `QuizCard(ask|pill|think|reveal)`, `Banner`, `LowerThird`, `Signature_Sx`, `EndCard` → `work/t14_XX/gfx/*.mov` (ProRes 4444).
6. **Таймлайн (Palmier MCP):** `manage_project(create "t14_XX_v1")` → імпорт VO/кліпів/gfx/музики/SFX → розкладка за `lines[]` → переходи `transition_in` → ducking → експорт `t14_XX_pre.mov` + стеми.
7. **Мікс/мастер (ffmpeg):** за `design_system/MUSIC.md §3` → `mix.wav` (−14 LUFS/−1.5 dBTP) → mux → `out/t14_XX.mp4` (H.264 High, CRF 18, AAC 192k) + `t14_XX.srt`.
8. **QC:** §5 нижче; звіт `qc/t14_XX.md` з кадрами. Публікацію не робимо в цій задачі.

## 3. Файлові контракти

```
v14/
  stories/t14_XX.json            # джерело правди сцени (генерується build_top10.py)
  work/t14_XX/vo/line_NN.wav     # VO по рядках
  work/t14_XX/vo_words.json      # [{word,start,end}]
  work/t14_XX/clips/NN.mp4       # 1080x1920 30fps, без аудіо або з mute-доріжкою
  work/t14_XX/gfx/*.mov          # ProRes 4444 alpha з Remotion
  work/t14_XX/stems/{vo,music,sfx}.wav  # 48 kHz
  out/t14_XX.mp4, out/t14_XX.srt
  qc/t14_XX.md + qc/t14_XX/*.png
  MUSIC_SFX_LEDGER.csv           # file,source_url,id,licence,used_in (заповнити при виборі SFX без локального шляху)
```

JSON-розширення v14 (поверх v13 `SCHEMA.md`): `style.variant/accent/accent_hex`, `lines[].shots[].plan{source,moment,tc}`, `lines[].v14_text`, `lines[].v14_timing_est`, `lines[].sfx[]{name,when,purpose,gain}`, `v14{logline,why_now,heroes,format,distinct_element,reference_videos,music_cue,publish,rights_notes,est_duration_s,vo_words}`. Роль `hook` записано як `claim` (сумісність з v13).

## 4. Відтворення ефектів референсів (процедура)

Ефекти референсів у `TOP10_SCENARIOS.md` описано за метаданими/жанром (INTERPRETATION). Перед збиранням кожного:
1. `yt-dlp --skip-download -j URL` → тривалість, розділи; переглянути в браузері (не завантажувати відео).
2. Записати покадрово 3–5 прийомів (таймкод → що відбувається → тривалість), у `qc/refs/t14_XX.md`.
3. Відтворити **прийом, не кадри**: наш шрифт, кольори, наш футаж/графіка. Не копіювати логотипи, музику, голос, текст.

## 5. QC-чекліст (кожне відео — усе обов'язково)

| # | Перевірка | Метод | Поріг |
|---|---|---|---|
| 1 | Тривалість | ffprobe | 48–58 с |
| 2 | Гучність master | ebur128 | −14 ± 0.5 LUFS, TP ≤ −1.5 |
| 3 | Розбірливість VO | стеми, short-term | VO − музика ≥ 12 dB |
| 4 | SFX | cue-list vs таймлайн; кадр у момент cue | ≤ 7 cue, кожен має джерело в кадрі (`SFX_LIBRARY.md §1`) |
| 5 | Синхрон субтитрів | Whisper vs SRT | ≤ 2 кадри зсуву, 2–4 слова на картку |
| 6 | Картинка = слова | hero/факт з'являється на сказаному слові | ≤ 3 кадри після слова, тримається ≥ 2 с |
| 7 | Безпечні зони | накласти `design_system/samples/00_safe_zones_on_hook.png` на 8 кадрів | нічого в unsafe |
| 8 | Quiz | відповідь не видно/не чути до reveal; think 2.5 с тиші VO; ding ≥ 0.12 с перед голосом | так/ні |
| 9 | Факти | кожна цифра на екрані має джерело+дату в `sources` | 100 % |
| 10 | Статус | REPORTED/RUMOUR видно банером | так/ні |
| 11 | Права | футаж-кредити, атрибуція CC BY, «NOT AN AD» на T09 | так/ні |
| 12 | Перший кадр | обкладинка-кадр з хуком (cover_frame stage) | читається на 1/4 розміру |

## 6. Зміна валідатора v13

`build13` обмежує SFX до 2 на відео. v14 піднімає ліміт до ≤ 7 смислових cue (фактично 2–6) з лімітами на тип із `_tools/sfx_data.py`. Перевірку вже робить `_tools/build_top10.py`; при перенесенні в рендер-пайплайн додати ту саму перевірку.

## 7. Ризики

- Palmier MCP не запущено → fallback ffmpeg-збірка (перевірено у v13).
- Remotion checkout із lockfile не перевірявся в цій задачі (GAP) — запустити Studio і короткий рендер перед роботою.
- Футаж матчів: права залежать від джерела (кліпи клубів/ліг); див. `rights` у кожному сценарії.
