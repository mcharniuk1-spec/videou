# t04 script notes - Olise, "NOT FOR SALE" quiz Short (FIX lane, 2026-12-06)

Story file: stories/t04.json. Validator: `build13.py stories/t04.json --validate` printed "story 't04' valid (13 lines)", zero ERROR, zero WARNING lines.
Spoken words: 128 by my count (validator range 105-140 passes; spec 115-135). Longest sentence 14 words.
Measured TTS (scratch run, Kokoro bm_george speed 1.05, not part of the project output): speech 51.8 s. With lead 0.05 s, gap 0.15 s per line and the 1.2 s closer gap, the timeline is about 55.5 s. Cap 58 s. If it runs over: cut "a record" in line 6 first, then "in the cup" in line 5. Never cut the think pause.
Quiz: A 5/1, B 10/1, C 8/1. Correct C. Music: dot-tech-house-vibes, start_s 2.488.
Nobody has listened to the voice or the music mix. Alignment of the quiz words and the HUD words was checked on the whisper output (some ASR words are garbled, for example "bay" for "B", but every trigger word resolves through `line_tokens`).

## Beat table (start times from the measured scratch TTS)

| Beat | Line | ~Start s | VO | Picture (clip -> moment) | Hero / HUD | Transition |
|---|---|---|---|---|---|---|
| 1 claim | 1 | 0.0 | "Bayern's president says even three hundred million wouldn't buy Olise." | 01 -> m08 shush close-up (slow-mo 0.6) | hook title "HAINER: EUR 300M WOULDN'T BUY OLISE", status REPORTED, sub-line "Bayern president - t-online - 18 Nov 2026 - hypothetical, no offer made" | none |
| 1 quiz_q | 2 | 4.6 | "Olise's Ballon d'Or odds, per bet three-six-five, seventeenth of November? A, five to one. B, ten. C, eight." | 02 -> m04 Olise carries the ball, 03 -> m06 run + shush | quiz card on "Ballon"; options on "five", "ten", "eight" | none |
| 2 | 3 | 13.5 | "Reading debut at seventeen, Bayern at twenty-two, for a reported sixty million euros." | 04 -> m05 pointing, 05 -> m09 Olise after a shot | transfer_card at "Bayern" (EUR 60M, Sky Sports + Crystal Palace FC, 8 Jul 2024) | halftone |
| 3 | 4 | 19.3 | "Ninth in this year's Ballon d'Or vote." | 06 -> m05 hug | hero "9TH", kicker "Ballon d'Or vote", sub "Kane won it - FootballTransfers - 26 Oct 2026" | dissolve in |
| 4 | 5 | 22.1 | "Back from a foot bruise, he needed seventy-four seconds to score in the cup. Friday, another." | 07 -> m06 goal + run, 08 -> m07 close replay, 09 -> m03 Paderborn replay | hero "74 SEC" on "seventy-four" (Bayern 6-1 Hertha, 1 Dec, ZDF); lower-third and ball_marker on "Friday" (Bayern 1-0 Paderborn, Al Jazeera 5 Dec) | dot_wipe |
| 5 | 6 | 28.1 | "Bundesliga Player of the Season, seven World Cup assists, a record." | 10 -> m10 Mbappe finish, 11 -> m11 Mbappe celebrates | lower-third on "Bundesliga" (ESPN 16 May 2026); hero "7" on "Seven" (Pele 6 in 1970, Bundesliga.com 18 Jul 2026); lower-third on "World" (third-place match, Olise set up both Mbappe goals) | streak "2025-26" |
| 6 | 7 | 32.7 | "Third, behind Mbappe at five to one. Raphinha is fourth, at nine to one." | 12 -> m10 Mbappe close-up, 13 -> m01 Olise stand-in | hero "3RD" (bet365 prices via OLBG, 17 Nov 2026); lower-third table 1 Yamal 3/1, 2 Mbappe 5/1, 3 Olise, 4 Raphinha 9/1 | none |
| 7 | 8 | 38.5 | "Sport Bild reports Bayern want his plans by next summer." | 14 -> m04 slow-mo 0.7 | rumour_card REPORTED (Sport Bild via SB Nation / Yahoo, 3 Dec 2026; no talks yet) | hourglass |
| 7 | 9 | 42.2 | "My read: he's still a Bayern player next autumn." | 15 -> m06 close-up | hero "MY READ" (Hypothesis, not betting advice) | none |
| 8 lock_in | 10 | 45.3 | "Lock in your answer." | 16 -> m05 Olise points at camera | quiz pill expands | none |
| 8 think | 11 | 46.9 | (silence, 2.5 s) | 17 -> m08 slow-mo 0.4, push-in | countdown | none |
| 8 reveal | 12 | 49.6 | "It's C. Eight to one." | 18 -> m07 slow-mo finish | answer card "8/1" (bet365 prices via OLBG, 17 Nov 2026), ding at the first word, gain -6 | none |
| 8 closer | 13 | 51.9 | "Not for sale. Did you pick C?" | 19 -> m08 slow-mo, freeze last frame | end card | none |

