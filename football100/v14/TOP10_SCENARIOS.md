# v14 · TOP-10 сценарії

Джерело правди — `_tools/stories_data.py`; цей файл і `stories/t14_XX.json` згенеровано `_tools/build_top10.py` (перевіряє бюджет слів 115–135, тривалість 48–58 с, ≥ 4 quiz, ліміти SFX). VO, заголовки й текст на екрані — англійською; опис — українською.

**Таймкоди — оцінка** (2.75 слова/с, bm_george @1.15, як у v13); точні часи дає Whisper після озвучки. Числа у VO записані словами (чесний підрахунок слів). Ефекти референсів описано за метаданими/жанром — **перед збиранням переглянути референс покадрово** (`MONTAGE_ARCHITECTURE.md §4`).

## Зведення

| # | ID | Заголовок | Формат | Стиль (відмінний елемент) | Quiz | Слова | Тривалість |
|---|---|---|---|---|---|---|---|
| 1 | `t14_01` | Mbappé needed 4 minutes. Arsenal had not done this since 1963 | news/result + quiz (v13 DOT формула) | **S1 DOT CLASSIC XL** — Найближче до Vinícius p05 | так (C) | 130 | 53.9 с |
| 2 | `t14_02` | Vinícius tied Puskás. Two weeks later: how many minutes did he play? | personal story / conflict + quiz | **S2 SPOTLIGHT MONO** — Чорно-біла (desat 90 %) картинка, єдиний колір у кадрі — червоне неонове кільце-прожектор навколо Vinícius | так (A) | 130 | 53.9 с |
| 3 | `t14_03` | RONALDO IS 12 GOALS FROM 1,000. THE NERVOUS MOMENT WAS NOT A MATCH | record countdown + personal story (без quiz) | **S3 ODOMETER** — Гігантський механічний лічильник 988→1000 (хромовані цифри з ember-підсвіткою), вертикальна «рейка прогресу» праворуч, що заповнюється | — | 131 | 50.6 с |
| 4 | `t14_04` | Messi scored in 7 straight World Cup games. How many goals in 2026? | personal story / season ledger + quiz | **S4 SPLIT-FLAP LEDGER** — Табло з механічними пластинками (split-flap) у кольорі ice-blue | так (B) | 116 | 48.8 с |
| 5 | `t14_05` | "Too old, too much": United said no to Kane and Rice | podcast clip (без quiz) | **S5 PODCAST STUDIO** — Подкаст-рамка | — | 131 | 50.6 с |
| 6 | `t14_06` | Emi Martínez spent six years at Villa. His verdict on Birmingham: a cemetery | interview / conflict (без quiz) | **S6 PAPER QUOTE-STAMP** — Єдине світле відео серії | — | 130 | 50.2 с |
| 7 | `t14_07` | Yamal is 19 and worth €220M. Only one player matches him | data / leaderboard + quiz | **S7 PRICE-TAG LEADERBOARD** — Лідерборд | так (C) | 127 | 52.8 с |
| 8 | `t14_08` | Rooney is King of the Jungle. United are 19th | show/appearance + contrast (без quiz) | **S8 SHOWBIZ CROWN SPLIT** — Горизонтальний спліт | — | 127 | 49.1 с |
| 9 | `t14_09` | Mbappé left Nike after 20 years. His new boots are sprayed on | brand story / player business (без quiz) | **S9 PRODUCT-AD COLOUR BLOCK** — Мова продуктової реклами (Beats/Nike) | — | 129 | 49.9 с |
| 10 | `t14_10` | United fans blocked the bus. How late did kick-off start? | conflict + quiz | **S10 CONTROL ROOM TICKER** — «Диспетчерська» | так (B) | 135 | 55.8 с |

Quiz: 5 із 10, правильні літери: C, A, B, C, B (без шаблону). Музика: 10 різних треків. Акценти: ember, ember-mono, chrome, ice, magenta, paper, volt, champagne, ember-block, amber.

---

## 1. `t14_01` — Mbappé needed 4 minutes. Arsenal had not done this since 1963

