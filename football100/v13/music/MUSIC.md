# v13 music + SFX (open-library only)

Built 2026-12-05. Folder: `v13/music/`. Machine-readable twin: `music.json`. Sound was **NOT heard** by the agent (no audio playback is possible). Every statement about vibe is from library metadata plus numbers (LUFS, spectrum, onsets) and visual review of spectrograms (`_tools/spectrograms/*.png`).

## Quick pick

| Use | Slug | Why (numbers) |
|---|---|---|
| dark cinematic trap, heist/crime | `trap-daylight-robbery` | dark trap / crime-mission hook (120 grid, 56% sub/low energy) |
| dark trap, open-world crime | `trap-city-of-sins` | steady 808 pulse, big mid-track drop at 96 s (loudness x4.5) |
| drill/phonk-lite, sub-heavy sparse | `drill-king-paranoia` | hot takes: sparse, 85% low-band energy, strong grid (99% of onsets on 8ths) |
| orchestral epic tension, dark strings + drums, speed-metal-orchestral | `orch-aggressor` | tension/payoff: 150 BPM locked grid (87% on-beat), -10.6 LUFS |
| epic orchestral-rock hybrid, starts big (hook-ready) | `orch-killers` | hype opener: starts big, -7.6 LUFS short-term peak |
| orchestral-hybrid, pulsing bass | `hybrid-shark-thank` | pulsing-bass orchestral-hybrid with a mid-track lift |
| synthwave, Vice-City night-drive | `synth-sun-in-your-eyes` | Vice-City night-drive, locked 100 BPM grid (70% on-beat), loud (-10.6) |
| dark synth / night-drive, neon-city (visual only), moody | `synth-cyberpunk-city` | darker synth bed with pulsed bass section after ~20 s |
| reggaeton, stadium-Latin swagger | `latin-a-sexy-assassin` | reggaeton/dembow feel at 90 BPM, 80% low energy |
| electro-Latin dance, driving percussion | `latin-industries` | stadium Latin-electro, loudest track (-9.0 LUFS), 122 BPM |

## Tracks (10 kept of 53 analysed)

