# t05 script notes (v13 quiz Short, topic MADRID RUMOUR) - revised after review, 2026-12-06

Story file: `v13/stories/t05.json` (validates "valid (12 lines)"). Voice bm_george speed 1.10 (L2 quiz line 1.12). Music dot-brainiac (start 4.069 s). `quiz.correct` = A. `auto.source_card` = false (see Pipeline note).
Timing from a real Kokoro + Whisper run of the new text into a scratch voice dir, then `build13.py --stage gfxjson` with stub clips: **57.70 s** (cap 58 s), gfx_dot validate: 0 errors, 0 warnings. Counting method: **116 spoken words by whitespace count** (121 if a hyphenated number counts as two). The 115 floor and the 58 s cap are tight together with this voice (about 2.0 words/s measured, pauses of 0.3 s after every sentence); words were traded against time, not the reverse. SFX: one ("ding" on "It's", gain -6).

## What changed after the review (and what the reviewer got right or wrong)

| Review point | Verdict | Change |
|---|---|---|
| High: denial misattributed | Right. Goal (17 Nov): Romano's "entertaining, but not true" quote and City's "false / no chance" statement answered Riquelme's summer election-campaign claims, not Harris's post | L5 now "Earlier this year, his camp called Madrid talk untrue." Lower third "His camp, summer 2026 / Denied election-campaign claims, via Romano". Description states it was not a reply to this report |
| Med: hook overstates | Right. Origin is a Nick Harris X post relaying an unnamed contact; it says Perez, not "Madrid", is confident | Hook "Madrid's president reportedly thinks otherwise"; title "Why is Pérez reportedly confident?"; card source "Nick Harris via Goal, 17 Nov 2026" |
| Med: quiz weakly fair | Partly right. Scale was missing (fixed). The 12 vs 38 split cannot be fully separated by clues: kept and documented | Question vo: "Football Whispers' score out of one hundred?"; the card shows "x / 100". The index page names no window, so no window is spoken |
| Med: forecast has no outcome | Right | "City reportedly expect him to stay, barring serious sanctions. My read: he stays in 2027." Hero "My read / STAY", sub basis TEAMtalk via Yahoo, 1 Dec 2026 |
| Med: reported schedule spoken as fact | Right | "reportedly opens mid-December"; sub "Reported by The Times, 4 Dec 2026" |
| Med: picture does not match the legal story | Right | See picture table. Not fully solvable: no footage of the case or of Perez exists |
| Low: word count | Right | 116 whitespace words; method stated above |
| Low: pinned comment | Right | "Which did you pick, A, B or C, and why?" |
| Low: lower third / hero hold | Right | Arsenal lower third starts at its shot (3.05 s into L3 line) and ends before the beat; hero 3 len 2.0 (spills about 0.5 s over the hard cut into beat 3, no cover transition there) |
| Low: MID-DEC / LUNCH | Kept | Unchanged, not blocking |
| Low: rights wording, smirk clip | Right | Description: "uncleared third-party broadcast footage ... used for commentary/news reporting"; smirk clip (m10) removed |
| Low: "found guilty" | Kept | Sources (BBC, Al Jazeera, news pages) say guilty; hero sub credits the Commission |

## Script (final)

| Beat | Role | VO | Hero / HUD (time on the final timeline, from gfx.json) |
|---|---|---|---|
| 1 | claim | Haaland's deal runs to twenty thirty-four. Madrid's president reportedly thinks otherwise. | hook title |
| 1 | quiz_q | Haaland to Madrid: Football Whispers' score out of one hundred? A, thirty-eight. B, twelve. C, sixty-four. | quiz card 6.15 s; A 10.0, B 11.7, C 13.0 |
| 2 | story | Born in Leeds, just after his father joined City. Now: three Golden Boots. | halftone 13.8; lower thirds Leeds 14.8, Arsenal 17.2; hero 3 at 17.8 |
| 3 | story | Florentino Pérez is reportedly confident of signing him next season. | lower third Bernabeu 19.6; REPORTED card at "confident" 21.35 (Nick Harris via Goal, 17 Nov 2026) |
| 4 | story | Source: a contact who lunched with Pérez. Earlier this year, his camp called Madrid talk untrue. | dot_wipe 23.7; hero LUNCH 25.4 (sub Nick Harris via Goal, 17 Nov 2026); lower third camp, summer 2026 at 26.8 |
| 5 | story | City were found guilty on 114 of 115 charges. | streak CHARGES 30.1; interlude (paper) 114/115 at 31.95, len 2.0 |
| 6 | story | The appeal reportedly opens mid-December, ruling expected next year. | hero MID-DEC 37.0 (sub Reported by The Times, 4 Dec 2026) |
| 7 | story | City reportedly expect him to stay, barring serious sanctions. My read: he stays in 2027. | hourglass 39.6; hero STAY 45.3 (sub Basis: TEAMtalk via Yahoo, 1 Dec 2026) |
| 8 | lock_in / think / reveal / closer | Lock in your answer. (2.5 s silence) It's A. Thirty-eight. Unlikely. Lunch is not a contract. Did you pick A? | window hourglass 48.8; ding at "It's"; reveal answer chip: 38 / 100, Football Whispers Index, 29 Nov 2026 |

