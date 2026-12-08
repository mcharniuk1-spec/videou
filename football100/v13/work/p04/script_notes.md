# p04 script notes (revised after review 1, 2026-12-06)

Hook line: "WIRTZ: A GOAL OR ASSIST IN SEVEN STRAIGHT GAMES." Quiz: Liverpool at Chelsea, score? Correct C (Chelsea 3-0). 12 lines, 108 spoken words. Voice rendered (Kokoro bm_george 1.04, timing in `work/p04/voice_timing_review2.json`, a scratch render): **56.3 s total** (speech 51.5 s incl. 2.5 s think; leads 1.5 s; gaps 3.3 s). Below the 115-word spec minimum on purpose: see "Runtime finding".

## Runtime finding (review item 9, worse than the review thought)
The old 13-line / 128-word draft measured **71.2 s** with the real voice (speech 65.5 s), not 57-61 s. Kokoro bm_george runs about 2.0-2.1 words/s including the fixed 0.30 s sentence pauses; speed 1.1 only gains 6 %. To fit the 58 s hard cap the script was cut to 108 words (and speed 1.04). Other stories show the same pattern (t01 103, t02 95, p05 99 words). Recommendation for the batch lead: the 115-135 word budget in QUIZ_HOOK.md cannot be met inside 58 s with this voice; plan 100-110 words.
Cuts made: "ten chances / David Silva" line (whole line), "unbeaten away", "for club and country" in the voice, "Liverpool's", "TNT Sports, four December" after the title price, "Odds are opinion. Three-nil is fact.", shorter forecast, 12 lines instead of 13.

## Beat table (times from the scratch voice render; line start -> end)

| L | beat | role | s | vo | picture (clip: moment) | HUD | transition |
|---|---|---|---|---|---|---|---|
| 1 | 1 | claim | 0.0-4.0 | Florian Wirtz scored or assisted in seven straight games. | 01: m02 Wirtz arms-out celebration (2 Dec goal) | hook title + pill; lower_third "7 GOALS · 3 ASSISTS · 7 GAMES / Club and country · Sports Mole · 2 Dec 2026" at "seven" | none |
| 2 | 1 | quiz_q | 4.0-12.5 | Liverpool at Chelsea. The score? A, Liverpool two-one. B, Chelsea one-nil. C, Chelsea three-nil. | 02: m01 Wirtz chip over keeper (slow ~0.76) | quiz_card (card enters on "Chelsea" 4.9 s, options on A/B/C); lower_third "ARCHIVE · LIV 2-1 SUN / Wirtz goal · 2 Dec 2026" | none |
| 3 | 2 | story | 12.5-18.3 | Wirtz: a hundred-million-pound signing, then fifteen league games without a goal or assist. | 03: m05 Wirtz dribble (in 0.5) | ball_marker FLORIAN WIRTZ "£100M SIGNING · JUN 2025"; hero "15 games" / "Zero goals in" / premierleague.com 27 Dec 2025 at "fifteen" (15.2 s); lower_third "ARCHIVE · LIV 4-0 MUN / 22 Nov 2026" | none |
| 4 | 3 | story | 18.3-25.2 | TNT Sports, four December: Liverpool, evens to win. Chelsea were ninth, five injured. | 04: m04 Liverpool attack, Wirtz pass (to 22.7 s) then 06: m08 Chelsea corner build-up (wide, 0.72) | hero "2.00" / "Priced at" / "market snapshot · TNT Sports · 4 Dec 2026" at "evens" (21.4 s); lower_third archive label at 19.2 s; lower_third "CHELSEA · 9TH · 19 POINTS / Five injured · TNT Sports · 4 Dec 2026" at "ninth" (23.5 s) | halftone (new beat, lead 0.4 s so the voice starts after it opens) |
| 5 | 4 | story | 25.2-29.6 | Sixty minutes in, Liverpool's summer signing Barcola was sent off. | 07: m11 Barcola close-up (0.6) then 08: m12 yellow then red card | hero "RED CARD" / "At Stamford Bridge" / 60' Sky Sports 5 Dec 2026 at "sent" (28.8 s) | dot_wipe (twist beat) |
| 6 | 5 | story | 29.6-33.6 | Two yellows: kicking the ball away, then fouling Pep Chavarria. | 19: m09 2.2-3.8 Barcola kicks at the ball (0.7) then 09: m09 1.2-2.2 contact with Chavarria (0.6) | ball_marker BARCOLA "SUMMER 2026 SIGNING · £106M+" at "fouling" | none |
| 7 | 6 | story | 33.6-36.4 | Nine-to-two for the title, same day. | 10: m10 Barcola on the touchline (mood shot) | hero "9/2" / "Title market" / "snapshot · bet365 via TNT Sports · 4 Dec 2026" at the first word (33.7 s, len 2.0) | none (see "Transitions") |
| 8 | 7 | story | 36.4-42.5 | Five points behind Arsenal. My read: still a race, if Wirtz keeps creating. | 11: m03 Wirtz volley (0.72) | hero "5 POINTS" / "Liverpool are" / "behind Arsenal · Al Jazeera · 5 Dec 2026" at "five" (36.8 s); lower_third "ARCHIVE · LIV 4-0 MUN / Wirtz volley · 22 Nov 2026" at "Wirtz" | hourglass (forecast cover, lead 0.45 s) |
| 9 | 8 | lock_in | 42.5-44.0 | Lock in your answer. | 12: m02 Wirtz arms-out | none | builder window hourglass |
| 10 | 8 | think | 44.0-46.5 | (silent 2.5 s) | 13: m02 freeze, slow push-in | countdown (builder) | none |
| 11 | 8 | reveal | 46.5-51.0 | It's C. Chelsea three-nil: Caicedo, Emegha, Estevao. (ding at "It's") | 14: m08 Chelsea celebration (2.15 s) / 20: m08 CAICEDO 25 name print (0.7) / 15: m14 second goal wide (0.5) / 16: m13 Estevao strike (rest) | answer + source (builder) | none |
| 12 | 8 | closer | 51.0-56.3 | Wirtz's run ended at seven games. Did you pick C? | 17: m07 WIRTZ 7 back view (Brugge, labelled) then 18: m02 loop frame = clip 01 crop | lower_third "ARCHIVE · LIV AT BRUGGE / Nov 2026"; end card (builder) | none |

