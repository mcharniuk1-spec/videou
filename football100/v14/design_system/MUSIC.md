# v14 · MUSIC — треки, мапінг і мікс-специфікація

Дата: 2026-12-11. Музику **не завантажували**: усі треки топ-10 уже лежать локально (`research/football100/v13/music/`), з v13/v11. Онлайн-посилання — сторінки бібліотек. **Жоден трек у цій задачі не прослуханий на слух** (GAP) — BPM/drop узято з `v13/music/dot_music.json` і `music.json` (виміряно раніше librosa).

## 1. Що грало на нашому каналі (FACT, переглядів на 2026-12-10)

| Трек (slug) | Автор · бібліотека | BPM | Drop, с | v13-відео · перегляди |
|---|---|---|---|---|
| dot-digital-clouds | A. Magaña · Mixkit 175 | 129 | 29.9 | **p05 Vinícius 839** (лідер v13) |
| dot-tech-house-vibes | A. Magaña · Mixkit 130 | 122 | 14.29 | t04 255, t01 153 |
| dot-swish-swed | Arulo · Mixkit 201 | 120 | 39.98 | p04 248, t06 23 |
| dot-electro-dreams | Arulo · Mixkit 190 | 120 | 15.75 | p03 195 |
| dot-loner | Arulo · Mixkit 199 | 117.5 | 15.04 | p02 110, t03 47 |
| dot-brainiac | A. Magaña · Mixkit 167 | 118 | 16.28 | t05 78, t02 25 |

INTERPRETATION: n = 1–2 відео на трек; різниця переглядів пояснюється героєм і хуком сильніше, ніж музикою (той самий трек дав 248 і 23). Тому трек обираємо за настроєм історії, а не «щасливий трек». Брендова тяглість — DOT-пул (4 з 10 відео v14), решта — контрастні жанри для різних стилів.

## 2. Тренди конкурентів і платформ (FACT з трекерів; не футбольні)

yt-dlp не повернув `track/artist` для жодного з 98 футбольних Shorts конкурентів (GAP: YouTube не віддає назву звуку в метаданих). Списки трендових звуків Instagram Reels (сторонні трекери, тиждень 2–10 грудня 2026):

| Звук | Автор | Позиція / джерело | Чи використовуємо |
|---|---|---|---|
| Y Viva España | Manolo Escobar | #1 · [Metricool](https://metricool.com/trending-instagram-songs/) | ні — комерційний запис, Content ID; лише як ідея «іспанський гімн» для Madrid-сюжетів у нативному редакторі IG/YT |
| Last Christmas | Wham! | #6 · Metricool | ні (права); сезонна ідея: фан-шорт lfcaaron «Last Christmas.» 1.49M — формат «різдвяний ностальгійний» |
| Deck The Halls (Jazz) | Global Genius | #1 · [SocialPilot](https://www.socialpilot.co/blog/instagram-trends) | резерв на 20–31.12 (перевірити ліцензію бібліотеки) |
| DROP IT LIKE IT'S HOT x STAYIN' ALIVE (ALTÉGO MIX) | altego_music | #6 SocialPilot, #1 [Buffer](https://buffer.com/resources/trending-audio-instagram/) | ні (права) |
| Windows in Brazil (Sped Up) | VHM4D | #4 · Buffer (листопад) | ні (права) |
| Yellow | Coldplay | #9 · SocialPilot | ні |

Правило: трендові комерційні треки додаються **лише через бібліотеку звуків платформи** у нативному редакторі (YouTube Shorts audio / IG Reels audio) і лише в копію для цієї платформи; у наш master — тільки ліцензовані Mixkit/Incompetech. Ставок і порад не даємо.

## 3. Мікс-специфікація (усі 10 відео)

| Параметр | Ціль | Як перевірити |
|---|---|---|
| VO-стем | −16 LUFS integrated, піки ≤ −3 dBTP | `ffmpeg -i vo.wav -af ebur128=peak=true -f null -` |
| Музика під VO | **−14 dB відносно VO** (≈ 20 % сприйнятої гучності) → ≈ −30 LUFS short-term | ebur128 short-term на стемі в межах реплік |
| Музика в паузах / think / reveal | гап-рівень −8 dB vs VO (підйом +6 dB, атака 0.25 с, реліз 0.4 с) | огинаюча в таймлайні |
| SFX | за `SFX_LIBRARY.md` (−14…−28 dB vs VO); музика додатково −2 dB на 150 мс під SFX-хітом | |
| Master | **−14 LUFS integrated, −1.5 dBTP**, LRA ≤ 9 | `loudnorm` 2-прохідний |
| Розбірливість | жодна репліка VO не тоне: VO − музика ≥ 12 dB short-term у кожному вікні 3 с з мовленням | скрипт QC (§5) |

