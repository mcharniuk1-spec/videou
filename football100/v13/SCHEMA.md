# v13 story schema and assembler contract

Owner: assembler lane (`voice13.py`, `build13.py`). Times are seconds, frames are 30 fps, frame size 1080x1920.
Validate any story: `python3 v13/build13.py <id|path.json> --validate`. Working example: `v13/stories/_example.json` (fictional numbers, validated).

## 1. Story file `v13/stories/<id>.json`

```jsonc
{
  "id": "haaland_x",                       // [A-Za-z0-9_-]+, also the folder name in work/, voice/, out/
  "title": "...", "hook": "ALL CAPS HOOK", // hook is shown by hook_title in the first 1.3 s
  "status": {"tag": "CONFIRMED|OFFICIAL|REPORTED|RUMOUR|MARKET", "color": "#hex"},
  "news_date": "YYYY-MM-DD",               // warning if older than 7 days
  "voice": {"name": "bm_lewis", "speed": 1.0},          // optional (voice13 defaults)
  "music": {"track": "369", "start_s": 20.0, "level": 0}, // level = dB offset on top of the -10/-4 dB rule, default 0
  "style": {"drift": 0.03},                // optional: gentle push-in/out per shot (fraction), 0 = off
  "lead_s": 0.10, "gap_s": 0.30,           // optional defaults for lines (first line lead 0.25; last line gap 1.3)
  "auto": {"hook_title": true, "source_card": true, "end_card": true},  // auto items, all default true
  "end_card": {"cta": "..."},              // optional extra props merged into the end_card
  "beat_snap": true,                       // snap inner-line cuts to music beats (+-5 frames) if a beat map exists
  "lines": [ LINE, ... ],
  "sources": [{"claim": "...", "url": "...", "name": "...", "date": "YYYY-MM-DD", "show": true}],   // all 4 required; show:true -> on the source_card
  "footage_credits": ["..."]               // free text, provenance.json is built from this + clip sidecars
}
LINE = {
  "vo": "Spoken text. Short sentences. '|' = explicit 0.55 s beat.",
  "show": "OPTIONAL caption text override",   // "" = no caption for this line; words are timed proportionally across the line's voice
  "hi": ["words to emphasise"],                // IGNORED since 2026-12-07: captions are plain white (gfx subtitle_hi "white")
  "srt": "OPTIONAL .srt text for this line",   // else mixed-case `show`, else `vo` (display map applied)
  "lead_s": 0.10, "gap_s": 0.30,               // silence before the voice / after the voice (line length = lead + voice + gap)
  "speed": 1.0,                                // per-line TTS speed
  "shots": [ {"clip": "03", "dur_s": 1.8, "hold": "freeze_last_s", "in_s": 0.0, "anchor": "goal", "ev_at": 0.62,
              "rate": 1.0, "into": "cut|dissolve|dip", "into_frames": 5, "drift": 0.03, "subject": "haaland"} ],
  "items": [ {"type": "scorebug|goal_banner|player_tag|stat_row|prob_bars|rumour_card|transfer_card|rating_badge|lower_third|hook_title|source_card|end_card",
              "t_offset": 0.4, "at_word": "percent", "len": 2.5, "props": {...}} ],
  "sfx": [ {"name": "kick", "t_offset": 0.4, "at_word": "goals", "gain": -6} ]   // max 2 in the WHOLE story; "ding": default -16, clamped <= -14
}
```

* **Line timeline.** `line_start` = sum of earlier line lengths. The voice starts at `line_start + lead_s`. Total video length = sum of all line lengths, rounded to whole frames (so it is exact in audio and video). Target 40-58 s (the planner warns outside this).
* **Items.** `t_offset` is seconds from `line_start` (not from the voice). `at_word` (word text, optionally `word#2` for the 2nd occurrence, or an integer token index) overrides it: the item starts 0.05 s before that spoken word, and `t_offset` then acts as an extra shift. Items are clipped to the video end.
* `props.track` of a `player_tag` is a subject-track id. Shortcut `"clip:03"` = the subject track of the shot that uses clip 03 (same line first, else the first one in the story).
* **SFX.** Names (real recordings, Mixkit SFX licence, `v9/sfx/`): `kick, post, net, cheer, swell (reversed crowd roar = riser), applause, chant, groan, steps`. `gain` is dB relative to the voice RMS (default -5); quiet by construction, peak-capped. At most 2 per video (validator error otherwise).
* **Status colours** are only for the pill: green `#2ECC71`, amber `#FFAA1E`, red `#EB4034`; gold for MARKET.

