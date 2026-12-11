# v15 DEDUP CHECK — що вже використано і чому 10 сценаріїв v15 нові

Згенеровано `v15/_tools/build_dedup.py` 2026-12-11. Джерела: `_github/videou/catalog/performance.csv` (122 live), `catalog/youtube_published.csv` (+2 відсутні в performance), `UNPUBLISHED_INVENTORY.md` (161 англ. назв), сценарії v13/v14 (21), інші story/publish-файли v2–v12 (23 назв), повнотекстовий скан 2600 текстових файлів v1–v14 (без research/news/audit/media/qa-транскриптів).

Машинна перевірка заголовків (Jaccard токенів ≥ 0.5 = помилка, ≥ 0.34 = попередження) і заборонених кутів — у `v15/_tools/check_stories.py`; результат прогону 2026-12-11: **0 помилок, 0 попереджень**.

## 1. Відомі дублі, яких уникаємо (з брифу)

| Кут | Де вже є | Як v15 уникає |
|---|---|---|
| Вінісіус після Пушкаша | VWyiCc129zY (v13 p05), v14 t14_02 | Вінісіус у v15 відсутній; regex `puskás` у валідаторі |
| Роналду, N голів до 1 000 | v1 (985), v12 (12 from 1,000), v14 t14_03, v10 (goal 900) | v15_09 — Роналду лише через правило 16 легіонерів; regex `1,000/thousand goals` |
| Мбаппе Golden Shoe | v11 neon (707 переглядів) | v15_08 — реакція на програш Золотого м'яча (28 очок), не Golden Shoe |
| Арсенал і пенальті | v7, v9, v10 (серія пенальті) | v15_05 — рішення KMI-панелі про руку Дьокереша; regex на Arsenal+penalty в одному реченні |
| Усі 10 тем v14 (відхилено власником) | v14/stories t14_01–t14_10 | жодна тема v14 не повторена (Arsenal 2-4 Madrid лише 1 рядок контексту у v15_08) |

## 2. Використані герої (published, поле `star` у performance.csv)