### ffmpeg (еталон, працює без Palmier)

```bash
# 1) VO -> -16 LUFS
ffmpeg -i vo_raw.wav -af loudnorm=I=-16:TP=-3:LRA=7 -ar 48000 vo.wav
# 2) музика: обрізати зі start_s, базове зниження, sidechain від VO (ducking ~6 dB поверх -8 dB гап-рівня = -14 dB під голосом)
ffmpeg -ss {start_s} -i music.mp3 -i vo.wav -i sfx.wav -filter_complex \
 "[0:a]atrim=0:{dur},asetpts=N/SR/TB,volume=-8dB,afade=t=in:d=0.3,afade=t=out:st={dur-1.2}:d=1.2[m];\
  [1:a]asplit=2[v][vsc];\
  [m][vsc]sidechaincompress=threshold=0.02:ratio=8:attack=25:release=400:makeup=1[md];\
  [md][v][2:a]amix=inputs=3:normalize=0:weights='1 1 1'[mix]" -map "[mix]" mix_pre.wav
# 3) master, 2-прохідний loudnorm (перший прохід print_format=json -> підставити measured_*)
ffmpeg -i mix_pre.wav -af loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json -f null -
ffmpeg -i mix_pre.wav -af loudnorm=I=-14:TP=-1.5:LRA=9:measured_I=..:measured_TP=..:measured_LRA=..:measured_thresh=..:offset=..:linear=true mix.wav
```

Think-пауза: sidechain сам відпускає музику до гап-рівня (VO мовчить); якщо реліз 400 мс замалий — автоматизувати гучність у таймлайні (+6 dB рампа 0.25 с).

### Palmier Pro (основний монтаж, MCP поки не запущено)

- Доріжки: A1 VO (0 dB після нормалізації), A2 музика (−8 dB кліп-гейн), A3 SFX (рівні з cue-sheet), A4 оригінальний звук кліпів (за замовчуванням mute — права/коментатор).
- На A2: ducking/sidechain від A1, глибина −6 dB, attack 25 мс, release 400 мс; якщо ducking-ефекту немає в MCP — ключові точки гучності за таймкодами `v14_timing_est` (−14 dB під репліками, −8 dB у паузах).
- Експорт: стем-mix → ffmpeg `loudnorm` (крок 3) — мастеринг завжди у ffmpeg, щоб QC був однаковий.

### Remotion (HUD/quiz/графіка, якщо монтаж у Remotion)

- `<Audio src={music} startFrom={start_s*30} volume={(f)=> duckCurve(f)} />` — `duckCurve` з таймкодів реплік (0.2 під VO ≈ −14 dB, 0.4 у паузах ≈ −8 dB, лінійні рампи 8 кадрів).
- VO і SFX — окремі `<Audio>`; рівні SFX як множник `10**(dB/20)`. Фінальний мастер усе одно через ffmpeg loudnorm.

## 4. Мапінг на топ-10