## 2. Shot rules (how clips fill a line)

The line spans `L` frames. Shots are cut back to back inside it.
1. **Durations.** Shots with `dur_s` keep it; shots without share the remaining frames equally (min 12 frames). If every shot has `dur_s`, the last shot absorbs the difference. If fixed durations do not fit, all are scaled (warning).
2. **Clip longer than the slot** (`clip_len >= slot * rate`): trim. Start `a = in_s` if given; else, if the sidecar has events, the best event (priority goal > strike > save > card = celebration > talk, or the `anchor` kind/time) is placed at 62 % of the window (`ev_at`) so the build-up plays before the payoff; clamped to the clip. No events: start at 0.
3. **Clip shorter than the slot**, in this order:
   * missing <= 3 frames: freeze the last frame silently;
   * `hold: "freeze_last_s"`: play the whole clip at speed 1, then hold the last frame;
   * else if the stretch is <= 1.39x (rate >= 0.72): uniform slow-motion over the whole clip (frame-blended, no stutter);
   * else: rate 0.72 and freeze the rest. A freeze > 1 s prints a warning: give the line a longer clip or another shot.
   **A clip is never looped.** An explicit `rate` disables the auto slow-down.
4. **Transitions.** `into` on a shot describes the join with the previous shot: `cut` (default, hard), `dissolve` (crossfade), `dip` (dip to black). `into_frames` 4-6 recommended (2-8 allowed), centred on the cut so audio/gfx timing does not move. Dissolve/dip borrow half the frames from each side of the boundary (clone-padded when the clip has no more frames).
5. **Beat snapping** (optional). With `v13/music/music.json` (or `--music-json`) containing beats for the story's `music.track` (`{"<track>": {"beats": [s...]}}`, `{"tracks": {...}}` or a list with `track|id|name`; fields `beats|beat_times|downbeats`, seconds in the music file), inner-line cuts move to the nearest beat when within 5 frames and both shots stay >= 12 frames. Line boundaries stay on the voice.
6. **Camera drift.** Each shot >= 0.9 s gets a gentle 3 % push-in / push-out (alternating) on a 2x supersampled frame (sub-pixel quantisation <= 0.5 px, measured). `drift: 0` per shot, `style.drift` for the story or `--no-drift` turns it off, e.g. when the clip lane already baked in a punch-in.

## 3. Inputs and outputs

| What | Path |
| --- | --- |
| Prepped clips (clip lane) | `work/<id>/clips/NN.mp4` + `NN.json` (`events`, `subject_track` with `t,cx,cy,w,h` normalised, optional `subject` name) |
| Voice | `voice/<id>_<n>.wav` + `voice/<id>.json` (`durs`, `words` per line relative to the line wav, `text`, `lufs`, `peak`, `voice`, `speed`) |
| Overlay (gfx lane) | `work/<id>/gfx.mov` (ProRes 4444 alpha, 1080x1920, 30 fps); missing = built without overlay + warning (`--require-gfx` makes it an error) |
| `gfx.json` (written here) | `work/<id>/gfx.json` exactly the shared contract: `{fps, duration, captions[{t0,t1,text,hi?}], items[{type,t,len,props}], subject_tracks[{id,t0,t1,track[{t,cx,cy,w,h}]}]}` |
| `timeline.json` (written here) | line start/voice times, per-shot source window (`a`, `rate`, `freeze_s`, `mode`, `f0`, `n`, `into`), subject ids. Palmier assemblies read this to place clips |
| Mix | `work/<id>/mix.wav` (48 kHz stereo 24-bit, **already loudnorm -14 LUFS / -1.5 dBTP**), `work/<id>/stems/{voice,music,sfx}.wav` (pre-loudnorm), `work/<id>/mix.json` |
| Finals | `out/<id>/<id>-v13.mp4`, `<id>-v13-upload.mp4` (<= 9.4 MB), `<id>-first-frame.png`, `qc.json` |

