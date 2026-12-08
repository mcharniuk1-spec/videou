# p03 script notes - Yamal out v Man City (v13) - revision 2 (fix lane, 2026-12-06)

Spoken words: 132 (split on spaces, hyphenated numbers count as one). voice.speed raised to 1.04 (PLAYBOOK). Estimated length about 54-56 s (words / 2.7 + 2.5 s think + pauses); NOT measured: voice13.py has not been run and no voice or music was heard. Hard cap 58 s: if the real voice runs long, cut story words (L4 second sentence, L8 "Out until January.") before touching the think pause or the reveal.

**PUBLISH BY: Tue 8 Dec 2026 18:00 Europe/Sofia (kick-off 20:00 UK).** "City visit Tuesday", the forecast and the pinned comment are stale after that. Re-read the KickOff prediction (48/20/32 at 19:08 UTC on 6 Dec; it moved earlier the same day) and the UEFA head-to-head (Barcelona 5, City 1) on publish day.

## Script (8 beats)
| Line | Role / beat | VO | Picture (clip = moment window) | Hero / HUD | Transition in |
|---|---|---|---|---|---|
| L1 | claim / 1 | Fifteen goals, fifteen assists this season. Yamal is out until January. | 01 m15 1.0-3.0; 02 m15 3.0-4.2 (zoom_base 1.25, same take) | stat_row 15 / 15 at 1.4 s; hook title YAMAL IS OUT UNTIL JANUARY. | - |
| L2 | quiz_q / 1 | City visit Tuesday. How many Champions League games have they won against Barcelona? A, three. B, one. C, none. | 03 m17; 04 m11; 05 m19 0.0-2.4 (no City, no Atletico kit) | quiz_card (builder); lower_third BARCELONA v MAN CITY . Champions League . Tue 8 Dec 2026 . Camp Nou on "Tuesday" | - |
| L3 | story / 2 | Yamal is nineteen. Debuted aged fifteen, Ballon d'Or runner-up, twenty twenty-five. | 06 m05; 07 m07 (dissolve) | hero 15 (kicker Barcelona debut, sub 29 Apr 2023 . Wikipedia); ball_marker LAMINE YAMAL 0.5 s after "nineteen" | dot_wipe on clip 06 |
| L4 | story / 2 | He was nine when they last met. Barcelona had knocked City out twice. | 08 m02 | hero 9 (kicker Last met, aged; sub Born 13 Jul 2007 . Wikipedia) | - |
| L5 | story / 3 expectation | Opta's supercomputer had Barcelona fourth in the league phase, City seventh. | 09 m16; 10 m19 2.6-5.0 (dissolve) | lower_third Opta supercomputer / League phase: Barcelona 4th, City 7th . 26 Nov 2026 | streak "4TH V 7TH" |
| L6 | story / 4 twist | He won a penalty, then scored the second goal. | 11 m01 2.6-4.2 (foul on "penalty"); 12 m03 3.0-5.6 (net at 5.5 on "goal") | hero PENALTY (sub Barcelona 2-1 Atletico . SI . 2 Dec 2026) | dot_wipe on clip 11 |
| L7 | story / 4 | Then, in the sixty-second minute, he came off. | 13 m09 2.0-2.35; 14 m13 3.0-4.2 (both 0.55x) | hero 62' (sub Substituted . SI . 2 Dec 2026) | - |
| L8 | story / 5 why | The club says: mild hamstring injury. Out until January. | 15 m13 4.2-5.9 (0.55x) | hero MILD. (sub Right hamstring . ESPN . 3 Dec 2026) | dot_wipe on clip 15 |
| L9 | story / 6 context | Without him, Barcelona beat Celta four-one. | 16 m12 0.0-1.7 | hero 4-1 (sub Barcelona v Celta . ESPN . 5 Dec 2026) | - (cover would fall < 3.5 s after the L10 hourglass) |
| L10 | story / 7 forecast | KickOff's algorithm gives Barcelona forty-eight percent, City thirty-two. My read: Barcelona, even without Yamal. | 17 m18 1.0-4.4 (0.62x) | hero 48 % (kicker KickOff prediction; sub City 32 % . draw 20 % . 6 Dec 2026) | hourglass 0.8 s |
| L11 | lock_in / 8 | Lock in your answer. | 18 m19 5.0-5.6 (0.5x, short freeze) | - | - |
| L12 | think / 8 | (silent 2.5 s) | 19 m09 0.9-1.45 then freeze | builder hourglass window | - |
| L13 | reveal / 8 | It's B. One win: three-one, November twenty sixteen. | 20 m01 0.0-2.6 | quiz reveal, ding on "It's" (-6 dB) | - |
| L14 | closer / 8 | Barcelona won the other five. Did you pick B? | 21 m18 0.0-0.9; then 01 (loop echo of frame 1) | - | - |

Quiz: type count, correct **B** (kept). Question card "CITY'S UCL WINS V BARCELONA?" (now says UCL; the spoken line says Champions League). Dot grammar: full stop on the hook, on MILD and on the answer (three), none on 48 %.

