# v13 DOT music pool (6 new tracks) - 2026-12-06

Machine-readable twin: `dot_music.json`. Tools: `dot-analyse.py`, `dot-build.py` (re-runs the whole analysis and the excerpt renders). Spectrogram sheet of the six excerpts: `dot-spectrograms.png` (top to bottom: brainiac, digital-clouds, electro-dreams, loner, swish-swed, tech-house-vibes; the drop sits at 8.0 s = x 360 in every row).

**NO ONE HAS LISTENED TO THESE TRACKS.** Every "feel" statement below comes from the library's own tags plus numbers (tempo, grid fit, band shares, energy over time, spectrograms). Audition each file once before its first use. "Instrumental" is the library's claim (Mixkit lists no vocals); it was not checked by ear.

## Decision (reels' audio)

The two reels use the authors' "Original audio". Instagram gives no download and no licence. It was NOT downloaded or used. The pool below is the open-licence substitute for the same feel: minimal, rhythmic, tech/electronic pulse, 118-129 BPM, build and drop. None of these is a real GTA or Shakira recording. None of the six is in the earlier `music/` pool or the v3 pool (ids 369, 370, 357, 293, 706, 777, 836, 126, 124, 301).

## Licence (read 2026-12-06)

All six: **Mixkit Stock Music Free License**, https://mixkit.co/license/#musicFree (text served at https://mixkit.co/license/modal/musicFree/). Quote: "You're permitted to download, copy, modify, distribute and publicly perform the Music Items on any web or social media platform, including internet-based video on demand services, podcasts and advertisements." Allowed list on the card includes YouTube videos (* "If you receive a claim, please forward the details to team@mixkit.co"). Not allowed: CDs/DVDs, TV/radio broadcast, video games; no remixing or use in a music-only track; no claiming as own; no registering on any rights-management service (Content ID). **Attribution: none required.** Optional courtesy line: `"<Title>" - <Artist>, Mixkit`. Rule in practice: use as a bed under voice and picture only, never register the finished video's audio in Content ID.

Pixabay Music (403 to scripts) and Free Music Archive (download needs sign-in) were not usable here; YouTube Audio Library lives in Studio and is out of bounds. Same reasons as `MUSIC.md`.

## Pool

Source for every file: `https://assets.mixkit.co/music/<id>/<id>.mp3` (the file Mixkit serves; MP3, 44.1 kHz stereo, 256 kbps). Downloaded 2026-12-06. Listing pages carry title, artist, tags. `bpm` is the measured grid; `bpm2` is `tools/palmier_notes/beat_grid.py` as a cross-check.

| file | title / artist (Mixkit id) | size | dur / usable end (s) | bpm / bpm2 | beat offset (s) | first downbeat (s) | drop (s) | LUFS-I / ST-max / TP | on-grid beat / 8th | dyn spread (dB) / hi hits per s | bands low / mid / hi | recommended_for |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `dot-electro-dreams.mp3` | Electro Dreams / Arulo (190) | 3.70 MB | 115.8 / 113.0 | 119.98 / 120.19 | 0.244 | 0.744 (low conf) | 15.75 (x8.7); 2nd 63.26 | -13.0 / -9.8 / +0.3 | .47 / .89 | 27.7 / 2.35 | .49 / .46 / .06 | hype, quiz, odds |
| `dot-swish-swed.mp3` | Swish Swed / Arulo (201) | 4.59 MB | 143.5 / 138.0 | 119.98 / 120.07 | 0.470 | 1.970 | 39.98 (x2.9); break 23.98; 2nd 103.99 | -13.0 / -11.8 / +0.6 | .47 / .99 | 24.0 / 3.50 | .84 / .12 / .04 | hype, news, odds |
| `dot-loner.mp3` | Loner / Arulo (199) | 3.37 MB | 105.2 / 100.0 | 117.48 / 117.61 | 0.226 | 0.737 (low conf) | 15.04 (x1.5); 2nd 40.57 | -12.0 / -10.9 / +0.8 | .43 / .80 | 22.9 / 2.49 | .59 / .39 / .01 | news, rumour, quiz |
| `dot-tech-house-vibes.mp3` | Tech House vibes / Alejandro Magana (130) | 3.28 MB | 102.4 / 97.0 | 122.01 / 122.25 | 0.029 | 0.521 | 14.29 (x1.45); 2nd 83.14 | -9.9 / -8.2 / +0.6 | .53 / .82 | 19.9 / 3.43 | .75 / .22 / .01 | quiz, rumour, news |
| `dot-brainiac.mp3` | Brainiac / Alejandro Magana (167) | 3.40 MB | 106.4 / 103.0 | 117.98 / 117.83 | 0.000 | 0.000 | 16.28 (x1.6); 2nd 73.24 | -10.6 / -7.3 / +0.7 | .61 / .95 | 11.7 / 1.83 | .26 / .68 / .06 | rumour, news, quiz |
| `dot-digital-clouds.mp3` | Digital Clouds / Alejandro Magana (175) | 3.23 MB | 101.0 / 98.0 | 128.97 / 129.05 | 0.128 | 0.128 | 29.90 (x2.0); 2nd 67.12 | -13.1 / -9.8 / +0.7 | .55 / .78 | 18.0 / 1.81 | .67 / .26 / .03 | odds, quiz, hype |