Cover cuts: 17.9 (halftone), 25.2 (dot_wipe), 36.4 (hourglass): all >= 7 s apart.

## What each shot proves (picture = words)

- 01/12/13/18 Wirtz #7 celebration: Wirtz scoring on 2 Dec, one game of the run. Loop frame matches frame 1.
- 02 Wirtz chip over the keeper: a Wirtz goal. Labelled ARCHIVE (2 Dec) so it is not read as the Chelsea match.
- 03 Wirtz beating defenders (WIRTZ on shirt): who he is. Labelled ARCHIVE (22 Nov). Starts at 0.5 s (wide shot before).
- 04 Liverpool attack, Wirtz #7 pass, Munoz goal (22 Nov): mood under the odds line, labelled ARCHIVE. Starts at 0.55 s.
- 06 Chelsea corner build-up at Stamford Bridge (m08 0.0-2.0, before the goal): the "Chelsea were ninth" line; the claim itself sits in the lower_third. Wide and soft, 0.72 speed.
- 07 Barcola close-up: face and braids match m09/m10 (BARCOLA 29 readable there). No name caption on this clip.
- 08 yellow then red card raised in the Liverpool group: the sending off. Recipient inferred from reports: no caption.
- 19 + 09 (same take m09): Barcola (A. BARCOLA 29) kicks at the ball by the linesman's flag, then is in contact with Chavarria (PEP CHAVARRIA 29). In the raw take contact comes first (1.4-2.0 s), kick second (2.4-2.8 s); the cut shows kick then contact to follow the report order. The picture does NOT establish which booking each action was (GAP; same 3 s of play).
- 10 Barcola walking on the touchline: weak match for "nine-to-two for the title" (mood only; OPEN).
- 11 Wirtz volley v Man United (22 Nov): "if Wirtz keeps creating". Labelled ARCHIVE.
- 14 Chelsea celebration after Caicedo's goal; 20 CAICEDO 25 name print; 15 second goal wide (scorebug 1-0 until 2.4 s, 2-0 from 2.6 s; scorer not identifiable, no caption); 16 ESTEVAO 41 run and strike at 6.0-6.3 s (window now ends 6.4 s).
- 17 WIRTZ 7 back view at Club Brugge, labelled ARCHIVE. No Wirtz footage exists from the Chelsea match.
- All footage: uncleared third-party broadcast footage, never called licensed.

## Review round 1: verdicts (verified myself before changing)

