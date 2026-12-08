# p02 script notes - Salah / Trabzonspor (v13), FIX pass

Written 2026-12-06 after the Corum result. Spoken words: 108. Measured length 55.70 s with the real Kokoro voice (bm_george, speed 1.1) on dummy-clip timing (scratch run, 1671 frames, speech 52.4 s). Hard cap is 58 s, so slack is about 2.3 s.

Budget note: the "115-135 words at 2.7 w/s" budget in QUIZ_HOOK.md is not reachable with this voice. The measured rate is about 2.1 words/s, and speed 1.0 to 1.1 saves only about 0.5 s. A 127-word draft ran about 70 s. The cut to 108 words is deliberate and the 58 s cap wins over the word count.

## Hook
- Claim (0-4.8 s): "Seven league goals last season. Then Salah left Liverpool for free." Hook text: SEVEN LEAGUE GOALS. THEN SALAH LEFT LIVERPOOL FOR FREE. It sets a number clash (7 goals v a free exit) and an open loop.
- Quiz (4.8-12.1 s): "In Turkey, after fourteen league games, how many goals? A, ten. B, seven. C, twelve." The card carries the qualifier: "SALAH'S LEAGUE GOALS AFTER 14?". Options read at card +3.64 / +4.58 / +6.0 s (absolute 8.57 / 9.51 / 10.93 s). Pill from 12.03 s.
- Answer letter: A (kept). Correct letter varies across the batch per QUIZ_HOOK.md.

## Beat table (real timing)

| Line | Role / beat | Start s | VO | Picture (clip) | Hero / kicker | Cover |
|---|---|---|---|---|---|---|
| L1 | claim / 1 | 0.00 | Seven league goals last season. Then Salah left Liverpool for free. | 01, 02 | ball_marker on "Salah" (2.6-3.3 s) | none |
| L2 | quiz_q / 1 | 4.81 | In Turkey, after fourteen league games, how many goals? A, ten. B, seven. C, twelve. | 03, 04 | quiz card | none |
| L3 | story / 2 | 12.13 | Two hundred and fifty-seven Liverpool goals. Now Trabzonspor. | 05, 06 | 257 / HE LEFT WITH (13.33 s) + lower third | halftone, cut 12.13 |
| L4 | story / 3 | 16.89 | Club figure: seventeen million euros a year. | 07 | EUR 17M / FREE, NOT CHEAP (17.39 s) | none |
| L5 | story / 4 | 19.84 | Unbeaten champions Galatasaray came to town. | 08 | none | dot_wipe, cut 19.83 |
| L6 | story / 4 | 23.17 | Salah scored three. Four-nil. | 09, 10 | HAT-TRICK / UNBEATEN, UNTIL THEN (24.56 s) | none |
| L7 | story / 5 | 25.66 | Why? A goal every hundred and sixteen minutes. | 11 | 116 MIN / A GOAL EVERY (28.24 s) | none |
| L8 | story / 6 | 29.52 | Nine straight league wins. One point behind Galatasaray. | 12 | 1 POINT / NINE WINS RUNNING (31.54 s) | none |
| L9 | story / 7 | 33.75 | Stats Ultra's pre-match title model: Galatasaray seventy-five, Trabzonspor eleven percent. | 13, 14 | 11 % / PRE-MATCH MODEL (38.55 s) | hourglass, cut 33.77 |
| L10 | story / 7 | 39.98 | My read: one point is one bad weekend. | 15 | none | none |
| L11 | lock_in / 8 | 42.92 | Lock in your answer. | 16 | none | none |
| L12 | think / 8 | 44.46 | (silent 2.5 s) | 17 (freeze) | countdown | none |
| L13 | reveal / 8 | 46.96 | It's A. Ten league goals in fourteen games. | 18 | gold row A, 10 GOALS, source line, ding at "It's" (-6 dB) | none |
| L14 | closer / 8 | 50.54 | Three more than his last Liverpool season. Did you pick A? | 19, 20 (echo of frame 1) | end card | none |

Spacing check (real timing, from the scratch gfx.json): cover cuts at 12.13 / 19.83 / 33.77 s (gaps 7.7 and 13.9 s, minimum 3.5 s: pass). Hero starts 13.33, 17.39, 24.56, 28.24, 31.54, 38.55 s (smallest gap 3.30 s, minimum 2.5 s: pass). No hero holds across a cover cut: EUR 17M ends 19.79 (cut 19.83), 1 POINT ends 33.64 (cut 33.77). All streaks are label-free, because `transition_in` is centred on the line's first frame and a label would show before its number is spoken. Streaks were removed from L4 and L8 for spacing.

Humour (dry): in the kickers "FREE, NOT CHEAP" and "UNBEATEN, UNTIL THEN", and in "one point is one bad weekend".