Transition starts: 13.5, 22.1, 28.1, 38.5. Gaps 8.6, 6.1, 10.4 s (all above 3.5 s).
Hero starts: 19.3, 23.9, 30.1, 32.7, 42.6. Closest pair: 30.1 to 32.7 = 2.6 s (above 2.5 s, thin margin: if the whisper time for "Third" moves earlier by 0.1 s the spacing check can warn).
No hero starts inside a cover window.

## Why the story works now (and how the quiz is fair)

- Hook: one claim with a name and a number, dated on screen (Hainer, t-online, 18 Nov, hypothetical).
- Question: it names the bookmaker and the date, so 10/1 is no longer a possible right answer.
- Tension: he is ninth in the 2026 vote (Kane won) and third in the 2027 market (bet365 via OLBG, 17 Nov). That is the broken expectation.
- Clue before the reveal: "Third, behind Mbappe at five to one. Raphinha is fourth, at nine to one." His price sits between 5/1 and 9/1, so only C (8/1) fits. The words "eight" and "ten" are spoken only in the question.
- Forecast: "My read: he's still a Bayern player next autumn." Labelled opinion and hypothesis, not a tip.
- Humour (dry, informative): "Rusty?" over the 74 seconds; "Not a tip".
- The facts do support a workable story. They support a data story and a deduction puzzle more than a mystery. See `open_issues`.

## Clip proof table (what each shot shows, what it supports, limits)

All planned windows use frames I looked at (peek PNGs under work/t04/peek and work/t04/peek/fix). No clip has been prepped or rendered yet.