- **Logline:** Mbappé і Мадрид забивають Арсеналу 4 голи в першому таймі на «Емірейтс» — уперше вдома з жовтня 1963; глядач угадує рік.
- **Чому зараз:** Матч 9 грудня 2026 (2 дні тому); Mbappé — топ-герой каналу (медіана 707); Арсенал — лідер АПЛ, UK-аудиторія.
- **Герої:** Kylian Mbappé (головний), Jude Bellingham, Yan Diomande, Mikel Arteta, José Mourinho
- **Формат:** news/result + quiz (v13 DOT формула) · **Статус:** CONFIRMED · **Дата новини:** 2026-12-09
- **Стиль:** S1 DOT CLASSIC XL (акцент `ember` #FF5620). **Відмінний елемент:** Найближче до Vinícius p05: ink-панелі, червона крапка, hero-слова 260 px (на 30 % більші за v13), A/B/C quiz; унікальний елемент — хафтон-флешбек «1963» (чорно-білий растр) і великий лічильник років 1963→2026.

### Референси для відтворення

| Референс | Що там (інтерпретація) | Що копіюємо і як робимо своїм |
|---|---|---|
| [About Football p05 (own), 2026-12-07, 839](https://www.youtube.com/shorts/VWyiCc129zY) | весь каркас: claim → A/B/C → story → lock-in → 2.5 с тиші → reveal; quiz-картка з пігулкою; hero-слова з крапкою | беремо як є, але hero-шрифт Anton 260 px замість Poppins 200, пігулка питання — вище (y 150–230), кожна відповідь має неонову обводку ember 2 px з glow 12 px |
| [UEFA «Mbappé cooked», 2026-12-10, 1.46M, 11 s](https://www.youtube.com/shorts/4nVlKgzaY0U) | однокадровий payoff: дриблінг повністю в кадрі, без склейок, реакція в назві | для голу 19': один безперервний шот 3.5 с, speed-ramp 1.0→0.55 за 0.4 с до удару, ball_marker на Mbappé; без склейки всередині дії |

### Структура (8 бітів) і VO — 130 слів, ≈ 53.9 с

| Біт | Роль | Таймкод (оцінка) | VO (англ.) | Перехід |
|---|---|---|---|---|
| 1 | claim | 00.00–03.13 | Kylian Mbappé needed four minutes to break Arsenal. | cut / dissolve 4–6 fr |
| 2 | quiz_q | 03.13–12.11 | When did Arsenal last concede four in a home first half? A, nineteen eighty-seven. B, two thousand and eight. C, nineteen sixty-three. | cut / dissolve 4–6 fr |
| 3 | story | 12.11–17.06 | Arsenal arrived top of the league. Madrid arrived five from five in Europe. | halftone |
| 4 | story | 17.06–21.64 | Inside four minutes it was two-nil: Mbappé, then Diomande after Camavinga's run. | dot_wipe |
| 5 | story | 21.64–27.31 | Minute nineteen: one Valverde long ball, Mbappé outran Konsa and finished. Mourinho's verdict: crazy, crazy. | cut / dissolve 4–6 fr |
| 6 | story | 27.31–33.35 | Ødegaard and Gyökeres pulled two back, then Bellingham scored on half-time. Four conceded before the break. | streak |
| 7 | story | 33.35–42.30 | Madrid are six from six. Arsenal are winless in six, out of the top eight, and somehow still four points clear in the league. | cut / dissolve 4–6 fr |
| 8 | lock_in | 42.30–43.97 | Lock in your answer. | cut / dissolve 4–6 fr |
| 8 | think | 43.97–46.47 | *(2.5 с тиші — think: голос мовчить, музика на гап-рівні, без SFX і субтитрів)* | cut / dissolve 4–6 fr |
| 8 | reveal | 46.47–51.06 | The answer is C. Nineteen sixty-three. Sixty-three years, gone in forty-five minutes. | cut / dissolve 4–6 fr |
| 8 | closer | 51.06–53.93 | Did you pick C? | cut / dissolve 4–6 fr |

**Повний VO-скрипт:**

> Kylian Mbappé needed four minutes to break Arsenal. When did Arsenal last concede four in a home first half? A, nineteen eighty-seven. B, two thousand and eight. C, nineteen sixty-three. Arsenal arrived top of the league. Madrid arrived five from five in Europe. Inside four minutes it was two-nil: Mbappé, then Diomande after Camavinga's run. Minute nineteen: one Valverde long ball, Mbappé outran Konsa and finished. Mourinho's verdict: crazy, crazy. Ødegaard and Gyökeres pulled two back, then Bellingham scored on half-time. Four conceded before the break. Madrid are six from six. Arsenal are winless in six, out of the top eight, and somehow still four points clear in the league. Lock in your answer. The answer is C. Nineteen sixty-three. Sixty-three years, gone in forty-five minutes. Did you pick C?

### Шот-лист (реальні кадри першими)

| Біт | Кліп | Джерело | Момент | TC / хвилина |
|---|---|---|---|---|
| 1 (claim) | 01 | UEFA/BT Sport/Real Madrid official highlights, Arsenal 2-4 Real Madrid, 9 Dec 2026 | Mbappé opener, strike + celebration | ~2' |
| 2 (quiz_q) | 02 | same highlights | Arsenal players heads down after 2nd goal | ~4' |
| 2 (quiz_q) | 03 | same | Arteta on touchline | TBD |
| 3 (story) | 04 | Premier League official / Arsenal archive, Nov–Dec 2026 | Arsenal celebration earlier this season | TBD |
| 3 (story) | 05 | UEFA archive | Madrid team line-up pre-match, 9 Dec | TBD |
| 4 (story) | 06 | official highlights | Camavinga run + Diomande tap-in | ~4' |
| 5 (story) | 07 | official highlights | Valverde ball → Mbappé solo → finish | 19' |
| 5 (story) | 08 | TNT Sports post-match (ref 8bH3oPVvWm4) | Mourinho "crazy, crazy" — 1.2 s, captioned | post-match |
| 6 (story) | 09 | official highlights | Ødegaard 13' / Gyökeres 38' quick pair | 13', 38' |
| 6 (story) | 10 | official highlights | Bellingham 45' goal | 45' |
| 7 (story) | 11 | UEFA | Madrid players at full time | TBD |
| 7 (story) | 12 | Sky/PL graphics-free shot | Emirates empty seats / Arteta walking off | TBD |
| 8 (lock_in) | 13 | same | Mbappé freeze, slow push-in | TBD |
| 8 (think) | 13 | same | freeze continues (hourglass) | TBD |
| 8 (reveal) | 14 | archive photo/clip of Highbury 1963 — only if public-domain/licensed; else halftone typographic card | 1963 card | TBD |
| 8 (closer) | 01 | same | echo of frame 1 (loop) | TBD |

### Текст на екрані

| Біт | Hero / кікер / sub (джерело + дата) |
|---|---|
| 1 (claim) | **hook:** MBAPPÉ NEEDED FOUR MINUTES. · **status:** CONFIRMED · **sub:** Champions League · 9 Dec 2026 |
| 2 (quiz_q) | **quiz_card:** WHEN DID ARSENAL LAST CONCEDE 4 IN A HOME FIRST HALF? · **options:** A 1987 · B 2008 · C 1963 |
| 3 (story) | **kicker:** Before kick-off · **hero:** 5/5 · **sub:** Madrid in the league phase · UEFA · 9 Dec 2026 |
| 4 (story) | **kicker:** Minute four · **hero:** 2-0 · **sub:** ESPN · 9 Dec 2026 |
| 5 (story) | **kicker:** The solo goal · **hero:** 19' · **sub:** Mourinho to TNT · 9 Dec 2026 |
| 6 (story) | **kicker:** Half-time · **hero:** 2-4 · **sub:** ESPN · 9 Dec 2026 |
| 7 (story) | **kicker:** The table · **hero:** +4 · **sub:** PL table after 14 games · ESPN · 11 Dec 2026 |
| 8 (reveal) | **answer:** C · 1963 · **sub:** ESPN · 9 Dec 2026 |

### Quiz

- Питання (картка): **WHEN DID ARSENAL LAST CONCEDE 4 IN A HOME FIRST HALF?** · пігулка: `ARSENAL: LAST TIME?`
- A: 1987 · B: 2008 · C: 1963 → **правильна C (1963)**
- Джерело відповіді: ESPN, 9 Dec 2026 (“for the first time since October 1963”)
- Перевірка: відповідь не звучить і не показується до reveal; у день публікації перевірити ще раз.

### SFX cue sheet

| Біт | Коли | SFX | Рівень vs VO | Навіщо |
|---|---|---|---|---|
| 1 (00.00–03.13) | 0.00 | `sub_drop` — Sub drop / bass hit | -18 dB | посадка хук-тайтлу на перше слово |
| 2 (03.13–12.11) | at A/B/C | `ui_tick` — UI tick | -28 dB | по 1 тіку на появу кожного рядка (-28 dB) |
| 4 (17.06–21.64) | beat start | `whoosh_soft` — Air whoosh (soft) | -22 dB | dot_wipe на межі біту |
| 4 (17.06–21.64) | goal frame | `crowd_swell` — Crowd roar swell | -22 dB | лише якщо звук трансляції вимкнено; -20 dB |
| 5 (21.64–27.31) | strike frame | `ball_kick` — Ball strike | -14 dB | тільки якщо в кліпі немає власного звуку удару; -14 dB |
| 8 (46.47–51.06) | reveal-0.15 | `card_ding` — Card ding | -16 dB | -16 dB, атака до голосу |

### Музика

- **Electro Dreams** — Arulo (Mixkit (id 190)), 120 BPM, настрій: minimal tech pulse, build+drop. Локально: `v13/music/dot-electro-dreams.mp3`. Посилання: https://mixkit.co/free-stock-music/tag/electronic/. Ліцензія: Mixkit Stock Music Free License, no attribution.
- Старт у треку: 5.75 с. План: drop (15.75 s у треку) лягає на 10.0 s відео — момент «2-0 за 4 хвилини»; другий підйом — у think-паузі (+6 dB гап-рівень), стоп-хіт на reveal.
- Мікс: VO −16 LUFS (стем), музика під VO −14 dB відносно VO (≈ 20 % гучності), у паузах/think +6 dB (гап-рівень −8 dB vs VO), sidechain-ducking (`design_system/MUSIC.md §3`).

### Публікація (не публікуємо в цій задачі)

- **Title:** Mbappé needed 4 minutes. Arsenal had not done this since 1963
- **Description:**

```
Real Madrid scored four first-half goals at the Emirates on 9 Dec 2026. Guess the year before the end.
Sources: ESPN, 9 Dec 2026 (match report); ESPN, 10 Dec 2026 (Mourinho quote); PL table via ESPN, 11 Dec 2026.
Footage: short excerpts for news reporting and commentary; rights remain with the owners.
Music: "Electro Dreams" — Arulo (Mixkit).
```
- **Tags:** Mbappe, Real Madrid, Arsenal, Champions League, Bellingham, Arteta, football quiz, shorts
- **Pinned comment:** Did you get it before the reveal? A, B or C 👇 Next quiz drops tomorrow.

### Унікальність і права

- **Унікальність:** Найближче до Vinícius p05: ink-панелі, червона крапка, hero-слова 260 px (на 30 % більші за v13), A/B/C quiz; унікальний елемент — хафтон-флешбек «1963» (чорно-білий растр) і великий лічильник років 1963→2026.
- **Права на кадри:** Матчеві кадри — короткі (≤ 3.5 с) уривки офіційних хайлайтів UEFA/клубів для новинного коментаря; не більше 6 уривків, без звуку коментатора довше 1 с; 1963 — лише ліцензоване/PD фото, інакше типографічна картка. Content ID-ризик: середній (UEFA). Цитата Mourinho — 1.2 с з TNT із підписом джерела.

### Джерела

- n01: [ESPN match report](https://www.espn.com/soccer/story/_/id/50734994/champions-league-madrid-kylian-mbappe-rips-arsenal-apart) — 2026-12-09
- n02: [ESPN Mbappé goal / Mourinho](https://www.espn.com/soccer/story/_/id/50740297/mbappe-goal-arsenal-real-madrid-champions-league) — 2026-12-10
- n03: [ESPN Arsenal winless six](https://www.espn.com/soccer/story/_/id/50735971/arsenal-real-madrid-start-mikel-arteta-champions-league) — 2026-12-09
- n61: [ESPN PL table](https://www.espn.com/soccer/standings/_/league/eng.1) — 2026-12-11

---

## 2. `t14_02` — Vinícius tied Puskás. Two weeks later: how many minutes did he play?

- **Logline:** Через два тижні після того, як Vinícius зрівнявся з Пушкашем, він не вийшов на поле в перемозі 4-2 над Арсеналом, а Арсенал, за повідомленнями, відмовився від трансферу.
- **Чому зараз:** Матч 9 грудня, цитати Courtois 10 грудня, звіт The Athletic через Sky — 11 грудня (сьогодні). Пряме продовження найуспішнішого відео v13.
- **Герої:** Vinícius Júnior (головний), José Mourinho, Thibaut Courtois, Mbappé (фон)
- **Формат:** personal story / conflict + quiz · **Статус:** CONFIRMED · **Дата новини:** 2026-12-11
- **Стиль:** S2 SPOTLIGHT MONO (акцент `ember` #FF5620). **Відмінний елемент:** Чорно-біла (desat 90 %) картинка, єдиний колір у кадрі — червоне неонове кільце-прожектор навколо Vinícius; переходи — «iris» (коло прожектора стискається до крапки і відкривається на наступному шоті).

### Референси для відтворення

| Референс | Що там (інтерпретація) | Що копіюємо і як робимо своїм |
|---|---|---|
| [TNT Sports «Mourinho's brilliant response on Mbappé», 2026-12-09, 295k, 46 s](https://www.youtube.com/shorts/8bH3oPVvWm4) | прес-конференція: питання репортера → відповідь, субтитри вшиті | беремо структуру «питання → відповідь Mourinho» для цитати «no room», але як текстову цитату на чорному тлі з прожектором (без відео прес-конференції довше 1.5 с) |
| [About Football p05 (own), 839](https://www.youtube.com/shorts/VWyiCc129zY) | quiz-механіка, Vinícius як герой | той самий герой, інша емоція: замість голу — лава; quiz-картка в моно-версії (біла на чорному, правильна відповідь — червона) |

### Структура (8 бітів) і VO — 130 слів, ≈ 53.9 с

| Біт | Роль | Таймкод (оцінка) | VO (англ.) | Перехід |
|---|---|---|---|---|
| 1 | claim | 00.00–04.95 | Two weeks ago Vinícius tied Puskás. On Wednesday he never left the bench. | cut / dissolve 4–6 fr |
| 2 | quiz_q | 04.95–12.47 | How many minutes did he play as Madrid won four-two at Arsenal? A, zero. B, twelve. C, thirty-one. | cut / dissolve 4–6 fr |
| 3 | story | 12.47–15.97 | Mbappé scored twice. Bellingham scored. Even Yan Diomande scored. | iris |
| 4 | story | 15.97–21.64 | Mourinho said he had no room for Vinícius, Endrick, Brahim or Bernardo Silva, and apologised. | cut / dissolve 4–6 fr |
| 5 | story | 21.64–27.31 | This season: three goals and three assists in seventeen games. His ninth season in Madrid. | iris |
| 6 | story | 27.31–35.90 | This week, The Athletic reported Arsenal had dropped interest. ESPN says a fee above one hundred and thirty million euros was the obstacle. | cut / dissolve 4–6 fr |
| 7 | story | 35.90–42.30 | Courtois says he has not suddenly lost his quality. Mourinho says he plays against Osasuna on Sunday. | cut / dissolve 4–6 fr |
| 8 | lock_in | 42.30–43.97 | Lock in your answer. | cut / dissolve 4–6 fr |
| 8 | think | 43.97–46.47 | *(2.5 с тиші — think: голос мовчить, музика на гап-рівні, без SFX і субтитрів)* | cut / dissolve 4–6 fr |
| 8 | reveal | 46.47–49.60 | The answer is A. Zero minutes. Unused substitute. | cut / dissolve 4–6 fr |
| 8 | closer | 49.60–53.93 | Sunday, Osasuna. Does he start? Yes or no? | cut / dissolve 4–6 fr |

**Повний VO-скрипт:**

> Two weeks ago Vinícius tied Puskás. On Wednesday he never left the bench. How many minutes did he play as Madrid won four-two at Arsenal? A, zero. B, twelve. C, thirty-one. Mbappé scored twice. Bellingham scored. Even Yan Diomande scored. Mourinho said he had no room for Vinícius, Endrick, Brahim or Bernardo Silva, and apologised. This season: three goals and three assists in seventeen games. His ninth season in Madrid. This week, The Athletic reported Arsenal had dropped interest. ESPN says a fee above one hundred and thirty million euros was the obstacle. Courtois says he has not suddenly lost his quality. Mourinho says he plays against Osasuna on Sunday. Lock in your answer. The answer is A. Zero minutes. Unused substitute. Sunday, Osasuna. Does he start? Yes or no?

### Шот-лист (реальні кадри першими)

| Біт | Кліп | Джерело | Момент | TC / хвилина |
|---|---|---|---|---|
| 1 (claim) | 01 | Real Madrid/UEFA archive, Real Madrid 5-1 PSV, 24 Nov 2026 | Vinícius 87' finish (callback to p05) | 87' |
| 1 (claim) | 02 | UEFA/broadcaster highlights Arsenal 2-4 Madrid | Madrid bench wide shot, Vinícius in bib | TBD |
| 2 (quiz_q) | 03 | same | Madrid celebrating 4-2, Vinícius not in frame | TBD |
| 3 (story) | 04 | official highlights | Mbappé goal | 2', 19' |
| 3 (story) | 05 | same | Bellingham goal | 45' |
| 3 (story) | 06 | same | Diomande tap-in | ~4' |
| 4 (story) | 07 | broadcaster post-match | Mourinho at press conference (1.5 s, no audio), quote as text | post-match |
| 5 (story) | 08 | LaLiga/UEFA highlights 2026-27 | Vinícius miss / frustration moment | TBD |
| 6 (story) | 09 | Arsenal/PL archive | Emirates exterior / Arsenal crest (no player) | TBD |
| 6 (story) | 10 | Real Madrid archive | Vinícius close-up, training | TBD |
| 7 (story) | 11 | Real Madrid official | Courtois + Vinícius together, celebration archive | TBD |
| 8 (lock_in) | 12 | same | Vinícius on bench, freeze, spotlight closes | TBD |
| 8 (think) | 12 | same | freeze, spotlight ring breathes | TBD |
| 8 (reveal) | 12 | same | spotlight snaps to full red ring | TBD |
| 8 (closer) | 01 | same | echo frame 1 | TBD |

### Текст на екрані

| Біт | Hero / кікер / sub (джерело + дата) |
|---|---|
| 1 (claim) | **hook:** VINÍCIUS DID NOT GET OFF THE BENCH. · **status:** CONFIRMED · **sub:** Arsenal 2-4 Real Madrid · 9 Dec 2026 |
| 2 (quiz_q) | **quiz_card:** HOW MANY MINUTES DID VINÍCIUS PLAY? · **options:** A 0 · B 12 · C 31 |
| 3 (story) | **kicker:** Madrid's scorers · **hero:** 4 · **sub:** ESPN · 9 Dec 2026 |
| 4 (story) | **kicker:** Mourinho · **hero:** NO ROOM · **sub:** Post-match · ESPN · 10 Dec 2026 |
| 5 (story) | **kicker:** 2026-27 · **hero:** 3+3 · **sub:** 17 games · ESPN · 10 Dec 2026 |
| 6 (story) | **kicker:** REPORTED · **hero:** €130M+ · **sub:** The Athletic via Sky Sports · 11 Dec 2026 · ESPN |
| 7 (story) | **kicker:** Next · **hero:** SUNDAY · **sub:** v Osasuna · ESPN · 10 Dec 2026 |
| 8 (reveal) | **answer:** A · 0 MINUTES · **sub:** ESPN · 10 Dec 2026 |

### Quiz

- Питання (картка): **HOW MANY MINUTES DID VINÍCIUS PLAY?** · пігулка: `VINI: MINUTES?`
- A: 0 · B: 12 · C: 31 → **правильна A (0 MINUTES)**
- Джерело відповіді: ESPN, 10 Dec 2026 (unused substitute)
- Перевірка: відповідь не звучить і не показується до reveal; у день публікації перевірити ще раз.

### SFX cue sheet

| Біт | Коли | SFX | Рівень vs VO | Навіщо |
|---|---|---|---|---|
| 1 (00.00–04.95) | 0.00 | `sub_drop` — Sub drop / bass hit | -18 dB | хук |
| 1 (00.00–04.95) | cut to bench | `boot_steps` — Boot steps (tunnel) | -24 dB | тихі кроки/тиша лави, -24 dB, 0.8 с |
| 2 (04.95–12.47) | at A/B/C | `ui_tick` — UI tick | -28 dB | 3 тіки -28 dB |
| 4 (15.97–21.64) | quote card | `camera_shutter` — Camera shutter | -22 dB | прес-цитата як фото-картка, -22 dB |
| 8 (46.47–49.60) | reveal-0.15 | `card_ding` — Card ding | -16 dB | -16 dB |

### Музика

- **Cyberpunk City** — Alejandro Magaña (A. M.) (Mixkit), 100 BPM, настрій: dark synth, moody, pulsed bass after ~20 s. Локально: `v13/music/synth-cyberpunk-city.mp3`. Посилання: https://mixkit.co/free-stock-music/tag/synth/. Ліцензія: Mixkit Stock Music Free License, no attribution.
- Старт у треку: 0.0 с. План: темний синт; пульсований бас після ~20 s треку припадає на «The Athletic reported» (≈20 s відео) — підйом напруги; у think-паузі бас лишається, хай-хет зникає.
- Мікс: VO −16 LUFS (стем), музика під VO −14 dB відносно VO (≈ 20 % гучності), у паузах/think +6 dB (гап-рівень −8 dB vs VO), sidechain-ducking (`design_system/MUSIC.md §3`).

### Публікація (не публікуємо в цій задачі)

- **Title:** Vinícius tied Puskás. Two weeks later: how many minutes did he play?
- **Description:**

```
Real Madrid won 4-2 at Arsenal on 9 Dec 2026. Where was Vinícius? Guess before the end.
Sources: ESPN, 9–10 Dec 2026; The Athletic via Sky Sports paper talk, 11 Dec 2026 (REPORTED).
Footage: short excerpts for commentary; rights with owners.
Music: "Cyberpunk City" — Alejandro Magaña (Mixkit).
```
- **Tags:** Vinicius, Real Madrid, Arsenal, Mourinho, Champions League, transfer news, football quiz, shorts
- **Pinned comment:** Does Vinícius start on Sunday? 👇 Yes or no.

### Унікальність і права

- **Унікальність:** Чорно-біла (desat 90 %) картинка, єдиний колір у кадрі — червоне неонове кільце-прожектор навколо Vinícius; переходи — «iris» (коло прожектора стискається до крапки і відкривається на наступному шоті).
- **Права на кадри:** Як T01; кадри лави — 2–3 с з трансляції/офіційних хайлайтів. Трансферна частина — REPORTED (плашка амбер). Без зображень Vinícius у приватному житті.

### Джерела

- n04: [ESPN Courtois/Vinícius](https://www.espn.com/soccer/story/_/id/50741115/thibaut-courtois-vinicius-junior-real-madrid) — 2026-12-10
- n36: [Sky Sports paper talk (The Athletic)](https://www.skysports.com/football/transfer-paper-talk) — 2026-12-11
- n01: [ESPN match report](https://www.espn.com/soccer/story/_/id/50734994/champions-league-madrid-kylian-mbappe-rips-arsenal-apart) — 2026-12-09

---

## 3. `t14_03` — RONALDO IS 12 GOALS FROM 1,000. THE NERVOUS MOMENT WAS NOT A MATCH

- **Logline:** Ronaldo забив 988-й гол; до тисячі — 12. Але найбільше він хвилювався, дивлячись, як тренується його 16-річний син.
- **Чому зараз:** Гол 4 грудня; цитата Postecoglou 3–4 грудня; наступні матчі Al Nassr — щотижня; Ronaldo — найчастіший герой каналу (макс 1242 — теж про 1000).
- **Герої:** Cristiano Ronaldo (головний), Cristiano Ronaldo Jr, Ange Postecoglou, João Félix
- **Формат:** record countdown + personal story (без quiz) · **Статус:** CONFIRMED · **Дата новини:** 2026-12-04
- **Стиль:** S3 ODOMETER (акцент `chrome` #D9DEE5). **Відмінний елемент:** Гігантський механічний лічильник 988→1000 (хромовані цифри з ember-підсвіткою), вертикальна «рейка прогресу» праворуч, що заповнюється; кожен біт = перекат цифри. Без quiz: відкрита петля «12 to go».

### Референси для відтворення

| Референс | Що там (інтерпретація) | Що копіюємо і як робимо своїм |
|---|---|---|
| [FIFA «Record Breaker! Mbappé becomes France's all-time top scorer», 2026-12-04, 117k, 37 s](https://www.youtube.com/shorts/af6hbHyQn34) | коментар трансляції + велике «рекордне» число | замість статичного супера — механічний odometer, що перекочується на кожне спокене число; коментаторський звук не використовуємо |
| [Panenka Shorts «Bellingham heartwarming moment with brother», 2026-11-13, 93k](https://www.youtube.com/shorts/kGiPcLxJoNY) | сімейний момент як емоційний поворот | поворот на синові: тихий біт, музика падає до −20 dB, лічильник гасне до 30 % |

### Структура (8 бітів) і VO — 131 слів, ≈ 50.6 с

| Біт | Роль | Таймкод (оцінка) | VO (англ.) | Перехід |
|---|---|---|---|---|
| 1 | claim | 00.00–03.13 | Cristiano Ronaldo is twelve goals from one thousand. | cut / dissolve 4–6 fr |
| 2 | story | 03.13–10.26 | Goal nine hundred and eighty-eight came on the fourth of December: a João Félix corner, a header, sixty-first minute. | streak |
| 3 | story | 10.26–18.48 | He is forty-one, and he has scored thirty-one goals in twenty twenty-six alone. Most strikers would take that as a career season. | cut / dissolve 4–6 fr |
| 4 | story | 18.48–23.06 | He is also the first player to score at six World Cups. | card |
| 5 | story | 23.06–28.37 | But the most nervous he has looked all season was not in a match. | cut / dissolve 4–6 fr |
| 6 | story | 28.37–40.96 | Coach Ange Postecoglou says Ronaldo was visibly nervous watching his son, sixteen, train with the first team. Junior plays for the under-seventeens. Dad has scored at six World Cups, and watching was apparently harder. | cut / dissolve 4–6 fr |
| 7 | story | 40.96–45.90 | My maths: at his twenty twenty-six rate, goal one thousand arrives around April. | cut / dissolve 4–6 fr |
| 8 | closer | 45.90–50.60 | Twelve to go. Before April or after? Your call. | cut / dissolve 4–6 fr |

**Повний VO-скрипт:**

> Cristiano Ronaldo is twelve goals from one thousand. Goal nine hundred and eighty-eight came on the fourth of December: a João Félix corner, a header, sixty-first minute. He is forty-one, and he has scored thirty-one goals in twenty twenty-six alone. Most strikers would take that as a career season. He is also the first player to score at six World Cups. But the most nervous he has looked all season was not in a match. Coach Ange Postecoglou says Ronaldo was visibly nervous watching his son, sixteen, train with the first team. Junior plays for the under-seventeens. Dad has scored at six World Cups, and watching was apparently harder. My maths: at his twenty twenty-six rate, goal one thousand arrives around April. Twelve to go. Before April or after? Your call.

### Шот-лист (реальні кадри першими)

| Біт | Кліп | Джерело | Момент | TC / хвилина |
|---|---|---|---|---|
| 1 (claim) | 01 | Al Nassr/SPL official highlights, Al Nassr 1-0 Al Qadsiah, 4 Dec 2026 | header goal 988 + celebration | 61' |
| 2 (story) | 02 | same | Félix corner delivery | 60' |
| 2 (story) | 01 | same | header from second angle | 61' |
| 3 (story) | 03 | Al Nassr/Portugal 2026 archive | quick 3-goal montage 2026 (3 × 0.8 s) | TBD |
| 4 (story) | 04 | FIFA archive 2006–2026 | six World Cup goals, 0.5 s each | TBD |
| 5 (story) | 05 | Al Nassr training (official) | Ronaldo watching from side, arms folded | TBD |
| 6 (story) | 06 | Al Nassr official social/training clip | Ronaldo Jr in training (only official club footage) | TBD |
| 6 (story) | 07 | press-conference | Postecoglou 1.5 s | TBD |
| 7 (story) | 08 | Al Nassr archive | Ronaldo celebration "siu" wide | TBD |
| 8 (closer) | 01 | same | echo frame 1, counter 988 pulses | TBD |

### Текст на екрані

| Біт | Hero / кікер / sub (джерело + дата) |
|---|---|
| 1 (claim) | **hook:** RONALDO: 12 FROM 1,000. · **status:** CONFIRMED · **counter:** 988 → 1000 |
| 2 (story) | **kicker:** Goal · **hero:** 988 · **sub:** v Al Qadsiah · ESPN tracker · 4 Dec 2026 |
| 3 (story) | **kicker:** In 2026 · **hero:** 31 · **sub:** ESPN goal tracker · 4 Dec 2026 |
| 4 (story) | **kicker:** World Cups · **hero:** 6 · **sub:** ESPN · 4 Dec 2026 |
| 5 (story) | **kicker:** Then · **hero:** NERVOUS · **sub:**  |
| 6 (story) | **kicker:** Postecoglou · **hero:** 16 · **sub:** Ronaldo Jr, U17 · ESPN · 4 Dec 2026 |
| 7 (story) | **kicker:** My estimate · **hero:** APRIL? · **sub:** 31 goals in ~330 days = 1 per ~11 days · our calc |
| 8 (closer) | **hero:** 12 · **sub:** TO GO |

### SFX cue sheet

| Біт | Коли | SFX | Рівень vs VO | Навіщо |
|---|---|---|---|---|
| 1 (00.00–03.13) | 0.00 | `sub_drop` — Sub drop / bass hit | -18 dB | хук |
| 1 (00.00–03.13) | counter | `mech_roll` — Mechanical counter roll | -24 dB | перекат лічильника, -24 dB |
| 3 (10.26–18.48) | montage | `mech_roll` — Mechanical counter roll | -24 dB | перекат цифр лічильника (S3 Odometer) |
| 6 (28.37–40.96) | beat start | `whoosh_soft` — Air whoosh (soft) | -22 dB | м'який перехід, -24 dB |
| 8 (45.90–50.60) | last word | `impact_hit` — Cinematic impact | -18 dB | один хіт на «12», -18 dB |

### Музика

- **Killers** — Kevin MacLeod (Incompetech), 105 BPM, настрій: epic orchestral-rock, starts big. Локально: `v13/music/orch-killers.mp3`. Посилання: https://incompetech.com/music/royalty-free/music.html. Ліцензія: CC BY 4.0 — attribution REQUIRED in description: "Killers" Kevin MacLeod (incompetech.com), Licensed under CC BY 4.0.
- Старт у треку: 0.0 с. План: трек «починається великим» — стартуємо з 0 s під хук; ducking −14 dB під VO; підйом у паузі перед «But the most nervous…» (≈16 s) і фінальний акорд на «Twelve to go».
- Мікс: VO −16 LUFS (стем), музика під VO −14 dB відносно VO (≈ 20 % гучності), у паузах/think +6 dB (гап-рівень −8 dB vs VO), sidechain-ducking (`design_system/MUSIC.md §3`).

### Публікація (не публікуємо в цій задачі)

- **Title:** RONALDO IS 12 GOALS FROM 1,000. THE NERVOUS MOMENT WAS NOT A MATCH
- **Description:**

```
Goal 988 came on 4 Dec 2026. Then his coach revealed what really made Ronaldo nervous.
Sources: ESPN goal tracker, 4 Dec 2026; ESPN (Postecoglou on Ronaldo Jr), 4 Dec 2026. Estimate of the date of goal 1,000 is our own calculation, not a forecast.
Music: "Killers" Kevin MacLeod (incompetech.com), Licensed under Creative Commons: By Attribution 4.0 License, http://creativecommons.org/licenses/by/4.0/
```
- **Tags:** Ronaldo, Cristiano Ronaldo, 1000 goals, Al Nassr, Ronaldo Jr, Saudi Pro League, football, shorts
- **Pinned comment:** Goal 1,000: before April or after? 👇

### Унікальність і права

- **Унікальність:** Гігантський механічний лічильник 988→1000 (хромовані цифри з ember-підсвіткою), вертикальна «рейка прогресу» праворуч, що заповнюється; кожен біт = перекат цифри. Без quiz: відкрита петля «12 to go».
- **Права на кадри:** Кадри SPL/Al Nassr — короткі уривки; Ronaldo Jr — неповнолітній: лише офіційні кадри клубу з тренування, без крупних планів обличчя довше 1 с, без приватних/сімейних фото. Підрахунок «April» — позначено як наш розрахунок.

### Джерела

- n25: [ESPN goal tracker](https://www.espn.com/soccer/story/_/id/46751020/cristiano-ronaldo-goal-tracker-road-1000-career-goals) — 2026-12-04
- n26: [ESPN Ronaldo Jr training](https://www.espn.com/soccer/story/_/id/50683033/cristiano-ronaldo-jr-al-nassr-training) — 2026-12-04

---

## 4. `t14_04` — Messi scored in 7 straight World Cup games. How many goals in 2026?

- **Logline:** Рік Messi: рекорд чемпіонатів світу, програний фінал Іспанії, виліт Маямі в плей-оф — і скільки голів за рік?
- **Чому зараз:** Підсумок року (ESPN tracker 27 Nov), новина про переговори Маямі з Suárez 10 грудня; Messi — медіана 503 на каналі.
- **Герої:** Lionel Messi (головний), Luis Suárez, Argentina, Spain
- **Формат:** personal story / season ledger + quiz · **Статус:** REPORTED · **Дата новини:** 2026-12-10
- **Стиль:** S4 SPLIT-FLAP LEDGER (акцент `ice` #5CE1FF). **Відмінний елемент:** Табло з механічними пластинками (split-flap) у кольорі ice-blue: усі числа «перегортаються»; рядки сезону складаються в «гросбух» 2026; quiz-варіанти теж на пластинках.

### Референси для відтворення

| Референс | Що там (інтерпретація) | Що копіюємо і як робимо своїм |
|---|---|---|
| [GOAL «Harry Kane's legendary football knockout game», 2026-10-27, 2.37M, 57 s](https://www.youtube.com/shorts/PYdxBlPGBz4) | швидкий ритм питань, варіанти один за одним, рішення без пауз | варіанти A/B/C читаються в рівному ритмі 0.9 с, кожен перегортається пластинкою; рядки сезону — так само швидко |
| [ESPN FC «Messi on extending his Inter Miami contract», 2026-12-08, 26k](https://www.youtube.com/shorts/0ZvqqGgtCk4) | реакція Messi на питання про контракт | 1.2 с реакції як фінальний «emotion shot» перед lock-in (з підписом джерела) — якщо Content ID дозволить; інакше архів Маямі |

### Структура (8 бітів) і VO — 116 слів, ≈ 48.8 с

| Біт | Роль | Таймкод (оцінка) | VO (англ.) | Перехід |
|---|---|---|---|---|
| 1 | claim | 00.00–05.31 | Lionel Messi scored in seven straight World Cup games. He still lost the final. | cut / dissolve 4–6 fr |
| 2 | quiz_q | 05.31–12.11 | So how many goals did he score in twenty twenty-six? A, twenty-nine. B, forty-one. C, fifty-two. | cut / dissolve 4–6 fr |
| 3 | story | 12.11–16.33 | This summer he became the outright all-time World Cup top scorer. | card |
| 4 | story | 16.33–21.28 | Then, on the nineteenth of July, Spain beat Argentina one-nil after extra time. | cut / dissolve 4–6 fr |
| 5 | story | 21.28–26.59 | Back in Miami, the playoffs lasted two games: three-nil and one-nil defeats to Columbus. | streak |
| 6 | story | 26.59–30.08 | Forty-nine games this year, and nineteen assists on top. | cut / dissolve 4–6 fr |
| 7 | story | 30.08–36.85 | Now Miami are still negotiating with Luis Suárez, who is thirty-nine and produced seventeen goals and twelve assists. | cut / dissolve 4–6 fr |
| 8 | lock_in | 36.85–38.52 | Lock in your answer. | cut / dissolve 4–6 fr |
| 8 | think | 38.52–41.02 | *(2.5 с тиші — think: голос мовчить, музика на гап-рівні, без SFX і субтитрів)* | cut / dissolve 4–6 fr |
| 8 | reveal | 41.02–45.24 | The answer is B. Forty-one goals in forty-nine games. At thirty-nine. | cut / dissolve 4–6 fr |
| 8 | closer | 45.24–48.84 | Rate his year out of ten. | cut / dissolve 4–6 fr |

**Повний VO-скрипт:**

> Lionel Messi scored in seven straight World Cup games. He still lost the final. So how many goals did he score in twenty twenty-six? A, twenty-nine. B, forty-one. C, fifty-two. This summer he became the outright all-time World Cup top scorer. Then, on the nineteenth of July, Spain beat Argentina one-nil after extra time. Back in Miami, the playoffs lasted two games: three-nil and one-nil defeats to Columbus. Forty-nine games this year, and nineteen assists on top. Now Miami are still negotiating with Luis Suárez, who is thirty-nine and produced seventeen goals and twelve assists. Lock in your answer. The answer is B. Forty-one goals in forty-nine games. At thirty-nine. Rate his year out of ten.

### Шот-лист (реальні кадри першими)

| Біт | Кліп | Джерело | Момент | TC / хвилина |
|---|---|---|---|---|
| 1 (claim) | 01 | FIFA official World Cup 2026 highlights | Messi goal montage 3 × 0.7 s | TBD |
| 1 (claim) | 02 | FIFA | final whistle, Spain celebrate, Messi walking | TBD |
| 2 (quiz_q) | 03 | Inter Miami official | Messi celebration MLS 2026 | TBD |
| 3 (story) | 04 | FIFA | record goal + scoreboard | TBD |
| 4 (story) | 05 | FIFA | Spain winner in extra time | TBD |
| 4 (story) | 06 | FIFA | Messi on knees / medal walk | TBD |
| 5 (story) | 07 | MLS official highlights | Columbus v Miami, 21 & 27 Nov | TBD |
| 6 (story) | 08 | Inter Miami/Argentina archive | Messi assist montage 3 × 0.6 s | TBD |
| 7 (story) | 09 | Inter Miami official | Messi & Suárez celebrating together | TBD |
| 8 (lock_in) | 10 | Inter Miami | Messi close-up freeze | TBD |
| 8 (think) | 10 | same | freeze; split-flap board idles | TBD |
| 8 (reveal) | 11 | same | Messi celebration | TBD |
| 8 (closer) | 01 | same | echo frame 1 | TBD |

### Текст на екрані

| Біт | Hero / кікер / sub (джерело + дата) |
|---|---|
| 1 (claim) | **hook:** MESSI SCORED IN 7 STRAIGHT WORLD CUP GAMES. · **status:** REPORTED · **sub:** ESPN tracker · 27 Nov 2026 |
| 2 (quiz_q) | **quiz_card:** HOW MANY GOALS DID MESSI SCORE IN 2026? · **options:** A 29 · B 41 · C 52 |
| 3 (story) | **kicker:** World Cup · **hero:** No.1 · **sub:** All-time scorer · ESPN · 27 Nov 2026 |
| 4 (story) | **kicker:** 19 July · **hero:** 0-1 · **sub:** Final, a.e.t. · ESPN · 27 Nov 2026 |
| 5 (story) | **kicker:** MLS playoffs · **hero:** 0-3 · 0-1 · **sub:** v Columbus · ESPN · 10 Dec 2026 |
| 6 (story) | **kicker:** 2026 · **hero:** 49 · **sub:** games · 19 assists · ESPN · 27 Nov 2026 |
| 7 (story) | **kicker:** Still talking · **hero:** SUÁREZ · **sub:** 17G 12A · ESPN · 10 Dec 2026 |
| 8 (reveal) | **answer:** B · 41 · **sub:** ESPN tracker · 27 Nov 2026 |

### Quiz

- Питання (картка): **HOW MANY GOALS DID MESSI SCORE IN 2026?** · пігулка: `MESSI 2026 GOALS?`
- A: 29 · B: 41 · C: 52 → **правильна B (41)**
- Джерело відповіді: ESPN Messi 2026 tracker, 27 Nov 2026 (REPORTED tally: 49 games, 41 goals, 19 assists)
- Перевірка: відповідь не звучить і не показується до reveal; у день публікації перевірити ще раз.

### SFX cue sheet

| Біт | Коли | SFX | Рівень vs VO | Навіщо |
|---|---|---|---|---|
| 1 (00.00–05.31) | 0.00 | `sub_drop` — Sub drop / bass hit | -18 dB | хук |
| 2 (05.31–12.11) | at A/B/C | `split_flap` — Split-flap flutter | -26 dB | перегортання кожного рядка -26 dB |
| 4 (16.33–21.28) | winner frame | `crowd_groan` — Crowd groan | -22 dB | -22 dB, тільки якщо звук трансляції вимкнено |
| 6 (26.59–30.08) | hero | `split_flap` — Split-flap flutter | -26 dB | перегортання цифр табло (S4 Ledger) |
| 8 (41.02–45.24) | reveal-0.15 | `card_ding` — Card ding | -16 dB | -16 dB |

### Музика

- **Digital Clouds** — Alejandro Magaña (A. M.) (Mixkit (id 175)), 129 BPM, настрій: bright tech house; used on p05 Vinícius (839). Локально: `v13/music/dot-digital-clouds.mp3`. Посилання: https://mixkit.co/free-stock-music/tag/electronic/. Ліцензія: Mixkit Stock Music Free License, no attribution.
- Старт у треку: 10.0 с. План: трек p05 (найкраще відео); drop (29.9 s) — на 19.9 s відео = «Spain beat Argentina»: удар музики на поразці; гап-рівень у think; reveal — без нового хіта, лише ding.
- Мікс: VO −16 LUFS (стем), музика під VO −14 dB відносно VO (≈ 20 % гучності), у паузах/think +6 dB (гап-рівень −8 dB vs VO), sidechain-ducking (`design_system/MUSIC.md §3`).

### Публікація (не публікуємо в цій задачі)

- **Title:** Messi scored in 7 straight World Cup games. How many goals in 2026?
- **Description:**

```
Record, final, playoffs: Messi's 2026 in 50 seconds. Guess his goal total before the end.
Sources: ESPN Messi 2026 tracker, 27 Nov 2026; ESPN (Suárez talks), 10 Dec 2026.
Footage: short excerpts for commentary; rights with owners.
Music: "Digital Clouds" — Alejandro Magaña (Mixkit).
```
- **Tags:** Messi, Inter Miami, Argentina, World Cup, Suarez, MLS, football quiz, shorts
- **Pinned comment:** Your rating for Messi's 2026: out of 10 👇

### Унікальність і права

- **Унікальність:** Табло з механічними пластинками (split-flap) у кольорі ice-blue: усі числа «перегортаються»; рядки сезону складаються в «гросбух» 2026; quiz-варіанти теж на пластинках.
- **Права на кадри:** Кадри FIFA World Cup — високий Content ID-ризик: ≤ 2.5 с на уривок, максимум 4 уривки FIFA, решта — MLS/Inter Miami. Альтернатива: фото з ліцензією + typographic. Статус підсумку — REPORTED (трекер ESPN).

### Джерела

- n31: [ESPN Messi 2026 tracker](https://www.espn.com/soccer/story/_/id/47978642/lionel-messi-2026-tracker-inter-miami-argentina-games-goals-assists-stats) — 2026-11-27
- n30: [ESPN Suárez negotiations](https://www.espn.com/soccer/story/_/id/50746442/inter-miami-negotiations-luis-suarez-new-contract) — 2026-12-10

---

## 5. `t14_05` — "Too old, too much": United said no to Kane and Rice

- **Logline:** Колишній асистент Ten Hag Стів Макларен каже: Юнайтед відмовився від Кейна й Райса, бо «too old, too much». Кейн потім забив 73 і виграв «Золотий м'яч», Арсенал Райса — лідер.
- **Чому зараз:** Цитати опубліковані ESPN 9 грудня (інтерв'ю для The Jeff Stelling Show, вихід 20 січня); Юнайтед 19-й — гаряча UK-тема; формат подкаст-кліпу — топ у конкурентів (Overlap 1.56M).
- **Герої:** Harry Kane, Declan Rice, Steve McClaren, Erik ten Hag (згадка), Glazers
- **Формат:** podcast clip (без quiz) · **Статус:** REPORTED · **Дата новини:** 2026-12-09
- **Стиль:** S5 PODCAST STUDIO (акцент `magenta` #FF3EA5). **Відмінний елемент:** Подкаст-рамка: живий аудіо-waveform magenta внизу кадру, іконка мікрофона, картки цитат із підписом спікера, спліт-екран 50/50 Kane | Rice зі штампом «TOO OLD» / «TOO MUCH».

### Референси для відтворення

| Референс | Що там (інтерпретація) | Що копіюємо і як робимо своїм |
|---|---|---|
| [Rio Ferdinand Presents «Man Utd 0-4 Brentford — Rio Reacts», 2026-11-28, 457k, 61 s](https://www.youtube.com/shorts/YX7A47g1alQ) | вердикт першим реченням, студійний план, обличчя спікера | вердикт-цитата — перший кадр як картка (без відео Rio); студійна рамка = наша magenta waveform-смуга і мікрофон |
| [The Overlap «R9 names the BEST team he played for!», 2026-11-27, 1.56M, 95 s](https://www.youtube.com/shorts/u2D5ygFkXM0) | ім'я + суперлатив у назві, серійний брендинг | серійна плашка «ABOUT FOOTBALL · ON THE RECORD» (наша), назва = цитата |

### Структура (8 бітів) і VO — 131 слів, ≈ 50.6 с

| Біт | Роль | Таймкод (оцінка) | VO (англ.) | Перехід |
|---|---|---|---|---|
| 1 | hook | 00.00–05.31 | Manchester United said Harry Kane and Declan Rice were too old and too expensive. | cut / dissolve 4–6 fr |
| 2 | story | 05.31–12.80 | That is Steve McClaren, Erik ten Hag's assistant at Old Trafford, in an interview recorded for The Jeff Stelling Show. | card |
| 3 | story | 12.80–18.11 | He says the coaches wanted both players. He claims the Glazers blocked the moves. | cut / dissolve 4–6 fr |
| 4 | story | 18.11–22.33 | The verdict from above, in his words: too old, too much. | cut / dissolve 4–6 fr |
| 5 | story | 22.33–28.01 | Kane went on to score seventy-three goals in a season and win the Ballon d'Or. | streak |
| 6 | story | 28.01–33.68 | Rice became the engine of the Arsenal side that is top of the league today. | cut / dissolve 4–6 fr |
| 7 | story | 33.68–39.72 | United? Nineteenth, with eleven points from fourteen games, and a club-record run without a clean sheet. | cut / dissolve 4–6 fr |
| 8 | closer | 39.72–50.60 | The full interview is out on the twentieth of January. United fans may want to sit down for it. Which miss hurts more, Kane or Rice? | cut / dissolve 4–6 fr |

**Повний VO-скрипт:**

> Manchester United said Harry Kane and Declan Rice were too old and too expensive. That is Steve McClaren, Erik ten Hag's assistant at Old Trafford, in an interview recorded for The Jeff Stelling Show. He says the coaches wanted both players. He claims the Glazers blocked the moves. The verdict from above, in his words: too old, too much. Kane went on to score seventy-three goals in a season and win the Ballon d'Or. Rice became the engine of the Arsenal side that is top of the league today. United? Nineteenth, with eleven points from fourteen games, and a club-record run without a clean sheet. The full interview is out on the twentieth of January. United fans may want to sit down for it. Which miss hurts more, Kane or Rice?

### Шот-лист (реальні кадри першими)

| Біт | Кліп | Джерело | Момент | TC / хвилина |
|---|---|---|---|---|
| 1 (hook) | 01 | Bayern/Ballon d'Or archive (Kane), Arsenal official (Rice) | split-screen Kane | Rice, both celebrating | TBD |
| 2 (story) | 02 | Man United archive 2022–23 | McClaren on touchline with Ten Hag | TBD |
| 3 (story) | 03 | Old Trafford exterior / protest banners archive | Glazers banner (no faces of private persons) | TBD |
| 4 (story) | 04 | typographic card on magenta waveform | quote card full-bleed | TBD |
| 5 (story) | 05 | Bayern official highlights 2025-26 | Kane goals 3 × 0.6 s | TBD |
| 5 (story) | 06 | Ballon d'Or ceremony (Sky ref XGjby0y9T9A) | Kane lifting trophy 1.5 s | 26 Oct 2026 |
| 6 (story) | 07 | Arsenal official | Rice tackle + celebration 2026-27 | TBD |
| 7 (story) | 08 | PL/Man United highlights Dec 2026 | United concede, players dejected | TBD |
| 8 (closer) | 01 | same | split-screen echo | TBD |

### Текст на екрані

| Біт | Hero / кікер / sub (джерело + дата) |
|---|---|
| 1 (hook) | **hook:** "TOO OLD, TOO MUCH." · **status:** REPORTED · **sub:** McClaren via ESPN · 9 Dec 2026 |
| 2 (story) | **kicker:** Who said it · **hero:** McCLAREN · **sub:** Ten Hag's assistant · ESPN · 9 Dec 2026 |
| 3 (story) | **kicker:** He claims · **hero:** BLOCKED · **sub:** REPORTED · ESPN · 9 Dec 2026 |
| 4 (story) | **quote:** "Too old, too much." · **sub:** Steve McClaren · ESPN · 9 Dec 2026 |
| 5 (story) | **kicker:** Kane since · **hero:** 73 · **sub:** goals in a season · Ballon d'Or 2026 · ESPN · 9 Dec 2026 |
| 6 (story) | **kicker:** Rice since · **hero:** 1st · **sub:** Arsenal, PL table · ESPN · 11 Dec 2026 |
| 7 (story) | **kicker:** United now · **hero:** 19th · **sub:** 11 pts after 14 · ESPN · 11 Dec 2026 |
| 8 (closer) | **hero:** KANE | RICE? · **sub:** Jeff Stelling Show · 20 Jan |

### SFX cue sheet

| Біт | Коли | SFX | Рівень vs VO | Навіщо |
|---|---|---|---|---|
| 1 (00.00–05.31) | 0.00 | `tape_start` — Tape/mic start | -22 dB | старт подкасту, -22 dB |
| 1 (00.00–05.31) | stamp 1 | `stamp_thud` — Rubber stamp thud | -18 dB | «TOO OLD» -18 dB |
| 1 (00.00–05.31) | stamp 2 | `stamp_thud` — Rubber stamp thud | -18 dB | «TOO MUCH» -18 dB |
| 4 (18.11–22.33) | quote | `stamp_thud` — Rubber stamp thud | -18 dB | штамп «REPORTED», «TOO OLD», цитата-штамп (S5, S6) |
| 5 (22.33–28.01) | trophy lift | `applause` — Applause | -24 dB | -24 dB, 1 с |

### Музика

- **King Paranoia** — Michael Ramir C. (Mixkit), 120 BPM, настрій: sparse sub-heavy drill-lite, hot-take. Локально: `v13/music/drill-king-paranoia.mp3`. Посилання: https://mixkit.co/free-stock-music/mood/ominous/. Ліцензія: Mixkit Stock Music Free License, no attribution.
- Старт у треку: 0.0 с. План: розріджений drill: бас-удари синхронні зі штампами «TOO OLD» (≈6 s) і «TOO MUCH» (≈7 s); музика глушиться до −20 dB під цитату Макларена, повертається на «Kane went on…».
- Мікс: VO −16 LUFS (стем), музика під VO −14 dB відносно VO (≈ 20 % гучності), у паузах/think +6 dB (гап-рівень −8 dB vs VO), sidechain-ducking (`design_system/MUSIC.md §3`).

### Публікація (не публікуємо в цій задачі)

- **Title:** "Too old, too much": United said no to Kane and Rice
- **Description:**

```
Steve McClaren says Man United passed on Harry Kane and Declan Rice. Then look what happened.
Sources: ESPN, 9 Dec 2026 (McClaren quotes, interview for The Jeff Stelling Show, due 20 Jan) — REPORTED; ESPN PL table, 11 Dec 2026.
Music: "King Paranoia" — Michael Ramir C. (Mixkit).
```
- **Tags:** Man United, Harry Kane, Declan Rice, McClaren, Ten Hag, Glazers, Premier League, shorts
- **Pinned comment:** Kane or Rice: which one would have changed United more? 👇

### Унікальність і права

- **Унікальність:** Подкаст-рамка: живий аудіо-waveform magenta внизу кадру, іконка мікрофона, картки цитат із підписом спікера, спліт-екран 50/50 Kane | Rice зі штампом «TOO OLD» / «TOO MUCH».
- **Права на кадри:** Аудіо подкасту не використовуємо (не вийшов; і без ліцензії) — цитати читає наш голос із підписом «REPORTED · ESPN». Кадри — короткі офіційні уривки. Твердження про Glazers — лише як «he claims».

### Джерела

- n57: [ESPN McClaren](https://www.espn.com/soccer/story/_/id/50730499/man-united-harry-kane-declan-rice-steve-mcclaren) — 2026-12-09
- n06: [Al Jazeera Kane 73-goal season](https://aljazeera.com/sports/2026/9/18/kane-not-focused-on-ballon-dor-despite-73-goal-season) — 2026-09-18
- n61: [ESPN PL table](https://www.espn.com/soccer/standings/_/league/eng.1) — 2026-12-11

---

## 6. `t14_06` — Emi Martínez spent six years at Villa. His verdict on Birmingham: a cemetery

- **Logline:** Воротар «Челсі» Емі Мартінес, шість сезонів в «Астон Віллі», назвав Бірмінгем «кладовищем, дуже потворним» на YouTube-каналі Агустіна Кревея.
- **Чому зараз:** Цитата 9 грудня; гарантована реакція UK-аудиторії (Villa, Birmingham); Martínez у нас — відео про сейв 123' (999).
- **Герої:** Emiliano Martínez (головний), Aston Villa fans, Chelsea
- **Формат:** interview / conflict (без quiz) · **Статус:** REPORTED · **Дата новини:** 2026-12-09
- **Стиль:** S6 PAPER QUOTE-STAMP (акцент `ember-on-paper` #FF5620). **Відмінний елемент:** Єдине світле відео серії: тема paper (#EDEDED), чорний Anton, величезні червоні лапки, «штамп» REPORTED, вертикальний спліт «BIRMINGHAM | LONDON» з листівковими рамками.

### Референси для відтворення

| Референс | Що там (інтерпретація) | Що копіюємо і як робимо своїм |
|---|---|---|
| [talkSPORT «Simon Jordan is not the biggest fan of I'm A Celeb», 2026-12-08, 149k, 33 s](https://www.youtube.com/shorts/B7JEhwXGw5A) | гостра думка першою фразою, одна людина, жорсткий вердикт | наша версія: цитата Martínez — перший кадр як штамп на папері, далі контекст і «fair comment?» |
| [CBS Golazo «Why'd you have to do that…», 2026-12-10, 3.04M, 12 s](https://www.youtube.com/shorts/9V9NBkrnTHM) | дружній «roast» між гравцем і студією, сміх | тон — дружній roast, без образ; закриваємо питанням до Бірмінгема |

### Структура (8 бітів) і VO — 130 слів, ≈ 50.2 с

| Біт | Роль | Таймкод (оцінка) | VO (англ.) | Перехід |
|---|---|---|---|---|
| 1 | hook | 00.00–05.31 | Emi Martínez spent six seasons at Aston Villa. His review of Birmingham: a cemetery. | cut / dissolve 4–6 fr |
| 2 | story | 05.31–10.62 | The Chelsea goalkeeper said it on Agustín Creevy's YouTube channel: a cemetery, very ugly. | card |
| 3 | story | 10.62–17.75 | He says he prefers London, and would never stay in England after he retires. Not exactly a tourism advert. | cut / dissolve 4–6 fr |
| 4 | story | 17.75–24.15 | This is the man who won the World Cup, and the Golden Glove, while playing for Villa. | dot_wipe |
| 5 | story | 24.15–32.37 | Villa fans sang his name for six seasons. They gave him a stadium that adored him. Now they get a travel review. | cut / dissolve 4–6 fr |
| 6 | story | 32.37–38.05 | He joined Chelsea on a three-year deal, so London gets him for a while yet. | cut / dissolve 4–6 fr |
| 7 | story | 38.05–45.90 | My read: his next visit to Villa Park will not be quiet, and the Holte End will have a song ready. | cut / dissolve 4–6 fr |
| 8 | closer | 45.90–50.23 | Fair comment or friendly fire? Birmingham, your move. | cut / dissolve 4–6 fr |

**Повний VO-скрипт:**

> Emi Martínez spent six seasons at Aston Villa. His review of Birmingham: a cemetery. The Chelsea goalkeeper said it on Agustín Creevy's YouTube channel: a cemetery, very ugly. He says he prefers London, and would never stay in England after he retires. Not exactly a tourism advert. This is the man who won the World Cup, and the Golden Glove, while playing for Villa. Villa fans sang his name for six seasons. They gave him a stadium that adored him. Now they get a travel review. He joined Chelsea on a three-year deal, so London gets him for a while yet. My read: his next visit to Villa Park will not be quiet, and the Holte End will have a song ready. Fair comment or friendly fire? Birmingham, your move.

### Шот-лист (реальні кадри першими)

| Біт | Кліп | Джерело | Момент | TC / хвилина |
|---|---|---|---|---|
| 1 (hook) | 01 | Aston Villa official archive | Martínez save + celebration at Villa Park | TBD |
| 2 (story) | 02 | Chelsea official 2026-27 | Martínez in Chelsea kit, training | TBD |
| 3 (story) | 03 | B-roll London skyline (licensed stock, e.g. Pexels) | London | TBD |
| 3 (story) | 04 | B-roll Birmingham city centre (licensed stock) | Birmingham | TBD |
| 4 (story) | 05 | FIFA 2022 archive | Martínez with Golden Glove / final save | TBD |
| 5 (story) | 06 | Aston Villa official | Holte End crowd singing (crowd wide) | TBD |
| 6 (story) | 07 | Chelsea official | Martínez unveiling photo/clip | TBD |
| 7 (story) | 08 | Villa Park exterior (official/stock) | stadium at night | TBD |
| 8 (closer) | 01 | same | echo frame 1; stamp returns | TBD |

### Текст на екрані

| Біт | Hero / кікер / sub (джерело + дата) |
|---|---|
| 1 (hook) | **hook:** "BIRMINGHAM IS A CEMETERY." · **status:** REPORTED · **sub:** Agustín Creevy YouTube via ESPN · 9 Dec 2026 |
| 2 (story) | **quote:** "A cemetery, very ugly." · **sub:** ESPN · 9 Dec 2026 |
| 3 (story) | **split:** BIRMINGHAM | LONDON · **sub:** ESPN · 9 Dec 2026 |
| 4 (story) | **kicker:** 2022 · **hero:** WORLD CUP · **sub:** Argentina · while at Villa |
| 5 (story) | **kicker:** Six seasons · **hero:** 6 · **sub:** Aston Villa · ESPN · 9 Dec 2026 |
| 6 (story) | **kicker:** Chelsea · **hero:** 3 YRS · **sub:** contract · ESPN · 9 Dec 2026 |
| 7 (story) | **kicker:** My read · **hero:** VILLA PARK · **sub:** opinion |
| 8 (closer) | **hero:** YOUR MOVE. · **sub:**  |

### SFX cue sheet

| Біт | Коли | SFX | Рівень vs VO | Навіщо |
|---|---|---|---|---|
| 1 (00.00–05.31) | 0.00 | `stamp_thud` — Rubber stamp thud | -18 dB | штамп цитати, -16 dB |
| 2 (05.31–10.62) | quote card | `paper_flip` — Paper flip | -24 dB | -24 dB |
| 5 (24.15–32.37) | crowd | `crowd_swell` — Crowd roar swell | -22 dB | -24 dB, натуральний спів трибун |

### Музика

- **A Sexy Assassin** — Michael Ramir C. (Mixkit), 90 BPM, настрій: reggaeton/dembow swagger. Локально: `v13/music/latin-a-sexy-assassin.mp3`. Посилання: https://mixkit.co/free-stock-music/. Ліцензія: Mixkit Stock Music Free License, no attribution.
- Старт у треку: 0.0 с. План: реггетон-свагер 90 BPM під аргентинського героя; бас-удар на кожну «штамп»-появу; −14 dB під VO; на «Villa fans sang his name» музика падає (контраст), повертається на «Fair comment».
- Мікс: VO −16 LUFS (стем), музика під VO −14 dB відносно VO (≈ 20 % гучності), у паузах/think +6 dB (гап-рівень −8 dB vs VO), sidechain-ducking (`design_system/MUSIC.md §3`).

### Публікація (не публікуємо в цій задачі)

- **Title:** Emi Martínez spent six years at Villa. His verdict on Birmingham: a cemetery
- **Description:**

```
The Chelsea keeper's words, in context. Fair comment or friendly fire?
Source: ESPN, 9 Dec 2026, citing Martínez on Agustín Creevy's YouTube channel (REPORTED).
Music: "A Sexy Assassin" — Michael Ramir C. (Mixkit).
```
- **Tags:** Emi Martinez, Aston Villa, Birmingham, Chelsea, Argentina, Premier League, football news, shorts
- **Pinned comment:** Birmingham, defend your city 👇 (keep it friendly)

### Унікальність і права

- **Унікальність:** Єдине світле відео серії: тема paper (#EDEDED), чорний Anton, величезні червоні лапки, «штамп» REPORTED, вертикальний спліт «BIRMINGHAM | LONDON» з листівковими рамками.
- **Права на кадри:** Відео з каналу Creevy не використовуємо (немає ліцензії) — лише цитата з підписом. Міські B-roll — стокові ліцензовані (Pexels/Pixabay video, записати ID). Модерація коментарів: без образ міста/людей.

### Джерела

- n56: [ESPN Emi Martínez](https://www.espn.com/soccer/story/_/id/50730919/emi-martinez-aston-villa-birmingham-chelsea-argentina) — 2026-12-09
- wiki: [Wikipedia — Emiliano Martínez (2022 World Cup, Golden Glove; accessed 2026-12-11)](https://en.wikipedia.org/wiki/Emiliano_Mart%C3%ADnez) — 2026-12-11

---

## 7. `t14_07` — Yamal is 19 and worth €220M. Only one player matches him

- **Logline:** Transfermarkt оцінює 19-річного Ямаля в €220 млн — це вершина ринку разом з ще одним гравцем; тим часом Ямаль травмований до кінця 2026.
- **Чому зараз:** Значення Transfermarkt опубліковані 11 грудня (сьогодні); травма Ямаля — 3 грудня, пропускає матчі 12 і 19 грудня; Ямаль — наш найкращий герой (1598).
- **Герої:** Lamine Yamal (головний), Erling Haaland (відповідь), Mbappé, Bellingham, Vinícius, Hansi Flick
- **Формат:** data / leaderboard + quiz · **Статус:** REPORTED · **Дата новини:** 2026-12-11
- **Стиль:** S7 PRICE-TAG LEADERBOARD (акцент `volt` #D4FF3A). **Відмінний елемент:** Лідерборд: вертикальні бари вартості з вирізаними фігурами гравців, «цінник-бирка» volt, що гойдається на нитці; quiz-відповідь — це «друга бирка», яка з'являється поруч із Yamal.

### Референси для відтворення

| Референс | Що там (інтерпретація) | Що копіюємо і як робимо своїм |
|---|---|---|
| [Real Madrid «Can you guess WHO SCORED THIS BANGER?», 2026-12-04, 218k, 6 s](https://www.youtube.com/shorts/9mMUyDo_0WY) | guess-механіка в першому кадрі, питання як заголовок | питання «only one player matches him» — уже на 2-й секунді, силуети трьох кандидатів затемнені до reveal |
| [Tifo «Who's on my head?», 2026-11-01, 1.97M](https://www.youtube.com/shorts/TytJMOVYn7Q) | дедукція за підказками | у story даємо підказки (не називаємо гравців A і B), щоб глядач міг вивести відповідь |

### Структура (8 бітів) і VO — 127 слів, ≈ 52.8 с

| Біт | Роль | Таймкод (оцінка) | VO (англ.) | Перехід |
|---|---|---|---|---|
| 1 | claim | 00.00–04.58 | Lamine Yamal is nineteen and worth two hundred and twenty million euros. | cut / dissolve 4–6 fr |
| 2 | quiz_q | 04.58–10.65 | Only one player matches him. A, Kylian Mbappé. B, Michael Olise. C, Erling Haaland. | cut / dissolve 4–6 fr |
| 3 | story | 10.65–14.87 | These are Transfermarkt's latest values, reported on the eleventh of December. | streak |
| 4 | story | 14.87–21.28 | Jude Bellingham sits at one hundred and sixty. Vinícius has slipped to one hundred and thirty, tenth. | cut / dissolve 4–6 fr |
| 5 | story | 21.28–26.22 | And the timing hurts. Yamal strained his hamstring right after scoring at Atlético. | dot_wipe |
| 6 | story | 26.22–34.08 | Barcelona say he will not play again in twenty twenty-six. A return against Espanyol on the third of January is possible. | cut / dissolve 4–6 fr |
| 7 | story | 34.08–38.30 | So the most valuable teenager in football finishes his year watching. | cut / dissolve 4–6 fr |
| 8 | lock_in | 38.30–39.97 | Lock in your answer. | cut / dissolve 4–6 fr |
| 8 | think | 39.97–42.47 | *(2.5 с тиші — think: голос мовчить, музика на гап-рівні, без SFX і субтитрів)* | cut / dissolve 4–6 fr |
| 8 | reveal | 42.47–48.15 | The answer is C. Erling Haaland, also two hundred and twenty million. Mbappé is third. | cut / dissolve 4–6 fr |
| 8 | closer | 48.15–52.84 | Who would you pay it for: Yamal or Haaland? | cut / dissolve 4–6 fr |

**Повний VO-скрипт:**

> Lamine Yamal is nineteen and worth two hundred and twenty million euros. Only one player matches him. A, Kylian Mbappé. B, Michael Olise. C, Erling Haaland. These are Transfermarkt's latest values, reported on the eleventh of December. Jude Bellingham sits at one hundred and sixty. Vinícius has slipped to one hundred and thirty, tenth. And the timing hurts. Yamal strained his hamstring right after scoring at Atlético. Barcelona say he will not play again in twenty twenty-six. A return against Espanyol on the third of January is possible. So the most valuable teenager in football finishes his year watching. Lock in your answer. The answer is C. Erling Haaland, also two hundred and twenty million. Mbappé is third. Who would you pay it for: Yamal or Haaland?

### Шот-лист (реальні кадри першими)

| Біт | Кліп | Джерело | Момент | TC / хвилина |
|---|---|---|---|---|
| 1 (claim) | 01 | Barcelona official highlights 2026-27 | Yamal dribble + goal at Atlético (pre-injury) | 3 Dec 2026 |
| 2 (quiz_q) | 02 | club official archives | three silhouettes (Mbappé, Olise, Haaland), darkened | TBD |
| 3 (story) | 03 | typographic leaderboard (Remotion) | bars rising | TBD |
| 4 (story) | 04 | Real Madrid official | Bellingham celebration | TBD |
| 4 (story) | 05 | Real Madrid official | Vinícius warm-up | TBD |
| 5 (story) | 06 | Barcelona highlights | Yamal goal then grabbing hamstring | 3 Dec 2026 |
| 6 (story) | 07 | Barcelona official | Yamal leaving pitch / on bench in tracksuit | TBD |
| 7 (story) | 08 | Barcelona official | Yamal in stands / bench | TBD |
| 8 (lock_in) | 02 | same | silhouettes, freeze | TBD |
| 8 (think) | 02 | same | price tag swings like a pendulum | TBD |
| 8 (reveal) | 09 | Man City official | Haaland celebration | TBD |
| 8 (closer) | 01 | same | echo frame 1 | TBD |

### Текст на екрані

| Біт | Hero / кікер / sub (джерело + дата) |
|---|---|
| 1 (claim) | **hook:** YAMAL: €220M AT 19. · **status:** REPORTED · **sub:** Transfermarkt via Archysport · 11 Dec 2026 |
| 2 (quiz_q) | **quiz_card:** WHO SHARES THE TOP VALUE WITH YAMAL? · **options:** A MBAPPÉ · B OLISE · C HAALAND |
| 3 (story) | **kicker:** Market values · **hero:** TOP 10 · **sub:** Transfermarkt via Archysport · 11 Dec 2026 |
| 4 (story) | **kicker:** Further down · **hero:** €160M · **sub:** Bellingham · Vinícius €130M (10th) · 11 Dec 2026 |
| 5 (story) | **kicker:** 3 December · **hero:** HAMSTRING · **sub:** Barcelona / SI · 3 Dec 2026 |
| 6 (story) | **kicker:** Back? · **hero:** 3 JAN · **sub:** v Espanyol, possible · SI · 3 Dec 2026 |
| 7 (story) | **kicker:** 2026 · **hero:** WATCHING · **sub:**  |
| 8 (reveal) | **answer:** C · HAALAND €220M · **sub:** Transfermarkt via Archysport · 11 Dec 2026 |

### Quiz

- Питання (картка): **WHO SHARES THE TOP VALUE WITH YAMAL?** · пігулка: `WHO MATCHES YAMAL?`
- A: MBAPPÉ · B: OLISE · C: HAALAND → **правильна C (HAALAND · €220M)**
- Джерело відповіді: Transfermarkt values via Archysport, 11 Dec 2026 (REPORTED; re-check transfermarkt.com on publish day)
- Перевірка: відповідь не звучить і не показується до reveal; у день публікації перевірити ще раз.

### SFX cue sheet

| Біт | Коли | SFX | Рівень vs VO | Навіщо |
|---|---|---|---|---|
| 1 (00.00–04.58) | 0.00 | `sub_drop` — Sub drop / bass hit | -18 dB | хук |
| 1 (00.00–04.58) | price tag | `ui_tick` — UI tick | -28 dB | бирка «дзенькає» — не гроші! -26 dB |
| 2 (04.58–10.65) | at A/B/C | `ui_tick` — UI tick | -28 dB | -28 dB |
| 5 (21.28–26.22) | injury frame | `impact_hit` — Cinematic impact | -18 dB | глухий хіт, -20 dB |
| 8 (42.47–48.15) | reveal-0.15 | `card_ding` — Card ding | -16 dB | -16 dB |

### Музика

- **Tech House vibes** — Alejandro Magaña (A. M.) (Mixkit (id 130)), 122 BPM, настрій: driving house, confident. Локально: `v13/music/dot-tech-house-vibes.mp3`. Посилання: https://mixkit.co/free-stock-music/tag/house/. Ліцензія: Mixkit Stock Music Free License, no attribution.
- Старт у треку: 0.0 с. План: house 122 BPM; drop (14.3 s) = «the timing hurts» (≈14 s): поворот на травму; бари лідерборду ростуть на біт (кожен бар = 2 удари).
- Мікс: VO −16 LUFS (стем), музика під VO −14 dB відносно VO (≈ 20 % гучності), у паузах/think +6 dB (гап-рівень −8 dB vs VO), sidechain-ducking (`design_system/MUSIC.md §3`).

### Публікація (не публікуємо в цій задачі)

- **Title:** Yamal is 19 and worth €220M. Only one player matches him
- **Description:**

```
The new market values are out, and Yamal is injured for the rest of 2026. Guess who matches him.
Sources: Transfermarkt values via Archysport, 11 Dec 2026 (REPORTED); Sports Illustrated, 3 Dec 2026 (injury). Market values are estimates, not fees.
Music: "Tech House vibes" — Alejandro Magaña (Mixkit).
```
- **Tags:** Lamine Yamal, Haaland, Mbappe, Barcelona, Transfermarkt, market value, football quiz, shorts
- **Pinned comment:** Yamal or Haaland — who is worth €220M to you? 👇

### Унікальність і права

- **Унікальність:** Лідерборд: вертикальні бари вартості з вирізаними фігурами гравців, «цінник-бирка» volt, що гойдається на нитці; quiz-відповідь — це «друга бирка», яка з'являється поруч із Yamal.
- **Права на кадри:** Ліга/клубні кадри — короткі уривки; вирізки гравців для лідерборду — з власних кадрів (не з фото агенцій без ліцензії). Перед публікацією звірити значення напряму на transfermarkt.com (первинне джерело; тут — через вторинне).

### Джерела

- n52: [Archysport (Transfermarkt values)](https://www.archysport.com/2026/12/erling-haaland-and-lamine-yamal-each-have-a-market-value-of-e220-million/) — 2026-12-11
- n53: [Sports Illustrated Yamal injury](https://www.si.com/soccer/lamine-yamal-injury-progress-potential-return-date-barcelona-superstar-december-2026/app/) — 2026-12-03

---

## 8. `t14_08` — Rooney is King of the Jungle. United are 19th

- **Logline:** Вейн Руні виграв I'm A Celebrity, поки його колишній клуб — 19-й з клубним антирекордом без «сухих» матчів.
- **Чому зараз:** Фінал шоу 7 грудня; TNT-кліп з Angry Ginge — 563k (9 грудня); UK-аудиторія; формат «шоу/поява» — топ у конкурентів.
- **Герої:** Wayne Rooney (головний), Angry Ginge, Man United
- **Формат:** show/appearance + contrast (без quiz) · **Статус:** CONFIRMED · **Дата новини:** 2026-12-07
- **Стиль:** S8 SHOWBIZ CROWN SPLIT (акцент `champagne` #E8C77A). **Відмінний елемент:** Горизонтальний спліт: зверху — «шоу-світ» (шампань-золото, мерехтливий хафтон-глітер, корона-гліф), знизу — «футбол» (ink + таблиця АПЛ з червоною зоною); межа спліту рухається за сюжетом.

### Референси для відтворення

| Референс | Що там (інтерпретація) | Що копіюємо і як робимо своїм |
|---|---|---|
| [TNT Sports «Angry Ginge updates Wayne Rooney on Man United», 2026-12-09, 563k, 20 s](https://www.youtube.com/shorts/mB4ZV5W6uqA) | шоубіз-зірка + футбольна реальність, сміх | беремо контраст «шоу ↔ таблиця», але візуально спліт-екраном; відео TNT/ITV не використовуємо |
| [Manchester United «Angry Ginge talks all things I'm A Celebrity», 2026-12-07, 52k](https://www.youtube.com/shorts/B_YcT1wAVj4) | клуб сам підхоплює шоу-тему | тон теплий, без глузування з Руні; жарт — про ситуацію клубу |

### Структура (8 бітів) і VO — 127 слів, ≈ 49.1 с

| Біт | Роль | Таймкод (оцінка) | VO (англ.) | Перехід |
|---|---|---|---|---|
| 1 | hook | 00.00–04.22 | Wayne Rooney is King of the Jungle. Manchester United are nineteenth. | cut / dissolve 4–6 fr |
| 2 | story | 04.22–10.62 | On the seventh of December, Rooney won I'm A Celebrity, ahead of Chloe Burrows and Leigh Francis. | card |
| 3 | story | 10.62–18.84 | He was crowned by last year's winner, Angry Ginge, and said he wanted people to see Wayne the human, not the footballer. | cut / dissolve 4–6 fr |
| 4 | story | 18.84–27.43 | The papers put his fee at around eight hundred thousand pounds. That figure is not official, but it buys a lot of bugs. | cut / dissolve 4–6 fr |
| 5 | story | 27.43–34.19 | Meanwhile, back at his old club: nineteenth, eleven points, and a club-record seventeen games without a clean sheet. | split_move |
| 6 | story | 34.19–39.14 | United's record goalscorer survived the jungle. United's defence could not keep out Coventry. | cut / dissolve 4–6 fr |
| 7 | story | 39.14–45.18 | Two hundred and fifty-three goals for United, a record that still stands, and now a crown. | cut / dissolve 4–6 fr |
| 8 | closer | 45.18–49.14 | Should United call him? Coach, or contestant? | cut / dissolve 4–6 fr |

**Повний VO-скрипт:**

> Wayne Rooney is King of the Jungle. Manchester United are nineteenth. On the seventh of December, Rooney won I'm A Celebrity, ahead of Chloe Burrows and Leigh Francis. He was crowned by last year's winner, Angry Ginge, and said he wanted people to see Wayne the human, not the footballer. The papers put his fee at around eight hundred thousand pounds. That figure is not official, but it buys a lot of bugs. Meanwhile, back at his old club: nineteenth, eleven points, and a club-record seventeen games without a clean sheet. United's record goalscorer survived the jungle. United's defence could not keep out Coventry. Two hundred and fifty-three goals for United, a record that still stands, and now a crown. Should United call him? Coach, or contestant?

### Шот-лист (реальні кадри першими)

| Біт | Кліп | Джерело | Момент | TC / хвилина |
|---|---|---|---|---|
| 1 (hook) | 01 | Man United archive (Premier League era) | Rooney bicycle kick v City 2011 (iconic, 1.5 s) | 2011 |
| 1 (hook) | 02 | PL Dec 2026 | United dejected | TBD |
| 2 (story) | 03 | press photo with licence (PA/ITV press) or typographic podium | 1-2-3 podium card | TBD |
| 3 (story) | 04 | Man United official (ref B_YcT1wAVj4) | Angry Ginge at Carrington, 1.5 s, credited | TBD |
| 3 (story) | 05 | Rooney archive | Rooney interview, smiling | TBD |
| 4 (story) | 06 | typographic card | £800k with REPORTED stamp | TBD |
| 5 (story) | 07 | PL highlights Dec 2026 | United concede | TBD |
| 5 (story) | 08 | typographic table (Remotion) | PL table bottom 3 | TBD |
| 6 (story) | 09 | Man United archive | Rooney 250th goal celebration | 2017 |
| 6 (story) | 10 | PL highlights 5 Dec 2026 | Coventry goal v United (3-1) | TBD |
| 7 (story) | 11 | archive | Rooney waving to Old Trafford | TBD |
| 8 (closer) | 01 | same | echo frame 1 with crown overlay | TBD |

### Текст на екрані

| Біт | Hero / кікер / sub (джерело + дата) |
|---|---|
| 1 (hook) | **hook:** KING OF THE JUNGLE. UNITED: 19TH. · **status:** CONFIRMED · **sub:** ITV final 7 Dec 2026 · PL table 11 Dec 2026 |
| 2 (story) | **kicker:** 7 December · **hero:** KING · **sub:** ahead of Burrows, Francis · Capital FM · 7 Dec 2026 |
| 3 (story) | **quote:** "Wayne the human, not the footballer." · **sub:** Capital FM · 7 Dec 2026 |
| 4 (story) | **kicker:** Press reports · **hero:** £800K? · **sub:** not official · Capital FM · 7 Dec 2026 |
| 5 (story) | **kicker:** United · **hero:** 17 · **sub:** games without a clean sheet · ESPN · 10 Dec 2026 |
| 6 (story) | **kicker:** Record scorer · **hero:** 253 · **sub:** United goals · Wikipedia (accessed 11 Dec 2026) |
| 7 (story) | **kicker:** Career · **hero:** 👑 · **sub:**  |
| 8 (closer) | **hero:** COACH OR CONTESTANT? · **sub:**  |

### SFX cue sheet

| Біт | Коли | SFX | Рівень vs VO | Навіщо |
|---|---|---|---|---|
| 1 (00.00–04.22) | 0.00 | `sub_drop` — Sub drop / bass hit | -18 dB | хук |
| 1 (00.00–04.22) | crown | `sparkle` — Sparkle shimmer | -26 dB | одне мерехтіння корони, -26 dB |
| 2 (04.22–10.62) | podium | `applause` — Applause | -24 dB | -24 dB, 1.2 с |
| 5 (27.43–34.19) | split flips | `whoosh_soft` — Air whoosh (soft) | -22 dB | межа спліту їде вгору, -22 dB |

### Музика

- **Sun in Your Eyes** — Alejandro Magaña (A. M.) (Mixkit), 100 BPM, настрій: synthwave night-drive, showbiz glow. Локально: `v13/music/synth-sun-in-your-eyes.mp3`. Посилання: https://mixkit.co/free-stock-music/tag/synth/. Ліцензія: Mixkit Stock Music Free License, no attribution.
- Старт у треку: 0.0 с. План: synthwave «шоу-ніч» під верхню половину; на «Meanwhile, back at his old club» (≈20 s) — фільтр low-pass 800 Гц на 1 біт (контраст «футбол»), далі повертається.
- Мікс: VO −16 LUFS (стем), музика під VO −14 dB відносно VO (≈ 20 % гучності), у паузах/think +6 dB (гап-рівень −8 dB vs VO), sidechain-ducking (`design_system/MUSIC.md §3`).

### Публікація (не публікуємо в цій задачі)

- **Title:** Rooney is King of the Jungle. United are 19th
- **Description:**

```
Wayne Rooney won I'm A Celebrity on 7 Dec 2026. His old club? Not so much.
Sources: Capital FM, 7 Dec 2026 (result, quote; fee is a press report, not official); ESPN, 10–11 Dec 2026 (United record, table); Wikipedia (Rooney United goals).
Music: "Sun in Your Eyes" — Alejandro Magaña (Mixkit).
```
- **Tags:** Wayne Rooney, Im A Celebrity, Man United, Angry Ginge, Premier League, football news, shorts
- **Pinned comment:** Rooney back at United: coach or contestant? 👇

### Унікальність і права

- **Унікальність:** Горизонтальний спліт: зверху — «шоу-світ» (шампань-золото, мерехтливий хафтон-глітер, корона-гліф), знизу — «футбол» (ink + таблиця АПЛ з червоною зоною); межа спліту рухається за сюжетом.
- **Права на кадри:** Кадри ITV з шоу НЕ використовуємо (немає права; високий ризик) — лише ліцензоване прес-фото або типографіка. Архів Руні — короткі офіційні уривки PL/United. Кліп Angry Ginge — ≤ 1.5 с з офіційного каналу United з підписом, або замінити фото.

### Джерела

- n19: [Capital FM](https://www.capitalfm.com/news/tv-film/im-a-celebrity/2026-who-won-winner-wayne-rooney/) — 2026-12-07
- n16: [ESPN United record](https://www.espn.com/soccer/story/_/id/50715981/man-united-january-transfers-mauricio-pochettino) — 2026-12-10
- n14: [ESPN United 3-1 Coventry](https://www.espn.com/soccer/story/_/id/50677506/premier-league-live-updates-chelsea-liverpool-manchester-united) — 2026-12-05
- wiki: [Wikipedia — Wayne Rooney (United goals 253; accessed 2026-12-11)](https://en.wikipedia.org/wiki/Wayne_Rooney) — 2026-12-11

---

## 9. `t14_09` — Mbappé left Nike after 20 years. His new boots are sprayed on

- **Logline:** Мбаппе після ~20 років з Nike став обличчям футбольного бізнесу швейцарського On; за повідомленнями — з часткою; бутси роблять розпиленням за ~3 хвилини.
- **Чому зараз:** BFM Business показав технологію 9 грудня (72k); підпис Мбаппе — вересень 2026; бренд-формат запитаний власником; Мбаппе — топ-герой.
- **Герої:** Kylian Mbappé (головний), Thierry Henry, On
- **Формат:** brand story / player business (без quiz) · **Статус:** REPORTED · **Дата новини:** 2026-12-09
- **Стиль:** S9 PRODUCT-AD COLOUR BLOCK (акцент `ember-block` #FF5620). **Відмінний елемент:** Мова продуктової реклами (Beats/Nike): суцільні кольорові фони ember/ink, макро-кадри бутс, повільне 3D-обертання, одно-словні супери по центру, пауза-тиша перед «sprayed on»; плашка «NOT AN AD».

### Референси для відтворення

| Референс | Що там (інтерпретація) | Що копіюємо і як робимо своїм |
|---|---|---|
| [Sports Direct Australia «Unwrap Potential ft. Haaland», 2026-11-30, 142k, 15 s](https://www.youtube.com/shorts/58sE00i14ME) | продукт як момент зі зіркою, без «продажу», ритм коротких фраз | макро-кадри бутс, одне слово на кадр, монтаж на біт; без логотипів брендів у наших графіках |
| [BFM Business «Nouveaux crampons révolutionnaires pour Kylian Mbappé», 2026-12-09, 72k, 113 s](https://www.youtube.com/shorts/j0oei6Y6-_M) | новинне пояснення технології LightSpray | фактична основа T09; беремо 1 факт («≈ 3 хвилини») із підписом BFM; відео BFM не використовуємо |
| [adidas Football «even behind the scenes… #pedri», 2026-12-04, 79k, 10 s](https://www.youtube.com/shorts/hl_O4saes9U) | повільний рух, мінімалізм, тиша | пауза-тиша перед ключовим словом |

### Структура (8 бітів) і VO — 129 слів, ≈ 49.9 с

| Біт | Роль | Таймкод (оцінка) | VO (англ.) | Перехід |
|---|---|---|---|---|
| 1 | hook | 00.00–06.04 | Kylian Mbappé wore Nike for about twenty years. Then he left for a Swiss running brand. | cut / dissolve 4–6 fr |
| 2 | story | 06.04–13.53 | In September, On signed him as the face of its new football business. Thierry Henry joined as director of football. | colour_block |
| 3 | story | 13.53–18.11 | The Athletic reported Mbappé also got equity. On has not confirmed that. | cut / dissolve 4–6 fr |
| 4 | story | 18.11–25.24 | And the boots? This week, French channel BFM Business showed the idea: an upper sprayed in about three minutes. | colour_block |
| 5 | story | 25.24–32.01 | The first On football boots are due in shops in twenty twenty-seven, so nobody can buy them yet. | cut / dissolve 4–6 fr |
| 6 | story | 32.01–38.77 | Why it matters: most stars rent their name to a brand. Mbappé may own a piece of one. | cut / dissolve 4–6 fr |
| 7 | story | 38.77–45.54 | Not an ad, by the way. Nobody paid us. Nike will not be sending us a Christmas card. | cut / dissolve 4–6 fr |
| 8 | closer | 45.54–49.87 | Would you wear sprayed-on boots? Yes or no? | cut / dissolve 4–6 fr |

**Повний VO-скрипт:**

> Kylian Mbappé wore Nike for about twenty years. Then he left for a Swiss running brand. In September, On signed him as the face of its new football business. Thierry Henry joined as director of football. The Athletic reported Mbappé also got equity. On has not confirmed that. And the boots? This week, French channel BFM Business showed the idea: an upper sprayed in about three minutes. The first On football boots are due in shops in twenty twenty-seven, so nobody can buy them yet. Why it matters: most stars rent their name to a brand. Mbappé may own a piece of one. Not an ad, by the way. Nobody paid us. Nike will not be sending us a Christmas card. Would you wear sprayed-on boots? Yes or no?

### Шот-лист (реальні кадри першими)

| Біт | Кліп | Джерело | Момент | TC / хвилина |
|---|---|---|---|---|
| 1 (hook) | 01 | PSG/France/Madrid archive | Mbappé sprint (boots in frame) slow-mo 0.5x | TBD |
| 2 (story) | 02 | On official press clip (if press kit allows) or typographic | Mbappé × On announcement | TBD |
| 2 (story) | 03 | archive | Henry and Mbappé together (France) | TBD |
| 3 (story) | 04 | colour-block ember card | "EQUITY?" super | TBD |
| 4 (story) | 05 | licensed stock / On press b-roll | spray nozzle macro (no logos) | TBD |
| 4 (story) | 06 | macro | fibres forming on last | TBD |
| 5 (story) | 07 | colour-block card | "2027" on ember | TBD |
| 6 (story) | 08 | Real Madrid official | Mbappé celebration, slow 3D push | TBD |
| 7 (story) | 09 | ink card | NOT AN AD stamp | TBD |
| 8 (closer) | 01 | same | echo frame 1 | TBD |

### Текст на екрані

| Біт | Hero / кікер / sub (джерело + дата) |
|---|---|
| 1 (hook) | **hook:** MBAPPÉ LEFT NIKE. · **status:** REPORTED · **sub:** SGB Media · 18 Sep 2026 |
| 2 (story) | **kicker:** September · **hero:** ON · **sub:** SGB Media · 18 Sep 2026 |
| 3 (story) | **kicker:** REPORTED · **hero:** EQUITY? · **sub:** The Athletic via SGB · not confirmed by On |
| 4 (story) | **kicker:** This week · **hero:** 3 MIN · **sub:** LightSpray · BFM Business · 9 Dec 2026 |
| 5 (story) | **kicker:** In shops · **hero:** 2027 · **sub:** SGB Media · 18 Sep 2026 |
| 6 (story) | **kicker:** Why it matters · **hero:** OWNER? · **sub:** REPORTED |
| 7 (story) | **kicker:** Disclosure · **hero:** NOT AN AD. · **sub:** no paid partnership |
| 8 (closer) | **hero:** YES / NO? · **sub:**  |

### SFX cue sheet

| Біт | Коли | SFX | Рівень vs VO | Навіщо |
|---|---|---|---|---|
| 1 (00.00–06.04) | 0.00 | `sub_drop` — Sub drop / bass hit | -18 dB | хук |
| 4 (18.11–25.24) | nozzle | `spray_hiss` — Spray hiss | -20 dB | реальний шип розпилення, -20 dB, 1.2 с |

### Музика

- **Brainiac** — Alejandro Magaña (A. M.) (Mixkit (id 167)), 118 BPM, настрій: clean minimal, product-ad space. Локально: `v13/music/dot-brainiac.mp3`. Посилання: https://mixkit.co/free-stock-music/tag/electronic/. Ліцензія: Mixkit Stock Music Free License, no attribution.
- Старт у треку: 0.0 с. План: мінімал 118 BPM — «рекламний простір»; повна тиша 0.6 с перед «sprayed» (≈19 s), потім drop треку (16.3 s → вирівняти start_s так, щоб drop = 19.6 s відео: start_s ≈ 0 → зсув у монтажі −3.3 s).
- Мікс: VO −16 LUFS (стем), музика під VO −14 dB відносно VO (≈ 20 % гучності), у паузах/think +6 dB (гап-рівень −8 dB vs VO), sidechain-ducking (`design_system/MUSIC.md §3`).

### Публікація (не публікуємо в цій задачі)

- **Title:** Mbappé left Nike after 20 years. His new boots are sprayed on
- **Description:**

```
Not an ad — no paid partnership. How Mbappé became the face of On's football business.
Sources: SGB Media, 18 Sep 2026 (signing; equity reported by The Athletic, not confirmed by On); BFM Business, 9 Dec 2026 (LightSpray boots).
Music: "Brainiac" — Alejandro Magaña (Mixkit).
```
- **Tags:** Mbappe, On, Nike, football boots, Thierry Henry, Real Madrid, sports business, shorts
- **Pinned comment:** Sprayed-on boots: yes or no? 👇

### Унікальність і права

- **Унікальність:** Мова продуктової реклами (Beats/Nike): суцільні кольорові фони ember/ink, макро-кадри бутс, повільне 3D-обертання, одно-словні супери по центру, пауза-тиша перед «sprayed on»; плашка «NOT AN AD».
- **Права на кадри:** Брендові логотипи/рекламні ролики On/Nike не відтворюємо як власну графіку; кадри продукту — лише прес-кіт On (перевірити умови) або нейтральний сток без логотипів. Чітка плашка «NOT AN AD». Не імітувати айдентику On.

### Джерела

- n49: [SGB Media](https://sgbonline.com/on-signs-kylian-mbappe-to-signal-ambitions-in-soccer/) — 2026-09-18
- bfm: [BFM Business short (YouTube)](https://www.youtube.com/shorts/j0oei6Y6-_M) — 2026-12-09

---

## 10. `t14_10` — United fans blocked the bus. How late did kick-off start?

- **Logline:** Фанати Юнайтед заблокували автобус команди — старт матчу з Ковентрі затримали; глядач угадує, на скільки.
- **Чому зараз:** 5 грудня + наслідки (рекорд без «сухих», стадіон за £-млрд «навіть у разі вильоту» 8–9 грудня); Rio Ferdinand 7 грудня підтримав протест — подкасти гудуть.
- **Герої:** Manchester United fans, Mauricio Pochettino, Avram Glazer, Lord Coe
- **Формат:** conflict + quiz · **Статус:** CONFIRMED · **Дата новини:** 2026-12-05
- **Стиль:** S10 CONTROL ROOM TICKER (акцент `amber` #FFAA1E). **Відмінний елемент:** «Диспетчерська»: таймер 00:00→95:00, що біжить, біжучий рядок LIVE (amber), рамка як у камер спостереження з таймкодом у куті, легкі скан-лінії 3 %; quiz-картка стилізована під табло затримки рейсів.

### Референси для відтворення

| Референс | Що там (інтерпретація) | Що копіюємо і як робимо своїм |
|---|---|---|
| [Men in Blazers «Pochettino's conversation with a Man United fan protesting», 2026-12-05, 161k, 70 s](https://www.youtube.com/shorts/JqiKio6Jpzk) | конфлікт: тренер і протестувальник, реальний момент | показуємо зіткнення першим кадром (автобус/фанати), підписи «хто є хто», джерело й дата |
| [talkSPORT «The Glazers WILL SELL Man United in 2027», 2026-12-08, 144k, 22 s](https://www.youtube.com/shorts/_s0YEHTZfJo) | гостра заява + CAPS-заголовок | біжучий рядок LIVE з ключовими фактами; заяви — лише з позначкою статусу |

### Структура (8 бітів) і VO — 135 слів, ≈ 55.8 с

| Біт | Роль | Таймкод (оцінка) | VO (англ.) | Перехід |
|---|---|---|---|---|
| 1 | claim | 00.00–03.86 | Manchester United's players could not get to their own stadium. | cut / dissolve 4–6 fr |
| 2 | quiz_q | 03.86–09.93 | How late did kick-off against Coventry start? A, twenty-five minutes. B, ninety-five. C, forty-five. | cut / dissolve 4–6 fr |
| 3 | story | 09.93–18.15 | On the fifth of December, a fan group blocked the team bus at Carrington, then again on the road to Old Trafford. | streak |
| 4 | story | 18.15–23.46 | Two police officers were injured. Avram Glazer said he does not blame the fans. | cut / dissolve 4–6 fr |
| 5 | story | 23.46–30.22 | When the game finally started, United won three-one. Pochettino's first win, and their first league win since August. | dot_wipe |
| 6 | story | 30.22–36.63 | The table is still brutal: nineteenth, eleven points, and a club-record seventeen games without a clean sheet. | cut / dissolve 4–6 fr |
| 7 | story | 36.63–42.66 | And the new hundred-thousand-seat stadium? Lord Coe says it goes ahead even if they go down. | cut / dissolve 4–6 fr |
| 8 | lock_in | 42.66–44.34 | Lock in your answer. | cut / dissolve 4–6 fr |
| 8 | think | 44.34–46.84 | *(2.5 с тиші — think: голос мовчить, музика на гап-рівні, без SFX і субтитрів)* | cut / dissolve 4–6 fr |
| 8 | reveal | 46.84–51.06 | The answer is B. Ninety-five minutes. Longer than the match itself. | cut / dissolve 4–6 fr |
| 8 | closer | 51.06–55.75 | Protest that works, or protest that hurts the team? | cut / dissolve 4–6 fr |

**Повний VO-скрипт:**

> Manchester United's players could not get to their own stadium. How late did kick-off against Coventry start? A, twenty-five minutes. B, ninety-five. C, forty-five. On the fifth of December, a fan group blocked the team bus at Carrington, then again on the road to Old Trafford. Two police officers were injured. Avram Glazer said he does not blame the fans. When the game finally started, United won three-one. Pochettino's first win, and their first league win since August. The table is still brutal: nineteenth, eleven points, and a club-record seventeen games without a clean sheet. And the new hundred-thousand-seat stadium? Lord Coe says it goes ahead even if they go down. Lock in your answer. The answer is B. Ninety-five minutes. Longer than the match itself. Protest that works, or protest that hurts the team?

### Шот-лист (реальні кадри першими)

| Біт | Кліп | Джерело | Момент | TC / хвилина |
|---|---|---|---|---|
| 1 (claim) | 01 | broadcaster/news agency clip (Sky/PA) of bus blocked, 5 Dec 2026 — licensed or ≤2 s | fans around team bus | TBD |
| 2 (quiz_q) | 02 | Old Trafford exterior/stands waiting | empty pitch, crowd waiting | TBD |
| 3 (story) | 03 | news clip | bus surrounded, Carrington | TBD |
| 3 (story) | 04 | news clip | road blockade | TBD |
| 4 (story) | 05 | news clip | police line (no injured persons shown) | TBD |
| 5 (story) | 06 | PL highlights Man United 3-1 Coventry | Cunha / Fernandes goals | TBD |
| 5 (story) | 07 | same | Pochettino fist pump | TBD |
| 6 (story) | 08 | typographic table | PL bottom three, red zone | TBD |
| 7 (story) | 09 | Man United/Foster + Partners official renders | stadium render (credited) | TBD |
| 8 (lock_in) | 02 | same | stands freeze; timer frozen | TBD |
| 8 (think) | 02 | same | timer blinks | TBD |
| 8 (reveal) | 01 | same | bus, timer reads 95:00 | TBD |
| 8 (closer) | 01 | same | echo frame 1 | TBD |

### Текст на екрані

| Біт | Hero / кікер / sub (джерело + дата) |
|---|---|
| 1 (claim) | **hook:** UNITED COULD NOT REACH THEIR OWN STADIUM. · **status:** CONFIRMED · **sub:** ESPN · 7 Dec 2026 |
| 2 (quiz_q) | **quiz_card:** HOW LATE DID KICK-OFF START? · **options:** A 25 MIN · B 95 MIN · C 45 MIN |
| 3 (story) | **kicker:** 5 December · **hero:** BLOCKED · **sub:** ESPN · 7 Dec 2026 |
| 4 (story) | **kicker:** Owner · **hero:** "NO BLAME" · **sub:** Avram Glazer via ESPN · 7 Dec 2026 |
| 5 (story) | **kicker:** Result · **hero:** 3-1 · **sub:** v Coventry · ESPN · 5 Dec 2026 |
| 6 (story) | **kicker:** Table · **hero:** 19th · **sub:** ESPN · 10 Dec 2026 |
| 7 (story) | **kicker:** Lord Coe · **hero:** 100,000 · **sub:** seats · ESPN (PA) · 9 Dec 2026 |
| 8 (reveal) | **answer:** B · 95 MIN · **sub:** ESPN · 7 Dec 2026 |

### Quiz

- Питання (картка): **HOW LATE DID KICK-OFF START?** · пігулка: `DELAY: HOW LONG?`
- A: 25 MIN · B: 95 MIN · C: 45 MIN → **правильна B (95 MINUTES)**
- Джерело відповіді: ESPN, 7 Dec 2026
- Перевірка: відповідь не звучить і не показується до reveal; у день публікації перевірити ще раз.

### SFX cue sheet

| Біт | Коли | SFX | Рівень vs VO | Навіщо |
|---|---|---|---|---|
| 1 (00.00–03.86) | 0.00 | `sub_drop` — Sub drop / bass hit | -18 dB | хук |
| 1 (00.00–03.86) | ticker in | `clock_tick` — Clock tick | -28 dB | тік таймера, -28 dB, лише 2 с |
| 2 (03.86–09.93) | at A/B/C | `ui_tick` — UI tick | -28 dB | -28 dB |
| 3 (09.93–18.15) | crowd | `chant_bed` — Crowd chant bed | -26 dB | натуральний гул/скандування -26 dB, 2 с |
| 5 (23.46–30.22) | goal | `crowd_swell` — Crowd roar swell | -22 dB | -22 dB |
| 8 (46.84–51.06) | reveal-0.15 | `card_ding` — Card ding | -16 dB | -16 dB |

### Музика

- **Aggressor** — Kevin MacLeod (Incompetech), 150 BPM, настрій: orchestral tension, 150 BPM locked grid. Локально: `v13/music/orch-aggressor.mp3`. Посилання: https://incompetech.com/music/royalty-free/index.html?isrc=USUAN1700051. Ліцензія: CC BY 4.0 — attribution REQUIRED: "Aggressor" Kevin MacLeod (incompetech.com), Licensed under CC BY 4.0.
- Старт у треку: 0.0 с. План: оркестрова напруга 150 BPM; таймер «тікає» на восьмих; ducking −14 dB; у think — тільки струнний остінато (гап-рівень), без ударних.
- Мікс: VO −16 LUFS (стем), музика під VO −14 dB відносно VO (≈ 20 % гучності), у паузах/think +6 dB (гап-рівень −8 dB vs VO), sidechain-ducking (`design_system/MUSIC.md §3`).

### Публікація (не публікуємо в цій задачі)

- **Title:** United fans blocked the bus. How late did kick-off start?
- **Description:**

```
Man United v Coventry, 5 Dec 2026: the protest, the result, the table. Guess the delay before the end.
Sources: ESPN, 5–10 Dec 2026; ESPN (PA), 9 Dec 2026 (Lord Coe).
Music: "Aggressor" Kevin MacLeod (incompetech.com), Licensed under Creative Commons: By Attribution 4.0 License, http://creativecommons.org/licenses/by/4.0/
```
- **Tags:** Man United, Pochettino, Glazers, Old Trafford, Coventry, fan protest, football quiz, shorts
- **Pinned comment:** Protest that works, or protest that hurts the team? 👇

### Унікальність і права

- **Унікальність:** «Диспетчерська»: таймер 00:00→95:00, що біжить, біжучий рядок LIVE (amber), рамка як у камер спостереження з таймкодом у куті, легкі скан-лінії 3 %; quiz-картка стилізована під табло затримки рейсів.
- **Права на кадри:** Протестні кадри — агенційні/новинні, лише короткі уривки або ліцензовані; не показувати травмованих поліцейських і впізнавані обличчя приватних осіб крупно (блюр). Не закликати до протестів. Рендери стадіону — з офіційного релізу з підписом.

### Джерела

- n15: [ESPN Neville / protest](https://www.espn.com/soccer/story/_/id/50712806/gary-neville-man-united-fan-protest-coventry-bus-training) — 2026-12-07
- n14: [ESPN 3-1 Coventry](https://www.espn.com/soccer/story/_/id/50677506/premier-league-live-updates-chelsea-liverpool-manchester-united) — 2026-12-05
- n16: [ESPN United record](https://www.espn.com/soccer/story/_/id/50715981/man-united-january-transfers-mauricio-pochettino) — 2026-12-10
- n17: [ESPN (PA) Lord Coe](https://www.espn.com/soccer/story/_/id/50729832/man-united-old-trafford-lord-coe) — 2026-12-09

---

## GAP і що перевірити перед збиранням

- Ефекти референсів — INTERPRETATION за метаданими; переглянути покадрово (`MONTAGE_ARCHITECTURE.md §4`).
- Таймкоди — оцінка 2.75 слова/с; реальні — після Kokoro + Whisper.
- Треки й SFX не прослухані; SFX без локального шляху мають лише посилання на пошук бібліотеки.
- Факти перевірити в день збирання: T03 (лічильник голів Роналду, спірний №982), T07 (оцінки вартості — вторинне джерело Transfermarkt), T08 (гонорар Руні — лише преса), T05/T06 (цитати — звірити з першоджерелом інтерв'ю).
- BBC/Guardian блокували автоматичне читання; The Best / Globe Soccer / MLS Cup у вікні не знайдено.
- Instagram/Threads референси без постійних посилань; утримання (retention) відео v13 не читалося.