| Відео | Трек | Автор · ліцензія | BPM | start_s | Настрій | Як лягає (drop/підйом) |
|---|---|---|---|---|---|---|
| `t14_01` | Electro Dreams (`v13/music/dot-electro-dreams.mp3`) · [бібліотека](https://mixkit.co/free-stock-music/tag/electronic/) | Arulo · Mixkit Stock Music Free License, no attribution | 120 | 5.75 | minimal tech pulse, build+drop | drop (15.75 s у треку) лягає на 10.0 s відео — момент «2-0 за 4 хвилини»; другий підйом — у think-паузі (+6 dB гап-рівень), стоп-хіт на reveal. |
| `t14_02` | Cyberpunk City (`v13/music/synth-cyberpunk-city.mp3`) · [бібліотека](https://mixkit.co/free-stock-music/tag/synth/) | Alejandro Magaña (A. M.) · Mixkit Stock Music Free License, no attribution | 100 | 0.0 | dark synth, moody, pulsed bass after ~20 s | темний синт; пульсований бас після ~20 s треку припадає на «The Athletic reported» (≈20 s відео) — підйом напруги; у think-паузі бас лишається, хай-хет зникає. |
| `t14_03` | Killers (`v13/music/orch-killers.mp3`) · [бібліотека](https://incompetech.com/music/royalty-free/music.html) | Kevin MacLeod · CC BY 4.0 — attribution REQUIRED in description: "Killers" Kevin MacLeod (incompetech.com), Licensed under CC BY 4.0 | 105 | 0.0 | epic orchestral-rock, starts big | трек «починається великим» — стартуємо з 0 s під хук; ducking −14 dB під VO; підйом у паузі перед «But the most nervous…» (≈16 s) і фінальний акорд на «Twelve to go». |
| `t14_04` | Digital Clouds (`v13/music/dot-digital-clouds.mp3`) · [бібліотека](https://mixkit.co/free-stock-music/tag/electronic/) | Alejandro Magaña (A. M.) · Mixkit Stock Music Free License, no attribution | 129 | 10.0 | bright tech house; used on p05 Vinícius (839) | трек p05 (найкраще відео); drop (29.9 s) — на 19.9 s відео = «Spain beat Argentina»: удар музики на поразці; гап-рівень у think; reveal — без нового хіта, лише ding. |
| `t14_05` | King Paranoia (`v13/music/drill-king-paranoia.mp3`) · [бібліотека](https://mixkit.co/free-stock-music/mood/ominous/) | Michael Ramir C. · Mixkit Stock Music Free License, no attribution | 120 | 0.0 | sparse sub-heavy drill-lite, hot-take | розріджений drill: бас-удари синхронні зі штампами «TOO OLD» (≈6 s) і «TOO MUCH» (≈7 s); музика глушиться до −20 dB під цитату Макларена, повертається на «Kane went on…». |
| `t14_06` | A Sexy Assassin (`v13/music/latin-a-sexy-assassin.mp3`) · [бібліотека](https://mixkit.co/free-stock-music/) | Michael Ramir C. · Mixkit Stock Music Free License, no attribution | 90 | 0.0 | reggaeton/dembow swagger | реггетон-свагер 90 BPM під аргентинського героя; бас-удар на кожну «штамп»-появу; −14 dB під VO; на «Villa fans sang his name» музика падає (контраст), повертається на «Fair comment». |
| `t14_07` | Tech House vibes (`v13/music/dot-tech-house-vibes.mp3`) · [бібліотека](https://mixkit.co/free-stock-music/tag/house/) | Alejandro Magaña (A. M.) · Mixkit Stock Music Free License, no attribution | 122 | 0.0 | driving house, confident | house 122 BPM; drop (14.3 s) = «the timing hurts» (≈14 s): поворот на травму; бари лідерборду ростуть на біт (кожен бар = 2 удари). |
| `t14_08` | Sun in Your Eyes (`v13/music/synth-sun-in-your-eyes.mp3`) · [бібліотека](https://mixkit.co/free-stock-music/tag/synth/) | Alejandro Magaña (A. M.) · Mixkit Stock Music Free License, no attribution | 100 | 0.0 | synthwave night-drive, showbiz glow | synthwave «шоу-ніч» під верхню половину; на «Meanwhile, back at his old club» (≈20 s) — фільтр low-pass 800 Гц на 1 біт (контраст «футбол»), далі повертається. |
| `t14_09` | Brainiac (`v13/music/dot-brainiac.mp3`) · [бібліотека](https://mixkit.co/free-stock-music/tag/electronic/) | Alejandro Magaña (A. M.) · Mixkit Stock Music Free License, no attribution | 118 | 0.0 | clean minimal, product-ad space | мінімал 118 BPM — «рекламний простір»; повна тиша 0.6 с перед «sprayed» (≈19 s), потім drop треку (16.3 s → вирівняти start_s так, щоб drop = 19.6 s відео: start_s ≈ 0 → зсув у монтажі −3.3 s). |
| `t14_10` | Aggressor (`v13/music/orch-aggressor.mp3`) · [бібліотека](https://incompetech.com/music/royalty-free/index.html?isrc=USUAN1700051) | Kevin MacLeod · CC BY 4.0 — attribution REQUIRED: "Aggressor" Kevin MacLeod (incompetech.com), Licensed under CC BY 4.0 | 150 | 0.0 | orchestral tension, 150 BPM locked grid | оркестрова напруга 150 BPM; таймер «тікає» на восьмих; ducking −14 dB; у think — тільки струнний остінато (гап-рівень), без ударних. |

10 відео — 10 різних треків. Атрибуція обов'язкова для `orch-killers` (t14_03) і `orch-aggressor` (t14_10): рядок CC BY 4.0 уже вписано в їхні description у `TOP10_SCENARIOS.md`/JSON — перевірити перед публікацією. Mixkit: без атрибуції, не реєструвати в Content ID.

## 5. QC музики/міксу (кожне відео)

1. `ebur128` master: I = −14 ± 0.5 LUFS, TP ≤ −1.5 dBTP.
2. Для кожного вікна 3 с з VO: short-term(VO) − short-term(music) ≥ 12 dB (рендерити стеми окремо).
3. Think-пауза: музика на гап-рівні, без SFX, без субтитрів.
4. Drop/підйом трапляється в запланованому біті ± 0.5 с (див. «Як лягає»).
5. Людське прослуховування: навушники + динамік телефона.