other ×36, Ronaldo ×19, Messi ×10, Yamal ×6, Man(chester)? (Utd ×5, Arsenal ×5, Liverpool ×4, Benzema ×4, Mbapp ×3, Shevchenko ×3, Kane ×3, Real Madrid ×3, Haaland ×3, Dembele ×2, Owen ×2, Figo ×2, Kaka ×2, Modric ×1, Vinicius ×1, Barcelona ×1, Olise ×1, Wirtz ×1, Ronaldinho ×1, Salah ×1, PSG ×1, Bellingham ×1, Raphinha ×1

## 3. Карта кутів v15 ↔ архів (повнотекстовий скан v1–v14)

| v15 | Проба (regex) | Збігів у файлах v1–v14 | Приклади файлів | Висновок |
|---|---|---:|---|---|
| v15_01 | `Betis` | 4 | `v2/timing/023.json`, `v7/bak_el/timing/023.json`, `v7/bak_el/asr/023.json` | новий матч і герой |
|  | `Ezzalzouli` | 0 | — |  |
|  | `\bAntony\b` | 0 | — |  |
|  | `\b6-5\b|six-five` | 5 | `v9/publish/SPEC.md`, `v13/stories/t06.json`, `v13/stories/t02.json` |  |
| v15_02 | `Slavia` | 0 | — | новий матч |
|  | `Kompany` | 0 | — |  |
|  | `Jur[aá]sek` | 0 | — |  |
|  | `40[- ]game home|forty home` | 0 | — |  |
| v15_03 | `Raphinha[^.\n]{0,60}100|100[^.\n]{0,40}Raphinha|hundred Barcelona goals` | 12 | `v2/out/040_meta.json`, `v2/out/verify_prev_1123.json`, `v2/out/verify.json` | Рафінья раніше лише як хет-трик/ринок (v12); 100 голів/Флік — новий |
|  | `Flick` | 92 | `v2/remotion/DSL.md`, `v6/packs/F02/FACTCHECK.md`, `v9/plan.json` |  |
| v15_04 | `\bchess\b` | 0 | — | бізнес Голанда новий |
|  | `Pillage` | 0 | — |  |
|  | `Haaland[^.\n]{0,80}(Forbes|business|invest)` | 0 | — |  |
| v15_05 | `Gy[oö]keres` | 20 | `v10/STATE.md`, `v10/editorial/TREATMENTS.md`, `v10/production/168/gyokeres-39/metadata.txt` | KMI-панель нова |
|  | `Key Match Incidents|\bKMI\b` | 0 | — |  |
|  | `Timber` | 1 | `v10/production/105/scout/SOURCE-SCOUT.md` |  |
|  | `Maresca` | 2 | `v2/content/100.json`, `v2/timing/100.json` |  |
| v15_06 | `Porto[^.\n]{0,60}(Anfield|England)|first (ever )?win in England` | 0 | — | Porto-Anfield новий; Wirtz раніше як серія 7 матчів |
|  | `Borja Sainz|\bSainz\b` | 0 | — |  |
|  | `Iraola` | 16 | `v2/out/089_meta.json`, `v2/out/verify_prev_1123.json`, `v2/out/verify.json` |  |
| v15_07 | `Lord Coe|Sebastian Coe` | 2 | `v14/TOP10_SCENARIOS.md`, `v14/stories/t14_10.json` | стадіон/Коу новий |
|  | `100,000[- ]seat|hundred thousand seats` | 0 | — |  |
|  | `regeneration` | 0 | — |  |
| v15_08 | `28 points|twenty-eight points|1055|1,055` | 24 | `v2/out/029_meta.json`, `v2/content/019.json`, `v2/content/029.json` | 28 очок/реакція нова |
|  | `Kane deserved` | 0 | — |  |
| v15_09 | `foreign[- ]player limit|sixteen foreign|16 foreign` | 0 | — | правило легіонерів нове |
|  | `King's Cup` | 2 | `v9/story/010.json`, `v9/src/010.json` |  |
| v15_10 | `Luis Enrique` | 3 | `v2/content/057.json`, `v10/production/137/psg-first-ucl/SOURCE-REVIEW.md`, `v10/production/057/hakimi-caf-2025/SOURCES.md` | матч і цитата нові |
|  | `Pacho` | 0 | — |  |
|  | `Goretzka` | 0 | — |  |
|  | `worst match` | 0 | — |  |

INTERPRETATION: ненульові збіги для загальних імен (Flick, Timber, Antony, Kompany) — це згадки в інших контекстах (див. приклади); перевірено вручну, що жоден файл не має того самого події/кута.

## 4. Опубліковані Shorts (124)

| Дата | Видання | Перегляди | Зірка | Заголовок |
|---|---|---:|---|---|
| 2026-11-23 | v1 cut-edit | 1242 | Ronaldo | RONALDO: 985 GOALS, 15 FROM 1,000. NO MAN HAS EVER REACHED IT |
| 2026-11-23 | v1 cut-edit | 1029 | Shevchenko | A VHS TAPE SOLD MILAN ON SHEVCHENKO. PRICE: ABOUT $24 MILLION |
| 2026-11-23 | v1 cut-edit | 613 | Shevchenko | SHEVCHENKO: UKRAINE IS IN "EXACTLY THE DIVISION IT DESERVES" |
| 2026-11-23 | v1 cut-edit | 57 | Kaka | KAKA COST A REPORTED €67M AT REAL MADRID. 29 GOALS IN 120 GAMES |
| 2026-11-23 | v1 cut-edit | 36 | Kaka | KAKA CRIED ON THE SAN SIRO PITCH. THEN MILAN BEAT INTER 3-1 |
| 2026-11-23 | v1 cut-edit | 28 | Benzema | BENZEMA'S AL HILAL REPLACEMENT WAS ANNOUNCED THE DAY BEFORE HE LEFT |
| 2026-11-23 | v1 cut-edit | 25 | other | 690 WORLD CUP MINUTES, NOT ONE CARD. THEN CAME THE COACHING CV |
| 2026-11-23 | v1 cut-edit | 16 | other | CANNAVARO'S UZBEKISTAN BLEW A 2-0 LEAD IN 9 MINUTES. HIS DREAM? ITALY |
| 2026-11-23 | v1 cut-edit | 14 | Ronaldo | RONALDO'S GOAL OR AN OWN GOAL? THE LEAGUE AND OPTA DISAGREE |
| 2026-11-24 | v4 | 1531 | Dembele | DEMBELE WON THE BALLON D'OR, NOW SEVENTH? 😳 |
| 2026-11-24 | v4 | 1231 | Messi | WILL MESSI TAKE THE ARGENTINA STAFF JOB? 🧢 |
| 2026-11-24 | v4 | 1081 | Owen | OWEN TIPPED UNITED TOP FOUR. NOW RELEGATION ZONE? 😬 |
| 2026-11-24 | v4 | 990 | Kane | CROATIA LOST 7-0. MODRIC GIFTED KANE 🎁 |
| 2026-11-24 | v4 | 898 | Modric | MODRIC, 41, STILL WON'T RETIRE. 208 CAPS 😅 |
| 2026-11-24 | v4 | 785 | Figo | FIGO CALLED A 2-2 CLASICO. MADRID WON 2-1 😬 |
| 2026-11-24 | v4 | 616 | Dembele | DEMBELE COST 105M, SOLD FOR 50.4M. WORTH IT? 🤔 |
| 2026-11-24 | v4 | 396 | Owen | OWEN WON BALLON D'OR. NOW HE JUDGES ISAK? 🤔 |
| 2026-11-24 | v4 | 200 | Figo | FIGO FOR FIFA PRESIDENT? NOT ON THE LIST 🗳️ |
| 2026-11-24 | v4 | 9 | Messi | IS MESSI THE ONLY ONE FIXING MIAMI? 😬 |
| 2026-11-26 | v7 | 985 | Man(chester)? (Utd | UNITED CONSIDERED HURZELER. BRIGHTON ARE SECOND NOW? 😏 |
| 2026-11-26 | v7 | 961 | Benzema | BENZEMA WON BY 356 POINTS, NOW STUCK IN SAUDI? 😳 |
| 2026-11-26 | v7 | 811 | Arsenal | A 19-YEAR-OLD WHO NEVER PRACTISED PENALTIES KNOCKED OUT ARSENAL 😳 |
| 2026-11-26 | v7 | 572 | other | MULLER CALLS MLS CARELESS. HE PLAYS THERE. BRAVE? 😅 |
| 2026-11-26 | v7 | 469 | other | WEST HAM 3-0 DOWN, PARKER'S FIRST GAME ENDS 3-3 AT CARDIFF 😳 |
| 2026-11-26 | v7 | 375 | Yamal | ESPN RANKS YAMAL FIRST, KANE ONLY FIFTH, NO DORTMUND? 😳 |
| 2026-11-26 | v7 | 351 | other | BILLY SHARP RETIRED AFTER A HAT-TRICK, BACK IN 3 WEEKS? 😳 |
| 2026-11-26 | v7 | 341 | Ronaldo | RONALDO SCORED 8 AT THE 2002 WORLD CUP, THEN THAT HAIRCUT? 😬 |
| 2026-11-26 | v7 | 297 | other | TZOLIS CAPTAINED HIMSELF. ARTETA JUST BANNED IT? 😳 |
| 2026-11-26 | v7 | 244 | other | NEDVED KEEPS FAITH: ZERO POINTS, 14 GOALS AGAINST? 😳 |
| 2026-11-27 | v9 cartoon short | 228 | Ronaldo | Ronaldo R9 said sorry. Not for a miss... 💇 |
| 2026-11-27 | v9 cartoon short | 136 | Benzema | Benzema called himself F1. So why the pit lane? 🏎️ |
| 2026-11-27 | v9 cartoon short | 135 | Arsenal | Arsenal OUT: his winning penalty came with no practice 😳 |
| 2026-11-27 | v9 cartoon short | 103 | Liverpool | Liverpool led TWICE in Istanbul. Still lost 😬 |
| 2026-11-27 | v9 cartoon short | 99 | Kane | Ballon d'Or winner Kane only FIFTH on ESPN's list? 🤔 |
| 2026-11-27 | v9 cartoon short | 59 | other | Müller: MLS can be careless at the back. He's staying 👀 |
| 2026-11-27 | v9 cartoon short | 58 | Man(chester)? (Utd | Man Utd reportedly eyed Hurzeler. Brighton still have him 👀 |
| 2026-11-27 | v9 cartoon short | 58 | other | His followers got a vote on this footballer's decisions 🌍 |
| 2026-11-27 | v9 cartoon short | 53 | other | 57 places apart, and the part-timers won 2-0 😳 |
| 2026-11-27 | v9 cartoon short | 28 | other | Chile to Hull, no lifts. He even SWAM the Channel 🌊 |
| 2026-11-29 | v9 full | 263 | Liverpool | Two leads in Istanbul, and Liverpool still went home beaten 😬 |
| 2026-11-29 | v9 full | 98 | other | Scott Parker's first game as boss: from 3-0 down to 3-3 🤯 |
| 2026-11-29 | v9 full | 63 | other | Zero points from six, and the boss still backs Denia 🤔 |
| 2026-11-29 | v9 full | 59 | other | Seventh-tier Wimborne knock Crawley out, then Bradford City await 🏆 |
| 2026-11-29 | v9 full | 50 | Man(chester)? (Utd | Man Utd reportedly eyed Hurzeler. Brighton will fight to keep him ⚽ |
| 2026-11-29 | v9 full | 49 | Kane | ESPN's November top ten: Kane is the Ballon d'Or winner, yet fifth 🤔 |
| 2026-11-29 | v9 full | 40 | other | Arteta bans self-picks after Tzolis backed himself in FPL 🚫 |
| 2026-11-29 | v9 full | 32 | other | Three weeks of retirement, then Billy Sharp laced up again 🥾 |
| 2026-11-29 | v9 full | 26 | other | Müller calls MLS careless at the back, yet he's staying 👀 |
| 2026-11-29 | v9 full | 2 | other | Walked from Chile to Hull in 28 years, no ferry allowed 🚶 |
| 2026-12-01 | v10 | 1022 | Ronaldo | RONALDO HELD UP A 2021 SHIRT. HE LEFT MADRID IN 2018. |
| 2026-12-01 | v10 | 542 | Messi | MESSI’S PINK BALL. MIAMI’S FIRST MLS CUP. |
| 2026-12-01 | v10 | 387 | Barcelona | BARÇA’S 17-YEAR-OLD STAR TURNED UP AT A SCHOOL FINAL |
| 2026-12-01 | v10 | 237 | Ronaldo | RONALDO R9 APOLOGISED FOR A HAIRCUT, NOT A MISS 💇 |
| 2026-12-01 | v10 | 213 | Benzema | BENZEMA CALLED HIMSELF FORMULA ONE. THEN CAME SAUDI ARABIA |
| 2026-12-01 | v10 | 200 | Real Madrid | FIRST VAR. GOAL GONE. AJAX VS REAL MADRID. |
| 2026-12-01 | v10 | 119 | Ronaldinho | RONALDINHO MEANT TO SHOOT. HE AIMED AT THE OTHER SIDE. |
| 2026-12-01 | v10 | 61 | other | TWO JAPAN SUBS. EIGHT MINUTES FROM LEVEL TO AHEAD. |
| 2026-12-02 | v10 | 1598 | Yamal | YAMAL WAS 18. HE ALREADY HAD TWO LAUREUS AWARDS. |
| 2026-12-02 | v10 | 1127 | Ronaldo | RONALDO WON TWO HONOURS IN SEVEN DAYS. HE STILL WANTED THE WORLD CUP. |
| 2026-12-02 | v10 | 1111 | Messi | MESSI BECAME MLS’S FIRST BACK-TO-BACK MVP |
| 2026-12-02 | v10 | 1081 | Mbapp | MBAPPÉ WAS 19. THEN PARIS ERUPTED. |
| 2026-12-02 | v10 | 1059 | other | PAU CUBARSÍ WON GOLDEN BOY WITH 475 OUT OF 500 POINTS |
| 2026-12-02 | v10 | 998 | Liverpool | TWO LIVERPOOL PLAYERS SCORED. THE DERBY FINISHED 1–1. |
| 2026-12-02 | v10 | 815 | Messi | BEIJING PACKED THE STADIUM. MESSI SCORED INSIDE TWO MINUTES |
| 2026-12-02 | v10 | 464 | Messi | MESSI’S GUARANTEED PAY BEATS 25 ENTIRE MLS ROSTERS. |
| 2026-12-02 | v10 | 290 | other | SOSA’S DAD SAID HE’D SCORE. THEN HE WON THE FINAL |
| 2026-12-02 | v10 | 284 | other | COLE PALMER SCORED TWICE IN EIGHT MINUTES. TRUMP STAYED FOR THE TROPHY LIFT. |
| 2026-12-05 | v11 neon | 999 | Messi | THE 123RD-MINUTE SAVE THAT KEPT MESSI’S WORLD CUP ALIVE |
| 2026-12-05 | v11 neon | 961 | Ronaldo | RONALDO NAZÁRIO WELCOMED VINÍCIUS AT 18. FOUR SEASONS LATER HE WON MADRID THE FINAL. |
| 2026-12-05 | v11 neon | 932 | Yamal | YAMAL TURNED 17. THE NEXT DAY HE WON THE EUROS. |
| 2026-12-05 | v11 neon | 881 | Ronaldo | RONALDO CAME ON AT 83′. HE GOT THE BIGGEST CHEER. |
| 2026-12-05 | v11 neon | 832 | Ronaldo | MÜLLER SCORED THREE. RONALDO’S PORTUGAL LOST 4–0. |
| 2026-12-05 | v11 neon | 780 | Real Madrid | 92:48. SERGIO RAMOS BOUGHT REAL MADRID ANOTHER HALF-HOUR. |
| 2026-12-05 | v11 neon | 707 | Mbapp | 39 GOALS. WHY DID MBAPPÉ WIN THE GOLDEN SHOE WITH 31? |
| 2026-12-05 | v11 neon | 474 | Yamal | WHY BARCELONA GAVE YAMAL AND AITANA A SECOND UNIFORM |
| 2026-12-05 | v11 neon | 416 | Ronaldo | RONALDO WENT OFF AT 25′. ÉDER WON IT AT 109′. 🏆 #SHORTS |
| 2026-12-05 | v11 neon | 351 | Messi | MESSI PLAYED ZERO MINUTES. THE ORGANISER OFFERED 50% BACK. |
| 2026-12-05 | v12 BallBlitz | 79 | Arsenal | ARSENAL V REAL MADRID: OPTA RATES ARSENAL HIGHER. KALSHI DISAGREES ⚔️ |
| 2026-12-05 | v12 BallBlitz | 55 | Yamal | THE MARKET HAS YAMAL 4 POINTS BEHIND MBAPPÉ 👀 |
| 2026-12-05 | v12 BallBlitz | 44 | other | THE BALLON D'OR WINNER IS OUT FOR MONTHS 😨 |
| 2026-12-05 | v12 BallBlitz | 34 | Ronaldo | RONALDO IS 12 GOALS FROM 1,000. LAST SEASON? 🐐 |
| 2026-12-05 | v12 BallBlitz | 31 | Bellingham | BELLINGHAM RED CARD: DIVE OR NOT? MOURINHO BACKS HIM 😳 |
| 2026-12-05 | v12 BallBlitz | 11 | Arsenal | BET365: ARSENAL 75% TO WIN THE LEAGUE. THEN 4 DRAWS IN A ROW 😬 |
| 2026-12-05 | v12 BallBlitz | 9 | Haaland | HAALAND'S 100TH ETIHAD GOAL. IS CITY'S SLUMP OVER? 🔥 |
| 2026-12-05 | v12 BallBlitz | 8 | Mbapp | MBAPPÉ HAS SCORED IN 7 STRAIGHT CHAMPIONS LEAGUE GAMES ⚡ |
| 2026-12-05 | v12 BallBlitz | 7 | Messi | MESSI SCORED 26 AND STILL GOT SWEPT OUT 😳 |
| 2026-12-05 | v12 BallBlitz | 4 | Raphinha | RAPHINHA SCORED A HAT-TRICK. WHERE IS HE IN THE BALLON D'OR MARKET? 🤔 |
| 2026-12-07 | v13 DOT quiz | 839 | Vinicius | Vinicius: 90 days without a Madrid goal. Then he tied a legend |
| 2026-12-07 | v13 DOT quiz | 255 | Olise | Olise: €300M can't buy him, Bayern say. His Ballon d'Or odds? |
| 2026-12-07 | v13 DOT quiz | 248 | Wirtz | Wirtz scored or assisted 7 games in a row. Then Chelsea |
| 2026-12-07 | v13 DOT quiz | 195 | Yamal | YAMAL IS OUT. HOW MANY UCL WINS HAS CITY OVER BARCA? |
| 2026-12-07 | v13 DOT quiz | 153 | Man(chester)? (Utd | MAN UTD ON 8 POINTS AFTER 13 GAMES: HOW MANY WENT DOWN? |
| 2026-12-07 | v13 DOT quiz | 110 | Salah | SALAH: 7 LEAGUE GOALS AT LIVERPOOL. HOW MANY IN TURKEY? |
| 2026-12-07 | v10 | 92 | PSG | THE 19-YEAR-OLD BEHIND PSG’S RECORD 5–0 FINAL |
| 2026-12-07 | v13 DOT quiz | 78 | Haaland | Haaland's contract runs to 2034. Why is Pérez reportedly confident? |
| 2026-12-07 | v10 | 62 | Shevchenko | SHEVCHENKO PUT HIS BALLON D’OR ON A TRAIN. IT WENT 5,454 KM. |
| 2026-12-07 | v10 | 59 | other | HAKIMI ARRIVED ON A KNEE SCOOTER. HE WON WITH 533 POINTS. |
| 2026-12-07 | v10 | 58 | Ronaldo | RONALDO SCORED ZERO AT EURO 2024. THEN HE HIT GOAL 900. |
| 2026-12-07 | v10 | 50 | other | OCHOA MADE HIS FIRST WORLD CUP SQUAD BEFORE MORA WAS BORN |
| 2026-12-07 | v13 DOT quiz | 47 | other | FERNANDES REPORTEDLY EXTENDED. WHEN IS HIS EXIT MORE LIKELY? |
| 2026-12-07 | v10 | 45 | Arsenal | ARSENAL LOST ON PENALTIES. THE NEXT DAY, NORTH LONDON TURNED RED. |
| 2026-12-07 | v10 | 38 | other | GOODISON HAD 133 YEARS. NDIAYE HAD ONE HALF. |
| 2026-12-07 | v10 | 34 | other | SON CAME ON AT 61′. BY 81′, HE’D CHANGED HIS MLS DEBUT. |
| 2026-12-07 | v10 | 31 | other | MOURINHO LEFT BENFICA AFTER 11 GAMES. HE CAME BACK 25 YEARS LATER. |
| 2026-12-07 | v10 | 29 | other | RAÚL JIMÉNEZ’S FIRST WORLD CUP GOAL WAS FOR HIS DAD |
| 2026-12-07 | v10 | 28 | Ronaldo | RONALDO SCORED. JUVENTUS FANS APPLAUDED. |
| 2026-12-07 | v10 | 27 | Ronaldo | RONALDO HIT 100 FOR ONE CLUB. PSG HAD SCORED FIRST. |
| 2026-12-07 | v10 | 26 | other | 3–3 ON AGGREGATE. WHY DID MEXICO GO THROUGH? |
| 2026-12-07 | v13 DOT quiz | 25 | Liverpool | ALONSO WAS 4/1 TO BE SACKED NEXT. THEN CAME LIVERPOOL. |
| 2026-12-07 | v13 DOT quiz | 23 | Haaland | Isak 7, Haaland 12: who is second in the Golden Boot table? |
| 2026-12-07 | v10 | 17 | Messi | IRAN NEARLY HELD MESSI. THEN CAME 90+1′. |
| 2026-12-07 | v10 | 17 | other | CHAMPIONS LEAGUE CLUBS WANTED MBEUMO. HE PICKED 15TH. |
| 2026-12-07 | v10 | 17 | Man(chester)? (Utd | MAN UNITED SOLD HIM. HE SCORED NAPOLI’S TITLE-WINNER. |
| 2026-12-07 | v10 | 11 | other | NAPLES CALLED HIM CIRO. THEN THE CITY MADE IT OFFICIAL. |
| 2026-12-07 | v10 | 11 | other | OVALLE SCORED FROM 34.4 METRES. TWO TICKETS, ONE GAME. #SHORTS |
| 2026-12-07 | v10 | 10 | Real Madrid | CR7 ARRIVED AT REAL MADRID IN A NO. 9 SHIRT. |
| 2026-12-07 | v10 | 10 | Ronaldo | RONALDO SCORED HIS 100TH GOAL TWICE IN SIX DAYS. |
| 2026-12-07 | v10 | 7 | other | INTER WON THEIR SECOND STAR IN AC MILAN’S HOME DERBY |
| 2026-12-07 | v10 | 7 | Ronaldo | RONALDO LEFT THE WHITE HOUSE WITH A GOLD-COLOURED KEY. |
| 2026-12-07 | v10 | 7 | other | THEIR FIRST BOCA GAME. THE END OF AN 18-YEAR WAIT |
| 2026-12-07 | v10 | 6 | Ronaldo | RONALDO HAD ONE LAST CROSS. VARELA SCORED AT 90+5′. |
| 2026-12-07 | v10 | 5 | Ronaldo | JUANFRAN HIT THE POST. RONALDO GOT THE LAST KICK. |
| 2026-12-01 | v10 | — | — | RONALDO ALMOST QUIT PORTUGAL. HIS NEXT CAP BROKE A RECORD. |
| 2026-12-01 | v10 | — | — | MESSI VS YAMAL? FERRAN WON THE FINAL. |

## 5. Неопубліковані кандидати (`UNPUBLISHED_INVENTORY.md`, 161 назв)

- 10 YEARS OF MESSI OR RONALDO. THEN MODRIĆ WON.
- 39 GOALS. WHY DID MBAPPÉ WIN THE GOLDEN SHOE WITH 31?
- 50,000 CAME TO SEE HAZARD. HE PLAYED 76 GAMES FOR MADRID.
- 690 WORLD CUP MINUTES, NOT ONE CARD. THEN CAME THE COACHING CV
- 9 SECONDS LEFT. GEOFF HURST MADE WORLD CUP HISTORY.
- 92:48. SERGIO RAMOS BOUGHT REAL MADRID ANOTHER HALF-HOUR.
- A 19-YEAR-OLD WHO NEVER PRACTISED PENALTIES KNOCKED OUT ARSENAL 😳
- A DRONE FILMED UNITED'S FIRST POCHETTINO SESSION. 8 MILLION VIEWS.
- A MILLION VIEWS FOR ONE PHOTO: IRAOLA AT A KIDS' GRASSROOTS MATCH
- A RED CARD ALMOST RUINED ALI KRIEGER’S LAST MATCH
- A VHS TAPE SOLD MILAN ON SHEVCHENKO. PRICE: ABOUT $24 MILLION
- ABOUT 300 FANS, A WHATSAPP GROUP, SIX CONFEDERATIONS: THIS WINGER'S CV IS WILD
- ALLEGRI SENT OFF, BANNED, THEN JOKES IT COULD BE FOUR MATCHES
- AMORIM SAID SPORTING WERE FAILING. THEN THEY HIT 90 POINTS.
- ARENA TORCHES US SOCCER AFTER POCHETTINO'S EXIT FOR MAN UNITED
- ARGENTINA WANT MESSI BACK. JUST NOT ON THE PITCH.
- ARSENAL PAID A REPORTED £75M. ARTETA STILL WANTS MORE FROM BRUNO
- ARSENAL’S INVINCIBLES HAD AN 18-YEAR-OLD CHAMPION.
- AT 90 MINUTES CITY WERE LOSING. AT 93:20 THEY WERE CHAMPIONS.
- BALE STARTED ON THE BENCH. HE SCORED TWICE IN THE FINAL.
- BARBOZA PLAYED IN ALL SIX CONFEDERATIONS, NOW 300 FANS VOTE? 😳
- BARCELONA AND REAL MADRID AGREE ON ONE THING: THIS 19-YEAR-OLD
- BARCELONA WANT BAYERN'S TAH. BAYERN REPORTEDLY WANT TO KEEP HIM
- BARCELONA WANT €55M FOR THE FORMER CAPTAIN THEY COULD NOT FIND MINUTES FOR
- BAYERN REPORTEDLY OFFERED €70M AND STILL HAVE NO LEFT WINGER
- BENZEMA WON BY 356 POINTS, NOW STUCK IN SAUDI? 😳
- BENZEMA'S AL HILAL REPLACEMENT WAS ANNOUNCED THE DAY BEFORE HE LEFT
- BEST PLAYER IN EUROPE, MISSING THE BIGGEST GAME: THE NEDVĚD STORY
- BILBAO WAITED 40 YEARS TO PUT THE COPA DEL REY ON A BOAT
- BILLY SHARP RETIRED AFTER A HAT-TRICK, BACK IN 3 WEEKS? 😳
- BRAZIL'S CAPTAIN AND COACH BOTH SEE RED, THEN LOSE 3-2 TO JAPAN
- BRIGHTON JUMP ABOVE MAN CITY AFTER BRENTFORD'S 8-MINUTE COLLAPSE
- BRISTOL CITY FANS CHANT FOR MANAGER'S SACKING AS NORWICH WIN 5-0
- CANNAVARO'S UZBEKISTAN BLEW A 2-0 LEAD IN 9 MINUTES. HIS DREAM? ITALY
- CARLI LLOYD SCORED THREE BY 16 MINUTES. THEN OBAMA BROUGHT UP HER ‘NEW JOB’.
- CAROLE COSTA HAD ONE PENALTY TO SEND PORTUGAL TO ITS FIRST WOMEN’S WORLD CUP
- CF MONTREAL ARE FOR SALE AFTER 34 YEARS, AND THERE IS NO PRICE YET
- COMO HAD 57% OF THE BALL AND STILL LOST TO INTER
- COMO SCORED NINE AWAY FROM HOME IN THE CHAMPIONS LEAGUE. NINE!
- CROATIA LOST 7-0 TO ENGLAND. MODRIC STILL GAVE HARRY KANE A GIFT.
- CROATIA LOST THE FINAL. HALF A MILLION STILL TURNED UP.
- DE BRUYNE: PSV SAY NO, NAPOLI SAY NO, ALLEGRI REPORTEDLY SAYS NO
- DONNARUMMA SAVED THE LAST PENALTY. THEN HE REALISED THEY'D WON.
- ESPN'S NO.3 PLAYER IN THE WORLD? REAL MADRID REPORTEDLY STILL WANT HIM
- FIFA COUNTED 16 TIM HOWARD SAVES. THEN OBAMA CALLED.
- FIGO CALLED A 2-2 CLASICO. REAL MADRID WON 2-1.
- FIGO FOR FIFA PRESIDENT? FIFA'S FINAL LIST SAYS NO
- FIRST DEFENDER TO WIN THE GOLDEN BOY SINCE 2018, AND HE'S 19
- FIVE SUB APPEARANCES, €40M TALK, AND BARCELONA STILL SAY NO TO BALDE
- FRANK'S NEW PALACE JOB COMES WITH AN OLD ARSENAL CUP PROBLEM
- FROM BALLON D'OR TO 140 HORSES: OWEN SAYS ISAK IS 'A YARD OFF'
- GABIGOL NEEDED THREE MINUTES TO END FLAMENGO’S 38-YEAR WAIT
- GERMANY NEEDED FIVE GOALS. KLOPP'S SIDE SCORED FIVE.
- GREALISH DROPPED BY EVERTON, THEN SAYS SORRY ON INSTAGRAM
- GRIEZMANN’S DOUBLE ENDED A 58-YEAR WAIT | EURO 2016
- GÖTZE NEEDED TWO TOUCHES TO WIN THE WORLD CUP.
- HAALAND SCORES THE WINNER AND STILL TELLS CITY TO STEP UP
- HAKIMI: THREE GOALS, TWO ASSISTS, AND HE IS A DEFENDER
- HAMPTON SAVED TWO. SHE DIDN’T KNOW KELLY COULD WIN IT
- HARRY GREGG RETURNED TO UNITED’S GOAL 13 DAYS AFTER MUNICH
- HE LEFT BENFICA AT 22. HE CAME BACK A WORLD CHAMPION.
- HE WALKED FROM CHILE TO HULL FOR 28 YEARS. NO BUSES, NO TRAINS, NO LIFTS
- HULK WON TWO TROPHIES. HE TOPPED BOTH SCORING CHARTS.
- INIESTA WON THE WORLD CUP. THEN HE SHOWED ONE NAME.
- JUVE'S OWN FANS JEERED THEM, THEN THEY BEAT 10-MAN NAPOLI 2-0
- KAKA COST A REPORTED €67M AT REAL MADRID. 29 GOALS IN 120 GAMES
- KAKA CRIED ON THE SAN SIRO PITCH. THEN MILAN BEAT INTER 3-1
- KANE WANTS THE BALLON D'OR IN BAYERN'S MUSEUM. THEN HIT THE CROSSBAR
- KIKA SCORED AT A WORLD CUP YOUNGER THAN RONALDO.
- KLOPP LOST SIX FINALS IN A ROW. THEN CAME A PENALTY.
- KLOPP SAYS FIFA IS WORSE THAN IN BLATTER'S DAY, HOPES INFANTINO IS REPLACED
- KLOSE BROKE RONALDO’S RECORD IN BRAZIL. THEN CAME 7–1.
- KROOS SET UP THE CHAMPIONS LEAGUE WINNER IN HIS LAST MADRID MATCH.
- LANDON DONOVAN WAS INCHES FROM GOAL 58.
- LIVERPOOL LED TWICE IN ISTANBUL. THEN THE PERFECT START WAS OVER
- LOST 0-2, STILL PROMOTED: RONALDO'S CLUB IS HEADING TO SERIE B
- MADRID BEAT COURTOIS IN A FINAL. THEN THEY HANDED HIM THE GLOVES.
- MAN CITY: SEVEN WINS IN A ROW, THEN THREE LEAGUE DEFEATS IN A ROW
- MARTA WENT TO HER SIXTH WORLD CUP. BRAZIL WON THE RIGHT TO HOST THE NEXT ONE.
- MBAPPE WAS OFFSIDE SEVEN TIMES AND STILL WON EL CLASICO
- MESSI PLAYED ZERO MINUTES. THE ORGANISER OFFERED 50% BACK.
- MILAN HAD AN EXTRA MAN AND STILL LOST 2-0 AT SAN SIRO
- MISSED DORTMUND TRAINING, 105M FEE, WORLD CUP HAT-TRICK BY MINUTE 32
- MODRIC, 41, IS LEVEL WITH MESSI ON 208 CAPS. RETIREMENT? NO.
- MOURINHO CLAIMS RODRI HESITATED, SO MADRID WALKED AWAY
- Mudryk dump truck (pilot small)
- Mudryk speed (pilot small)
- MÜLLER SCORED THREE. RONALDO’S PORTUGAL LOST 4–0.
- NEDVED KEEPS FAITH: ZERO POINTS, 14 GOALS AGAINST? 😳
- NEWCASTLE LED FOR THREE MINUTES. NOW THE PRESSURE GROWS ON JAISSLE!
- NEWCASTLE WAITED 70 YEARS FOR THIS BUS
- NEYMAR TURNED A $15,000 POKER BUY-IN INTO A $24,000 PAYOUT
- NO SHOT ON TARGET, A POLITE TRICKLE OF A GOAL. NEWCASTLE BOOED.
- OLD CLUB, NEW COLOURS: GUIMARAES WALKS BACK INTO ST JAMES' PARK
- ONE OSIMHEN GOAL. NAPOLI’S 33-YEAR WAIT WAS OVER.
- ONE POINT FROM THREE GAMES. THEN HEARTS WENT TO THUN AND LOST 3-1
- OWEN PICKED MAN UTD FOR THE TOP FOUR. THEN CAME THE RELEGATION ZONE.
- PALACE SACK SAGE AFTER FIVE MONTHS, ABOUT AN HOUR AFTER UNITED SACK CARRICK
- PART-TIMERS, 57 PLACES BELOW, KNOCK CRAWLEY OUT OF THE FA CUP
- PELÉ PLAYED FOOTBALL IN A SUIT AT THE WHITE HOUSE
- PEP LEFT NASRI OUT. THEN HE ASKED HIM TO STAY.
- RAPINOE GETS IN FIRST TIME. BECKHAM TAKES THE SIDE DOOR
- RAPINOE MISSED A WORLD CUP QUALIFIER. WHERE WAS SHE?
- REAL MADRID LINED UP 22 TROPHIES FOR ONE GOODBYE.
- REAL MADRID WON EUROPE. THEN THEY DRESSED A STATUE.
- RODRYGO SCORED WITH BOTH FEET AND HIS HEAD. HE WAS 18.
- RONALDINHO, 46, PLAYS 45 MINUTES IN SERIE C: 2,000 SHIRTS SOLD IN 48 HOURS
- RONALDO CAME ON AT 83′. HE GOT THE BIGGEST CHEER.
- RONALDO LEFT CRUZEIRO AS A TEENAGER. HE CAME BACK TO BUY IT.
- RONALDO NAZÁRIO WELCOMED VINÍCIUS AT 18. FOUR SEASONS LATER HE WON MADRID THE FINAL.
- RONALDO SCORED 8 AT THE 2002 WORLD CUP, THEN THAT HAIRCUT? 😬
- RONALDO WENT OFF AT 25′. ÉDER WON IT AT 109′. 🏆 #SHORTS
- RONALDO'S GOAL OR AN OWN GOAL? THE LEAGUE AND OPTA DISAGREE
- RONALDO: 985 GOALS, 15 FROM 1,000. NO MAN HAS EVER REACHED IT
- Ronaldinho comeback (pilot small)
- Ronaldinho legend (pilot small)
- SAN MARINO HAD NEVER WON AWAY. THEN THEY SCORED THREE IN ONE HALF.
- SCORED FROM 40 YARDS, SENT OFF SEVEN MINUTES LATER: RONALDINHO VS ENGLAND
- SERIE A'S TOP SCORER REPORTEDLY COST €2.5M. NOW SPURS ARE ASKING.
- SHE TOOK THE WORLD CUP PENALTY WITH HER OTHER FOOT
- SHEVCHENKO: UKRAINE IS IN "EXACTLY THE DIVISION IT DESERVES"
- SIX CLUBS WANT HIM. FEYENOORD REPORTEDLY TURNED DOWN £35M
- SOLD FOR €6M. NOW REAL MADRID MAY PAY €80M TO GET HIM BACK?
- SON SCORED INTO AN EMPTY NET. MEXICO WENT THROUGH.
- SOUTHAMPTON THROWN OUT OF A FINAL, THEN GIVE THEIR COACH A DEAL TO 2029
- SOUTHAMPTON'S PLAYOFF WIN WIPED OUT. THEN THEY STARTED ON MINUS FOUR
- SPAIN HADN'T LOST IN 43 GAMES. THEN ENGLAND TURNED UP IN MADRID.
- SPORTING AND LYON AGREE A 5 MILLION EURO PRICE TAG ON FONSECA
- SUNDERLAND BEAT CHELSEA 1-0. FIRST PREMIER LEAGUE WIN SINCE AUGUST!
- TEENAGER LENNART KARL JOINS YAMAL, MBAPPE AND RAUL ON A VERY SHORT LIST
- TEN MEN, A LATE EQUALISER AND A TEAM SHEET MYSTERY AT PALACE
- TEN PREMIER LEAGUE GAMES, ONE START: ESTEVAO IS STILL WAITING AT CHELSEA
- THE "LOW-BUDGET" CLUB JUST BROKE THE MLS POINTS RECORD
- THE 123RD-MINUTE SAVE THAT KEPT MESSI’S WORLD CUP ALIVE
- THE BALLON D'OR WINNER WITH ZERO SOCIAL MEDIA ACCOUNTS
- THE HEADER THAT WON BECKHAM HIS FIRST MLS CUP.
- THE REIGNING BALLON D'OR WINNER JUST FINISHED SEVENTH
- THEY CALLED HIM MICKEY MOUSE. HE SCORED ON HIS 1948 DEBUT.
- THREE LOST FINALS, ONE BALLON D'OR: KANE STILL WANTS THE BIG ONE
- THREE PENALTIES MISSED. THREE COACHES. ONE MESSI.
- THREE-TIME CHAMPIONS NIGERIA COULD MISS THE NEXT AFRICA CUP OF NATIONS
- TOM BRADY LEAVES BIRMINGHAM, AND BIRMINGHAM GO TOP. COINCIDENCE?
- TRENT ALEXANDER-ARNOLD WANTED THE BALLON D'OR. NOW HE'S ON THE BENCH
- TWO DOWN IN 15 MINUTES, THEN HAALAND AND VAR: NORWAY BEAT DENMARK 3-2!
- TWO DOWN IN 18 MINUTES. UNITED STILL WON 3-2.
- TWO FILM STARS WATCHED AS WREXHAM DENIED WOLVES SOLE TOP SPOT
- TWO SAVES ENDED ARGENTINA’S 24-YEAR WAIT.
- TWO WINNING GOALS. ONE LEFT-BACK.
- TWO WORLD CUPS. ONE PRIZE POT. HOW U.S. SOCCER CHANGED PAY.
- TZOLIS CAPTAINED HIMSELF. ARTETA JUST BANNED IT? 😳
- VILLA'S PERFECT EUROPEAN RECORD MEETS CAMP NOU. 3-0.
- VINICIUS BLAMES THE WORLD CUP FOR HIS SLOW START. MOURINHO DISAGREES!
- VINICIUS SCORES A HAT-TRICK IN 21 MINUTES AND STILL LOOKS FAR FROM HAPPY
- WAYNE ROONEY HIT 50, 150 AND 200 AGAINST THE SAME TEAM
- WEST HAM 3-0 DOWN, PARKER'S FIRST GAME ENDS 3-3 AT CARDIFF 😳
- WEST HAM'S PATIENCE LASTED 13 MONTHS. THEN CAME PARKER.
- WHY BARCELONA GAVE YAMAL AND AITANA A SECOND UNIFORM
- WREXHAM LOST A 3–1 LEAD. THEN CAME THE 96TH MINUTE
- YAMAL TURNED 17. THE NEXT DAY HE WON THE EUROS.
- ZERO SHOTS ON TARGET AT ANFIELD FOR THE FIRST TIME IN 442 LEAGUE GAMES
- ZIDANE WON THREE STRAIGHT. FIVE DAYS LATER HE QUIT.

## 6. Сценарії v13/v14 (21)

- `v13/stories/_example.json` — Valdez hat-trick moves Northbridge title odds
- `v13/stories/p02.json` — Salah: seven league goals at Liverpool, how many in Turkey?
- `v13/stories/p03.json` — YAMAL IS OUT. HOW MANY UCL WINS HAS CITY OVER BARCA?
- `v13/stories/p04.json` — Wirtz scored or assisted 7 games in a row. Then Chelsea
- `v13/stories/p05.json` — Vinicius: 90 days without a Madrid goal. Then he tied a legend
- `v13/stories/t01.json` — Man Utd were 41% to go down, said Opta. Then they won.
- `v13/stories/t02.json` — Alonso was 4/1 to be sacked next, then Chelsea v Liverpool
- `v13/stories/t03.json` — Bruno Fernandes reportedly extended to 2028. Ornstein sees a very good chance he goes.
- `v13/stories/t04.json` — Olise: Bayern's president says 300 million cannot buy him - what are his Ballon d'Or odds?
- `v13/stories/t05.json` — Haaland's contract runs to 2034. Why is Pérez reportedly confident?
- `v13/stories/t06.json` — Isak 7, Haaland 12: who is second in the Golden Boot table?
- `v14/stories/t14_01.json` — Mbappé needed 4 minutes. Arsenal had not done this since 1963
- `v14/stories/t14_02.json` — Vinícius tied Puskás. Two weeks later: how many minutes did he play?
- `v14/stories/t14_03.json` — RONALDO IS 12 GOALS FROM 1,000. THE NERVOUS MOMENT WAS NOT A MATCH
- `v14/stories/t14_04.json` — Messi scored in 7 straight World Cup games. How many goals in 2026?
- `v14/stories/t14_05.json` — "Too old, too much": United said no to Kane and Rice
- `v14/stories/t14_06.json` — Emi Martínez spent six years at Villa. His verdict on Birmingham: a cemetery
- `v14/stories/t14_07.json` — Yamal is 19 and worth €220M. Only one player matches him
- `v14/stories/t14_08.json` — Rooney is King of the Jungle. United are 19th
- `v14/stories/t14_09.json` — Mbappé left Nike after 20 years. His new boots are sprayed on
- `v14/stories/t14_10.json` — United fans blocked the bus. How late did kick-off start?

## 7. Інші story/publish-назви v2–v12 (23)

- `v6/packs/F01/publish.json` — KANE ENDS 25-YEAR WAIT, STAYS 'JUST HARRY' 🏆
- `v6/packs/F02/publish.json` — YAMAL: ESPN'S NO.1, BALLON D'OR NO.3 😬
- `v6/packs/F03/publish.json` — MESSI: 26 GOALS, 1 THROW-IN, 3-0 LOSS 🟨
- `v6/packs/F04/publish.json` — VINI TRAINED LESS, YET SCORED 5 FOR BRAZIL 😬
- `v6/packs/F05/publish.json` — NICO PAZ: €60M TO KEEP, €80M TO RETURN? 💰
- `v6/packs/F06/publish.json` — RONALDO SAYS 30 MINUTES ENDED PORTUGAL ⏱️
- `v6/packs/F07/publish.json` — MBAPPE FLAGGED 7 TIMES. STILL WON EL CLASICO 🚩
- `v6/packs/F08/publish.json` — DENMARK LED 2-0. HAALAND STILL WON 🔥
- `v6/packs/F09/publish.json` — RODRI: 0 GOALS, GOLDEN BALL, THEN FOURTH 🤔
- `v6/packs/F10/publish.json` — RONALDINHO: ZERO GOALS, 200K REPORTED NEW FOLLOWERS 📈
- `v10/production/027/story.json` — INTER DE LIMEIRA LOST 2–0 AND STILL WENT UP
- `v10/production/029/story.json` — KANE PASSED SHILTON, THEN SCORED ENGLAND'S WINNER
- `v10/production/102/story.json` — BELLINGHAM WON A PENALTY. THEN HE SAW RED.
- `v10/production/106/story.json` — REAL MADRID WERE DOWN. THEN MBAPPÉ HIT 76.
- `v10/production/112/story.json` — MADDISON SCORED STRAIGHT FROM A CORNER
- `v10/production/134/story.json` — BARÇA’S 17-YEAR-OLD STAR TURNED UP AT A SCHOOL FINAL
- `v10/production/138/story.json` — RONALDO HELD UP A 2021 SHIRT. HE LEFT MADRID IN 2018.
- `v10/production/155/story.json` — RONALDO ALMOST QUIT PORTUGAL. HIS NEXT CAP BROKE A RECORD.
- `v10/production/167/story.json` — MESSI VS YAMAL? FERRAN WON THE FINAL.
- `v10/production/176/story.json` — RONALDO HIT THE BAR. AL NASSR STILL HIT 100.
- `v10/production/177/story.json` — TWO JAPAN SUBS. EIGHT MINUTES FROM LEVEL TO AHEAD.
- `v10/production/178/story.json` — CARLI LLOYD SCORED THREE BY 16 MINUTES. THEN OBAMA BROUGHT UP HER ‘NEW JOB’.
- `v10/production/179/story.json` — MESSI’S PINK BALL. MIAMI’S FIRST MLS CUP.