Beat grid: `t = beat_offset_s + k * 60/bpm` (period 0.5000, 0.5000, 0.5107, 0.4918, 0.5085, 0.4652 s in table order). `downbeats_s` (first 40) is in the JSON. SHA-256 of each file is in the JSON.

Listing pages: electro-dreams and loner https://mixkit.co/free-stock-music/house/ ; swish-swed and tech-house-vibes https://mixkit.co/free-stock-music/discover/tech/ ; brainiac and digital-clouds https://mixkit.co/free-stock-music/electronic/ (per-track pages redirect to a search page, as noted in `MUSIC.md`).

## Why each fits the DOT feel (numbers, not ears)

Target: minimal tech pulse, tick/kick, warm sub, sparse plucks, clean space between hits so cover-transition hits are audible, build and drop. "Clean space" is measured as the spread between loud and quiet 20 ms frames in the body of the track (higher = more air between hits).

- **electro-dreams** - best structure. Energy profile: about 16 s at -29 dB (near-silent sparse intro), then a x8.7 jump to the full groove, a break at 46.8 s, a second drop at 63.3 s. Widest dynamic spread (27.7 dB), so transition hits stay audible. Weak point: the comb score is low in the second half (.20), so verify the grid late in the file; quietest of the pool (-13.0 LUFS) which suits "under voice".
- **swish-swed** - cleanest grid (99% of onsets on 8th positions, two estimators agree at 120.0). Sub-bass led (84% low band), mid-body thin = room for the voice. Full groove to 24 s, break (-20 dB) 24-40 s, drop at 40 s. 143.5 s long, so the 45-100 s window is a section choice: use 28-110 s.
- **loner** - sparse and steady tech-house (hi band 1% of energy, 22.9 dB spread). Lifts at 15 s and 40.6 s only; calm and low-key, not a big drop. Good for news and rumours where the picture must lead.
- **tech-house-vibes** - warm sub (75% low band), solid grid in both halves (comb .61 then .49), 15 s intro then full groove. Library tags: Electronica, Sexy, Relaxed, Intro.
- **brainiac** - the "Mechanical / Futuristic / Investigation" one: 68% of energy in the mid band (plucky, not bass-led), 95% of onsets on 8ths, beat-on-grid .61 (highest). Least air (11.7 dB spread), so keep it lower under hits. Second half comb is weak (.26) because it thins out from about 80 s; use the first 75 s.
- **digital-clouds** - sparsest top band (1.8 hits per s), airy, grid confirmed by both estimators at 129 BPM. Two lifts (30 s, 67 s). 129 BPM sits 4% above the 124 target.

## Where to start a 40-58 s video

Start on a bar so the drop lands about 12 s in (hook, then drop with the first hero card). Or play from 0 for the natural build. `plays clean` = usable end minus start.

| slug | start on bar (s) | drop lands at (s) | plays clean (s) | or from 0: drop at (s) |
|---|---|---|---|---|
| electro-dreams | 4.745 | 11.0 | 108 | 15.7 |
| swish-swed | 27.975 | 12.0 | 110 | 40.0 (long intro) |
| loner | 2.780 | 12.3 | 97 | 15.0 |
| tech-house-vibes | 2.488 | 11.8 | 94 | 14.3 |
| brainiac | 4.069 | 12.2 | 99 | 16.3 |
| digital-clouds | 18.736 | 11.2 | 79 | 29.9 |

Ending: all six end in a tail or fade at the usable-end time (not loopable). For a 55 s video no ending is needed; fade the bed 1.0 s at the end.

## 20 s test excerpts (for the transition-hit audibility test)

`ROOT/v13/work/_dot_test/music_<slug>.wav` (PCM 16-bit 44.1 kHz stereo, 20 ms edge fades). Each starts on a beat, 8.0 s before the main drop, so the drop is at about 8.0 s (7.87-8.17 s; see `excerpt` in the JSON, incl. beat offset inside the excerpt and excerpt LUFS). Start points: electro-dreams 7.745 s, swish-swed 31.976 s, loner 6.865 s, tech-house-vibes 6.422 s, brainiac 8.138 s, digital-clouds 21.992 s. Excerpt loudness (LUFS-I): -13.6, -13.2, -12.6, -10.2, -9.5, -12.6.

## Level notes

