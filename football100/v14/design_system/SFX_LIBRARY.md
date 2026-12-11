# v14 · SFX LIBRARY — звукові типи і правила

Дата: 2026-12-11. Машинна версія типів: `../_tools/sfx_data.py`; карта використань генерується `build_top10.py` → `_src/sfx_usage.json`. Рівні — у dB відносно інтегральної гучності VO-стему (VO = 0 dB ≈ −16 LUFS до мастерингу).

## 1. Чому власник сказав «you use sound effects badly and inappropriately» і що змінюємо

FACT (story-файли): v11 ставив **3–4 SFX-«чипи» на кожне відео**, і зміст звуку не збігався з картинкою: `money` (монети) на «TROPHY», «European Cup», «4-0»; `goal` на картці рахунку, а не на ударі; `whistle` на «0 хвилин»/«83' came on». v3/v9 мали мультяшні `boing`, `coin`, `sparkle`, `marimba`, `pop`. v13 — навпаки, 1 SFX (`card-ding`), переходи без звуку виглядали «німими».
Конкуренти (FACT за auto-captions): у звукових тегах — `[laughter]`, `[music]`, `[screaming]`; брендові ролики (adidas Pedri, Sports Direct × Haaland) роблять ставку на тишу й реальні фолі. GAP: точні SFX конкурентів із метаданих не читаються.

