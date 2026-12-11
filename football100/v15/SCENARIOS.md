# v15 — 10 нових Shorts для About Football (сценарії)

Згенеровано з `v15/stories/*.json` скриптом `v15/_tools/build_docs.py`, 2026-12-11. Валідатор: `python3 v15/_tools/check_stories.py` → PASS (0 помилок, 0 попереджень). Голос Kokoro `bm_george` ×1.15; модель тривалості 2.65 сл/с + паузи (калібровано на t14_01).

Нічого не рендерилось і не публікувалось. Футаж — лише офіційні канали, права не оформлені. Перед збіркою перевірити всі цифри ще раз (дата перевірки 2026-12-11).

## Зведення

| id | Заголовок | Формат | Quiz | Статус | Слів | ~с | Музика (BPM) | Варіант |
|---|---|---|---|---|---:|---:|---|---|
| v15_01 | 11 goals in one game. Antony set up the last one | news/result + quiz | так (C: 90+9') | CONFIRMED | 118 | 49.6 | latin-industries (122) | V1 STOPPAGE-TIME ODOMETER |
| v15_02 | Kompany's Bayern: 40 home games unbeaten. Then Slavia scored 5 | news/record + quiz | так (A: 2013) | CONFIRMED | 138 | 56.6 | orch-aggressor (150) | V2 FORTRESS CRACK |
| v15_03 | Raphinha: 100 Barcelona goals. Guess how many came under Flick | personal story / milestone + quiz | так (A: 80) | CONFIRMED | 125 | 51.6 | dot-tech-house-vibes (122) | V3 CENTURY SPLIT BAR |
| v15_04 | Haaland earned $85M in 2026. Guess which game he bought into | players' business / brand + quiz | так (B: CHESS) | REPORTED | 136 | 55.8 | dot-brainiac (118) | V4 PORTFOLIO MOSAIC → BOARD |
| v15_05 | Gyökeres handball at 96': guess how the panel voted | conflict / officiating + quiz | так (C: 5-0) | OFFICIAL | 125 | 51.6 | drill-king-paranoia (120) | V5 TRIBUNAL LIGHTS |
| v15_06 | Wirtz scored at Anfield. Porto still won in England for the 1st time | news/history first (no quiz) | ні | CONFIRMED | 123 | 48.9 | orch-killers (105) | V6 FLIGHT-PATH STAMP |
| v15_07 | United are 19th. Lord Coe says the 100,000-seat stadium still happens | business / club project (no quiz) | ні | REPORTED | 126 | 50.6 | synth-cyberpunk-city (100) | V7 BLUEPRINT vs TABLE |
| v15_08 | Mbappé lost the Ballon d'Or by 28 points. Now: 'Kane deserved it' | interview / award reaction (no quiz) | ні | REPORTED | 120 | 48.4 | dot-digital-clouds (129) | V8 PHOTO-FINISH |
| v15_09 | Ronaldo's league will allow 16 foreign players. He'll be 43 by then | league business / rule change (no quiz) | ні | OFFICIAL | 125 | 49.5 | trap-daylight-robbery (120) | V9 SQUAD BOARD 16 |
| v15_10 | Luis Enrique: 'one of our worst games.' PSG still scored at 88' | interview / press-conference honesty (no quiz) | ні | CONFIRMED | 125 | 49.4 | dot-loner (117.5) | V10 HONESTY MIC |

Правила, які виконано в кожному: хук ≤1.5 с (claim 6–8 слів), hero-число на своєму слові (`hero.at_word`), `hi` фокус-слова, `transition_in` на кожному біті (візуал + звук), без повторних кліпів (крім freeze на think і echo першого кадру в closer), ≤7 SFX за правилом «звук = подія в кадрі», дружній roast без тем допінгу/здоров'я/війни/сім'ї.


---

## v15_01 — 11 goals in one game. Antony set up the last one

**Тема:** BETIS 6-5 ATLÉTICO · **Статус-банер:** CONFIRMED · **Дата новини:** 2026-12-06 · **Формат:** news/result + quiz

**Логлайн:** Найбожевільніший матч тижня: 11 голів, переможний на 90+9', асист Антоні; глядач угадує хвилину.

**Чому нове:** Матч Betis-Atlético ніде не публікувався (0 збігів у v1-v14); Антоні як герой вперше.

**Хук-банер:** «ELEVEN GOALS. ONE GAME.» (ESPN match report, 2026-12-06)

**Візуал:** V1 STOPPAGE-TIME ODOMETER · акцент ember `#FF5620` — A giant stoppage-time clock (90:00 ->) rolls on every late beat and freezes unreadable at 9X:XX before the reveal; scoreline chips stack like a pinball counter (2-0, 4-2, 4-5, 5-5).

**Музика:** «Latin Industries» — Kevin MacLeod (Incompetech), 122 BPM, старт 100.0 с; CC BY 4.0 — потрібна атрибуція. Мікс: music about 20% of voice: -10 dB under speech, -4 dB in pauses, ducked

**Quiz:** WHEN DID THE WINNER ARRIVE? — A: 90+3' / B: 90+6' / C: 90+9' → **C 90+9'** (Ezzalzouli, assist Antony; ESPN, 6 Dec 2026). Think 2.5 с, відповідь не звучить до reveal (перевірено валідатором).

### VO і біти

| # | Роль | VO (англ.) | Кадр (джерело · момент) | Hero / фокус | Перехід | SFX |
|---|---|---|---|---|---|---|
| 1 | claim | Eleven goals. Antony set up the last one. | 01: LaLiga official highlights, Atlético v Betis, 6 Dec 2026 · Ezzalzouli winner: ball hits net + bench sprint | **11** @«Eleven» [s1] · hi: Eleven, Antony |  | sub_drop@0.00 |
| 2 | quiz_q | When did the winner arrive? A, ninety plus three. B, ninety plus six. C, ninety plus nine. | 02: LaLiga official highlights · Antony wide on the right, wind-up before the cross (no contact shown); 03: LaLiga official highlights · Fourth official raises the stoppage-time board | hi: winner |  | ui_tick@at A/B/C |
| 3 | story | One LaLiga game, and Atlético Madrid went two-nil up. A normal Sunday, right? ‖ Wrong. | 04: LaLiga official highlights · Atlético's second goal, celebration at the corner flag | **2-0** @«two-nil» [s1] · hi: two-nil, Wrong | blur_to_text / whoosh_soft on the cut | whoosh_soft@beat start |
| 4 | story | Betis hit back and led four-two early in the second half. | 05: LaLiga official highlights · Betis third goal (go-ahead), players run to the crowd; 06: LaLiga official highlights · Betis fourth goal, net ripple close-up | **4-2** @«four-two» [s2] · hi: four-two | dot_wipe / music lift +2 dB |  |
| 5 | story | Then Atlético scored three in a row. Five-four. Game over, surely. | 07: LaLiga official highlights · Atlético equaliser at 4-4, striker slides on knees; 08: LaLiga official highlights · Atlético fifth goal, Simeone fist pump on touchline | **5-4** @«Five-four» [s1] · hi: three, Five-four | streak / music drops to half-time feel | crowd_groan@Atlético fifth goal frame |
| 6 | story | Troy Parrott made it five-five with four minutes left. Then the clock kept running. | 09: LaLiga official highlights · Parrott equaliser (86'), strike from the box; 10: LaLiga official highlights · Referee checks watch, crowd on its feet | **86'** @«four» [s1] · hi: five-five, clock | zoom_punch / riser_short under 'kept running' | riser_short@1.5 s before line end |
| 7 | story | Deep in stoppage time, Antony crossed and Abde Ezzalzouli scored his second goal of the game. | 11: LaLiga official highlights · Ezzalzouli header/finish, keeper beaten (cut before the clock graphic) | hi: Antony, Ezzalzouli | whip_blur / stop-hit: music cut 1 beat on the finish | crowd_swell@0.4 s before the finish frame |
| 8 | lock_in | Lock in your answer. | 12: LaLiga official highlights · Antony celebration close-up, freeze + slow push-in |  |  |  |
| 9 | think | (тиша 2.5 с) | 12: same · freeze continues (countdown ring) (freeze) |  |  |  |
| 10 | reveal | The answer is C. Ninety plus nine. Atlético defended for ninety-eight minutes and forgot the ninety-ninth. | 13: LaLiga official highlights · Betis squad pile-on by the corner flag | **90+9'** @«Ninety» [s3] · hi: Ninety plus nine |  | card_ding@reveal -0.15 s |
| 11 | closer | Would you have switched off at five-four? | 01: LaLiga official highlights · echo of frame 1 (loop) (echo кадру 01) |  |  |  |

### Publish pack

- **Title (48 симв.):** 11 goals in one game. Antony set up the last one
- **Description:**

```
Atlético Madrid v Real Betis, LaLiga, 6 Dec 2026: 2-0, 4-2, 4-5, 5-5... and a winner very late. Guess the minute before the reveal.
Sources: ESPN match report (6 Dec 2026); Flashscore (6 Dec 2026); Livescore (6 Dec 2026); Fanatik (6 Dec 2026).
Footage: short excerpts used for news reporting and commentary; rights remain with the owners (not licensed).
Music: "Latin Industries" by Kevin MacLeod (incompetech.com). Licensed under Creative Commons: By Attribution 4.0 License http://creativecommons.org/licenses/by/4.0/
```
- **Pinned:** Which did you pick: A, B or C? Tell me why.
- **Tags:** Antony, Real Betis, Atletico Madrid, LaLiga, Ezzalzouli, football quiz, shorts

### Джерела

- `s1` ESPN match report, 2026-12-06: 2-0 Atlético lead, Betis trailed 5-4, Parrott 86', winner 90+9' — <https://www.espn.com/soccer/report/_/gameId/401882784>
- `s2` Flashscore UK, 2026-12-06: Betis 4-2 up early in the second half; 11-goal game — <https://www.flashscore.co.uk/news/football-laliga-betis-mount-stunning-late-comeback-against-atletico-madrid-to-edge-11-goal-classic/IRJM2N7s/>
- `s3` Livescore, 2026-12-06: Winner in the 99th minute (90+9) — <https://www.livescore.com/en/news/football/more/atltico-madrid-lose-5-6-winner-comes-in-99th-minute-of-wild-clash-goal/>
- `s4` Fanatik (EN), 2026-12-06: Ezzalzouli stoppage-time winner, his second goal — <https://www.fanatik.com.tr/en/abde-ezzalzouli-scores-stoppage-time-winner-as-real-betis-beat-atletico-madrid-6-5-in-laliga-thriller-2647400>
- `s5` SoccerNews match page, 2026-12-06: Antony credited with the assist for the winner (line-up record) — <https://www.soccernews.com/matches/club-atletico-de-madrid-vs-real-betis-balompie-primera-division-2026-27-564771/> — ⚠ assist credited in one record only; re-check on build day

---

## v15_02 — Kompany's Bayern: 40 home games unbeaten. Then Slavia scored 5

**Тема:** BAYERN 3-5 SLAVIA · **Статус-банер:** CONFIRMED · **Дата новини:** 2026-12-08 · **Формат:** news/record + quiz

**Логлайн:** Слáвія з 1 очком розбиває Баварію 5-3 і обриває 40-матчеву домашню серію з 2013; глядач угадує рік.

**Чому нове:** Slavia/Bayern 5-3 у каналі не було; Kompany в заголовку вперше.

**Хук-банер:** «ONE POINT IN. FIVE GOALS OUT.» (Al Jazeera, 2026-12-08)

**Візуал:** V2 FORTRESS CRACK · акцент ice `#6FD3FF` — The number 40 is built as a stone wall tile; each Slavia goal cracks it (5 crack lines, glass-shatter transition on the fifth); cold ice accent instead of ember.

**Музика:** «Aggressor» — Kevin MacLeod (Incompetech), 150 BPM, старт 156.0 с; CC BY 4.0 — потрібна атрибуція. Мікс: music about 20% of voice: -10 dB under speech, -4 dB in pauses, ducked

**Quiz:** WHEN DID BAYERN LAST LOSE AT HOME IN THIS STAGE? — A: 2013 / B: 2017 / C: 2020 → **A 2013** (Bayern 2-3 Man City, Dec 2013; ESPN, 8 Dec 2026). Think 2.5 с, відповідь не звучить до reveal (перевірено валідатором).

### VO і біти

| # | Роль | VO (англ.) | Кадр (джерело · момент) | Hero / фокус | Перехід | SFX |
|---|---|---|---|---|---|---|
| 1 | claim | Slavia Prague just scored five in Munich. | 01: UEFA official highlights, Bayern 3-5 Slavia Praha, 8 Dec 2026 · Slavia fifth goal: ball in net, away end erupts | **5** @«five» [s1] · hi: five, Munich |  | sub_drop@0.00 |
| 2 | quiz_q | When did Bayern last lose a group game at home? A, twenty thirteen. B, twenty seventeen. C, twenty twenty. | 02: UEFA official highlights · Allianz Arena exterior lit red, pre-match; 03: UEFA official highlights · Kompany arms folded on touchline | hi: last lose |  | ui_tick@at A/B/C |
| 3 | story | They arrived with one point from five games. Bayern had gone forty home games without defeat. Kompany's Bayern were the hardest away trip in Europe. | 04: FC Bayern official archive, 2025-26 home UCL win · Bayern players applaud the Südkurve after a home win | **40** @«forty» [s2] · hi: Forty, hardest | blur_to_text / whoosh_soft | whoosh_soft@beat start |
| 4 | story | No Harry Kane, but still Bayern. And Slavia had not won a Champions League game in nineteen years. | 05: UEFA official highlights · Bayern starting XI line-up shot in tunnel (no Kane); 06: UEFA official highlights · Slavia fans' banners in the away block | **19** @«nineteen» [s4] · hi: nineteen years | dot_wipe / music lift |  |
| 5 | story | David Jurásek did not care. Two goals, two assists, one very quiet stadium. | 07: UEFA official highlights · Jurásek first goal, low finish; 08: UEFA official highlights · Jurásek assist: cutback for a Slavia goal | **2+2** @«Two» [s5] · hi: Jurásek, quiet | glass_shatter / stop-hit on 'quiet' | impact_hit@on glass_shatter at line start |
| 6 | story | Bayern scored three and still lost. No visiting team had ever scored five in Munich in Europe. | 09: UEFA official highlights · Bayern third goal (Olise strike), little celebration; 10: UEFA official highlights · Empty-looking Bayern rows at full time | **5** @«five» [s2] · hi: ever, five | streak / whoosh_soft | whoosh_soft@beat start |
| 7 | story | Kompany called it a wake-up call. Bayern are eighteenth in the table. | 11: UEFA/FC Bayern post-match · Kompany post-match interview, 1.5 s, captioned | **18th** @«eighteenth» [s2] · hi: wake-up call, eighteenth |  |  |
| 8 | lock_in | Lock in your answer. | 12: UEFA official highlights · Slavia players' huddle on the pitch, freeze + push-in |  |  |  |
| 9 | think | (тиша 2.5 с) | 12: same · freeze continues (freeze) |  |  |  |
| 10 | reveal | The answer is A. Twenty thirteen, against Manchester City. Thirteen years of home safety, gone in one night. | 13: typographic card (no footage) · DEC 2013 · BAYERN 2-3 MAN CITY card, ice crack motif | **2013** @«Twenty» [s2] · hi: Twenty thirteen |  | card_ding@reveal -0.15 s |
| 11 | closer | Did you pick answer A? | 01: UEFA official highlights · echo of frame 1 (loop) (echo кадру 01) |  |  |  |

### Publish pack

- **Title (62 симв.):** Kompany's Bayern: 40 home games unbeaten. Then Slavia scored 5
- **Description:**

```
Bayern 3-5 Slavia Praha, Champions League, 8 Dec 2026. A 40-game home run ended. Guess the year of the last defeat.
Sources: ESPN (8 Dec 2026); Al Jazeera (8 Dec 2026); TimesLIVE/Reuters (9 Dec 2026); Flashscore (8 Dec 2026).
Footage: short excerpts used for news reporting and commentary; rights remain with the owners (not licensed).
Music: "Aggressor" by Kevin MacLeod (incompetech.com). Licensed under Creative Commons: By Attribution 4.0 License http://creativecommons.org/licenses/by/4.0/
```
- **Pinned:** Which did you pick: A, B or C? Tell me why.
- **Tags:** Bayern Munich, Slavia Prague, Kompany, Champions League, Jurasek, football quiz, shorts

### Джерела

- `s1` Al Jazeera, 2026-12-08: Slavia won 5-3 in Munich; arrived with one point from five games — <https://aljazeera.com/sports/2026/12/8/slavia-prague-stun-bayern-munich-in-5-3-champions-league-win-in-germany>
- `s2` ESPN, 2026-12-08: 40-game home unbeaten run (group/league phase) ended; last loss Dec 2013 v Man City; first visitors to score five in Munich in UEFA competition; Bayern 18th — <https://www.espn.com/soccer/story/_/id/50726016/bayern-munich-humiliated-home-champions-league-historic>
- `s3` TimesLIVE (Reuters), 2026-12-09: Kompany: defeat should be a wake-up call — <https://www.timeslive.co.za/sport/soccer/2026-12-09-bayerns-shock-champions-league-defeat-as-slavia-hit-five-should-be-wake-up-call-kompany/>
- `s4` Flashscore UK, 2026-12-08: Slavia ended a 19-year wait for a Champions League win — <https://www.flashscore.co.uk/news/football-champions-league-slavia-prague-hit-five-past-shell-shocked-bayern-in-champions-league/OlCdILy9/> — ⚠ 19-year figure seen in search summary; confirm wording on build day
- `s5` AllFootball, 2026-12-08: Jurásek 2 goals + 2 assists — <https://m.allfootballapp.com/news/Headline/Bayern-Munich-3-5-SK-Praha-annihilation-Jurasek-2-goals%2B2-assists-Olise-worldie-pull-1-back/6164446> — ⚠ aggregator; confirm with UEFA match centre

---

## v15_03 — Raphinha: 100 Barcelona goals. Guess how many came under Flick

**Тема:** RAPHINHA 100 · **Статус-банер:** CONFIRMED · **Дата новини:** 2026-12-05 · **Формат:** personal story / milestone + quiz

**Логлайн:** Рафінья: 100 голів за Барсу, з них 80 при Фліку; глядач угадує частку Фліка.

**Чому нове:** Опубліковано лише v12 'Raphinha hat-trick / Ballon d'Or market'; кут '100 голів і ефект Фліка' новий.

**Хук-банер:** «RAPHINHA: 100.» (ESPN, 2026-12-05)

**Візуал:** V3 CENTURY SPLIT BAR · акцент volt `#D4FF3A` — One horizontal 100-segment bar fills during the hook; before the reveal it is split into two unlabeled blocks (BEFORE FLICK / FLICK) with the sizes hidden; the reveal snaps the split to 20|80.

**Музика:** «Tech House vibes» — Alejandro Magaña (Mixkit), 122 BPM, старт 4.3 с; Mixkit Stock Music Free License. Мікс: music about 20% of voice: -10 dB under speech, -4 dB in pauses, ducked

**Quiz:** HOW MANY CAME UNDER FLICK? — A: 80 / B: 64 / C: 50 → **A 80** (80 in 109 games under Flick; ESPN, 5 Dec 2026). Think 2.5 с, відповідь не звучить до reveal (перевірено валідатором).

### VO і біти

| # | Роль | VO (англ.) | Кадр (джерело · момент) | Hero / фокус | Перехід | SFX |
|---|---|---|---|---|---|---|
| 1 | claim | Raphinha just reached one hundred Barcelona goals. | 01: LaLiga official highlights, Barcelona 4-1 Celta, 5 Dec 2026 · Raphinha's 100th goal, finish + arms-out celebration | **100** @«hundred» [s1] · hi: hundred |  | sub_drop@0.00 |
| 2 | quiz_q | How many came under Hansi Flick? A, eighty. B, sixty-four. C, fifty. | 02: FC Barcelona official media · Flick on the touchline, clapping | hi: Flick |  | ui_tick@at A/B/C |
| 3 | story | He came off the bench against Celta and scored twice. Now rewind to twenty twenty-two. A Leeds winger, a big fee, and lots of doubts. | 03: FC Barcelona official archive · Raphinha unveiling at Camp Nou, July 2022 | hi: Leeds, doubts | halftone / music dips (flashback) |  |
| 4 | story | His first two seasons were fine, not special. The transfer rumours never stopped. | 04: FC Barcelona official archive · Raphinha substituted, walks off head down (2023-24) | hi: fine, rumours |  |  |
| 5 | story | Then Hansi Flick arrived, moved him inside and later gave him the captain's armband. | 05: FC Barcelona official media · Flick and Raphinha embrace after a 2024-25 win; 06: FC Barcelona official media · Raphinha wearing the captain's armband, close-up | hi: Flick, armband | blur_to_text / riser into the drop | whoosh_soft@beat start |
| 6 | story | Three days after goal one hundred, he scored the winner against Manchester City. | 07: UEFA official highlights, Barcelona 2-1 Man City, 8 Dec 2026 · Raphinha winner (78'), slots in from the right | **2-1** @«winner» [s3] · hi: winner, City | streak / whoosh_soft | whoosh_soft@beat start |
| 7 | story | Erling Haaland had just scored for City. Raphinha answered five minutes later. | 08: UEFA official highlights · Haaland equaliser (73'), finish; 09: UEFA official highlights · Raphinha celebration with Fermín in front of fans | **5 min** @«five» [s4] · hi: Haaland, five minutes |  | crowd_swell@0.4 s before Raphinha celebration cut |
| 8 | lock_in | Lock in your answer. | 10: LaLiga official highlights · Raphinha points to the sky after goal 100, freeze + push-in |  |  |  |
| 9 | think | (тиша 2.5 с) | 10: same · freeze continues (freeze) |  |  |  |
| 10 | reveal | The answer is A. Eighty, in one hundred and nine games under Flick. Before him? Only twenty. | 11: typographic card (no footage) · split bar snaps to 20 / 80 | **80** @«Eighty» [s1] · hi: Eighty, twenty |  | card_ding@reveal -0.15 s |
| 11 | closer | Is Raphinha Barcelona's most important player right now? | 01: LaLiga official highlights · echo of frame 1 (loop) (echo кадру 01) |  |  |  |

### Publish pack

- **Title (62 симв.):** Raphinha: 100 Barcelona goals. Guess how many came under Flick
- **Description:**

```
Raphinha reached 100 Barcelona goals v Celta (5 Dec 2026) and beat Man City three days later. How many came under Hansi Flick?
Sources: ESPN (5 Dec 2026); Livescore (5 Dec 2026); Al Jazeera (8 Dec 2026); Sky Sports (8 Dec 2026).
Footage: short excerpts used for news reporting and commentary; rights remain with the owners (not licensed).
Music: "Tech House vibes" - Alejandro Magaña (Mixkit, Mixkit Stock Music Free License).
```
- **Pinned:** Which did you pick: A, B or C? Tell me why.
- **Tags:** Raphinha, Barcelona, Hansi Flick, LaLiga, Champions League, football quiz, shorts

### Джерела

- `s1` ESPN, 2026-12-05: 100 Barcelona goals v Celta; 80 in 109 games under Flick after 20 in first two seasons — <https://www.espn.com/soccer/story/_/id/50696828/hansi-flick-raphinha-barcelona-celta-vigo>
- `s2` Livescore, 2026-12-05: Came off the bench, scored twice, 4-1 v Celta — <https://www.livescore.com/en/news/football/laliga/raphinha-reaches-100-bara-goals-off-the-bench-as-barcelona-beat-celta-vigo-4-1-sempre-bara/>
- `s3` Al Jazeera, 2026-12-08: Raphinha winner, Barcelona 2-1 Man City — <https://aljazeera.com/sports/2026/12/8/raphinha-hands-barcelona-champions-league-win-over-man-city>
- `s4` Sky Sports report, 2026-12-08: Haaland 73', Raphinha 78' — <https://skysports.com/football/barcelona-vs-manchester-city/report/577689>

---

## v15_04 — Haaland earned $85M in 2026. Guess which game he bought into

**Тема:** HAALAND, INC. · **Статус-банер:** REPORTED · **Дата новини:** 2026-12-08 · **Формат:** players' business / brand + quiz

**Логлайн:** Бізнес Голанда: $85M за 2026, реклама, фірма Pillage і ставка в шахи; глядач угадує гру.

**Чому нове:** Голанд у каналі лише про голи/контракт/Golden Boot; бізнес-кут (шахи) новий.

**Хук-банер:** «$85 MILLION. NOT ALL ON FOOTBALL.» (Sports Illustrated (Forbes figure), 2026-12-08)

**Візуал:** V4 PORTFOLIO MOSAIC → BOARD · акцент champagne `#C9A24B` — Brand tiles (headphones, watch, card, Viking shield) slide into a 3x3 portfolio mosaic; on the reveal the mosaic flips into an 8x8 board pattern. No board, piece or square motif appears before the reveal.

**Музика:** «Brainiac» — Alejandro Magaña (Mixkit), 118 BPM, старт 6.3 с; Mixkit Stock Music Free License. Мікс: music about 20% of voice: -10 dB under speech, -4 dB in pauses, ducked

**Quiz:** WHICH GAME DID HAALAND INVEST IN? — A: POKER / B: CHESS / C: PADEL → **B CHESS** (Chess Mates → Norway Chess; FIDE, Mar 2026). Think 2.5 с, відповідь не звучить до reveal (перевірено валідатором).

### VO і біти

| # | Роль | VO (англ.) | Кадр (джерело · момент) | Hero / фокус | Перехід | SFX |
|---|---|---|---|---|---|---|
| 1 | claim | Haaland earned about eighty-five million dollars this year. | 01: Man City official highlights, Dec 2026 · Haaland goal celebration, the 'meditation' pose | **$85M** @«eighty-five» [s1] · hi: eighty-five million |  | sub_drop@0.00 |
| 2 | quiz_q | Which game did he invest in? A, poker. B, chess. C, padel. | 02: Norway Chess / FIDE press video, Mar 2026 · Haaland at the investor press event, smiling, wide (no board in frame) | hi: game |  | ui_tick@at A/B/C |
| 3 | story | That is the Forbes figure, and not all of it is football. His face sells Beats headphones, Breitling watches and Visa cards. | 03: Breitling official campaign film (brand channel) · Haaland close-up with watch, studio light; 04: Beats official ad (brand channel) · Haaland wearing headphones, walking | hi: Beats, Breitling, Visa | blur_to_text / whoosh_soft | whoosh_soft@beat start |
| 4 | story | He even has his own investment company. Its name? Pillage. Very Viking. | 05: typographic card (no footage) · PILLAGE 3 AS company card, shield icon | **PILLAGE** @«Pillage» [s1] · hi: Pillage, Viking | card / music break 1 bar |  |
| 5 | story | This year he co-founded a firm with Norwegian businessman Morten Borge. Its first big move: a stake in a tournament company back home. | 06: Norway Chess / FIDE press video, Mar 2026 · Haaland and Morten Borge shake hands at the announcement | **2026** @«year» [s2] · hi: co-founded, stake | dot_wipe / music lift into drop | camera_shutter@press-photo frame |
| 6 | story | The new world tour starts in twenty twenty-seven. Four events a season, and at least two point seven million dollars in prizes. | 07: typographic card (no footage) · TOUR 2027 · 4 EVENTS · $2.7M+ prize card | **$2.7M** @«two» [s3] · hi: twenty twenty-seven, million |  |  |
| 7 | story | No sprinting, no tackles. Just thinking. | 08: Man City official highlights, Dec 2026 · Haaland sprint in behind, full speed | hi: Just thinking | whip_blur / stop-hit (silence 0.3 s) before 'Just thinking' |  |
| 8 | lock_in | Lock in your answer. | 09: Man City official media · Haaland thinking pose on the bench, freeze + push-in |  |  |  |
| 9 | think | (тиша 2.5 с) | 09: same · freeze continues (freeze) |  |  |  |
| 10 | reveal | The answer is B. Chess. The man who never stops running bought into a game where you sit still for hours. | 10: Norway Chess / FIDE press video, Mar 2026 · Haaland moving a piece at the launch board | **CHESS** @«Chess» [s2] · hi: Chess |  | card_ding@reveal -0.15 s |
| 11 | closer | Would you watch Haaland play chess? | 01: Man City official highlights, Dec 2026 · echo of frame 1 (loop) (echo кадру 01) |  |  |  |

### Publish pack

- **Title (60 симв.):** Haaland earned $85M in 2026. Guess which game he bought into
- **Description:**

```
Forbes puts Erling Haaland's 2026 earnings at about $85m (via Sports Illustrated, 8 Dec 2026). Beyond the ads, he co-founded an investment firm in March 2026. Which game?
Sources: Sports Illustrated (8 Dec 2026); FIDE press release (Mar 2026); AP via WTOP (Mar 2026). Not an ad: no brand paid for this video.
Footage: short excerpts used for news reporting and commentary; rights remain with the owners (not licensed).
Music: "Brainiac" - Alejandro Magaña (Mixkit, Mixkit Stock Music Free License).
```
- **Pinned:** Which did you pick: A, B or C? Tell me why.
- **Tags:** Haaland, Erling Haaland, Manchester City, football business, Norway, football quiz, shorts

### Джерела

- `s1` Sports Illustrated, 2026-12-08: Forbes puts Haaland's 2026 earnings at $85m; Beats, Breitling, Visa; investment company Pillage 3 AS — <https://si.com/soccer/in-2026-erling-haaland-conquered-the-world>
- `s2` FIDE press release, 2026-03-20: Haaland co-founded Chess Mates with Morten Borge; significant owner of Norway Chess — <https://www.fide.com/erling-haaland-invests-in-norway-chess-to-launch-the-new-total-chess-world-championship-tour/>
- `s3` AP via WTOP, 2026-03-20: Total Chess tour launches 2027; four events a season; minimum $2.7m prize pool — <https://wtop.com/news/2026/03/check-out-soccer-star-erling-haalands-latest-business-venture-in-chess/>

---

## v15_05 — Gyökeres handball at 96': guess how the panel voted

**Тема:** THE PANEL VERDICT · **Статус-банер:** OFFICIAL · **Дата новини:** 2026-12-09 · **Формат:** conflict / officiating + quiz

**Логлайн:** Офіційна панель визнала дві помилки в Арсенал-Сіті; глядач угадує, як голосували за руку Дьокереша.

**Чому нове:** Опублікований Arsenal-контент — про серію пенальті і таблицю; рішення KMI-панелі ніде не було.

**Хук-банер:** «TWO WRONG CALLS. ONE POINT KEPT.» (ESPN, 2026-12-09)

**Візуал:** V5 TRIBUNAL LIGHTS · акцент magenta `#FF3DA8` — Five panel seats as dark pill lights across the top; during the story they stay unlit; on the reveal they light one by one (sound: one ui_tick for the whole row). Freeze-frames get a VAR-style scan line.

**Музика:** «King Paranoia» — Michael Ramir C. (Mixkit), 120 BPM, старт 0.0 с; Mixkit Stock Music Free License. Мікс: music about 20% of voice: -10 dB under speech, -4 dB in pauses, ducked

**Quiz:** HOW DID THE PANEL VOTE ON THE HANDBALL? — A: 3-2 / B: 4-1 / C: 5-0 → **C 5-0** (KMI panel: penalty should have been given; ESPN, 9 Dec 2026). Think 2.5 с, відповідь не звучить до reveal (перевірено валідатором).

### VO і біти

| # | Роль | VO (англ.) | Кадр (джерело · момент) | Hero / фокус | Перехід | SFX |
|---|---|---|---|---|---|---|
| 1 | claim | Two wrong calls saved Arsenal a point. | 01: Premier League official highlights, Arsenal 2-2 Man City, 29 Nov 2026 · Gyökeres arm block in the box, 96', frozen frame | hi: Two wrong calls |  | sub_drop@0.00 |
| 2 | quiz_q | How did the panel vote on Gyökeres' handball? A, three-two. B, four-one. C, five-nil. | 02: Premier League official highlights · City players surround referee John Brooks | hi: panel |  | ui_tick@at A/B/C |
| 3 | story | Not a fan's opinion: the official panel's verdict. Arsenal against City, twenty-ninth of November. It finished two-two. | 03: Premier League official highlights · Emirates wide shot, teams line up | **2-2** @«two-two» [s2] · hi: two-two | blur_to_text / whoosh_soft | whoosh_soft@beat start |
| 4 | story | Arsenal's second goal came from Jurriën Timber, just after Gabriel had challenged Donnarumma. | 04: Premier League official highlights · Gabriel and Donnarumma contact at the set piece; 05: Premier League official highlights · Timber finish and celebration | hi: Timber, Donnarumma | dot_wipe / music lift |  |
| 5 | story | Then, in the ninety-sixth minute, a City shot hit Gyökeres' arm. No penalty. VAR said natural position. | 06: Premier League official highlights · City shot blocked by Gyökeres' raised right arm, replay angle; 07: Premier League official highlights · VAR check graphic-free shot of referee listening to earpiece | **96'** @«ninety-sixth» [s1] · hi: ninety-sixth, No penalty | zoom_punch / stop-hit on 'No penalty' | impact_hit@on 'No penalty' -0.15 s |
| 6 | story | City fumed. Their coach Enzo Maresca said he was waiting for an apology. | 08: Man City official post-match · Maresca press conference, 1.5 s, captioned | hi: apology | streak / whoosh_soft | whoosh_soft@beat start |
| 7 | story | The result stays two-two. Arsenal are still top, four points clear. | 09: Premier League official highlights · Arteta and Arsenal players applaud fans at full time | **+4** @«four» [s4] · hi: still top, four points |  |  |
| 8 | lock_in | Lock in your answer. | 10: Premier League official highlights · Gyökeres looks at his arm, freeze + push-in |  |  |  |
| 9 | think | (тиша 2.5 с) | 10: same · freeze continues (freeze) |  |  |  |
| 10 | reveal | The answer is C. Five-nil: a clear penalty. And the Timber goal? Four votes to one: it should not have counted. | 11: typographic card (no footage) · five panel lights all on: 5-0; second row 4-1 | **5-0** @«Five-nil» [s1] · hi: Five-nil |  | card_ding@reveal -0.15 s |
| 11 | closer | Should these panels be able to change results? | 01: Premier League official highlights · echo of frame 1 (loop) (echo кадру 01) |  |  |  |

### Publish pack

- **Title (51 симв.):** Gyökeres handball at 96': guess how the panel voted
- **Description:**

```
The Premier League's Key Match Incidents panel reviewed Arsenal 2-2 Man City (29 Nov 2026). Two calls were wrong. Guess the handball vote. The result does not change.
Sources: ESPN (9 Dec 2026); Al Jazeera (29 Nov 2026); Irish News/PA (30 Nov 2026); ESPN table (11 Dec 2026).
Footage: short excerpts used for news reporting and commentary; rights remain with the owners (not licensed).
Music: "King Paranoia" - Michael Ramir C. (Mixkit, Mixkit Stock Music Free License).
```
- **Pinned:** Which did you pick: A, B or C? Tell me why.
- **Tags:** Gyokeres, Arsenal, Manchester City, VAR, Premier League, Donnarumma, football quiz, shorts

### Джерела

- `s1` ESPN, 2026-12-09: KMI panel: Gyökeres handball should have been a penalty (5-0); Timber goal should have been ruled out for Gabriel foul on Donnarumma (4-1); handball in 96th minute — <https://www.espn.com/soccer/story/_/id/50730607/man-city-arsenal-gyokeres-var>
- `s2` Al Jazeera, 2026-11-29: Arsenal 2-2 Man City at the Emirates, 29 Nov 2026; VAR ruled natural position — <https://www.aljazeera.com/sports/2026/11/29/arsenal-survive-var-controversy-to-rescue-stormy-2-2-draw-with-man-city>
- `s3` Irish News (PA), 2026-11-30: Maresca waiting for an apology — <https://www.irishnews.com/sport/soccer/enzo-maresca-waiting-for-apology-over-decision-in-man-citys-draw-at-arsenal-SGML2CGWXFMMNCO3C3HX2DHDV4>
- `s4` ESPN standings, 2026-12-11: Arsenal 31, Man City 27 after 14 games — <https://www.espn.com/soccer/standings/_/league/eng.1>

---

## v15_06 — Wirtz scored at Anfield. Porto still won in England for the 1st time

**Тема:** LIVERPOOL 1-2 PORTO · **Статус-банер:** CONFIRMED · **Дата новини:** 2026-12-09 · **Формат:** news/history first (no quiz)

**Логлайн:** Порту вперше в історії виграє в Англії: Вірц забиває, але 80' і 89' перевертають матч.

**Чому нове:** Опублікований Wirtz-кут — серія 7 матчів і Челсі; історичний перший виграш Порту в Англії новий.

**Хук-банер:** «PORTO HAD NEVER WON IN ENGLAND.» (ESPN, 2026-12-09)

**Візуал:** V6 FLIGHT-PATH STAMP · акцент ember `#FF5620` — A dotted flight path Porto → Liverpool draws across a dark map on the hook; a passport-style stamp 'FIRST WIN IN ENGLAND' lands on the winner beat (stamp_thud); minute markers 60' 80' 89' pin onto a timeline rail.

**Музика:** «Killers» — Kevin MacLeod (Incompetech), 105 BPM, старт 14.0 с; CC BY 4.0 — потрібна атрибуція. Мікс: music about 20% of voice: -10 dB under speech, -4 dB in pauses, ducked

### VO і біти

| # | Роль | VO (англ.) | Кадр (джерело · момент) | Hero / фокус | Перехід | SFX |
|---|---|---|---|---|---|---|
| 1 | claim | Porto had never won a game in England. Never. Then they went to Anfield. | 01: UEFA official highlights, Liverpool 1-2 Porto, 9 Dec 2026 · Borja Sainz winner hits the net, Porto bench sprints | hi: never, Anfield |  | sub_drop@0.00 |
| 2 | story | Florian Wirtz scored first, on the hour. His eighth goal in nine games. | 02: UEFA official highlights · Wirtz opener (60'), finish into far corner | **8 in 9** @«eighth» [s1] · hi: Wirtz, eighth | blur_to_text / whoosh_soft | whoosh_soft@beat start |
| 3 | story | Liverpool fans did the maths. Win this, and the top eight is right there. | 03: UEFA official highlights · Kop celebrating the opener, scarves up | hi: top eight |  | crowd_swell@0.4 s before the Kop shot |
| 4 | story | Eighty minutes. Pepê shoots, it flicks off Trey Nyoni, and Alisson is going the wrong way. | 04: UEFA official highlights · Pepê shot deflects off Nyoni, Alisson wrong-footed | **80'** @«Eighty» [s2] · hi: Pepê, wrong way | zoom_punch / music lift |  |
| 5 | story | One-one. Then Porto send on Borja Sainz. | 05: UEFA official highlights · Sainz waits at the touchline for the substitution | hi: Borja Sainz |  |  |
| 6 | story | Minute eighty-nine. Sainz finds the corner. ‖ Silence at Anfield, except for one small corner full of Porto fans. | 06: UEFA official highlights · Sainz strike from the edge of the box into the corner; 07: UEFA official highlights · Porto away end celebrating, Anfield stands still | **89'** @«eighty-nine» [s1] · hi: eighty-nine, Silence | whip_blur / stop-hit: music cut on the '|' pause | stamp_thud@on 'Silence' stamp graphic |
| 7 | story | It is Porto's first ever win in England. Liverpool drop to seventh in the Champions League table. | 08: UEFA official highlights · Porto players hug in a circle at full time | **7th** @«seventh» [s1] · hi: first ever, seventh | streak / whoosh_soft | whoosh_soft@beat start |
| 8 | story | Andoni Iraola wanted a statement night. He got one, just the wrong way round. | 09: UEFA official highlights · Iraola on touchline, hands on head | hi: statement, wrong way round |  |  |
| 9 | closer | Was it a lucky deflection, or did Porto deserve it? | 01: UEFA official highlights · echo of frame 1 (loop) (echo кадру 01) |  |  |  |

### Publish pack

- **Title (68 симв.):** Wirtz scored at Anfield. Porto still won in England for the 1st time
- **Description:**

```
Liverpool 1-2 Porto, Champions League, 9 Dec 2026: Wirtz 60', Pepê 80', Sainz 89'. Porto's first ever win in England.
Sources: ESPN (9 Dec 2026); Flashscore (9 Dec 2026); ESPN (10 Dec 2026).
Footage: short excerpts used for news reporting and commentary; rights remain with the owners (not licensed).
Music: "Killers" by Kevin MacLeod (incompetech.com). Licensed under Creative Commons: By Attribution 4.0 License http://creativecommons.org/licenses/by/4.0/
```
- **Pinned:** Lucky deflection or deserved? Porto fans, where were you watching from?
- **Tags:** Wirtz, Liverpool, Porto, Anfield, Champions League, Borja Sainz, shorts

### Джерела

- `s1` ESPN live, 2026-12-09: Liverpool 1-2 Porto: Wirtz 60' (8th goal in 9 games), Pepê 80', Sainz 89'; Porto's first ever win in England; Liverpool seventh — <https://www.espn.com/soccer/story/_/id/50733129/liverpool-porto-live-champions-league-updates>
- `s2` Flashscore, 2026-12-09: Pepê shot deflected off Trey Nyoni past Alisson; first away win on English soil — <https://www.flashscore.com/news/soccer-champions-league-porto-pull-off-late-turnaround-to-stun-liverpool-at-anfield/SlHlvdml/>
- `s3` ESPN, 2026-12-10: Iraola is Liverpool manager (post-match context) — <https://www.espn.com/soccer/story/_/id/50739618/virgil-van-dijk-injury-andoni-iraola-liverpool>

---

## v15_07 — United are 19th. Lord Coe says the 100,000-seat stadium still happens

**Тема:** THE £2BN QUESTION · **Статус-банер:** REPORTED · **Дата новини:** 2026-12-09 · **Формат:** business / club project (no quiz)

**Логлайн:** МЮ 19-й, але Коу каже: стадіон на 100 000 буде навіть при вильоті.

**Чому нове:** МЮ-контент каналу — про таблицю/тренерів; стадіон і Коу ніде не було.

**Хук-банер:** «19TH IN THE LEAGUE. 100,000 SEATS.» (ESPN (PA), 2026-12-09)

**Візуал:** V7 BLUEPRINT vs TABLE · акцент ice `#6FD3FF` — Cyan architect blueprint lines draw the stadium bowl over dark footage; a live league-table strip pinned at 19th slides in from the right on every United fact. Split-screen blueprint | table on the roast line.

**Музика:** «Cyberpunk City» — Alejandro Magaña (Mixkit), 100 BPM, старт 2.2 с; Mixkit Stock Music Free License. Мікс: music about 20% of voice: -10 dB under speech, -4 dB in pauses, ducked

### VO і біти

| # | Роль | VO (англ.) | Кадр (джерело · момент) | Hero / фокус | Перехід | SFX |
|---|---|---|---|---|---|---|
| 1 | claim | Manchester United are nineteenth. Their new stadium will still have one hundred thousand seats. | 01: Manchester United official stadium reveal film (Foster + Partners render), Mar 2025 · Render flythrough: bowl from above, crowd lit | **100,000** @«hundred» [s1] · hi: nineteenth, hundred thousand |  | sub_drop@0.00 |
| 2 | story | Lord Sebastian Coe, the Olympic legend, leads the Old Trafford regeneration task force. | 02: Manchester United / task force press footage · Lord Coe at the Old Trafford regeneration briefing | hi: Sebastian Coe, task force | blur_to_text / whoosh_soft | whoosh_soft@beat start |
| 3 | story | Asked if relegation would change the plan, he said: ‖ No, it doesn't. | 03: typographic card (no footage) · quote card: 'NO, IT DOESN'T.' — Lord Coe to MEN | hi: No, it doesn't | card / music dips to -4 dB on the quote pause | stamp_thud@quote card lands |
| 4 | story | Industry estimates put the bill at around two billion pounds. The club has not confirmed a figure. | 04: Manchester United official stadium reveal film · Render: exterior canopy and masts at night | **£2BN** @«two» [s2] · hi: two billion, not confirmed | dot_wipe / music lift |  |
| 5 | story | Norman Foster's team is designing it. The wider project promises fifteen thousand new homes. | 05: Manchester United official stadium reveal film · Foster + Partners render: regeneration district aerial | **15,000** @«fifteen» [s1] · hi: Foster's, fifteen thousand |  |  |
| 6 | story | The target opening is the twenty thirty season. ‖ Right now, United have gone seventeen games without a clean sheet. A club record. | 06: Premier League official highlights, Dec 2026 · United concede: ball past the keeper, defenders appeal; 07: Premier League official highlights, Dec 2026 · United defender on his knees after another goal against | **17** @«seventeen» [s3] · hi: seventeen, club record | split_move / stop-hit on the '|' pause | crowd_groan@goal-against frame |
| 7 | story | So the stands are getting bigger while the defence keeps getting thinner. | 08: Old Trafford exterior, official club b-roll · Old Trafford East Stand, slow tilt up | hi: bigger, thinner |  |  |
| 8 | story | The task force's full recommendation is due around the end of the year. | 09: Manchester United official stadium reveal film · Render: crowd entering the new bowl, low angle | hi: end of the year |  |  |
| 9 | closer | Build the stadium first, or fix the team first? | 01: Manchester United official stadium reveal film · echo of frame 1 (loop) (echo кадру 01) |  |  |  |

### Publish pack

- **Title (69 симв.):** United are 19th. Lord Coe says the 100,000-seat stadium still happens
- **Description:**

```
Lord Coe says relegation would not stop Manchester United's planned 100,000-seat stadium (ESPN/PA, 9 Dec 2026). Cost: about £2bn by industry estimates; the club has not confirmed a figure.
Sources: ESPN/PA (9 Dec 2026); Football Ground Guide (Dec 2026); ESPN (10 Dec 2026).
Footage: short excerpts used for news reporting and commentary; rights remain with the owners (not licensed).
Music: "Cyberpunk City" - Alejandro Magaña (Mixkit, Mixkit Stock Music Free License).
```
- **Pinned:** Stadium first or squad first? Pick one.
- **Tags:** Manchester United, Old Trafford, Lord Coe, new stadium, Premier League, football business, shorts

### Джерела

- `s1` ESPN (PA), 2026-12-09: Coe: stadium goes ahead even if relegated; 100,000 seats; 15,000 homes; Norman Foster designs — <https://www.espn.com/soccer/story/_/id/50729832/man-united-old-trafford-lord-coe>
- `s2` Football Ground Guide, 2026-12-09: Coe quote 'No, it doesn't' (to MEN); ~£2bn industry estimate, club has not committed to a figure; target 2030/31; recommendation due towards end of year — <https://footballgroundguide.com/news/sebastian-coe-reveals-whether-man-utd-relegation-would-actually-affect-new-2bn-stadium-plans.html>
- `s3` ESPN, 2026-12-10: United 19th after 14 games; club-record 17 games without a clean sheet — <https://www.espn.com/soccer/story/_/id/50715981/man-united-january-transfers-mauricio-pochettino>

---

## v15_08 — Mbappé lost the Ballon d'Or by 28 points. Now: 'Kane deserved it'

**Тема:** THE 28-POINT GAP · **Статус-банер:** REPORTED · **Дата новини:** 2026-12-10 · **Формат:** interview / award reaction (no quiz)

**Логлайн:** Мбаппе програв Золотий м'яч 28 очками й тепер визнав: Кейн заслужив.

**Чому нове:** Опублікований Mbappé-контент: Golden Shoe, 7 матчів поспіль, Париж у 19; реакція на 28-очковий програш нова.

**Хук-банер:** «28 POINTS.» (TNT Sports / SI, 2026-10-27)

**Візуал:** V8 PHOTO-FINISH · акцент champagne `#C9A24B` — A vertical photo-finish line splits the frame: Kane left, Mbappé right, two point totals racing up on an odometer and stopping 28 apart; slit-scan smear on transitions; one gold hairline only.

**Музика:** «Digital Clouds» — Alejandro Magaña (Mixkit), 129 BPM, старт 20.0 с; Mixkit Stock Music Free License. Мікс: music about 20% of voice: -10 dB under speech, -4 dB in pauses, ducked

### VO і біти

| # | Роль | VO (англ.) | Кадр (джерело · момент) | Hero / фокус | Перехід | SFX |
|---|---|---|---|---|---|---|
| 1 | claim | Twenty-eight points. That was the gap between Kylian Mbappé and the Ballon d'Or. | 01: Real Madrid official media, Dec 2026 · Mbappé walks out of the tunnel, close-up | **28** @«Twenty-eight» [s2] · hi: Twenty-eight, Ballon d'Or |  | sub_drop@0.00 |
| 2 | story | Out of more than a thousand points each. That is basically a photo finish. | 02: Ballon d'Or 2026 ceremony official stream (France Football) · Wide shot of the ceremony stage in London | hi: photo finish | blur_to_text / whoosh_soft | whoosh_soft@beat start |
| 3 | story | Harry Kane got one thousand and fifty-five. Mbappé got one thousand and twenty-seven. | 03: typographic card (no footage) · photo-finish odometer 1055 / 1027 | **1055–1027** @«fifty-five» [s2] · hi: Kane, Mbappé | split_move / mech_roll under the counters | mech_roll@counter roll start |
| 4 | story | Weeks later, Mbappé finally spoke about it on American TV. His verdict: ‖ Harry Kane deserved it. | 04: CBS Sports interview clip (official channel), Dec 2026 · Mbappé seated interview, 1.5 s, captioned | hi: Harry Kane deserved it | card / music dips for the quote | camera_shutter@quote card appears |
| 5 | story | He admitted he was sad the night after. Fair. Kane had scored seventy-three goals in a season, the most since Messi's eighty-two. | 05: Bundesliga / FC Bayern official highlights 2025-26 · Kane penalty-box finish, celebration; 06: FC Bayern official media · Kane lifting the Ballon d'Or trophy on stage | **73** @«seventy-three» [s3] · hi: sad, seventy-three | dot_wipe / music lift | applause@trophy-lift frame |
| 6 | story | Lamine Yamal finished third. Two strikers and a teenager on the podium. | 07: Ballon d'Or 2026 ceremony official stream · Yamal on stage receiving the third-place applause | hi: Yamal, teenager |  |  |
| 7 | story | Even José Mourinho praised Mbappé's class and respect. | 08: Real Madrid TV press conference · Mourinho at the press table, 1.2 s | hi: class and respect |  |  |
| 8 | story | And this week Mbappé answered on the pitch, with two goals at the Emirates. | 09: UEFA official highlights, Arsenal 2-4 Real Madrid, 9 Dec 2026 · Mbappé solo goal finish (19'), single take | hi: two goals | streak / whoosh_soft | whoosh_soft@beat start |
| 9 | closer | Right winner, or wrong winner? ‖ Kane or Mbappé? | 01: Real Madrid official media, Dec 2026 · echo of frame 1 (loop) (echo кадру 01) |  |  |  |

### Publish pack

- **Title (65 симв.):** Mbappé lost the Ballon d'Or by 28 points. Now: 'Kane deserved it'
- **Description:**

```
Kane 1055, Mbappé 1027: the 2026 Ballon d'Or gap. In December Mbappé said Kane deserved it (ESPN, 10 Dec 2026).
Sources: ESPN (10 Dec 2026); TNT Sports (Oct 2026); Al Jazeera (Sep 2026); Sports Illustrated (Oct 2026).
Footage: short excerpts used for news reporting and commentary; rights remain with the owners (not licensed).
Music: "Digital Clouds" - Alejandro Magaña (Mixkit, Mixkit Stock Music Free License).
```
- **Pinned:** Kane or Mbappé: who would you have voted for?
- **Tags:** Mbappe, Harry Kane, Ballon d'Or, Real Madrid, Bayern Munich, Yamal, shorts

### Джерела

- `s1` ESPN, 2026-12-10: Mbappé told CBS 'Harry Kane deserved it'; admitted he was sad the night after — <https://www.espn.com/soccer/story/_/id/50739884/kylian-mbappe-ballon-dor-real-madrid> — ⚠ CBS interview itself not found by search on 2026-12-11; ESPN report verified by v14 research
- `s2` TNT Sports, 2026-10-27: Kane 1055 points, Mbappé 1027 (gap 28) — <https://www.tntsports.co.uk/_sto23351566/story.shtml>
- `s3` Al Jazeera, 2026-09-18: Kane 73-goal season, most since Messi's 82 in 2011-12 — <https://aljazeera.com/sports/2026/9/18/kane-not-focused-on-ballon-dor-despite-73-goal-season>
- `s4` Sports Illustrated, 2026-10-28: Mourinho: Mbappé showed class and respect — <https://www.si.com/soccer/kylian-mbappe-2026-ballon-dor-disappointment-his-fault> — ⚠ quote seen in search summary; confirm wording
- `s5` ESPN, 2026-12-10: Mbappé brace v Arsenal, 9 Dec 2026 — <https://www.espn.com/soccer/story/_/id/50740297/mbappe-goal-arsenal-real-madrid-champions-league>

---

## v15_09 — Ronaldo's league will allow 16 foreign players. He'll be 43 by then

**Тема:** SAUDI RULE CHANGE · **Статус-банер:** OFFICIAL · **Дата новини:** 2026-12-09 · **Формат:** league business / rule change (no quiz)

**Логлайн:** Саудівська ліга: 16 легіонерів з 2028-29 і 3 000 хвилин для молоді; Роналду тоді буде 43.

**Чому нове:** Роналду-контент каналу — голи/рекорди/1 000; правило 16 легіонерів ніде не було; без '1 000'.

**Хук-банер:** «10 FOREIGN STARS? NOT ENOUGH.» (ESPN, 2026-12-09)

**Візуал:** V9 SQUAD BOARD 16 · акцент volt `#D4FF3A` — A tactics board with 16 shirt slots fills one by one (10 lit, then 6 more in volt); a separate 3,000-minute progress ring for the young-players rule; age counter 41 → 43 on the Ronaldo beat.

**Музика:** «Daylight Robbery» — Michael Ramir C. (Mixkit), 120 BPM, старт 34.0 с; Mixkit Stock Music Free License. Мікс: music about 20% of voice: -10 dB under speech, -4 dB in pauses, ducked

### VO і біти

| # | Роль | VO (англ.) | Кадр (джерело · момент) | Hero / фокус | Перехід | SFX |
|---|---|---|---|---|---|---|
| 1 | claim | Saudi Arabia just decided ten foreign stars per team is not enough. The new number is sixteen. | 01: Saudi Pro League official highlights, Dec 2026 · Al Nassr attack: foreign stars combine for a goal | **16** @«sixteen» [s1] · hi: not enough, sixteen |  | sub_drop@0.00 |
| 2 | story | From the twenty twenty-eight season, every Saudi Pro League club can register sixteen foreign players. | 02: Saudi Pro League official media · SPL trophy and logo wall at a league event | hi: twenty twenty-eight, sixteen | blur_to_text / whoosh_soft | whoosh_soft@beat start |
| 3 | story | That is more foreigners than a full starting eleven, with five more for the bench. | 03: typographic card (no footage) · squad board: 11 slots lit + 5 bench slots | hi: starting eleven, five more | card / music lift |  |
| 4 | story | But there is a catch for the clubs. From next season, each club must give young Saudi players three thousand league minutes. | 04: Saudi Pro League official highlights · Young Saudi player dribbles past a defender | **3,000** @«thousand» [s1] · hi: catch, three thousand | dot_wipe / whoosh_soft | whoosh_soft@beat start |
| 5 | story | And from twenty twenty-eight, King's Cup teams must have four Saudis on the pitch. | 05: Saudi FF official highlights, King's Cup · King's Cup match, Saudi players celebrate | **4** @«four» [s1] · hi: King's Cup, four |  |  |
| 6 | story | Cristiano Ronaldo is forty-one. His Al Nassr contract runs to June twenty twenty-seven. | 06: Al Nassr official media, Dec 2026 · Ronaldo warm-up, close-up | hi: Ronaldo, forty-one | streak / music break |  |
| 7 | story | When the sixteen rule starts, he will be forty-three. ‖ Knowing Ronaldo, he will still be taking the free-kicks. | 07: Saudi Pro League official highlights · Ronaldo free-kick stance, the deep breath; 08: Saudi Pro League official highlights · Ronaldo free-kick strike, ball flight | **43** @«forty-three» [s3] · hi: forty-three, free-kicks | zoom_punch / stop-hit on '|' | ball_kick@strike frame |
| 8 | closer | So is this good for Saudi football, or bad for it? | 01: Saudi Pro League official highlights · echo of frame 1 (loop) (echo кадру 01) |  |  |  |

### Publish pack

- **Title (67 симв.):** Ronaldo's league will allow 16 foreign players. He'll be 43 by then
- **Description:**

```
The Saudi federation will raise the foreign-player limit from 10 to 16 from 2028-29, with new minutes rules for young Saudi players (ESPN, 9 Dec 2026).
Sources: ESPN (9 Dec 2026); ESPN (30 Oct 2026).
Footage: short excerpts used for news reporting and commentary; rights remain with the owners (not licensed).
Music: "Daylight Robbery" - Michael Ramir C. (Mixkit, Mixkit Stock Music Free License).
```
- **Pinned:** 16 foreigners per team: good idea or not?
- **Tags:** Ronaldo, Cristiano Ronaldo, Saudi Pro League, Al Nassr, football rules, shorts

### Джерела

- `s1` ESPN, 2026-12-09: Foreign limit 10→16 from 2028-29; 3,000 combined league minutes for Saudi U23s per club from next season; four Saudis in King's Cup from 2028-29 — <https://www.espn.com/soccer/story/_/id/50736918/saudi-pro-league-expand-foreign-players-limit-16-club>
- `s2` ESPN, 2026-10-30: Ronaldo's Al Nassr contract expires June 2027 — <https://www.espn.com/soccer/story/_/id/50326867/ac-milan-gerry-cardinale-buying-cristiano-ronaldo-al-nassr>
- `s3` Wikipedia (player profile), 2026-12-11: Ronaldo born 5 Feb 1985 (age 43 in the 2028-29 season) — <https://en.wikipedia.org/wiki/Cristiano_Ronaldo>

---

## v15_10 — Luis Enrique: 'one of our worst games.' PSG still scored at 88'

**Тема:** VILLA 1-1 PSG · **Статус-банер:** CONFIRMED · **Дата новини:** 2026-12-09 · **Формат:** interview / press-conference honesty (no quiz)

**Логлайн:** Чемпіони Європи рятуються на 88', а Луїс Енріке каже: один із найгірших матчів.

**Чому нове:** PSG у каналі — лише фінал 5-0 (v10); матч з Віллою і цитата тренера нові.

**Хук-банер:** «THE CHAMPIONS. 'ONE OF OUR WORST.'» (Al Jazeera, 2026-12-09)

**Візуал:** V10 HONESTY MIC · акцент magenta `#FF3DA8` — A single press-conference microphone silhouette sits bottom-left; quotes grow out of it as giant Anton type with a live waveform under the words; a red REC dot blinks only during the quote line.

**Музика:** «Loner» — Arulo (Mixkit), 117.5 BPM, старт 5.0 с; Mixkit Stock Music Free License. Мікс: music about 20% of voice: -10 dB under speech, -4 dB in pauses, ducked

### VO і біти

| # | Роль | VO (англ.) | Кадр (джерело · момент) | Hero / фокус | Перехід | SFX |
|---|---|---|---|---|---|---|
| 1 | claim | PSG are the champions of Europe. Their coach just called this one of their worst games. | 01: UEFA official highlights, Aston Villa 1-1 PSG, 8 Dec 2026 · Luis Enrique on the touchline, arms out in frustration | hi: champions, worst |  | sub_drop@0.00 |
| 2 | story | Aston Villa against PSG, eighth of December, Champions League. | 02: UEFA official highlights · Villa Park wide shot under lights, kick-off | hi: Villa, PSG | blur_to_text / whoosh_soft | whoosh_soft@beat start |
| 3 | story | Leon Goretzka, now a Villa player, put the home side ahead. | 03: UEFA official highlights · Goretzka goal for Villa, finish + celebration | **1-0** @«ahead» [s1] · hi: Goretzka, ahead |  |  |
| 4 | story | PSG pushed and pushed. Nothing. Eighty-seven minutes gone, still losing. | 04: UEFA official highlights · PSG shot saved by the Villa keeper; 05: UEFA official highlights · PSG player hands on head after a miss | hi: Nothing, still losing | dot_wipe / riser_short into the equaliser | riser_short@1.5 s before line end |
| 5 | story | Then Willian Pacho, a centre-back, rose for a header in the eighty-eighth minute. One-one. | 06: UEFA official highlights · Pacho header from a set piece into the net | **88'** @«eighty-eighth» [s1] · hi: Pacho, eighty-eighth | zoom_punch / stop-hit on the header | crowd_swell@0.4 s before the goal frame |
| 6 | story | Luis Enrique did not celebrate the point. He said it was one of the worst matches they had played. | 07: UEFA / PSG TV post-match interview · Luis Enrique interview, 1.5 s, captioned | hi: did not celebrate, worst matches | card / music dips for the quote | camera_shutter@quote card appears |
| 7 | story | PSG are still unbeaten: four wins, two draws, third in the table. | 08: UEFA official highlights · PSG players walk off at full time, Dembélé in frame | **4W 2D** @«four» [s1] · hi: unbeaten, third | streak / whoosh_soft | whoosh_soft@beat start |
| 8 | story | And next week they fly to Qatar for the Intercontinental Cup final on the sixteenth. | 09: FIFA official media · Intercontinental Cup trophy on a plinth | **16 DEC** @«sixteenth» [s2] · hi: Qatar, sixteenth |  |  |
| 9 | story | Brutal honesty, from a coach who just escaped with a draw. | 10: UEFA official highlights · Luis Enrique handshake with Villa coach, straight face | hi: Brutal honesty |  |  |
| 10 | closer | Is honesty like that good for a team? | 01: UEFA official highlights · echo of frame 1 (loop) (echo кадру 01) |  |  |  |

### Publish pack

- **Title (63 симв.):** Luis Enrique: 'one of our worst games.' PSG still scored at 88'
- **Description:**

```
Aston Villa 1-1 PSG, Champions League, 8 Dec 2026. Pacho equalised in the 88th minute; Luis Enrique called it one of PSG's worst matches.
Sources: Al Jazeera (9 Dec 2026); FIFA (9 Dec 2026).
Footage: short excerpts used for news reporting and commentary; rights remain with the owners (not licensed).
Music: "Loner" - Arulo (Mixkit, Mixkit Stock Music Free License).
```
- **Pinned:** Honest coach or harsh coach? What do you think?
- **Tags:** Luis Enrique, PSG, Aston Villa, Champions League, Pacho, Goretzka, shorts

### Джерела

- `s1` Al Jazeera, 2026-12-09: Aston Villa 1-1 PSG: Goretzka scored for Villa, Pacho 88' header; Luis Enrique: 'one of the worst matches that we played'; PSG 4W 2D, third — <https://aljazeera.com/sports/2026/12/9/psg-endure-one-of-their-worst-matches-says-luis-enrique-after-villa-draw>
- `s2` FIFA, 2026-12-09: Intercontinental Cup final 16 Dec, Al Rayyan (Qatar); PSG face the Palmeiras/Sundowns winner — <https://inside.fifa.com/news/qatar-host-final-matches-intercontinental-cup-2026>