| Clip | Moment window | Shows | Spoken claim it supports | Limit / disclosure |
|---|---|---|---|---|
| 01 | m08 1.0-3.7 | Olise close-up, hand at temple then finger to lips | Mood only ("won't buy") | Frame 1. In-point moved to 1.0 (0.0-0.4 is a wide pitch shot). Stand-in: Champions League v Bodo/Glimt, upload 10 Sep 2026. |
| 02 | m04 0.6-4.0 | Olise #17 (name on back) carries the ball, 1v1, keeper blocks | Nothing factual | Not a goal. ge/sportv logos. Overlaps clip 14 (2.4-4.0). |
| 03 | m06 6.9-9.4 | Arms-out run, then finger-to-lips close-up (cup goal celebration) | Nothing factual | bitvavo / Krypto boards visible in t 6.9-7.5: crop or blur. Shares 8.0-9.4 with clip 15. |
| 04 | m05 0.3-3.2 | Olise pointing after the Friday goal | Backstory beat, facts sit on the card | No Reading or Palace archive footage (GAP). ge/sportv logos. |
| 05 | m09 4.9-6.3 | Olise #17 (OLISE on back) after a shot, ball in the net behind the keeper | Backstory beat, generic | Stand-in: CL game, 10 Sep 2026 upload. Occluded before t 5.2. |
| 06 | m05 3.4-5.8 | Olise hugging team-mates | "Ninth" (hero carries the fact) | Same raw file as clip 04 and 16. Soft 1080p30. |
| 07 | m06 3.3-5.7 | Hertha goal, wide, then the run | "seventy-four seconds in the cup" | Scorebug shows FCB 1-0 at 01:15. Wide part about 0.6 s. bitvavo boards: crop. |
| 08 | m07 3.2-5.5 | Close replay of the same goal, Olise finishes near post | "score in the cup" | Do not use m07 t below 3.0. Reused by clip 18. |
| 09 | m03 0.3-2.3 | Low-angle replay, Olise finishes at t 1.6 | "Friday, another" | ge/sportv logos. 30 fps slowed 0.5, soft. |
| 10 | m10 15.7-17.7 | Mbappe finishes (France 1-4 England) | "seven World Cup assists" (context) | Olise NOT visible. In-point 15.7: Kalshi board gone. |
| 11 | m11 3.8-5.4 | Mbappe celebrates | same | Olise NOT visible. Builder slows to 0.72 and holds the last frame (under 0.5 s). |
| 12 | m10 12.7-13.7 | Mbappe close-up (#10) | "behind Mbappe" | Picture matches the word. Window ends before the crowd cutaway at 13.9. |
| 13 | m01 4.4-5.8 | Olise pointing, clean Bundesliga feed | "Raphinha is fourth" | Stand-in: no Raphinha footage in the pool. Claims nothing about Raphinha. |
| 14 | m04 2.4-4.7 | Olise carries the ball, back view | Rumour line (generic) | Overlaps clip 02. |
| 15 | m06 8.0-9.4 | Finger-to-lips close-up in the Bayern home shirt | "My read" (generic) | Same footage as the end of clip 03. |
| 16 | m05 0.3-1.9 | Olise points at the camera | "Lock in your answer" | Replaces the old m08 0.0-1.5 window (wrong first frame). Overlaps clip 04. |
| 17 | m08 1.5-2.5 | Shush close-up, slow-mo 0.4, push-in | Think pause | Window shared with clips 01 and 19. |
| 18 | m07 3.3-5.3 | Slow-mo finish behind the answer card | Nothing factual | Same raw window as clip 08. |
| 19 | m08 1.0-2.6 | Shush close-up slow-mo 0.5, then freeze | "Not for sale" | Loop: clip 01 starts at m08 1.0, this clip freezes at about m08 2.6. Same close-up and pose family, not an identical frame. |

Reuse summary: m08 three times (01, 17, 19); m06 three windows (03, 07, 15; 03 and 15 overlap at 8.0-9.4); m05 three windows (04, 06, 16; 04 and 16 overlap at 0.3-1.9); m04 twice (02, 14; overlap 2.4-4.0); m07 twice (08, 18); m10 twice (10, 12). Distinct Olise footage is about 28 s. All of this is disclosed in the plan.

## Self-check

1. Read as prose: claim, question, backstory, a surprise (ninth vs third), form, why (Player of the Season, the assist record), the market clue, a reported rumour, a dated forecast, the reveal.
2. The answer is not spoken or shown before the reveal. The validator's leak check printed nothing. I also checked the word forms by hand: "eight" appears only in the question.
3. Dated numbers: 300M (18 Nov), 9th (26 Oct), 74 s (1 Dec), Friday goal (4 Dec), 7 assists (18 Jul), Player of the Season (16 May), prices (17 Nov), Sport Bild (3 Dec). Rumour labelled REPORTED with the source named. Forecast labelled "MY READ - Hypothesis".
4. Betting rules: no stake advice, no "value" wording, price shown as "bet365 prices via OLBG, 17 Nov 2026". The word "bet" appears only inside the bookmaker's name.
5. Picture matches words: where the pool has no matching footage (Reading, Palace, Raphinha, the World Cup assist itself) the picture is a neutral stand-in and carries no claim. Nothing is called licensed.
6. Known builder mismatch: the builder passes `story.status` (an object) to the hook_title; the overlay expects a string. Worked around with `hook_props.status = "REPORTED"`. Check the first frame after render.

## Open items for later lanes

- Human listen to the voice and music. "bet three-six-five" and "Olise" TTS pronunciation not checked by ear.
- Re-check the OLBG/bet365 price, the Sport Bild story and any Hainer update on publish day.
- Crop or blur: ge/sportv logos (m03, m04, m05), bitvavo / Krypto boards (m06, m07), goal graphic (m01).
- Rights: all footage is uncleared third-party broadcast footage. provenance.json must carry "uncleared - needs clearance or counsel decision". Do not call it licensed. The owner's disclosure template and PLAYBOOK section 7 differ on footage wording; the publish text follows PLAYBOOK section 7.

## Story fix lane round 1 (2026-12-07)

No spoken words changed; no re-voice (voice/t04.json from 04:29 already carries the respell map and "The answer is C" reveal wording).
Edits: lines[6] clip 12 (Mbappe close-up) dur_s 2.25 so "Mbappe at five to one" plays over Mbappe (cut 36.40, after "one" at 36.35);
lines[6].gap_s 0.35, lines[7].lead_s 0.45 and hourglass frames 20 -> 16 so no caption is clipped by the hourglass wedges
(captions end 39.741 / start 40.332; cover 39.80-40.33); sources[0].claim matches the on-screen sub-line; publish standins text
rewritten (no doubled prefix, matches the current shots) and the duplicate footage/voice line removed from the description
(the builder appends its own footage disclosure).
Measured: think voice digital silence 48.579-51.084 = 2.505 s, music -16.8 dBFS RMS in it; ding peak -14.0 dBFS, RMS -27.2 vs voice
-12.3 (about 15 dB under); master -14.0 LUFS, TP -1.5; faster-whisper reveal wav: base.en "The answer is C." (C 0.97), small.en "C," 0.92.

## Round 2, 7 Dec 2026
- quiz_q vo now keeps the display spelling 'bet365'; story voice.respell maps it to 'bet three-six-five' (Kokoro input unchanged).
- Closer changed from 'Not for sale. Did you pick C?' to 'Not for sale. Did you get it right?': faster-whisper base.en and small.en both heard 'pick scene?' (p 0.35-0.48); the reveal line already says 'The answer is C' (C p 0.92-0.96).
- quiz trigger words now anchored on 'November?' + measured offsets (Whisper writes the option letters as 'Of'/'Bay'/'C8.', so plain word triggers failed and all rows appeared at 13.2 s).
- beat_snap off: the snap pulled the Mbappe->Raphinha cut 4 frames early under 'AT FIVE TO ONE'.