**Captions** come from the Whisper word times: script tokens are aligned to the ASR words (difflib; tokens the ASR changed, e.g. `75%` -> "seventy-five percent", are spread across the matching span), then a DP groups them into 2-4-word ALL CAPS cards (prefers 3 words, breaks after punctuation, never ends a card on a function word, keeps number + unit together, <= ~22 characters). A card starts 40 ms before its first word, ends 140 ms after its last word, and butts against the next card if the gap is < 0.3 s. Digits are auto-highlighted (`hi` index list); `line.hi` adds words.

**Subject tracks** are resampled to every output frame of the shot, mapped through trim/slow-motion (`src = a + k/30 * rate`), light Gaussian smoothing (sigma 1.5 frames). Id = `shot.subject` or sidecar `subject` or `c<clip>`; repeated ids get `_2`, `_3`. A `player_tag` whose window is outside its track prints a warning.

**Auto items:** `hook_title` t=0 len 1.3 (props: `text`, `title`, `status`, `news_date`); `source_card` at `end - 4.3 s`, len 2.5 (props `sources[{name,date,claim}]`, the entries flagged `show`, max 2); `end_card` at `end - 1.6 s`, len 1.6 (`handle`, `url`, + `story.end_card`).

## 4. Voice (voice13.py)

`kvenv/bin/python v13/voice13.py <id|story.json> [--voice bm_lewis] [--speed 1.0] [--voice-dir DIR]`. Default voice **bm_lewis**, speed 1.0. Each sentence is synthesised separately, its own silence trimmed, joined with real pauses (`.` 0.30 s, `?` 0.34 s, `!` 0.28 s, `|` 0.55 s). Chain: high-pass 75 Hz, +2 dB low shelf 140 Hz, +2 dB presence 3.2 kHz, -2.5 dB at 7.2 kHz, compressor 2.2:1, two-pass loudnorm to -16 LUFS / -1.5 dBTP (a look-ahead limiter tightens if a peaky line cannot reach -16 linearly), 48 kHz mono 24-bit. `aboutfootball.uk` is spoken "about football dot U K"; `£80m`/`$2bn` -> "80 million pounds"; `v`/`vs` before a capital -> "versus". Runs offline (HF_HUB_OFFLINE=1): a voice not in the local cache is skipped, never downloaded.

**Voice comparison (`voice13.py --compare`)** on one numeral-free test sentence, same chain for all, results in `work/_asm_test/voice_test/voice_compare.json`. Nobody could listen; the pick is by metrics only (F0 register, band balance, steadiness, sibilance, Whisper WER/confidence; weights in `score()`):

| voice | F0 Hz | presence-low dB | loudness std dB | ASR prob | WER | score |
| --- | --- | --- | --- | --- | --- | --- |
| bm_george | 138.7 | -13.1 | 4.13 | 0.971 | 0 | -2.31 |
| **bm_lewis** | 115.7 | -9.9 | 4.85 | 0.991 | 0 | **-1.20** |
| bm_fable | 127.0 | -8.2 | 3.93 | 0.969 | 0 | -1.83 |
| am_michael | not in the local HF cache, not downloaded | | | | | |

bm_lewis is a deeper, warmer register with a better-balanced spectrum, but the margin is small and depends on the proxy weights. An ear check is still advised; `--voice bm_george` (or `story.voice.name`) switches back.

## 5. Audio mix (build13.py --stage audio)

