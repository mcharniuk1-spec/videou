# v15 AUDIO SPEC — voice, music, SFX, master

Date: 2026-12-11. Engine: `v15/build15.py` (imports `v13/build13.py`, patches it; v13 unchanged). QC: `v15/_tools/qc_audio.py`. SFX licences: `v15/SFX_LEDGER.csv`.

## 1. Targets (owner, 2026-12-11)

| Item | Target | How build15 does it | How it is checked |
|---|---|---|---|
| Voice | always very clear | voice chain (§2); music and SFX are set relative to the voice | `speech_band_voice_over_music_db` ≥ 14 dB (1–4 kHz) |
| Music under speech | ≈20 % of the voice = **−14 dB** RMS | gain riding + sidechain envelope, closed-loop correction to −14.0 | qc_audio: −14 ± 1.5 dB |
| Music in pauses | about **−8 dB** | envelope target −7 dB (short pauses never reach it fully; measured ≈ −8 … −9.5) | qc_audio: −8 ± 2.5 dB |
| Ducking / rises | music follows the edit | attack 0.09 s, release 0.30 s, 60 ms look-ahead; **+3 dB rise** over 0.6 s into each cover cut, `zoom_punch` and `blur_type` (×0.3 under speech); **−2 dB dip** under SFX hits | `mix.json.music_rises_at_s` |
| SFX | appropriate, ≤ 7 per video | v14 SFX library names and limits (`v14/_tools/sfx_data.py`); default level per type | `build15` validation: total ≤ 7, per-type `max` |
| SFX peak | ≤ VO peak − 6 dB | per-cue amplitude cap | qc_audio `sfx_peak_vs_vo_peak_db` |
| SFX over speech | never masks a word | per-cue auto-cut (≤ 8 dB) so every 100 ms window with active voice keeps the cue ≥ 10 dB under the speech level | qc_audio `sfx_over_speech_worst_db` ≤ −10 |
| Master | **−14 LUFS / −1.5 dBTP** | 2-pass linear `loudnorm`; limiter pass only if TP overshoots | ebur128 on `mix.wav` and on the master |

## 2. Voice chain (ffmpeg, applied to the assembled VO before levels are measured)

`highpass 75 Hz → deesser (i 0.45, m 0.6, f 0.55) → −1.5 dB @ 260 Hz (mud) → +2.5 dB @ 3.4 kHz (presence) → +1 dB high shelf @ 10 kHz (air)`

`mix.json.sibilance_5_10k_db` reports the 5–10 kHz share before/after the chain (de-ess with an air shelf: net change is small; the de-esser acts on the peaks).

## 3. SFX names (story `lines[].sfx[].name`)

Real recordings (Mixkit licence): `sub_drop`, `impact_hit`, `whoosh_soft`, `camera_shutter`, `card_ding`, `crowd_swell`, `ball_kick`, `heartbeat`, `chant_bed`, `ref_whistle`, `boot_steps`, `net_swish`, `crowd_groan`, `applause`, `reverse_cymbal` (reversed crowd swell).
Synthesised UI sounds (numpy, `v15/_tools/make_sfx15.py`): `ui_tick`, `clock_tick`, `mech_roll`, `split_flap`, `stamp_thud`, `riser_short`.
v13 names (`ding`, `whoosh`, `bass`, `thud`, …) still work and count against the same type limits.

Default level = the SFX_LIBRARY level for the type (dB vs voice RMS); a cue's `gain` overrides it. `ding`/`card_ding` on a reveal line keeps the v13 rule (attack ends ≥ 0.12 s before the voice onset).

Placement rules (SFX_LIBRARY §1): sound = an event in the frame or our own graphics' UI. `whoosh_soft` peak on a cover cut (whip, iris, dot_wipe). `mech_roll` with `odometer`. `sub_drop`/`impact_hit` once each, on the hook number or the twist. No SFX in the quiz think pause.

## 4. Commands

```bash
python3 v15/build15.py <id> --stage gfxjson                   # v15/stories/<id>.json -> v15/work/<id>/gfx.json (needs v15/work/<id>/clips/, voice in v15/voice)
bash v14/gfx_lux/render.sh <id>                                # gfx.json -> gfx.mov
V13_STAGGER=1 V13_TWOPASS=1 python3 v15/build15.py <id> --stage all --require-gfx   # audio + video -> v15/out/<id>/<id>-v15.mp4, qc.json
python3 v15/_tools/qc_audio.py v15/work/<id> --master v15/out/<id>/<id>-v15.mp4 --json v15/work/<id>/qc_audio.json
```

## 5. Smoke test result (v13 p05 copy, `v15/work/_engine_test/`, 2026-12-11)

Story `v15/work/_engine_test/p05_engine.json` = v13 p05 + whip, zoom_punch, blur_type, odometer, iris, neon/sweep hero, word_slam and 6 SFX. Master `out/p05-v15.mp4` (57.73 s, 1080×1920, 30 fps), upload copy 9.06 MB.

| Measure (qc_audio.py, independent of mix.json) | Value | Target | |
|---|---|---|---|
| music vs voice under speech | −14.48 dB (18.9 % of voice) | −14 ± 1.5 | PASS |
| music vs voice in pauses (6.3 s measured) | −9.44 dB | −8 ± 2.5 | PASS (low side) |
| speech band 1–4 kHz voice over music | 18.5 dB | ≥ 14 | PASS |
| SFX peak vs VO peak | −14.6 dB | ≤ −6 | PASS |
| SFX vs speech level while voice active (worst 100 ms) | −11.6 dB | ≤ −10 | PASS |
| mix.wav / master | −14.0 LUFS, −1.5 dBTP, LRA 1.8 | −14 / −1.5 | PASS |

build13-style QC (`out/qc.json`, v15 checks): all 15 checks pass; black frames only inside designed covers (whip 10.37 s, iris 36.97 s, quiz pinch 44.2 s).
Builder auto-cuts applied (rule "never on top of the voice"): sub_drop −0.4 dB, card_ding −1.8 dB; other cues at library level.

Known gaps: music in pauses sits ~1.4 dB under −8 because most pauses are short (< 0.6 s) and the release is 0.30 s; raise `MUSIC_GAP_DB` to −6 if the owner wants more lift. Sibilance metric barely moves (−18.4 → −19.2 dB 5–10 kHz share) because the +1 dB air shelf offsets the de-esser on the mean; peaks are reduced. Final judgement by ear (headphones + phone speaker) is not done.