## What changed after the review (every high/med item)
1. **KickOff forecast (high).** Reproduced the instability: earlier 6 Dec read 52/19/29, now 48/20/32 (two curl reads and a WebFetch agree at 19:08 UTC). Could not reproduce the reviewer's 54/20/26 or "8th Sep". All text now uses the exact figures read (48 / 20 / 32), the label "KickOff prediction" (the page calls it its "predictive algorithm" and shows Bet365 prices separately, so it is not a copy of a price; no methodology), the read time, and an archived HTML copy. No better stable dated source was reachable (Polymarket API silent, The Analyst page has no match probability, search budget exhausted). Residual risk stays an open issue: the figure may move again before publish.
2. **"narrowly" (med).** 48 v 32 is a 16 point gap: replaced by "even without Yamal." (opinion, labelled "My read:"). The 30-contribution risk is not in the video (word budget).
3. **Quiz clue (med).** Added "Barcelona had knocked City out twice." (2014 and 2015 last 16, 4-1 and 3-1 on aggregate, Wikipedia). I did not use the reviewer's Camp Nou line: it is true (2-1, 1-0, 4-0) but it does not rule out A. Expectation beat 3 is now a dated number (Opta 26 Nov) before the twist.
4. **Clip 02 / m09 (med).** Confirmed by frames: m09 0.0-1.5 s = 53:14 in play (hand on head), cut to the 61:37 substitution between 1.5 and 2.0 s. Old clip 02 and clip 21 removed. Clip 02 is now m15 (same take as clip 01); the think hold uses m09 0.9-1.45 (back of shirt, clean, before the cut). m09 also has a LaLiga wipe graphic burned in from about 2.5 s, so clip 13 uses only 2.0-2.35.
5. **Beat 4 (med).** Raphinha's penalty clip is gone from L6; clip 11 = the foul (on "won a penalty"), clip 12 = goal replay starting on "then scored" with the net frame at the end. The m03 replay shows #10 clearly at 3.0-3.9 s (checked). Still to verify with whisper times.
6. **Quiz-question footage (med).** m10 (Atletico jackets) cut. The fixture is shown as a lower_third card (BARCELONA v MAN CITY). Clips 03-05 are labelled atmosphere, never captioned as City.
7. **Stand-ins (med).** m12 now used once (Celta line) and m18 twice only in disjoint windows (clips 17 and 21); Opta line has no repeated footage. Honest QC statement: **the Celta line (clip 16), Opta line (clips 09-10), the forecast (17) and the reveal "November twenty sixteen" (20) run on non-matching Barcelona footage** (Deportivo 29 Nov or Atletico 2 Dec; no Celta, Opta, 2016 or City footage exists). Clip 16 comes from Deportivo v Barcelona and its score bug (1-2 at 30:24) is top-left: check the rendered 9:16 frame; fall back to m16 / tighter crop if visible. The sub sequence (13-15) plays at 0.55x because only about 3.7 s of clean substitution footage exists for 6.7 s of voice.
8. **"Fifteen goals" timeframe (med).** "this season" added to L1.
9. **Dot count (med).** Period kept on MILD, removed from 52 %; now hook + MILD + answer.
10. **Humour (med).** "The club says: mild hamstring injury. Out until January." (hero MILD, then the deadpan). The claim stays factual; the sharper "Barcelona just lost him" was not used because the first words must name Yamal.
11. **Publish deadline (med).** publish_by field in the story file and the bold line above. "Last month" removed (date shown in the lower-third instead). Pinned comment flagged for deletion of the Tuesday question after kick-off.
12. **Title (med).** "YAMAL IS OUT. HOW MANY UCL WINS HAS CITY OVER BARCA?" (52 chars). Description line 1 says Champions League.
13. Low items: "league phase" now spoken and in the lower-third; facts.md corrected (8 point gap line removed, Bet365 line fixed, Ballon d'Or second source tried: only Wikipedia reachable, flagged SINGLE); description footage line reworded (no rights claim); "Debuted aged fifteen" with kicker "Barcelona debut".
Not accepted: the reviewer's claim that the old KickOff figures were exactly reproducible by his read (they were not, and mine differ again); the Camp Nou clue as a way to "rule out A".

## Self-check
1. Would a fan keep watching? Stat + out-until-January at 0 s, a question by 11 s, a clue, a twist at 62', a deadpan, a forecast, a 2.5 s lock-in. Risk: beats 2-4 are dense.
2. Answer given away early? No ("one win", "once", "three-one", "2016", "Etihad" only at the reveal). The option "B, one" is read in the question (expected).
3. Every sentence true? Checked against facts.md.
4. Picture = words: see the table and the limits in point 7.
5. Rights: uncleared third-party broadcast footage (FC Barcelona and LaLiga official uploads). Never described as licensed.

## Gaps
- voice13.py not run: heroes, transitions (>= 3.5 s apart) and the net frame on "goal" are checked only on estimated line lengths. After the voice exists: re-run `build13.py p03.json --validate`, check hero start vs cover end (L5 streak, L6 dot_wipe + PENALTY, L10 hourglass 0.8 s + 48 %), and the L9 4-1 hero (len 1.9) against the L10 cover.
- Clips not yet prepped (prep_clip.py from clips_plan); clip 18 box copied from clip 05 (run peek.py at m19 5.3 s first); clip 02 uses zoom_base 1.25 (a new plan field).
- KickOff figures and the Opta page can move; Ballon d'Or placing rests on Wikipedia only; debut date rests on Wikipedia only.
- Voice and music never heard by a human.