| slug | title | artist | library | licence | attribution | dur (s) / usable end | BPM (grid) / half / conf | first beat / first downbeat (s) | LUFS-I / ST-max / LRA / TP | vibe tags |
|---|---|---|---|---|---|---|---|---|---|---|
| `trap-daylight-robbery.mp3` | [Daylight Robbery](https://mixkit.co/free-stock-music/mood/ominous/) | Michael Ramir C. | Mixkit | [Mixkit Stock Music Free License](https://mixkit.co/license/#musicFree) | NONE required | 135.23 / 128.0 | 120.03 / 60.0 / high | 0.488 / 1.987 (conf 0.5) | -15.2 / -12.6 / 4.2 / -3.3 | dark cinematic trap; heist/crime; 808 + melodic bed; mission energy |
| `trap-city-of-sins.mp3` | [City Of Sins](https://mixkit.co/free-stock-music/mood/dangerous/) | Michael Ramir C. | Mixkit | [Mixkit Stock Music Free License](https://mixkit.co/license/#musicFree) | NONE required | 128.0 / 120.0 | 90.0 / 45.0 / medium | 0.639 / 2.639 (conf 0.55) | -15.8 / -14.3 / 9.6 / -0.4 | dark trap; open-world crime; steady 808 pulse; menacing |
| `drill-king-paranoia.mp3` | [King Paranoia](https://mixkit.co/free-stock-music/mood/ominous/) | Michael Ramir C. | Mixkit | [Mixkit Stock Music Free License](https://mixkit.co/license/#musicFree) | NONE required | 106.99 / 106.0 | 119.98 / 60.0 / high | 0.47 / 1.97 (conf 0.35) | -15.0 / -13.4 / 3.4 / -4.3 | drill/phonk-lite; sub-heavy sparse; hot-take; menacing |
| `orch-aggressor.mp3` | [Aggressor](https://incompetech.com/music/royalty-free/index.html?isrc=USUAN1700051) | Kevin MacLeod | Incompetech (Kevin MacLeod) | [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/) | **REQUIRED** (see below) | 238.86 / 232.0 | 150.0 / 75.0 / high | 0.0 / 1.2 (conf 0.43) | -10.6 / -7.8 / 4.1 / 0.8 | orchestral epic tension; dark strings + drums, speed-metal-orchestral; relentless pulse (150 BPM / 75 half-time); trailer / hot-take |
| `orch-killers.mp3` | [Killers](https://incompetech.com/music/royalty-free/index.html?isrc=USUAN1600024) | Kevin MacLeod | Incompetech (Kevin MacLeod) | [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/) | **REQUIRED** (see below) | 305.21 / 299.0 | 105.0 / 52.5 / high | 0.006 / 1.149 (conf 0.33) | -12.8 / -7.6 / 11.4 / 0.2 | epic orchestral-rock hybrid; starts big (hook-ready); choir + percussion; trailer |
| `hybrid-shark-thank.mp3` | [Shark Thank](https://mixkit.co/free-stock-music/mood/dangerous/) | Arulo | Mixkit | [Mixkit Stock Music Free License](https://mixkit.co/license/#musicFree) | NONE required | 97.34 / 95.0 | 90.0 / 45.0 / high | 0.0 / 0.0 (conf 0.48) | -16.2 / -14.6 / 5.9 / -0.2 | orchestral-hybrid; pulsing bass; tension/stinger drops; dangerous |
| `synth-sun-in-your-eyes.mp3` | [Sun in Your Eyes](https://mixkit.co/free-stock-music/tag/synthwave/) | Alejandro Magaña (A. M.) | Mixkit | [Mixkit Stock Music Free License](https://mixkit.co/license/#musicFree) | NONE required | 105.67 / 103.0 | 100.0 / 50.0 / high | 0.046 / 0.046 (conf 0.28) | -10.6 / -8.8 / 3.8 / 0.2 | synthwave; Vice-City night-drive; warm synth bed |
| `synth-cyberpunk-city.mp3` | [Cyberpunk City](https://mixkit.co/free-stock-music/mood/dark/) | Alejandro Magaña (A. M.) | Mixkit | [Mixkit Stock Music Free License](https://mixkit.co/license/#musicFree) | NONE required | 99.74 / 93.0 | 100.0 / 50.0 / high | 0.389 / 2.189 (conf 0.56) | -10.8 / -8.4 / 4.5 / 0.2 | dark synth / night-drive; neon-city (visual only), moody; pulsing bass drop |
| `latin-a-sexy-assassin.mp3` | [A Sexy Assassin](https://mixkit.co/free-stock-music/tag/reggaeton/) | Michael Ramir C. | Mixkit | [Mixkit Stock Music Free License](https://mixkit.co/license/#musicFree) | NONE required | 105.35 / 101.0 | 90.0 / 45.0 / medium | 0.308 / 0.974 (conf 0.43) | -12.9 / -11.0 / 3.4 / 0.5 | reggaeton; stadium-Latin swagger; dembow-style; bass-heavy |
| `latin-industries.mp3` | [Latin Industries](https://incompetech.com/music/royalty-free/index.html?isrc=USUAN1200015) | Kevin MacLeod | Incompetech (Kevin MacLeod) | [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/) | **REQUIRED** (see below) | 200.72 / 199.0 | 121.99 / 61.0 / medium | 0.482 / 1.466 (conf 0.34) | -9.0 / -6.1 / 3.9 / 1.7 | electro-Latin dance; driving percussion; big finale; stadium energy |

## Recommended start offsets (seconds into the track; all on the beat grid)

Cut grid: `t = first_beat_s + k * beat_period_s`. Bar phase (which beat is the "1") is a guess, so line up the strike/goal on any beat, not necessarily a downbeat. `plays_cleanly_for_s` = time left before the track fades/ends.

| slug | beat period (s) | offset 1 | offset 2 | offset 3 | offset 4 |
|---|---|---|---|---|---|
| `trap-daylight-robbery` | 0.4999 | 79.97 s (peak_energy, 48.0 s left) | 43.98 s (second_peak, 84.0 s left) | 1.99 s (track_intro, 126.0 s left) |  |
| `trap-city-of-sins` | 0.6667 | 95.98 s (drop_impact, 24.0 s left) | 69.31 s (peak_energy, 50.7 s left) | 45.31 s (second_peak, 74.7 s left) | 2.64 s (track_intro, 117.4 s left) |
| `drill-king-paranoia` | 0.5001 | 7.97 s (drop_impact, 98.0 s left) | 83.98 s (peak_energy, 22.0 s left) | 57.98 s (second_peak, 48.0 s left) | 1.97 s (track_intro, 104.0 s left) |
| `orch-aggressor` | 0.4 | 158.0 s (peak_energy, 74.0 s left) | 214.0 s (second_peak, 18.0 s left) | 1.2 s (track_intro, 230.8 s left) |  |
| `orch-killers` | 0.5714 | 168.01 s (drop_impact, 131.0 s left) | 188.58 s (peak_energy, 110.4 s left) | 24.01 s (second_peak, 275.0 s left) | 1.15 s (track_intro, 297.9 s left) |
| `hybrid-shark-thank` | 0.6667 | 21.33 s (drop_impact, 73.7 s left) | 29.33 s (peak_energy, 65.7 s left) | 74.67 s (second_peak, 20.3 s left) | 0.0 s (track_intro, 95.0 s left) |
| `synth-sun-in-your-eyes` | 0.6 | 16.85 s (peak_energy, 86.2 s left) | 57.65 s (second_peak, 45.4 s left) | 0.05 s (track_intro, 103.0 s left) |  |
| `synth-cyberpunk-city` | 0.6 | 50.19 s (peak_energy, 42.8 s left) | 11.79 s (second_peak, 81.2 s left) | 2.19 s (track_intro, 90.8 s left) |  |
| `latin-a-sexy-assassin` | 0.6667 | 6.31 s (drop_impact, 94.7 s left) | 27.64 s (peak_energy, 73.4 s left) | 83.64 s (second_peak, 17.4 s left) | 0.97 s (track_intro, 100.0 s left) |
| `latin-industries` | 0.4918 | 164.76 s (drop_impact, 34.2 s left) | 180.5 s (peak_energy, 18.5 s left) | 101.8 s (second_peak, 97.2 s left) | 1.47 s (track_intro, 197.5 s left) |

For 40-58 s videos pick an offset whose `plays_cleanly_for_s` is at least the video length plus fade (about 62 s).

## Licence proof per library

**Mixkit Stock Music Free License** (https://mixkit.co/license/#musicFree; text served at https://mixkit.co/license/modal/musicFree/), 7 tracks. Quote: "Items under the Mixkit Stock Music Free License can be used in your commercial and non-commercial projects for free. You’re permitted to download, copy, modify, distribute and publicly perform the Music Items on any web or social media platform, including internet-based video on demand services, podcasts and advertisements."

- Allowed list on the licence card: Allowed: Podcasts, Social Media video posts, Online marketing ads, Educational Purposes, YouTube videos * (* If you receive a claim, please forward the details to team@mixkit.co for assistance.)
- Not allowed: CDs & DVDs, TV & Radio Broadcasts, Video Games; no remixing / incorporating in a music-only track; no claiming as own; no registering with any rights-management service (Content ID).
- Attribution: none required. Per-track declaration in the Mixkit listing JSON-LD: `"copyrightNotice":"Mixkit Stock Music Free License"`, `"license":"https://mixkit.co/license/#musicFree"`.
- Practical rule: use the track only as a bed under voice/picture (no remix), do not register it with Content ID. If YouTube raises a claim, Mixkit asks you to forward it to team@mixkit.co.

**Creative Commons Attribution 4.0** (Kevin MacLeod / Incompetech; https://creativecommons.org/licenses/by/4.0/; FAQ https://incompetech.com/music/royalty-free/faq.html), 3 tracks. Quote from the FAQ: "Can I use your music... for YouTube videos? Yes, AND you can monetize the videos. Be sure to credit me."

- Attribution is REQUIRED. Put this in the YouTube description of every video that uses the track (copy-paste; FAQ format is `Title Kevin MacLeod (incompetech.com) Licensed under Creative Commons: By Attribution 4.0 https://creativecommons.org/licenses/by/4.0/`):

  - `orch-aggressor`:

    ```text
    "Aggressor" Kevin MacLeod (incompetech.com)
    Licensed under Creative Commons: By Attribution 4.0 License
    https://creativecommons.org/licenses/by/4.0/
    ```

  - `orch-killers`:

    ```text
    "Killers" Kevin MacLeod (incompetech.com)
    Licensed under Creative Commons: By Attribution 4.0 License
    https://creativecommons.org/licenses/by/4.0/
    ```

  - `latin-industries`:

    ```text
    "Latin Industries" Kevin MacLeod (incompetech.com)
    Licensed under Creative Commons: By Attribution 4.0 License
    https://creativecommons.org/licenses/by/4.0/
    ```

- Per-track evidence page (shows title, ISRC and the CC logo, as the FAQ advises printing): Aggressor: https://incompetech.com/music/royalty-free/index.html?isrc=USUAN1700051; Killers: https://incompetech.com/music/royalty-free/index.html?isrc=USUAN1600024; Latin Industries: https://incompetech.com/music/royalty-free/index.html?isrc=USUAN1200015

## SFX (v13/music/sfx/)

All from Mixkit Sound Effects (free licence, no attribution). WAV, 44.1 kHz, 16-bit PCM, mono where both channels were identical, otherwise stereo. Cut from the original Mixkit WAVs, short fades, peak-normalised as listed. Peak/RMS are dBFS; "active RMS" is the RMS of samples within 20 dB of the peak (more meaningful for hits). Use 1-2 per video, quiet.

Licence: **Mixkit Sound Effects Free License**, https://mixkit.co/license/#sfxFree. Quote: "Items under the Mixkit Sound Effects Free License can be used in your commercial and non-commercial projects for free. ... You’re permitted to download, copy, modify, distribute and publicly perform the Sound Effect Items on any web or social media platform, in podcasts and in video games, as well as in films and presentations distributed on CDs, DVDs, via TV or radio broadcast or internet based video on demand services."

| file | source (Mixkit id: title) | page | dur (s) | ch | peak | RMS | active RMS | use |
|---|---|---|---|---|---|---|---|---|
| `sfx/ball-strike-thud.wav` | 2108: Soccer ball quick kick (cut 0.08-0.85 s) | [ball](https://mixkit.co/free-sound-effects/ball/) | 0.77 | 2 | -3.0 | -25.1 | -10.8 | Low thump + short broadband slap; place the onset (0.06 s into file) on the strike frame. |
| `sfx/crowd-roar-swell.wav` | 3022: Stadium joy shouting crowd (cut 0.0-3.4 s) | [stadium](https://mixkit.co/free-sound-effects/stadium/) | 3.4 | 2 | -6.0 | -25.4 | -21.2 | Natural 3 s rise of a stadium crowd; start ~0.4 s before the goal/celebration cut. |
| `sfx/stadium-whoosh.wav` | 1489: Air woosh (cut 0.2-1.75 s) | [whoosh](https://mixkit.co/free-sound-effects/whoosh/) | 1.55 | 2 | -3.0 | -23.0 | -15.4 | Low air swoosh, peak ~0.5 s into file; peak lands on the cut. |
| `sfx/bass-hit-deep.wav` | 2299: Short bass hit (cut 0.04-1.1 s) | [bass](https://mixkit.co/free-sound-effects/bass/) | 1.06 | 1 | -3.0 | -15.6 | -10.0 | Sub-bass thump (centroid ~40 Hz) for title/odds reveals. Sound-design sample, not a field recording. |
| `sfx/camera-shutter.wav` | 1430: Camera shutter hard click (cut 0.07-0.62 s) | [camera](https://mixkit.co/free-sound-effects/camera/) | 0.55 | 2 | -3.0 | -29.9 | -16.4 | Mechanical SLR-style double click for photo/stat-card reveals. |
| `sfx/card-ding.wav` | 2864: Doorbell tone (cut 0.36-1.9 s) | [ding](https://mixkit.co/free-sound-effects/ding/) | 1.54 | 2 | -4.0 | -19.1 | -11.8 | Single soft bell tone (second note of the doorbell, ~1.3 kHz) for card/lower-third appear. |
| `sfx/whistle-short.wav` | 614: Police whistle (cut 0.05-1.1 s) | [whistle](https://mixkit.co/free-sound-effects/whistle/) | 1.05 | 1 | -3.0 | -13.9 | -11.2 | Referee-style pea whistle, tone 0.1-0.85 s. |
| `sfx/heartbeat-single.wav` | 490: Human single heart beat (cut 0.0-1.1 s) | [boom](https://mixkit.co/free-sound-effects/boom/) | 1.1 | 1 | -3.0 | -17.7 | -9.0 | Double thump heartbeat, sub-bass; tension beat before a reveal. |
| `sfx/crowd-chant-bed.wav` | 438: Crowd chanting at stadium (cut 0.0-8.0 s) | [stadium](https://mixkit.co/free-sound-effects/stadium/) | 8.0 | 2 | -8.0 | -24.1 | -21.3 | Stadium chant ambience bed; use very low under voice, <=1 per video. |
| `sfx/impact-cinematic.wav` | 2902: Movie impact intro presentation (cut 0.1-4.2 s) | [boom](https://mixkit.co/free-sound-effects/boom/) | 4.1 | 2 | -3.0 | -16.3 | -13.3 | Big trailer-style impact with tail; use only for the opening hook hit. |

Honest notes: `bass-hit-deep`, `impact-cinematic` and `heartbeat-single` are library sound-design/foley samples, not stadium field recordings. `crowd-roar-swell` is the first 3.4 s of a real stadium-crowd recording (natural rise, 0.9 s fade-out); `crowd-chant-bed` is an 8 s excerpt with 0.6 s fades. None of the files was auditioned by ear; spectrograms were checked (`_tools/spectrograms/sfx_final.png`).

## Sources tried that failed or were skipped

- **Pixabay Music (pixabay.com/music)**: curl -> HTTP 403 (bot protection) on /music/ and /service/license-summary/. WebFetch could read a search listing (titles, artists, durations) but no direct cdn.pixabay.com/audio MP3 URL is exposed in the page; no browser automation / bot-check bypass was attempted. Nothing used.
- **Uppbeat (uppbeat.io)**: curl -> HTTP 429 on /browse/music. Free tier needs an account and per-track attribution rules; skipped.
- **Free Music Archive (freemusicarchive.org)**: Search and track pages load; licence verified as CC BY 4.0 for the Alex Morgan drill/phonk/trap tracks, but /track/<handle>/download/ redirects to a Sign-in page (no account was created) and the player stream URL was not ripped. The uploader also flags those tracks "AI generated: Yes". Nothing used.
- **YouTube Audio Library**: Only reachable through YouTube Studio, which this lane must not touch. Skipped.
- **Mixkit per-track pages**: https://mixkit.co/free-stock-music/<slug>/ now 301-redirects to a search page, so page_url in this file is the Mixkit category/tag listing that shows the track; the exact asset URL and numeric Mixkit id are given instead. Per-track licence is declared in the listing JSON-LD ("copyrightNotice": "Mixkit Stock Music Free License", "license": "https://mixkit.co/license/#musicFree").
- **Mixkit id 462 (blind guess)**: A guessed asset id that is not in any listing I parsed; downloaded then deleted because its title/artist/licence could not be verified.
- **incompetech.com/music/royalty-free/licenses.html**: HTTP 404; the FAQ page https://incompetech.com/music/royalty-free/faq.html was used for the licence quote and credit format.

## Candidates analysed but not kept

- **Hitman (Kevin MacLeod)**: Orchestra is not click-locked: only 22% of strong onsets fall within 35 ms of the 76 BPM grid (37% on the 8th grid) and the second-half comb score collapses, so beat-synced cuts would drift. Dropped in favour of Aggressor.
- **Volatile Reaction (Kevin MacLeod)**: Published as 7/4 time (4/4 bar logic would be wrong). Loudest candidate (-7.9 LUFS) if odd metre is acceptable.
- **Black Vortex (Kevin MacLeod)**: Published as 7/8 time.
- **Crossing the Chasm / Hero Down / Cut and Run / Cyborg Ninja / Lagoa v2 / Neon Laser Horizon / Deep Haze / Hot Pursuit (Kevin MacLeod)**: Analysed; either weaker beat-grid evidence, bright/cheerful feel (Neon Laser Horizon), or duplicate vibe of a kept track.
- **Mixkit 404 Greed, 363 UK, 313 Highklassified, 768 Hip-Hop Beat, 318 Thunder, 304 Torey, 399 Billy the Kid**: Trap/hip-hop alternates. 404 has a good grid (0.37/0.63) and is the best spare; 363 and 313 have weak grid evidence (<0.3 on-beat) and 313 is almost pure sub-bass.
- **Mixkit 678/679/680 Epical Drums 03/05/04, 871 Fright Night, 677 Epical Drums 02, 552 Masking the Masters, 846 I Won't Surrender**: Orchestral/percussion-trailer alternates; weaker beat grid (<0.4 on-beat) or very quiet (-16 to -18 LUFS). Epical Drums 04 (679, 125 BPM) is the best spare.
- **Mixkit 974 Spanish Heart, 991 Esperanza, 339 Villa Penthouse, 1165 Back to East, 274 Reggaetton, 284 Mi Gente, 239 Be This Way, 435 Uncontrollable, 1071 Oscar el Asesino**: Latin/reggaeton alternates, softer or more lounge-like by loudness/spectrum; A Sexy Assassin (bass-heavy, -12.9 LUFS) and Latin Industries (-9.0 LUFS) were the most intense.
- **Mixkit 464 Sci-Fi Score, 114 Kodama Night Town**: Synth alternates; no dark pulse / too ambient.
- **Earlier channel tracks (Mixkit 369, 370, 357, 293, 706, 777, 836, 126, 124, 301 in v3/music)**: Not re-evaluated; the brief asked for mostly new tracks. None of the 10 kept tracks overlaps with them.

## Method and limits

- LUFS/LRA/true peak: `ffmpeg -af ebur128=peak=true` on the MP3 as downloaded.
- BPM: onset envelope from a log-compressed STFT (22.05 kHz, hop 256), autocorrelation with a tempo prior, then comb refinement of BPM and first beat (+-3%). Incompetech tracks were seeded with the published BPM (Aggressor 150, Killers 105, Latin Industries 122). `grid_validation` in music.json shows how many strong onsets land within 35 ms of the beat / 8th / half-time / bar grid (chance for the beat grid is about 0.07 / beat period, i.e. 0.13-0.2) and a comb score for each half of the track (tempo drift check).
- Confidence: `high` if >=85% of onsets are on the 8th grid and >=45% on the beat; `medium` if >=60% / >=30%; else `low`. `trap-city-of-sins`, `latin-a-sexy-assassin`, `latin-industries` are not `high` (dembow/808/syncopated patterns put many onsets off the main beat), so verify cut points against the waveform in Palmier (`mcp__palmier-pro__detect_beats` exists and is free) before relying on the grid.
- Not verified: actual listening, Content ID behaviour on YouTube, the true downbeat of any track.