**Правила v14 (обов'язкові):**
1. **Звук = подія в кадрі.** SFX звучить лише тоді, коли в кадрі є його джерело (удар → удар, сітка → сітка, натовп → натовп, штамп → штамп) або це звук інтерфейсу нашої ж графіки (tick, ding, flap). Ніяких «грошей» на трофеях, свистків як «уваги».
2. **Один звук — одна роль.** `card_ding` = тільки правильна відповідь; `sub_drop` = тільки хук/одне велике число; `whoosh_soft` = тільки cover-the-cut перехід на межі біту.
3. **Бюджет:** ≤ 7 cue на відео (у топ-10: 2–6), ≤ 3 типи поза UI-тиками. Кожен тип має свій `max`.
4. **Не на голосі:** SFX не накладається на hero-слово VO; якщо потрапляє — −6 dB додатково і атака закінчується ≥ 0.12 с до слова.
5. **Справжній звук трансляції важливіший** за бібліотечний: `ball_kick`, `net_swish`, `crowd_swell` — тільки якщо оригінальний звук кліпу вимкнено (права/коментатор).
6. **Тиша — інструмент:** think-пауза quiz = без SFX; перед ключовим словом бренд-ролика (T09) — 0.6 с тиші.
7. **Без мультяшних звуків** (`boing/pop/marimba/sparkle v3`) — заборонено. `record_scratch`, `coins_cash` — лише у резерві.
8. **Рівні:** UI −26…−28 dB, переходи −22…−24 dB, фолі −20…−24 dB, удари/хіти −14…−18 dB; пік SFX ≤ пік VO −6 dB; музика пригинається sidechain і від SFX-хітів на 2 dB (див. `MUSIC.md`).

## 2. Типи (30): призначення, коли так / коли ні, ліміт, рівень, джерело, використання в топ-10

Посилання — сторінки пошуку/категорій вільних бібліотек (Pixabay Content License; Mixkit Sound Effects Free License; Freesound — фільтр CC0). Конкретний файл ще не вибрано там, де локального шляху немає: вибрати один, записати ID і ліцензію в `MUSIC_SFX_LEDGER` (крок у `MONTAGE_ARCHITECTURE.md §3`). Посилання не перевірені скриптом (Pixabay повертає 403 скриптам) — відкриваються в браузері.

| ID | Тип | Призначення | Коли ТАК | Коли НІ | Max/відео | Рівень vs VO | Локально / онлайн | Топ-10: де звучить |
|---|---|---|---|---|---|---|---|---|
| `sub_drop` | Sub drop / bass hit | вага хук-тайтлу в 0.0 с, посадка великого числа | перший кадр (хук-тайтл), одне велике число на відео | під словами VO довше 0.3 с; більше 2 разів; на сумні/травматичні новини | 2 | -18 dB | `v13/music/sfx/bass-hit-deep.wav` · [онлайн](https://mixkit.co/free-sound-effects/bass/) | t14_01 b1 @0.0s; t14_02 b1 @0.0s; t14_03 b1 @0.0s; t14_04 b1 @0.0s; t14_07 b1 @0.0s; t14_08 b1 @0.0s; t14_09 b1 @0.0s; t14_10 b1 @0.0s |
| `impact_hit` | Cinematic impact | поворот сюжету (травма, поразка, фінальне число) | рівно один «twist»-кадр | на голі/святкування (там — живий звук стадіону); поруч із sub_drop < 3 с | 1 | -18 dB | `v13/music/sfx/impact-cinematic.wav` · [онлайн](https://mixkit.co/free-sound-effects/impact/) | t14_03 b8 @45.9s; t14_07 b5 @21.3s |
| `whoosh_soft` | Air whoosh (soft) | озвучити cover-the-cut перехід між бітами (dot_wipe, streak, split_move) | перехід на межі біту, пік whoosh = середина (закритий кадр) | між шотами одного біту; на кожній склейці; голосніше −20 dB | 3 | -22 dB | `v13/music/sfx/stadium-whoosh.wav` · [онлайн](https://mixkit.co/free-sound-effects/whoosh/) | t14_01 b4 @17.1s; t14_03 b6 @28.4s; t14_08 b5 @27.4s |
| `reverse_cymbal` | Reverse cymbal / swell-in | підвести до хук-тайтлу або до reveal без quiz | за 0.6–1.0 с до великої картки | під VO; разом із riser | 1 | -24 dB | — · [онлайн](https://pixabay.com/sound-effects/search/reverse%20cymbal/) | **reserve** (не використано в топ-10) |
| `riser_short` | Short riser | наростання перед twist у non-quiz відео | 1 раз, за 1.5 с до twist | у quiz перед reveal (там тиша think); у сумних новинах | 1 | -24 dB | `v6/sfx/riser.wav` · [онлайн](https://pixabay.com/sound-effects/search/riser/) | **reserve** (не використано в топ-10) |
| `ui_tick` | UI tick | поява рядка A/B/C quiz, бирки ціни | по 1 на кожен рядок опцій | як «гроші»; на субтитрах; частіше ніж 3 підряд | 3 | -28 dB | — · [онлайн](https://pixabay.com/sound-effects/search/ui%20click/) | t14_01 b2 @3.1s; t14_02 b2 @5.0s; t14_07 b1 @0.0s; t14_07 b2 @4.6s; t14_10 b2 @3.9s |
| `card_ding` | Card ding | подія reveal правильної відповіді | тільки reveal у quiz, атака ≥ 0.12 с до голосу | будь-де ще; в non-quiz | 1 | -16 dB | `v13/music/sfx/card-ding.wav` · [онлайн](https://mixkit.co/free-sound-effects/bell/) | t14_01 b8 @46.5s; t14_02 b8 @46.5s; t14_04 b8 @41.0s; t14_07 b8 @42.5s; t14_10 b8 @46.8s |
| `split_flap` | Split-flap flutter | перегортання цифр табло (S4 Ledger) | появи чисел у стилі S4 | в інших стилях (стає «шаблоном») | 3 | -26 dB | — · [онлайн](https://pixabay.com/sound-effects/search/split%20flap/) | t14_04 b2 @5.3s; t14_04 b6 @26.6s |
| `mech_roll` | Mechanical counter roll | перекат цифр лічильника (S3 Odometer) | лічильник 988→1000 | в інших стилях | 3 | -24 dB | — · [онлайн](https://pixabay.com/sound-effects/search/mechanical%20counter/) | t14_03 b1 @0.0s; t14_03 b3 @10.3s |
| `clock_tick` | Clock tick | таймер затримки (S10) | лише 1–2 с на старті таймера | під усім відео; у think-паузі | 1 | -28 dB | — · [онлайн](https://pixabay.com/sound-effects/search/clock%20tick/) | t14_10 b1 @0.0s |
| `camera_shutter` | Camera shutter | прес-цитата/фото-картка | появи цитати з прес-конференції або фото | на голі, таблиці, числа | 2 | -22 dB | `v13/music/sfx/camera-shutter.wav` · [онлайн](https://mixkit.co/free-sound-effects/camera/) | t14_02 b4 @16.0s |
| `stamp_thud` | Rubber stamp thud | штамп «REPORTED», «TOO OLD», цитата-штамп (S5, S6) | поява штампу/цитати | частіше 3 разів; на CONFIRMED-фактах (штамп = позначка статусу/цитати) | 3 | -18 dB | — · [онлайн](https://pixabay.com/sound-effects/search/stamp/) | t14_05 b1 @0.0s; t14_05 b1 @0.0s; t14_05 b4 @18.1s; t14_06 b1 @0.0s |
| `paper_flip` | Paper flip | перехід на paper-картку (S6) | одна поява цитати на папері | в темних стилях | 1 | -24 dB | — · [онлайн](https://pixabay.com/sound-effects/search/paper%20flip/) | t14_06 b2 @5.3s |
| `tape_start` | Tape/mic start | старт подкаст-рамки (S5) | перша секунда S5 | в інших стилях | 1 | -22 dB | — · [онлайн](https://pixabay.com/sound-effects/search/tape%20start/) | t14_05 b1 @0.0s |
| `spray_hiss` | Spray hiss | технологія розпилення бутс (S9) | кадр насадки | деінде | 1 | -20 dB | — · [онлайн](https://pixabay.com/sound-effects/search/spray/) | t14_09 b4 @18.1s |
| `boot_steps` | Boot steps (tunnel) | лава/тунель/вихід гравців | кадр лави/тунелю без звуку трансляції | під VO голосніше −24 dB | 1 | -24 dB | `v9/sfx/boot_steps_tunnel.mp3` · [онлайн](https://mixkit.co/free-sound-effects/footsteps/) | t14_02 b1 @0.0s |
| `ball_kick` | Ball strike | удар по м'ячу на кадрі удару | ТІЛЬКИ якщо в кліпі вимкнено власний звук і удар у кадрі | на типографічних картках; на числах «голів» (було в v11) | 1 | -14 dB | `v13/music/sfx/ball-strike-thud.wav` · [онлайн](https://mixkit.co/free-sound-effects/kick/) | t14_01 b5 @21.6s |
| `net_swish` | Net swish | м'яч у сітці | кадр сітки, якщо звук трансляції вимкнено | на картках «GOALS» | 1 | -18 dB | `v9/sfx/net_swish.mp3` · [онлайн](https://mixkit.co/free-sound-effects/soccer/) | **reserve** (не використано в топ-10) |
| `crowd_swell` | Crowd roar swell | гол/святкування/спів трибун | реальний гол або спів у кадрі (−0.4 с до кадру) | на картках, на поразках, на новинах без натовпу | 2 | -22 dB | `v13/music/sfx/crowd-roar-swell.wav` · [онлайн](https://mixkit.co/free-sound-effects/crowd/) | t14_01 b4 @17.1s; t14_06 b5 @24.1s; t14_10 b5 @23.5s |
| `crowd_groan` | Crowd groan | промах/поразка в кадрі | кадр голу суперника/промаху | на травмах (неетично), на картках | 1 | -22 dB | `v9/sfx/crowd_groan.mp3` · [онлайн](https://mixkit.co/free-sound-effects/crowd/) | t14_04 b4 @16.3s |
| `chant_bed` | Crowd chant bed | фон протесту/трибун (S10) | 2 с під кадрами натовпу | під VO-фактами довше 2 с | 1 | -26 dB | `v13/music/sfx/crowd-chant-bed.wav` · [онлайн](https://mixkit.co/free-sound-effects/crowd/) | t14_10 b3 @9.9s |
| `applause` | Applause | нагорода/корона/трофей | кадр вручення | на «грошах», на поразках | 1 | -24 dB | `v9/sfx/applause.mp3` · [онлайн](https://mixkit.co/free-sound-effects/applause/) | t14_05 b5 @22.3s; t14_08 b2 @4.2s |
| `ref_whistle` | Referee whistle | лише коли VO каже «kick-off / full time / penalty» і є кадр арбітра | кадр арбітра | як «перехід» або «увага» (v11 ставив свисток на «0 хвилин») | 1 | -20 dB | `v13/music/sfx/whistle-short.wav` · [онлайн](https://mixkit.co/free-sound-effects/whistle/) | **reserve** (не використано в топ-10) |
| `sparkle` | Sparkle shimmer | шоу-світ, корона (S8) | одна поява корони | у футбольних кадрах; більше 1 разу | 1 | -26 dB | — · [онлайн](https://pixabay.com/sound-effects/search/shimmer/) | t14_08 b1 @0.0s |
| `heartbeat` | Heartbeat | RESERVE — особисте напруження (пенальті, рішення) | лише якщо VO прямо про нерви/тиск і без музики | у think-паузі (там тиша), на травмах | 1 | -26 dB | `v13/music/sfx/heartbeat-single.wav` · [онлайн](https://mixkit.co/free-sound-effects/heartbeat/) | **reserve** |
| `record_scratch` | Record scratch | RESERVE — комічна зупинка; у v14 не використовуємо | — | у серйозних новинах (мультяшний штамп) | 0 | -24 dB | — · [онлайн](https://pixabay.com/sound-effects/search/record%20scratch/) | **reserve** |
| `glitch_zap` | Glitch zap | RESERVE — для RGB-split у streak-переходах, якщо власник попросить «цифровий» шар | — | разом із whoosh на тому самому переході | 1 | -26 dB | — · [онлайн](https://pixabay.com/sound-effects/search/glitch/) | **reserve** |
| `notification_pop` | Phone notification | RESERVE — для сюжетів про соцмережі (Snapchat Haaland, n60) | поява скріншоту поста | деінде | 1 | -24 dB | — · [онлайн](https://pixabay.com/sound-effects/search/notification/) | **reserve** |
| `coins_cash` | Coins / cash register | RESERVE / ЗАБОРОНЕНО за замовчуванням: був головною помилкою v11 (монети на трофеях) | тільки сюжет буквально про готівку | на трофеях, рекордах, «вартості» гравця | 0 | -24 dB | `v11/sfx/coins_clink.mp3` · [онлайн](https://mixkit.co/free-sound-effects/coins/) | **reserve** |
| `cartoon_boing` | Boing / pop / marimba (v3) | ЗАБОРОНЕНО: мультяшні звуки v3/v9 | — | завжди | 0 | 0 dB | `v3/sfx/boing.wav` | **reserve** |

## 3. Локальні файли (вже на диску, ліцензії)

- `v13/music/sfx/*.wav` — Mixkit Sound Effects Free License, нормалізовані, нотатки в `v13/music/sfx/sfx_levels.json` (ID Mixkit: ball-strike 2108, crowd-roar 3022, whoosh 1489, bass-hit 2299, shutter 1430 …).
- `v9/sfx/*.mp3` — Mixkit, `v9/sfx/LICENSE.md` (whistle 615/614, kick 2099, net 2084, post 2083, roar 462, groan 463, chant 438, applause 362, steps 543).
- `v6/sfx/{riser,whoosh,hit}.wav`, `video_build/sfx`, `video_build/audio/{riser2,whoosh}.wav` — походження не задокументоване (GAP) → у v14 використовувати лише `v6/sfx/riser.wav` після перевірки, або замінити на Pixabay.
- `v11/sfx/coins_*` — у резерві (заборонено за замовчуванням). `v3/sfx/*` — заборонено (мультяшні).

## 4. Перевірка в QC (кожне відео)

1. Список cue з `stories/t14_XX.json` (`lines[].sfx`) = cue у таймлайні Palmier/Remotion; кількість ≤ 7; ліміт `max` по типах.
2. Для кожного cue — кадр у цей момент: джерело звуку видно або це наша UI-подія (скриншот кадру в QC-звіті).
3. ebur128 по стемах: SFX-пік ≤ VO-пік −6 dB; у think-паузі SFX-стем < −60 dBFS.
4. Прослухати в навушниках і на телефонному динаміку (людина): чи не «мультяшно», чи не заважає словам.