* Voice = lines placed at `voice_start`. Voice RMS is measured over active speech frames (> -40 dBFS).
* Music from `v13/music/<track>.*` (fallback `v3/music/`), starts at `music.start_s`, loops with a 1.5 s equal-power crossfade if too short. High-pass 60 Hz, -2.5 dB mid scoop at 2.2 kHz, slow gain riding (65 % pull toward the track average, +-8 dB) so the targets hold even if the track is dynamic.
* Ducking from the voice envelope (10 ms frames): speech = frame within 24 dB of voice RMS, pauses < 0.28 s count as speech, 60 ms look-ahead, one-pole smoothing attack tau 0.09 s, release tau 0.40 s. Gain in dB = `-4 + env * (-10 - -4) + music.level` relative to the voice RMS, so **music is -10 dB under speech and -4 dB in long pauses**. Short pauses (0.3-0.5 s) only reach about -6/-7 dB because of the release time: that is intended (no pumping). A closed-loop check re-measures the speech windows and corrects the music level (+-6 dB) if it is off by more than 0.4 dB.
* Fades: music in 0.4 s (sin^2), out 1.8 s (cos^2). <= 2 SFX. Sum -> two-pass loudnorm (linear) to **-14 LUFS, -1.5 dBTP**, 48 kHz stereo; `mix.json` holds the measured values (voice RMS, music vs voice in speech and in pauses, final I/TP/LRA, SFX list).

## 6. Video (build13.py --stage video)

Shots are trimmed per input (`-ss/-t`), slowed/frozen as needed, drifted, grouped (hard cuts via `concat`, dissolve/dip via `xfade`), then graded and overlaid: S-curve (0.12->0.095, 0.88->0.905), warm highlights / cool shadows, saturation +4 %, vignette PI/5.5, temporal grain (`--grain`, default 3), overlay `gfx.mov`. Master: x264 High 4.2, CRF 16 (`--crf`), preset slow, `maxrate 35M`, 30 fps, bt709 tags, AAC 256k 48 kHz stereo, `+faststart`. Upload copy: two-pass x264 at the bitrate that gives <= 9.4 MB (retries with a lower bitrate if needed), AAC 128k. `qc.json`: duration, resolution, fps, codecs, LUFS/TP/LRA, black intervals (>= 0.1 s), planned vs scene-detected hard cuts, music/voice ratios, SFX count, and pass/fail checks. Heavy encodes run through `tools/slot.sh heavy 3 --`.

## 7. Using the mix from a Palmier assembly

Run `build13.py <id> --stage gfxjson` (writes `timeline.json`) and `--stage audio` (writes `mix.wav`). In Palmier: import `work/<id>/clips/*.mp4` and `mix.wav`, place each clip at `shots[].t0_s` for `n/30` seconds using `a` (source start), `rate`, and `freeze_s` from `timeline.json`, add `gfx.mov` on the top track, mute clip audio (clips have none), and use `mix.wav` as the only audio. Export at the same specs as section 6.

## 8. Fix-round additions (2026-12-07, B1-B12)

Story fields (all optional):
* `hook` may be an object `{"text": "...", "source": "ESPN", "date": "YYYY-MM-DD"}`; or `sources[i].hook: true` marks the source of
  the hook claim. `hook_title.props.source/date` come from `story.hook`, then the `sources[i].hook` entry, then `sources[0]`; never from
  `news_date`. The date is the SOURCE publication date shown as `3 Dec 2026` (`fmt_date`). `hook_props` still win (date normalised).
* `voice.respell {display: tts}` adds/overrides `tools/tts_respell.py` entries; `voice.letter_roles` (default `["reveal","closer"]`);
  `voice.reveal_wording: false` keeps "It's X" (default: reveal "It's X" -> "The answer is X" in voice AND display, `QUIZ_HOOK.md §7`).
* `display_map {vo spelling: display spelling}` adds to `tts_respell.DISPLAY_MAP` for captions and `.srt`.
* `quiz.answer_sub`, `quiz.reveal_large_s` (default 2.0, never below `gfx_dot/src/dot/timing.ts REVEAL_LARGE_MIN_S`), `quiz.kicker`,
  `quiz.question_display` (see `QUIZ_HOOK.md §3`).
* `publish.standins` (string or list): appended to the description as a stand-in-footage disclosure.