| # | sev | verdict | what was done |
|---|---|---|---|
| 1 club-record stale | high | CONFIRMED: Isak 125m, 1 Sep 2025 (Sky); Sky's Barcola article calls Isak's deal the club record and Barcola second | removed "club-record" from voice, label, sources, facts; spoken "a hundred-million-pound signing"; label "£100M SIGNING · JUN 2025"; Isak source added |
| 2 quiz not answerable | high | PARTLY: the missing Chelsea context was real (TNT: 9th, 19 pts, five injured) | added "Chelsea were ninth, five injured" + lower_third; rewrote question lead-in as "Liverpool at Chelsea. The score?". NOT done: re-asking "how many goals", and "Chelsea led by one" (would reduce to B/C). The TNT 1-3 Liverpool tip was not used (points to a wrong answer). The 1-0 vs 3-0 margin stays a guess |
| 3 clip 15 | med | CONFIRMED: scorebug 1-0 until 2.4 s, 2-0 from 2.6 s (own frames) | m14 window 2.0-2.7, event_t 2.4 |
| 4 hook misread | med | CONFIRMED (Sports Mole: club and country; Opta: 5 Liverpool games, 3 goals for Germany) | voice "scored or assisted in seven straight games"; the lower_third shows "Club and country · Sports Mole · 2 Dec 2026" |
| 5 forecast | med | CONFIRMED (no observed post-match price; gap unchanged: Sky "missed the chance to close the gap to two") | new forecast without price; GAP: Arsenal v Tottenham 6 Dec |
| 6 stand-in footage | med | PARTLY: stand-ins were real; "unbeaten away" is gone with the line | archive lower_thirds on clips 02, 03, 04, 11, 17; clip 06 is now Chelsea-match footage; clip 10 still a mood shot (OPEN). Not done: swapping L2 to Chelsea pictures (only 2 s clean pre-goal footage) |
| 7 booking order | med | CONFIRMED (Sky: kick first, about 52'; foul on Chavarria 60'; Al Jazeera agrees) | voice reordered; picture order matched; incident-to-booking assignment from the picture stays a GAP |
| 8 transitions/heroes | med | mostly CONFIRMED | L4 "ten" line cut; L7 streak removed (it would be only 3.15 s from the hourglass: validator rule 3.5 s) and the label clash vanished; L8 hourglass keeps lead 0.45 s so "five" lands after the opening; L4 hero 1.8 s ends before the cover; times checked on the rendered voice (see below) |
| 9 runtime | med | CONFIRMED and understated (71 s measured) | script cut to 108 words, 56.3 s |
| 10 reveal cuts | med | CONFIRMED | shots timed to whisper words; clip 16 extended to 6.4 s; closer no longer repeats m13 |
| 11 batch balance | med | NOT APPLIED: instruction says keep C | open for the batch lead (the batch has no B) |
| 12 Barcola sublabel | low | CONFIRMED (Sky says "set to sign") | "SUMMER 2026 SIGNING · £106M+" |
| 13 priced wording | low | CONFIRMED | "TNT Sports, four December: Liverpool, evens to win" + hero 2.00 + "market snapshot"; description says "trusted the market" |
| 14 description spoiler | low | CONFIRMED | result moved out of the description ("in the video"); score removed from tags; pinned comment has no score |
| 15 closer | low | CONFIRMED | "Wirtz's run ended at seven games." (Liverpool scored 0: DERIVED, no goal or assist) |
| 16 tokens | low | CHECKED on the render: ASR heard "scorn/score," for "score", "saying" for "C." in the reveal, "Casito/Omega/Estavo" for the scorers, "9 -2" for "nine-to-two"; A/B/C in the question were heard correctly | alignment goes by difflib spans; add aliases if the gfx validator times drift |
| 17 clips 03/04 | low | CONFIRMED by peek: m05 at 0.1 wide with Wirtz tiny, no box; m04 at 0.1 a scramble without Wirtz | in_s 0.5 / 0.55 |

## Transitions and heroes: timing check (scratch voice render)
Heroes: "15 games" 15.2-17.6, "2.00" 21.4-23.2, "RED CARD" 28.8-31.0, "9/2" 33.7-35.7, "5 POINTS" 36.8-39.0: every start >= 2.5 s apart, none inside a cover (covers 17.5-18.3, 24.9-25.5, 35.9-36.9; the L7 hero ends 0.1 s before the hourglass starts closing). The quiz pill phase starts 12.4 s; think 44.0-46.5; reveal large phase 46.5-48.9 (Caicedo is spoken at 48.9, just as the card collapses).
Re-run voice13 and the gfx validator in the production lane: if the production render differs, shift hero/at_word times, not the words.