Heroes: 17.8, 25.4, 37.0, 45.3 s (gaps over 2.5 s). Interlude 31.95-33.95 s hides the subtitles for "on 114 of 115". Cover cuts at 14.2, 24.0, 30.4, 40.1 s (over 3.5 s apart). Hero STAY (not "STAYS") so it does not repeat the subtitle word (validator warning).

## Picture = words (what each shot proves)

| Line | Shots | Honest status |
|---|---|---|
| L1 claim | 01 face (m04), 02 walking back (m11) | Haaland on screen under "Haaland's deal" and a calm shot under the report; no claim made by the picture |
| L2 quiz | 03 PSG header (m06), 04 PSG finish (m07) | Backdrop under the question |
| L3 Leeds / Arsenal | 05 Leeds goal (m03), 06 Arsenal winner (m09) | Lower thirds name each match; hero 3 and its sub carry "three Golden Boots" |
| L4 Perez | 07 Bernabeu stands (m12), 08 Haaland from behind (m04) | STAND-IN for Perez (no footage); lower third names the match; "him" = Haaland shown |
| L5 source | 09 Bernabeu stands, later window (m12), 10 Haaland dribble (m03) | STAND-IN. The picture shows Madrid, not Perez or his contact; hero LUNCH and the card carry the claim |
| L6 charges | 11 ball rolling beside the post (m05, stops before the ball enters the net), 12 wide Etihad play, tiny players, pre-goal (m01); interlude 114/115 | STAND-IN. No face, no goal. The 114/115 card covers the picture while "114 of 115" is spoken |
| L7 appeal | 13 Haaland calm close-up, slow (m11) | His future is the topic of the ruling; no claim made by the picture |
| L8 forecast | 14 Haaland face (m04), 15 Haaland low finish v PSG (m07) | "he stays": Haaland in a City shirt. Smirk clip removed |
| Lock-in / think / reveal / closer | 16, 17 face (m04), 18 Arsenal winner (m09, dimmed), 19 face (same crop as clip 01) | Last frame echoes frame 1 |

Footage base: 9 distinct moments (m01, m03, m04, m05, m06, m07, m09, m11, m12), m04 used six times (01, 08, 14, 16, 17, 19), m11 twice (02, 13), m12 twice (07, 09). Thin; the clip lane should vary crop and speed (done in clips_plan) and the remaining reuse is an open issue.

## Quiz design

- Correct answer A (38/100, Football Whispers Index, "Unlikely", updated 29 Nov 2026, re-read 2026-12-06). Clues that point low without saying a number: single-source report, camp denial earlier in the year, City reportedly expect him to stay, contract to 2034. B (12) is "too low" bait. C (64) is "too high" bait for a long contract plus "confident" president.
- Fairness limit: 38 vs 12 is a judgement call; the guess is partly luck. The scale ("out of one hundred") is now spoken. Re-check the score on publish day.
- The number is not spoken before the reveal except in the option read-out (the question itself).

## Pipeline notes

- `auto.source_card` is false for t05. With `show:true` sources the auto source_card item fails `gfx_dot/validate.mjs` ("props.author required", "props.text required"; the builder writes `sources[]`). It also would sit on top of the reveal and closer. Sources are on the hero subs, the reveal chip and in the description. Builder or validator owner should reconcile this for all quiz stories.
- Subtitles for the 114/115 interlude: hidden by the interlude span (0 captions inside hidden ranges reported).

## Remaining open issues

1. No Perez footage or still exists in the project; the beats 3-4 stand-in is Bernabeu atmosphere plus cards. A credited, licensed still of Perez would match the words better.
2. Rendered-frame check of crops still needed: sponsor boards (betway in m01, bet365 in m06), the "Subscribed" pill (m07) and the "NO IMPUNITY FOR NEGREIRA" banner (m12 window 2.1-3.7 s) must be out of the final crops.
3. Clip 12 (wide, tiny players, 1.4x upscale of a 4K crop) is soft; judge on the render.
4. Latest result Brentford 1-1 Man City (5 Dec 2026, Haaland penalty 45') is verified but not in the script (no room in 58 s).
5. Exact verdict day (25 or 29 Sep) is a source conflict; the video shows "Sep 2026".
6. The Whisper transcription of the Kokoro voice reads some names oddly ("Harlan's"). `at_word` matching uses the vo text, so triggers resolve; listen to the real render.
7. Runtime 57.7 s is above the 48-56 s target but under the 58 s cap; speed 1.10 is the lever if the real render runs long.