Voice json (`voice13.py`): `tts_text[i]` = exact Kokoro input; `display_vo[i]` = reworded display vo or null; `respell_map`.
`build13.apply_display_vo` uses `display_vo` in memory (old voice files without it are unchanged).

Builder behaviour:
* B6 quiz timing: `lock_in.gap_s` and `reveal.lead_s` are forced to 0 (plan warning) so the voice silence equals `think.hold_s`.
* B7 loop echo: the last 17 frames become a `loop` shot = a freeze of shot 0's first source frame (same clip, `a`, zoom), entered with a
  6-frame dissolve; `end_card.props.fade_out_s = 0.45`. Timeline shot fields: `loop`, `loop_zoompan`, `loop_zoom`, `mode
  "loop_freeze_frame0"`. QC `loop_echo` = mean |RGB| difference of the last frame vs frame 0 where the overlay alpha < 4 (target < 6/255).
* B8: an uncovered hard cut into the think line's first shot becomes a 6-frame dissolve (`auto_into`), unless the spec sets `into`.
* B5: the reveal ding is moved so its attack peak ends >= 0.12 s before the reveal voice onset (> -40 dBFS); `mix.json sfx[]` records
  `voice_onset_s`, `attack_s`, `moved_earlier`, `attack_end_before_onset_s`.
* Captions (B2): plain white; consecutive name tokens and number+unit stay on one card; none before `hook_title` ends (+0.25 s, hide
  range `[0, hook_end]`); tokens represented by an overlapping hero number are dropped; `quiz_q` captions end at card entry; the card
  trigger defaults to the first word of `quiz_q`. `hide_subtitle_ranges`: hook, quiz_q from card entry, think line, `[t_reveal,
  t_reveal + reveal_large_s + REVEAL_EXIT_S]` (integration: same span the overlay hides, REVEAL_EXIT_S read from timing.ts).
* `prob_bars.props.rows`: `{label, value, display, pct, sub?}` in spoken order, `row_order: "spoken"`.
* `.srt` (B1): integer-ms timestamps, phrase cues (flush at . ! ?, at , ; : — when >= 34 chars, or after 6 s), <= 42 chars x 2 lines,
  >= 300 ms, no overlaps, inside the duration, display spellings, quiz cues kept. `srt_check` errors stop the build (exit 5).
* QC (B4): `black_designed` (inside transitions, interludes, quiz think -> reveal) vs `black_unplanned`; warning when a designed black
  lasts > 0.2 s; checks `no_unplanned_black_frames`, `srt_valid`, `duration_<=58s`.
* Publish (B9): pinned comment that leaks the answer -> "Which did you pick: A, B or C? Tell me why." (warning); odds disclaimer only
  when the story shows odds/prices, else the model/statistics disclaimer; footage never "licensed"; accurate story-written footage
  disclosure kept, else the standard uncleared line; betting-brand names -> warning. Fields: `hook_source`, `has_odds`, `auto_edits`,
  `checks.{errors,warnings,pass}`.

## 9. Integration round (2026-12-07, t02 full rebuild)

* Duration fit: when lead/voice/gap sum exceeds `story.max_duration_s` (default 58.0 s), `plan()` compresses only the elastic pauses
  (leads of lines 2.., gaps of non-final lines; never the think hold, the quiz_q or lock_in gap, the reveal lead or the end-card tail)
  proportionally down to a 0.10 s floor, and logs `duration fit: ...` in `plan_warnings`. Narration is untouched. Cause: the B10 reveal
  wording ("The answer is X") adds about 0.7 s per quiz story after re-voicing.
* Captions are clipped to the merged `hide_subtitle_ranges` (a caption starting inside a range starts at its end; remnants < 0.2 s are
  dropped), so no caption remnant flashes for a few frames after the reveal veil.
* Hero numbers (B2): a numeric hero whose trigger word is not a number (t02 `12 DEC` on "Away") also represents the spoken number run
  whose value equals a number in the hero, when a matching unit/month word follows it ("twelve December") or the hero is exactly
  that single number.
