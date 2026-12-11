# About Football · v14 — дослідження, сценарії, дизайн-система

Дата: 2026-12-11. Статус: документи готові; відео **не рендерились і не публікувались**. Нічого не завантажено, не запушено, не опубліковано.

## Файли

| Файл | Що всередині |
|---|---|
| [CHANNEL_ANALYSIS.md](CHANNEL_ANALYSIS.md) | 122 Shorts каналу, що працює (v13 quiz, зірки, числа), розбір звуку, 34 канали конкурентів, переносні патерни |
| [NEWS_FRESH.md](NEWS_FRESH.md) | 65 новин (n01–n65) з первинними джерелами і датами, статуси CONFIRMED/REPORTED/RUMOUR |
| [RESEARCH_100.md](RESEARCH_100.md) · [research_100.json](research_100.json) | 100 нумерованих ідей: хук, герої, формат, референс-відео, датовані джерела, пріоритет |
| [TOP10_SCENARIOS.md](TOP10_SCENARIOS.md) · [stories/](stories/) | 10 повних сценаріїв (VO 116–135 слів, 48.8–55.8 с), шот-листи, текст на екрані, quiz, SFX cue-sheet, музика, публікаційний пакет, права; JSON за v13 SCHEMA + розширення v14 |
| [design_system/DESIGN_SYSTEM.md](design_system/DESIGN_SYSTEM.md) · [tokens.json](design_system/tokens.json) | LUX-NEON DOT: кольори, шрифти, шкала, сітка/безпечні зони, неон, рух, компоненти, 10 варіантів |
| [design_system/samples/](design_system/samples/) | 11 PNG 1080×1920: хук, hero-число, quiz ask/reveal/pill/think, субтитри, банер/lower-third/marker, end card, безпечні зони, лист 10 стилів |
| [design_system/fonts/](design_system/fonts/) | Anton, Poppins, Barlow Condensed (SIL OFL 1.1) |
| [design_system/SFX_LIBRARY.md](design_system/SFX_LIBRARY.md) | 30 типів SFX, правила проти старих помилок, рівні, мапінг на топ-10 / резерв |
| [design_system/MUSIC.md](design_system/MUSIC.md) | наші треки і перегляди, тренди, мікс-специфікація (LUFS, ducking, ffmpeg/Palmier/Remotion), мапінг |
| [MONTAGE_ARCHITECTURE.md](MONTAGE_ARCHITECTURE.md) | Palmier-first + Remotion + ffmpeg, контракти файлів, відтворення референсів, QC-чекліст |
| `_tools/` | `build_research100.py`, `stories_data.py` (джерело правди сценаріїв), `sfx_data.py`, `build_top10.py` (генерує JSON/MD, перевіряє слова/тривалість/quiz/SFX) |
| `data/` | сирі JSON: новини, 98 Shorts конкурентів, канали, трендові звуки |

Перебудова: `python3 _tools/build_research100.py && python3 _tools/build_top10.py && python3 design_system/_src/render_samples.py`.

## Що змінилося проти v13

1. **Формат:** база v13 (великий текст + A/B/C quiz) у 5 з 10 відео; інші 5 — нові формати (record countdown, podcast clip, interview-stamp, showbiz-контраст, brand story).
2. **Стиль:** одна марка (червона крапка, ink/ivory, Anton/Poppins, Impact-субтитри) + 10 сигнатурних варіантів з одним акцентом кожен; hero на 30–50 % більший (Anton 200–300 px); неон лише на одному елементі кадру.
3. **Звук:** замість «1 ding» (v13) або «монети на трофеях» (v11) — бібліотека з 30 типів, правило «звук = подія в кадрі», 2–6 cue на відео, рівні відносно VO, тиша як інструмент. Ліміт валідатора піднято з 2 до ≤ 7.
4. **Музика:** 10 різних треків, мікс-ціль: музика −14 dB під VO, −8 dB у паузах, master −14 LUFS/−1.5 dBTP, sidechain-ducking.
5. **Банер статусу** (REPORTED/RUMOUR) як окремий компонент; sub «факт · джерело · дата» на кожному hero.
6. **Монтаж:** Palmier-first через MCP (план), Remotion для графіки, ffmpeg для мастерингу/QC; QC-чекліст з 12 пунктів.
7. **Тривалість:** 48–56 с (v13: 57–58 с) — щільніший VO, 115–135 слів.

## FACT / INTERPRETATION / HYPOTHESIS / GAP — коротко

- FACT: метрики каналу з `catalog/performance.csv` (на 2026-12-10); новини перевірено за первинними джерелами (60 з 65 підтверджені агентом, ключові n01/n04/n25 перечитані вручну); 43 URL топ-10 відповіли HTTP 200 (2026-12-11).
- INTERPRETATION: ефекти референсів описано за метаданими й жанром, не покадрово.
- HYPOTHESIS: quiz + зірка + число в заголовку дасть > медіани каналу (98.5); не перевірено на v14.
- GAP: див. кінець `TOP10_SCENARIOS.md` та `CHANNEL_ANALYSIS.md`; треки й SFX не прослухані; посилання SFX — сторінки пошуку бібліотек.