- Library MP3s peak above -1 dBTP (+0.3 to +0.8). Use `gain_for_tp_minus_1_db` from the JSON (-1.3 to -1.8 dB) or a limiter before the final mix.
- Brief rule: music about -9 to -11 dB under the voice while speaking, -4 dB in pauses. The pool sits at -9.9 to -13.1 LUFS before ducking; `tools/palmier_notes/duck_keyframes.py` handles the dip. The DOT spec's tiny low-pass/duck dip on the cover frame stays the only "transition sound".

## Risks

1. **Never auditioned.** Feel claims are inferred. First use needs a human ear (or one look at the spectrogram sheet).
2. **Bar phase is a guess.** The beat grid is solid, the "1" of the bar is a vote of phrase boundaries: strong for tech-house-vibes (3 of 3), brainiac, digital-clouds, swish-swed; split for electro-dreams (phases 1 and 3 tie at 2:2) and loner. Treat bars as +-1 beat; hit transitions on beats, not "downbeats".
3. **ID3 tempo tags disagree** for brainiac and digital-clouds (TBPM 140, FL Studio export). The measured 118 and 129 BPM agree across two estimators and 95% / 78% of onsets sit on the 8th grid. Check with Palmier `detect_beats` before cutting on the grid.
4. **Content ID.** Mixkit tracks are re-uploaded by others; a false claim is possible. Licence says forward claims to team@mixkit.co. Keep the licence page URL in `provenance.json`.
5. **Artist diversity is low**: only Arulo and Alejandro Magana (three each), from one library. Two other libraries were not reachable without a sign-in or bot bypass.
6. **Swish Swed is 143.5 s** (over the 45-100 s target as a file). Only the section choice makes it fit.
7. **The look-alike risk**: tech-house beds are common in showreels. This is a feel match, not a sound match of the reels' original audio.

## Quiet UI / foley SFX candidates (listed, NOT downloaded into `music/`)

Licence: **Mixkit Sound Effects Free License**, https://mixkit.co/license/#sfxFree (text read 2026-12-06): free for YouTube and commercial use, no attribution, no Content ID registration, no stand-alone redistribution. Previews were fetched to a scratch folder only to measure them. "Real-recorded" is inferred from the titles; not auditioned. All three MP3 previews decode above 0 dBFS (+1.0 to +1.7): trim at least -6 dB.

| role | Mixkit id / title | file | dur (s) | peak at (s) | centroid | notes |
|---|---|---|---|---|---|---|
| soft pop | 2358 "Long pop" ([pop](https://mixkit.co/free-sound-effects/pop/)) | https://assets.mixkit.co/active_storage/sfx/2358/2358-preview.mp3 | 0.48 | 0.03 | 1.1 kHz | low-centred, soft |
| single tick | 1117 "Classic click" ([click](https://mixkit.co/free-sound-effects/click/)) | https://assets.mixkit.co/active_storage/sfx/1117/1117-preview.mp3 | 0.29 | 0.13 | 7.0 kHz | very short, dry; alt 2585 "On or off light switch tap" (20 ms event at 0.00 s) |
| paper / drop | 386 "Newspaper falling to the floor" ([paper](https://mixkit.co/free-sound-effects/paper/)) | https://assets.mixkit.co/active_storage/sfx/386/386-preview.mp3 | 0.61 | 0.21 | 4.9 kHz | soft paper slap, active 0.03-0.28 s; alt 1530 "Paper slide" |

Default reveal stays `music/sfx/card-ding.wav` (Mixkit 2864, 1.54 s, peak -4 dBFS). SFX limit stays at most 2 per video (DOT_STYLE.md section 7): if the quiz reveal uses the ding, the pop above is only an alternative, not an addition.

## Method

`music/_tools/analyse.py` (LUFS via ffmpeg ebur128, STFT onset envelope, autocorrelation, comb refinement; read-only import) plus `dot-analyse.py`: dynamic spread, hi-band onset density, per-beat energy, drop = beat where mean energy of the next 8 beats over the previous 8 is maximal (after a below-median stretch) localised to the single beat, break = the reverse, bar phase = vote of those boundaries mod 4, cross-check with `tools/palmier_notes/beat_grid.py`. 22 Mixkit candidates (ids 102, 106, 115, 123, 130, 143, 160, 161, 162, 167, 171, 175, 190, 199, 201, 623, 628, 719, 721, 722, 1062, 1168) were analysed; the six above were kept. Rejected: 123 and 162 (flat loud, no build), 160/162/628 and 102 (128-135 BPM), 623 (289 s), 1168 (105 BPM vs 140 conflict, weak spread), 722 (weak grid, 156 BPM estimator conflict), 1062 (very quiet, estimators conflict), 171 (beat-on-grid .27), 161/143/115/721/719 (about 85-94 BPM).
