# v14 · Аналіз каналу About Football і бенчмарк конкурентів

Дата: 2026-12-11. Джерела: `_github/videou/catalog/PERFORMANCE.md`, `catalog/performance.csv` (знімок публічних лічильників YouTube на 2026-12-11), `research/football100/publish/published_v13_dot.json`, story-файли v11/v13, бенчмарк конкурентів `v14/data/shorts.json` (98 Shorts, метадані yt-dlp без завантаження, зібрано 2026-12-11).

Позначки: **FACT** — виміряно в даних; **INTERPRETATION** — висновок із фактів; **HYPOTHESIS** — ще не перевірено; **GAP** — даних немає.

## 1. Висновок

1. **Формат-переможець — v13 DOT quiz із зіркою в заголовку і великим текстом** (Vinícius p05, 839 переглядів). Саме quiz дає коментарі: **10 із 12 коментарів каналу** прийшли з 10 відео v13 (кожне v13 має 1 коментар; 112 інших відео разом мають 2). FACT.
2. **Зірка в заголовку — найсильніший важіль**: медіана 416 проти 61 (FACT, n=41/81). Усередині v13: 517 (Vinícius, Yamal) проти 94 (FACT, n=2/8 — мала вибірка).
3. **Число в заголовку**: медіана 144.5 проти 62 (FACT, n=68/54).
4. **Реальні кадри обов'язкові**: v9 cartoon (медіана 79/50) і v12 BallBlitz odds/market (медіана 21) — найгірші; у той самий день 2026-12-05 v11 neon з реальними кадрами мав медіану 806 (FACT).
5. **Обсяг одного дня вбиває охоплення**: 2026-12-07 — 35 публікацій, медіана дня 29; v10 того дня — 26 (FACT). INTERPRETATION: алгоритм ділить тестові покази між усіма новими відео каналу; 10 v13 отримали медіану 132 попри навантаження.
6. Тому v14 = **10 відео, quiz у 5 із 10, кожне — окремий стиль у межах одного бренду, зірка + число в заголовку, публікація ≤ 3–4 відео на день** (рекомендація, не публікуємо в цій задачі).

## 2. Що трендило в нас і чому

### 2.1 Порівняння в один день (чесне, бо однаковий вік відео)

