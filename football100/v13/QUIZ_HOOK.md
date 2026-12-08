# v13 QUIZ HOOK — binding spec (owner request 2026-12-06)

Owner's words (intent): put a **provocative question with answer options** into the **hook** of every video, combined with the provocative claim at the start. Tell the story. At the end give **2–3 seconds to think**, then **show the right answer**. Integrate with the current setup (7-beat story arc, picture = words, HUD, Impact subtitles).

This is the new default format for all v13 videos. It complements `STORY_CRAFT.md` and `BRIEF.md`; where they conflict on structure/length, this file wins.

## 1. Shape of a video (target 48–56 s, hard cap 58 s)

| Block | Time (approx.) | What the voice says | What the viewer sees |
|---|---|---|---|
| H1 Claim | 0.0–2.2 s | One provocative, specific claim with a name + number. Open loop. | Hero in the most dramatic real frame, Impact hook title, status pill. No logo/intro. |
| H2 Question | 2.2–7.0 s | "So, [question]? A: …  B: …  C: …" (options read as short phrases, ≤ 1.2 s each). | `quiz_card` slides in on the first option word; options appear one by one on their trigger words. Footage keeps running behind a 35 % darkening. |
| S Story | 7.0–≈44 s | Beats 2–6 of the arc (background → expectation → twist → why → forecast). 95–110 spoken words. The answer is **never spoken or shown** here. | Picture matches words. Quiz card shrinks to a small pill (top, y≈170–250) "Q · short question · A B C" so nobody forgets it. |
| T Think | 2.5 s (2.0–3.0) | Line before: "Lock in your answer." Then **voice silent for 2.5 s**. | Pill expands back to centre, 3-2-1 countdown ring, options visible, picture frozen on the hero (slow push-in, no cut). Music sits at the gap level (−4 dB), no SFX, no subtitles. |
| R Reveal | ≈3.5 s | "It's B: [answer + number]." + one dry line + closer question (comment bait without "comment YES"). | Correct row turns champagne-gold with a check, other rows fade to 35 %, answer value counts up with source+date. 1 soft SFX (card-ding). |
| E End | last 1.2 s | — | `end_card` (≤ 1.2 s). Final frame visually echoes frame 1 (same hero crop) so the Short loops cleanly. |

Word budget: 115–135 spoken words in total (≈ 2.6–2.8 words/s) + 2.5 s think pause ⇒ 48–56 s. If it runs over 58 s, cut story words, never the think pause or the reveal.

## 2. Question design (fair, provocative, answerable)