## What each shot proves (and stand-ins)
- 01 (m09 1.0-3.0): Salah close-up, finger to temple, Trabzonspor No. 10. Under "Salah left Liverpool". Marker is 0.7 s long and ends with the clip.
- 02 (m14 6.0-7.6): clean Liverpool-kit cutaway, player unnamed, used only under the word "Liverpool" (Liverpool FC upload, credited). STAND-IN: no Salah-in-Liverpool-kit clip exists in the library.
- 03 (m08 0.5-3.4): Salah finishing v Besiktas. Mood for "how many goals". STAND-IN for the question.
- 04 (m01 1.0-4.1): tight tracking run, shirt 10 SALAH, for the A/B/C read-out.
- 05 (m04 3.0-5.4): Salah pointing to the sky in a Trabzonspor shirt, under "Now Trabzonspor".
- 06 (m07 1.0-1.9): clean smiling close-up (the 34 lower third is on screen over it). Estimated box.
- 07 (m12 0-3.0): Trabzonspor fans with the Salah banner. Subject is the banner, not a player. Estimated box.
- 08 (m05 0-2.8): wide shot of the 19 Sep match with the TS-GS scoreboard. Proves the fixture.
- 09 (m03 3.0-3.9, slow-mo 3.3-3.7): goal 2 (44') v Galatasaray, Salah No. 10.
- 10 (m01 6.8-7.6, slow-mo 7.0-7.3): goal 3 (80'), ball in the net at the end. Box peek-verified.
- 11 (m08 4.8-8.6): Salah run and finish v Besiktas (19 Oct). STAND-IN for the "goal every 116 minutes" line; no claim about the opponent is spoken.
- 12 (m02 0.2-4.2): Salah celebration v Galatasaray with the crowd. STAND-IN under "nine straight wins" (the streak itself has no footage here).
- 13 (m03 0-2.6): Galatasaray fixture with TS-GS scoreboard, under the model line.
- 14 (m05 3.3-6.0): Salah and team-mate celebrating the 4' goal v Galatasaray.
- 15 (m06 4.6-7.6): Goztepe match wide shot, mood only. No player is named by sight.
- 16 (m09 3.0-3.9): Salah ear-cup to arms-wide; ends on the frame the think shot freezes.
- 17 (m09 3.85-3.95): THINK freeze of that arms-wide frame, 2.5 s, slow push-in.
- 18 (m11 1.0-3.45): arms-wide celebration v Basaksehir, 23 Aug. STAND-IN for the reveal.
- 19 (m01 4.2-6.6): tight tracking run; subject_t 5.8, box peek-verified.
- 20 (m09 3.9-4.9): arms-wide frame, echoes frame 1 for the loop.

Footage is uncleared third-party broadcast footage (beIN SPORTS Turkiye and Liverpool FC uploads). Nothing in the story or description says it is licensed.

## Accepted plan warnings
- Clip 17 (think): 0.1 s native, 2.4 s freeze. Intended: the think shot is a freeze by design.
- Clip 20 (closer last shot): 1.0 s of footage, about 1.07 s short of its 2.07 s slot, so it holds on the arms-wide echo frame. Accepted; it is the loop frame.

## Forecast
Spoken, labelled opinion: "My read: one point is one bad weekend." Basis: ESPN table 6 Dec 2026 (35 v 34, 14 games each), nine straight wins, StatsUltra pre-match snapshot (75.1 / 10.9 %, model, not odds). Not betting advice.

## Disposition of the reviewer's issues (1 high, 7 med, 4 low)
Grouped by topic. The reviewer's own numbering is not reproduced here.

| Topic | Outcome |
|---|---|
| HIGH: facts stale after the Corum match (goals, table, streak) | FIXED. Re-verified about 21:05 EET: 3-0, 10 goals, 9 wins, table 35 v 34. Quiz re-based on "after 14 games", answer 10, letter A kept |
| Quiz card missing the qualifier | FIXED. "AFTER 14" on the card and the pill |
| Quiz fairness and distractor clashes | FIXED. 116 min/goal clue added. Distractors 7 and 12 (no 9 or 11 clash with other numbers) |
| Picture does not match words (Liverpool backstory) | PARTLY FIXED. Unnamed Liverpool-kit cutaway under the word "Liverpool". No Salah-in-Liverpool-kit footage exists; stand-ins are disclosed above. Hunter lane to source one |
| Bad picture/word matches (scramble clip, table-line stand-ins, "set up the latest") | FIXED. Clips replaced; the set-up line was removed from the script |
| Transition label and cover timing | FIXED. Label-free streaks; spacing verified on real timing |
| Story craft (hook clash, a "why", a forecast, humour) | FIXED. Free-exit hook, 116 min line, labelled "My read", humour in the kickers |
| Claim "scored in his first Trabzonspor game" | DISAGREE. Wrong: his league debut was a substitute appearance v Kasimpasa, and Basaksehir was his first start. Not used |
| League rank wording | FIXED. Rank removed everywhere |
| "Free transfer" wording | FIXED. Source says "free agent"; source claims reworded, spoken "for free" kept |
| Source and date labelling | FIXED. Al Jazeera 20 Sep article date v 19 Sep match; ESPN "fetched 6 Dec 2026"; model shown as 75 % and "pre-match" |
| Footage and music credit wording | FIXED. Neutral footage line; Loner / Arulo / Mixkit credit checked against dot_music.md |

## Open items
- Re-check the answer (10), table and model figure on publish day.
- StatsUltra may update tonight with a post-match figure.
- Source a Liverpool-kit Salah clip and the Corum goal clip (beIN rVjxSFgVq8E, C0N1om-V5pI). No media was downloaded in this pass.
- Subject boxes for clips 02, 06 and 07 are estimates; run peek.py again before prep_clip.
- Re-run voice13 and cuts.mjs with the production voice and real prepped clips; the numbers above come from a scratch run on dummy clips.

## Update 2026-12-07 (story lanes r1 + r2) - supersedes the stand-in lines above where they conflict

Current shot list (timeline after r2, 57.9 s):
- 01 (m09): Salah close-up, Trabzonspor No. 10, finger to temple. Frame 0 / cover; the loop tail re-uses its frame 0.
- 02 (m17, Liverpool FC upload DvEMr0reE7Y 56.4-58.0): ARCHIVE, Salah in Liverpool kit (M.SALAH 11), under "left Liverpool for free"; ball_marker ARCHIVE / SALAH AT LIVERPOOL. Replaces the unnamed m14 (Isak) cutaway.
- 03 (m08): Salah (#10) run-in v Besiktas, 19 Oct; r2 shot shortened to 0.83 s so the empty-grass tail is not shown.
- 04 (m01 1.0-6.4): tracking run of Salah v Galatasaray; r2 extended to 6.4 (strike at 6.7-7.0 is kept for clip 10), no freeze under the quiz rows.
- 05 (m19, 79.5-81.6): ARCHIVE arms-wide Salah in Liverpool kit under "257 Liverpool goals"; r2 in point moved from 79.3 to 79.5 because 79.3-79.47 was a different shot (Man City v Liverpool, Lay's boards, Mane #19).
- 06 (m07) close-up "Now Trabzonspor"; 07 (m12) fans' Salah banner under the club wage figure (mood).
- 08 (m05), 09 (m03), 10 (m01 6.7-7.35): the 19 Sep 4-0 v Galatasaray (match named in the voice).
- 11 (m08 replay) under "Why so good? A goal every 116 minutes" (another Salah goal, no opponent claim).
- 12 (m02) STAND-IN under "nine straight wins" (19 Sep celebration, not the streak).
- 13/14 (m03/m05): the two named clubs, 19 Sep fixture, under the title-model line.
- 15 (m06) mood wide shot, Goztepe 0-1 Trabzonspor, under "My read".
- 16/17 (m09) lock-in and think freeze.
- 18 (m18, beIN rVjxSFgVq8E 15.6-18.4): Salah's 10' goal celebration v Corum, 6 Dec 2026 = his 10th league goal (the reveal).
- 19 (m20, DvEMr0reE7Y 202.6-205.2): ARCHIVE Salah dribbling v Man City at Anfield (two broadcast angles of one play, kit 2021-22) under "his last Liverpool season"; ball_marker ARCHIVE. It is not footage from 2025-26: disclosed in publish.standins.
- 20 (m09) arms-wide hold, then the loop tail (clip 01 frame 0).

r2 voice: line 6 "Why?" -> "Why so good?" (Whisper heard "Wise" in base.en and small.en; probe of "Why so good?" 0.76 / 0.84). Voice take chosen out of four by Whisper (small) on key words: quiz letters A 0.39 / B 0.95 / C 0.99, "My read" 0.51 / 0.86, reveal "A." 0.80.

Open items now: none blocking. "Trabzonspor" is written "Trabzonspur"/"Trabs on Spur" by Whisper (no better respelling found: "Trabzon-spor" -> "trabs on spore"); "Salah scored" is "Salas Gord" in Whisper small but "Salah scored" in small.en (0.78).

- r2b (2026-12-07 07:47): clip 02 re-prepped from DvEMr0reE7Y 56.48-58.08 (was 56.40-58.00). The source cuts at about 56.42 s, so frame 0 of the old clip showed a wide goal shot with pitch boards. Rebuilt gfxjson (0 errors), overlay, audio, video: qc pass, -14.0 LUFS / TP -1.5, think voice silence 2.516 s (46.017-48.533), music -16.2 dB in the window, reveal heard by small.en as "The answer is A."