| День | Редакція | Відео | Медіана | Макс | Що відрізняє |
|---|---|---|---|---|---|
| 2026-12-05 | v11 neon | 10 | **806** | 999 | реальні архівні моменти легенд (Messi 123', Yamal 17, Vinícius 18), 29–32 с, неонові чипи |
| 2026-12-05 | v12 BallBlitz | 10 | 21 | 79 | odds/market-рамка, мультяшна графіка, емодзі в заголовку |
| 2026-12-07 | v13 DOT quiz | 10 | **132** | 839 | A/B/C quiz, великий текст, 57–58 с |
| 2026-12-07 | v10 | 25 | 26 | 92 | старий шаблон, перевантажений день |

INTERPRETATION: у межах дня стиль важить більше за тему. Перехід v12 → v11 дає ×38 медіани; v10 → v13 — ×5.

### 2.2 v13 по відео (усі 2026-12-07, усі quiz)

| ID | Перегляди | Зірка в заголовку | Заголовок |
|---|---|---|---|
| p05 | **839** | Vinícius | Vinicius: 90 days without a Madrid goal. Then he tied a legend |
| t04 | 255 | Olise | Olise: €300M can't buy him, Bayern say. His Ballon d'Or odds… |
| p04 | 248 | Wirtz | Wirtz scored or assisted 7 games in a row. Then Chelsea |
| p03 | 195 | Yamal | YAMAL IS OUT. HOW MANY UCL WINS HAS CITY OVER BARCA? |
| t01 | 153 | Man Utd | MAN UTD ON 8 POINTS AFTER 13 GAMES: HOW MANY WENT DOWN? |
| p02 | 110 | Salah | SALAH: 7 LEAGUE GOALS AT LIVERPOOL. HOW MANY IN TURKEY? |
| t05 | 78 | Haaland | Haaland's contract runs to 2034. Why is Pérez reportedly confident? |
| t03 | 47 | Fernandes | FERNANDES REPORTEDLY EXTENDED. WHEN IS HIS EXIT MORE LIKELY? |
| t02 | 25 | Alonso | ALONSO WAS 4/1 TO BE SACKED NEXT. THEN CAME LIVERPOOL. |
| t06 | 23 | Isak/Haaland | Isak 7, Haaland 12: who is second in the Golden Boot table? |

Патерни (INTERPRETATION):
- Перемогла **особиста драма зірки з числом і розв'язкою** («90 днів без голу → зрівнявся з легендою»). Найслабші — рамки «odds / table / contract / REPORTED» (t02, t03, t06): глядач не відчуває героя.
- Заголовок p05 має форму **«Ім'я: число + провал. Then + поворот»**. Повторюємо цю форму в v14.
- Sentence case у v13 (5 відео) мав медіану 248 проти 110 у CAPS — у цілому каналі CAPS сильніший (195 проти 59). Висновок: регістр не головний; головне — ім'я + число. HYPOTHESIS для v14: чергувати CAPS і Sentence case і виміряти.
- Тривалість: усі v13 — 57–58 с (біля ліміту). Канальна медіана для ≥ 55 с = 195, 30–45 с = 103. GAP: утримання (retention) зі Studio не зчитано — не знаємо, де глядачі йдуть.

### 2.3 Герої (≥ 2 відео, медіана переглядів)

Dembélé 1074 · Owen 738 · Mbappé 707 · Shevchenko 613 · **Messi 503 (n=10)** · Figo 492 · **Yamal 424 (n=6)** · **Ronaldo 228 (n=19, макс 1242)** · Real Madrid 200 · Liverpool 183 · Benzema 174 · Kane 99 · Arsenal 79 · Man Utd 58 · **Haaland 23 (n=3)**.
INTERPRETATION: Messi, Mbappé, Yamal, Ronaldo, Vinícius — ядро v14. Haaland у нас слабкий (але всі 3 його відео — у слабких форматах v12/v13 t05/t06): лишаємо лише як експеримент поза топ-10.

### 2.4 Звук (що робили і що не так)

FACT із story-файлів:
- v11 neon (найкращий день) мав синтезовану музику (bpm 96–128) і **по 3–4 SFX-чипи на відео**: `ding`, `goal`, `whistle`, `money` (монети) — `money` звучав на «трофей», «European Cup», «4-0». Тобто звук монет на трофеї — смислова помилка.
- v3 SFX-набір: `boing, coin, sparkle, marimba, pop` — мультяшні звуки, невідповідні серйозному футболу.
- v13: 1 SFX на відео (`card-ding` на reveal), решта — тиша; переходи без звукової ваги.
INTERPRETATION скарги власника «you use sound effects badly and inappropriately»: (а) звук не відповідав змісту (монети на трофеї, «goal» на табличці), (б) однакові звуки на кожному чипі, (в) мультяшні звуки, (г) у v13 — навпаки, переходи без звуку виглядають «німими». Правила виправлення — `design_system/SFX_LIBRARY.md §1`.

## 3. Бенчмарк конкурентів (98 Shorts, 34 канали, 2026-12-11)

Повні записи: `data/shorts.json`; канали: `data/channels.json`; патерни: `data/patterns.md`. Перегляди — публічні лічильники на дату збору. Формат визначено вручну (позначка `format_is_inferred`).

### 3.1 Медіани за форматом (з вибірки)

| Формат | Записів | Типова тривалість | Хто виграє | Приклад (переглядів) |
|---|---|---|---|---|
| highlight/skill | 13 | 6–17 с | офіційні канали з правами | [Real Madrid «CATCH HIM IF YOU CAN!»](https://www.youtube.com/shorts/LWX1qDazrx8) 5.86M |
| quiz/challenge | 17 | 45–177 с | Tifo, Overlap, GOAL | [GOAL · Kane knockout game](https://www.youtube.com/shorts/PYdxBlPGBz4) 2.37M; [Tifo «Who's on my head?»](https://www.youtube.com/shorts/TytJMOVYn7Q) 1.97M |
| show/appearance | 10 | 12–57 с | CBS Golazo, TNT | [Golazo «Why'd you have to do that…»](https://www.youtube.com/shorts/9V9NBkrnTHM) 3.04M; [TNT Angry Ginge × Rooney](https://www.youtube.com/shorts/mB4ZV5W6uqA) 563k |
| podcast clip | 8 | 32–95 с | The Overlap, Rio Ferdinand | [Overlap «R9 names the BEST team»](https://www.youtube.com/shorts/u2D5ygFkXM0) 1.56M |
| interview | 8 | 7–77 с | TNT, Golazo, Sky | [TNT «Mourinho's response on Mbappé»](https://www.youtube.com/shorts/8bH3oPVvWm4) 295k |
| brand/ad | 12 | 9–89 с | великі бренди | [FedEx × UCL](https://www.youtube.com/shorts/15gCyTHpckM) 1.58M; [Sports Direct «Unwrap Potential ft. Haaland»](https://www.youtube.com/shorts/58sE00i14ME) 142k |
| conflict | 7 | 7–137 с | ESPN FC, агрегатори | [Men in Blazers · Pochettino × протестувальник](https://www.youtube.com/shorts/JqiKio6Jpzk) 161k |
| news | 9 | 15–79 с | клуби, talkSPORT, Sky | [Sky «The moment Kane won the Ballon d'Or»](https://www.youtube.com/shorts/XGjby0y9T9A) 179k |
| personal story | 7 | 15–60 с | клуби (BTS) | [433 «Why is Pedri holding Lamine's phone?»](https://www.youtube.com/shorts/rK2ae5xuqdg) 624k |
| player business | 3 | 60–113 с | новинні (AP, BFM) | [BFM · Mbappé On Lightspray boots](https://www.youtube.com/shorts/j0oei6Y6-_M) 72k; [AP · Beckham sues for $41m](https://www.youtube.com/shorts/bM9592WFPH8) 37k |

### 3.2 Що переносимо в наш стиль (INTERPRETATION)

1. **Холодний старт без інтро**: у 20 із 49 Shorts із субтитрами мова починається ≤ 1 с. Ми вже стартуємо з claim — лишаємо, але перший кадр = найсильніший реальний момент.
2. **Питання в першу секунду** (Golazo, Tifo, Overlap): quiz-хук підтверджено ринком.
3. **Цитата як заголовок** для інтерв'ю/подкастів (`Nyoni: "My dad's a big Red"`), **вердикт першим реченням** (Rio Ferdinand).
4. **Серійний брендинг** (#UCLToday, «Who's on my head?»): v14 вводить серію `ABOUT FOOTBALL · QUIZ` (кікер на quiz-картці) і серійні рамки для подкаст-/інтерв'ю-відео.
5. **Конфлікт: показати зіткнення першим кадром** і підписати імена; агрегатори часто без джерел — ми виграємо джерелом і датою.
6. **Бренд-ролики: товар як момент, без «продажу»** (Pedri/adidas, Haaland/Sports Direct): для T09 (Mbappé × On) беремо мову продуктової реклами, але як історію.

### 3.3 Обмеження бенчмарку (GAP)

- Instagram Reels / Threads: публічні permalinks не знайдено (без логіну). Посилання на IG у дослідженні — лише 2 DOT-референси v13 (перевірені 2026-12-06 у v13) і посилання на профілі; **не перевірено** в цій задачі.
- Cut rate, стиль вшитих субтитрів, SFX не читаються з метаданих — для 10 референсів топ-10 їх треба переглянути покадрово в браузері перед збиранням (крок `MONTAGE_ARCHITECTURE.md §4`). Описи ефектів у сценаріях — план для перевірки, позначений як «інтерпретація за метаданими/жанром».
- Назви музики в метаданих YouTube-Shorts конкурентів порожні; трендові звуки — лише загальні списки IG (див. `design_system/MUSIC.md`).
- Retention/CTR/джерела трафіку зі Studio не зчитано.