1. **Three options, A/B/C.** Short (≤ 4 words / ≤ 18 characters each).
2. The **answer is a dated, sourced fact or number** that the story resolves: a market/odds/probability figure, a count, a date, a name, a place, or an outcome. Never opinion, never a rumour stated as fact (a rumour question must be "Which club is **reported** to …?" with the source in the reveal).
3. The story must give the viewer **enough clues for an informed guess** (background + expectation + the twist's setup), but **must not state the answer** before reveal. The reveal must feel earned: "I almost got it".
4. **Provocation in the question itself**: use the broken-expectation structure. Examples (shape only, facts come from research): "Bookmakers had him at 75 %. What do they give him now? A 75 % B 54 % C 31 %" / "Who is the market's second favourite for the Ballon d'Or? A … B … C …".
5. **Distractors**: plausible and sourced where possible (e.g. earlier snapshot, rival's number). No joke options. No option that is obviously absurd. Spread distractors so the right answer is not systematically the middle or the longest.
6. **Correct letter varies across the 10-video batch** (no pattern; use A×3, B×3, C×4 or similar). Record it in the story file.
7. **Question types** (mix across batch): `number` (percentage/price/goals), `who` (player/club), `outcome` (what happened), `date_or_count`. Avoid yes/no.
8. No betting advice: the question is about a published number/event, never "who should you back". Say "market/odds snapshot per <source>, <date>", never "bet".
9. If new facts arrive before publishing, **re-verify the answer** (the answer is the one fact that must not be stale).

## 3. Story-file fields (extends `SCHEMA.md`; the schema/build patch must support these)

```json
"quiz": {
  "type": "number",
  "question": "WHAT ARE THE ODDS NOW?",          // ≤ 6 words on the card, ALL CAPS
  "question_short": "ARSENAL TITLE ODDS?",         // ≤ 22 chars, for the small pill during the story
  "options": [{"key":"A","text":"75 %"},{"key":"B","text":"61 %"},{"key":"C","text":"48 %"}],
  "correct": "B",
  "answer_text": "61 %",                           // what the reveal counts up to / shows
  "answer_source": "Opta, 5 Dec 2026",             // dated, named source, shown under the answer
  "trigger_words": {"card":"which","A":"A","B":"B","C":"C"},   // words in the hook question lines (resolved to whisper times)
  "think_s": 2.5,
  "answer_sub": "Opta supercomputer, 5 Dec 2026",   // optional line under the answer on the reveal (fix round 2026-12-07)
  "reveal_large_s": 2.0,                           // optional; default 2.0, never below gfx_dot timing.ts REVEAL_LARGE_MIN_S
  "kicker": "GUESS BEFORE THE END",                // optional card label
  "question_display": "…"                          // optional mixed-case display text; default = question cased like the vo
}
```
Builder output (build13, fix round 2026-12-07): `quiz_card.props` also carries `reveal_large_s`, `kicker`, `question_display`,
`question_short_display`, `answer_sub`. The card trigger defaults to the FIRST word of the `quiz_q` line (minus 0.05 s); captions of
the `quiz_q` line stop exactly at card entry (hide range from `t`), the think line and `[t_reveal, t_reveal + reveal_large_s]` are hidden.
Quiz stories always get `lock_in.gap_s = 0` and `reveal.lead_s = 0` (forced, logged as a plan warning) so the voice-track silence
equals `hold_s` (measured 2.51 s on t02 and p03 stems).
Lines get a `role`: `claim` (H1), `quiz_q` (H2), `story` (default), `lock_in` ("Lock in your answer."), `think` (`"vo": ""`, `"hold_s": 2.5`, shot = hero freeze/slow push-in), `reveal`, `closer`. The builder must treat `think` as silence of exactly `hold_s` and must not trim it.

HUD item (gfx contract addition): `{"type":"quiz_card","t":<card enter>,"len":<until end of reveal>,"props":{"question":…,"question_short":…,"options":[…],"correct":"B","answer_text":…,"answer_source":…,"t_pill":<s after t when it shrinks>,"t_think":<s after t>,"t_reveal":<s after t>}}`. Phases: ask → pill → think (countdown) → reveal. Component spec in `PLAYBOOK.md §6` (visuals).

## 4. Visual spec of the quiz card (broadcast-luxury, no neon)

- Panel: `#0B0C0F` at 86 % opacity, radius 24 px, 1.5 px champagne `#C9A24B` hairline that draws in; soft drop shadow. Label "GUESS BEFORE THE END" (Barlow Condensed, tracked, ivory 70 %).
- Question: Anton/Bebas Neue, ivory, ≤ 3 lines. Option rows: 96 px, key chip (gold outline, gold letter) + text (ivory). Rows enter 0.12 s apart on their trigger words (rule: visible when spoken, held ≥ 2 s).
- Ask phase placement: panel x 60–1020, y ≈ 360–900 (above the subtitle band y 1160–1420; subtitles are paused/hidden while the card is large and the voice reads options—options ARE the text).
- Pill during story: x 60–720, y 170–240, `Q · {question_short} · A B C`, 70 % opacity, never overlaps player tag/scorebug (move those to the lower-third zone if both are needed).
- Think: dim picture 35 %, big countdown ring in the centre (3 → 2 → 1, 0.83 s each, ivory numerals, gold ring that empties), options small below it.
- Reveal: correct row scales 1.06 with gold fill + check; others fade to 35 %; answer line counts up (1.0 s) with `answer_source` in small caps; `card-ding` SFX once, default −16 dB relative to the voice, never louder than −14 dB (builder clamps); the ding attack ends ≥ 0.12 s before the reveal voice onset (builder moves it earlier and logs `sfx_placed`).
- Never flashing, no glow, no colour cycling. Muted-safe: everything readable without sound.

## 5. Writing the hook + question (voice)

- H1 must stand alone as a provocation even if the viewer scrolls away before H2.
- H2 reads the options **in a fixed rhythm**: "A, sixty-one percent. B, forty-eight. C, thirty-one." Short, evenly paced, falling intonation on each option; a micro-pause (0.25 s) between options so the whisper timings separate them.
- The question words must repeat the hook's key noun so the viewer links claim → question.
- Reveal wording: write the reveal vo as `"It's C. …"`; voice13 speaks AND displays it as `"The answer is C. …"` (a bare "It's B" is mis-heard by Whisper, see §7). Write any other reveal wording in full yourself.
- Closer after the reveal: one short dry line + the audience question phrased as "Did you pick {correct}?" / "Which one would you have picked next time?" / a side-picking question; no "comment YES"; no "follow for more".

## 6. Verification (mandatory per video)

1. Extract frames at: card enter, each option's trigger word, pill start, think start/middle/end, reveal start/end. Look at them (Read tool). The answer must not be visible before `t_reveal`.
2. Audio: think pause is silent for 2.45–2.6 s (voice stem measured, < −60 dBFS run), music audible in the pause, reveal SFX ≤ 1.
3. The correct letter in the JSON equals the letter highlighted in the frame and the letter spoken.
4. The answer value equals the value in `facts.md` with its source and date; re-check on publish day.

## 7. TTS respelling map and Whisper proof (fix round 2026-12-07)

Nobody listens to the voice; Whisper recognition is the measurable proxy. Rule: the story `vo` keeps the DISPLAY spelling; the map in
`tools/tts_respell.py` changes the Kokoro input only (`voice13.tts_line`). Captions and `.srt` use the display spelling
(`DISPLAY_MAP`: Puskás, Raúl, Di Stéfano, Estêvão, Vinícius, Chavarría). `build13` maps the Whisper words of a respelt name back to
the display tokens (`asr_aliases`). Do not re-voice stories for this map in the builder lane; story lanes re-voice.

Method: `tools/tts_probe.py` synthesises each case with the voice13 chain (bm_george, speed 1.1, sentence synthesis, EQ, −16 LUFS)
and transcribes it with faster-whisper `base.en` and `small.en` (beam 5, word timestamps). A hit = the target (accent/case/punctuation
folded, plus `ASR_ACCEPT` spellings) is matched AND its minimum word probability is ≥ 0.6. Raw reports: `v13/tools/probe_reports/2026-12-07_r1..r5_*` (cases + per-model transcripts and probabilities). Re-run: `kvenv/bin/python v13/tools/tts_probe.py --map --out r.json`.

| Display | Kokoro input | base.en | small.en | Decision |
|---|---|---|---|---|
| KickOff | Kick-off | 0.64 OK | 0.71 OK | adopted |
| Opta | Op-ta | 0.66 OK | 0.78 OK | adopted (plain "Opta": base.en only); Whisper writes "Optar": accepted alias, captions keep "Opta" |
| Yamal | Yamahl | 0.72 OK | 0.72 OK | adopted |
| Ornstein | Ornstine | 0.82 OK | 0.94 OK | adopted |
| Puskas | Pooskash | 0.53 | 0.70 OK | adopted (best form; plain: base.en 0.55 only) |
| Celta | Selta | "Seltar" | 0.68 OK | adopted (small.en only) |
| Vinicius | Vinisyus | 0.54 | 0.58 | adopted as most stable spelling; below 0.6 = GAP |
| Estevao / Estêvão | Estevao | < 0.6 all forms | < 0.6 all forms | no respelling (GAP: Whisper vocabulary) |
| Calvert-Lewin | (unchanged) | fail | 0.78–0.80 OK | unchanged |
| Evanilson | (unchanged) | 0.43–0.49 | fail | unchanged (GAP) |
| Le Bris | (unchanged) | fail | 0.47 | unchanged (GAP); "Le Bree"/"Le Brees" not better |
| Chavarria | (unchanged) | fail | unstable (0.63 then fail) | unchanged (GAP) |

Answer letters. Short forms fail: "It's A." → "It's Ray"; "It's: C." → "It's a scene"; "Did you pick B?" → "Did you pick me?" (base.en).

| Form | A | B | C |
|---|---|---|---|
| "The answer is X." (isolated, rounds 2–3) | 0.76 / 0.77 | 0.86 / 0.92 | 0.90 / 0.95 |
| "The answer is X. …" full reveal lines of all 10 stories (round 5) | p02 0.82/0.80, t02 0.78/0.78, t05 0.81/0.78 | p03 0.88/0.93, p05 0.83/0.91, t03 0.75/0.74 | p04 0.92/0.94, t01 0.93/0.94, t04 0.95/0.94, t06 0.86/0.91 |
| "It's: X." (colon pause) | fail / 0.73 | 0.91 / 0.51 | 0.23–0.90 / fail–0.91 (unstable) |
| "Did you pick X?" (closer) | 0.72 / 0.58 | fail / 0.90 | small.en OK |
| "Did you pick answer X?" | 0.51 / 0.70 | 0.77 / 0.62 | 0.87 / 0.92 |

(values: base.en / small.en minimum word probability.) Final live-map run r6 (`2026-12-07_r6_live_map*`) reproduces every row above within ±0.03; plain-spelling baselines there: Yamal → "YAML" (both models), Celta → "Keltar/KELTA", KickOff → small.en "Kikhov", Vinicius → "Vinishes". Decision: the reveal line is reworded "It's X" → "The answer is X" in voice
AND display (`tts_respell.reveal_wording`, recorded per line in the voice json `display_vo`, applied in memory by
`build13.apply_display_vo`, ding `at_word "It's"` → token 0). It adds about 0.3 s per video; the longest current build is 57.73 s
(p03), so re-check the 58 s cap after re-voicing. `story.voice.reveal_wording: false` disables it. Closers stay as written: no
form passes A, B and C on both models (GAP; the answer has already been shown and spoken by then).