## Open issues for production
- Real duration from the production voice render (here 56.3 s vs hard cap 58 s: little slack). If over, cut "My read:" tail ("if Wirtz keeps creating") first.
- Clips 02 and 11 subject boxes are hand-estimated (Wirtz occluded or merged at contact). Clips 06, 15 are wide and soft; clip 15 is 0.5 s. Clip 09 ball_marker: the tracker must follow Barcola (right side of the frame) through the contact.
- Clip 10 under "nine-to-two for the title" is a mood shot only.
- Re-check on publish day: the 5-point gap (Arsenal play Tottenham on 6 Dec), the score, and that no correction exists.

## Fix round 1 (2026-12-07): what changed and why

Script (11 lines, 102 words, voice 50.0 s, video 57.0 s):
1 claim "Florian Wirtz scored or assisted in seven straight games." | 2 quiz_q (unchanged) | 3 "Wirtz: a hundred-million-pound signing, then fifteen league games without a goal or assist." |
4 "TNT Sports, four December: Liverpool, evens to win. Chelsea were ninth, five injured." | 5 "And for the title: nine-to-two." (moved BEFORE the twist; 1.35 s pause so the 9/2 hero ends before the dot_wipe) |
6 "Sixty minutes in, Liverpool's summer signing Barcola was sent off: two yellows." | 7 "Now six points behind Arsenal. My read: still a race, if Wirtz keeps creating." |
8 lock_in | 9 think 2.5 s | 10 reveal "It's C. ..." (voiced and displayed "The answer is C. ...") | 11 "Wirtz's run ended at seven games. Did you pick answer C?"

| QA issue | fix |
|---|---|
| high: van Dijk/Jacquet under "Barcola was sent off" | clip 08 re-cut (m12 1.5-2.6, fixed crop): red card raised + B. BARCOLA 29 readable in one frame; cut lands 0.3 s before "Barcola"; RED CARD hero on "sent" |
| med: reveal card hides Caicedo/Emegha shots | reveal_large_s 2.0 (core default); clip 14 under the veil, clip 20 CAICEDO 25 on "Caicedo" (49.0), clip 15 2nd goal on "Emegha" (49.8), clip 16 ESTEVAO 41 on "Estevao" (50.5) |
| med: reveal letter "C" mis-heard | core reveal wording "The answer is C."; closer "Did you pick answer C?" (probe table form) |
| med: betting board in clip 19; kick/foul not legible | clips 19, 09, 10 dropped; voice reduced to "two yellows" |
| med: 5-point gap stale | re-checked: six points after Tottenham 1-1 Arsenal (Sky, 6 Dec) |
| low: chips overflow / lowercase kicker | core plate layout + story kicker/question_display with proper casing |
| low: card enters late; archive label under rows | card trigger = first word "Liverpool"; L2 label at y 1200 |
| low: think silence 2.74 s | core forces lock_in gap 0 |
| low: unlabelled stand-ins, clip 04 smear | archive labels at line starts (L3), walk-out label (L4), Wirtz marker with ARCHIVE sublabel (L5); clip 04 window ends before the pan |
| low: PLAY ON | Standard Chartered girls-in-sport logo swap (22 Nov), not betting |
| low: pinned comment leaks C | "Which did you pick: A, B or C? Tell me why. ..." |
| low: srt overlaps / qc black / hook duplicate | core fixes (srt check OK; designed covers; hook caption suppressed); halftone shortened to 20 frames |

## Lane fix r1b (2026-12-07, 07:20 Sofia)
- Clip 08 re-prepped to TRACK Barcola: the r1 fixed crop put WELBECK 18 (named on his shirt) under the raised red card exactly while "Barcola" was spoken (frames 31.77-32.1). Now B. BARCOLA 29 is the sharp subject from the cut; ball_marker "BRADLEY BARCOLA / LIVERPOOL · 29" from 31.8 to 32.85 (ends before the RED CARD hero).
- Line 7: the unlabelled Anfield walk-out (clip 21) under "Now six points behind Arsenal" replaced by clip 11 from in 0 (Wirtz attack, volley lands on "if Wirtz"); ARCHIVE label enters at 38.8 s right after the hero.
- Facts re-verified (see facts.md r1b). Reveal/closer "C" confirmed by faster-whisper small.en and base.en.
