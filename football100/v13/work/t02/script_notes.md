# t02 script notes (FIX lane after independent review) - 2026-12-06

Story file: v13/stories/t02.json. Validator: `build13.py stories/t02.json --validate --today 2026-12-06` -> "story 't02' valid (13 lines)"; only warning: "spoken words 95 (quiz spec 115-135)".
Facts: v13/work/t02/facts.md. Backups of the pre-fix files: `t02.pre-fix2.json`, `facts.pre-fix2.md`, `script_notes.pre-fix2.md` (this folder).
Voice: bm_george speed 1.1. Music: dot-brainiac start 4.069.
Measured with the real Kokoro + Whisper chain (scratch dir, not the production voice dir): total timeline 57.41 s (cap 58 s, 0.59 s slack). All numbers in the table come from that run.

## What the review found and what was done
| Finding | Verdict | Fix |
|---|---|---|
| 1 quiz unanswerable and leaking (no Liverpool clue; "calm until City away" + "paper talk" imply a Chelsea win; Estevao in 3 beats + think shot) | VALID | Pre-match clue added in L8 ("Chelsea were ninth. Liverpool, third.", FootballTransfers 5 Dec 2026 10:42 GMT). Forecast rewritten without a result. "Paper talk" line removed. Oct 2025 Estevao beat cut, so Estevao now appears in L5 (2 Dec) and the reveal/closer only. Think shot = Alonso profile (m13), not Estevao. Options kept as A Chelsea 3-0 / B 1-1 draw / C Liverpool 2-0, correct stays A: with Liverpool 3rd and Chelsea 9th the three options are all plausible and the clues do not point at A. The reviewer's all-Chelsea-win alternative was not used because it would announce a Chelsea win inside the options. |
| 2 "last October" reads as Oct 2026 | VALID | Beat cut for time. Not re-introduced. If it returns: "October 2025" / "A YEAR AGO". |
| 3 word count 95 vs 115-135 | VALID, NOT FIXABLE WITHOUT AN OWNER DECISION | See "Deviation". Cut the repeated four-to-one and used the words for the missing "why" (Leeds) and the pre-match table. |
| 4 4/1 said and carded three times | VALID | 4/1 now spoken twice: the claim and the closer callback (Friday, four-to-one. Saturday, three-nil.). L7 adds new information: Le Bris shortest at 5/2, Alonso second favourite. Streak label changed from "4/1" to "NEXT SACKED". |
| 5 picture=words (L7/L8/L3) | VALID, PARTLY FIXABLE | No Leverkusen, Real Madrid, Sunderland, Liverpool or City footage exists in the pool and no new footage was downloaded in this fix lane. Portraits stay, hero card + sub carry each claim (UNBEATEN, 5/2, 9th, 12 DEC), no name caption on any stand-in picture. Footage upgrade (Leverkusen/Real Madrid/Sunderland archive) is listed in open issues. |
| 6 scorebugs m18/m19 | VALID, RESOLVED BY REMOVAL | Both clips left the story. Same class of risk found and handled on the clips that stayed: m03 scorebug reads 1-1 CHE-CRY (same text as option B), m09 2-1, m17 0-1, m21 1-2: crop instructions are in clips_plan. |
| 7 pinned comment spoils the letter | VALID | "Which did you pick: A, B or C? Drop your pick and why." |
| 8 forecast vague and tied to a stale price | VALID | "My read: City away, twelve December, matters more." + sub "My read - fixture per SI - may change". The 4 Dec price is dated in the L7 voice ("Betano, Friday") and hero sub. The reviewer's "pressure eases" wording was not used: it also leaks the result. |
| 9 no humour | VALID | Added: kicker "THE LAST WORD" over 90+6'; "Blame Leeds:" opener for the why beat; "Alonso: second favourite". The first idea ("defeat number eight") was dropped after the NBC page contradicted the "seven straight" premise (see facts.md section 0). |
| 10 m15 out_s 4.3 spoils the goal | VALID | out_s 3.4. Peek m15_3.7 already shows the keeper spill, so even 3.7 s was too late. |
| 11 90+6 vs 97th | LOW RISK, KEPT | Hero 90+6' and "ninety-sixth" follow VAVEL + NBC recap. Fallback wording "in stoppage time" if the owner wants zero risk. |
| 12 "Liverpool" trigger twice | MOOT | build13 binds the first occurrence by default (`abs_time`, nth=1). Set explicitly to "Liverpool#1". |
| 13 "paper talk" has no time anchor | RESOLVED BY REMOVAL | Line removed. |
| 14 description footage line asserts a legal basis | PARTLY WRONG | The owner's template includes "used for commentary/news reporting"; that states purpose, not a licence. Kept, but the line now also says the footage is third-party, not licensed to us, credits/takedown on request. provenance.json still carries "uncleared". |
| 15 verification limits | NOTED | Prices still unconfirmed on Betano itself and no post-match price. Both are on the publish-day re-check list. |

NEW finding from this lane (not in the review): the previous ledger's "Palace had lost seven straight league games" going into 2 Dec is not supported. NBC says "have now lost seven straight PL games" in the post-match recap and VAVEL's form string differs. The claim and the planned "defeat number eight" joke were removed.

## Hook
- Claim (0-2.97 s, frame 1 title + L1): "ALONSO WAS 4/1 TO BE SACKED NEXT." (red full stop). Betano 4/1 "next Premier League manager sacked", 4 Dec 2026, Bookies.com.
- Quiz question (L2, 2.97-10.6 s): "Liverpool visited. Score? A, Chelsea three-nil. B, one-all. C, Liverpool two-nil." Card enters on the first "Liverpool", options on A / B / C.
- The claim creates the expectation (a manager one result from the sack); the question asks for the result; the story gives table and form clues but no result.

## Beat table (real Kokoro + Whisper measurement, speed 1.1)
Line length = lead_s + voice + gap_s (story gap 0.15 s; think = exact hold). Hero start = Whisper trigger-word time minus 0.05 s. Transition cut = line start; the cover window is line start +/- half the kind's length.

| Beat | Line, role | Start / len (s) | VO | Picture | Hero / kicker / sub | Transition into the line |
|---|---|---|---|---|---|---|
| 1 | L1 claim | 0.00 / 2.97 | Alonso was four-to-one to be sacked next. | clip 10 (m10) Alonso crouched, tense | (hook title frame 1) | none |
| 1 | L2 quiz_q | 2.97 / 7.63 | Liverpool visited. Score? A, Chelsea three-nil. B, one-all. C, Liverpool two-nil. | clip 11 (m11) stand atmosphere under the card | (quiz card) | none |
| 2 | L3 story | 10.60 / 5.78 | Unbeaten champion with Leverkusen. Sacked by Real Madrid in January. | clip 13 (m13) Alonso face; ball_marker XABI ALONSO | UNBEATEN at 10.95 / LEVERKUSEN 2023-24 / Bundesliga title - Al Jazeera - 17 May 2026 | dot_wipe anchored on Alonso |
| 3 | L4 story | 16.38 / 3.64 | Palace were bottom, on seven points. | clip 15 (m15) wide at 0-0, cut at 3.4 s | BOTTOM at 17.24 / CRYSTAL PALACE / 20th, 7 points - NBC Sports - 2 Dec 2026 | streak "LAST PLACE" |
| 4 | L5 story | 20.03 / 5.89 | Palace led. Colwill levelled late. Ninety-sixth minute: Estevao won it. | clips 17 (Mateta), 03 (Colwill), 09 (Estevao) | 90+6' at 23.23 / THE LAST WORD / Estevao - VAVEL - 2 Dec 2026 | dot_wipe |
| 5 | L6 story (why) | 25.92 / 4.95 | Blame Leeds: four-one at home, twenty-first of November. Fans booed. | clip 21 (m21) Leeds #9 penalty, Chelsea v Leeds | 1-4 at 26.83 / LEEDS, 21 NOV / Chelsea 1-4 Leeds - Yahoo Sports - 21 Nov 2026 | halftone (flashback) |
| 6 | L7 story (odds) | 30.86 / 5.72 | Betano, Friday: Sunderland's Le Bris, five-to-two. Alonso: second favourite. | clip 07 (m07) Alonso | 5/2 at 33.46 / BETANO, FRIDAY / Le Bris - Bookies.com - 4 Dec 2026 | streak "NEXT SACKED" |
| 6 | L8 story (clue) | 36.58 / 3.43 | Chelsea were ninth. Liverpool, third. | clip 08 (m08) pile-on, neutral Chelsea b-roll | 9th at 37.42 / BEFORE KICK-OFF / Liverpool 3rd - FootballTransfers - 5 Dec 2026 | none (same beat) |
| 7 | L9 story (forecast) | 40.01 / 3.55 | My read: City away, twelve December, matters more. | clip 06 (m06) generic Stamford Bridge scene | 12 DEC at 41.71 / CITY AWAY / My read - fixture per SI - may change | hourglass (cover) |
| 8 | L10 lock_in | 43.56 / 1.62 | Lock in your answer. | clip 16 (m10, frame-1 callback) | - | none |
| 8 | L11 think | 45.18 / 2.50 | (silent) | clip 14 (m13 later window) Alonso in profile, slow push-in | quiz marker + hourglass window (builder) | hourglass window (builder) |
| 8 | L12 reveal | 47.68 / 3.99 | It's A. Three-nil. Estevao got the third. | clip 20 (m20) Estevao shoots, 3-0 scorebug; SFX ding -6 dB | answer "3-0." (builder) | window opens |
| 8 | L13 closer | 51.67 / 5.74 | Friday, four-to-one. Saturday, three-nil. Did you pick A? | clip 24 (m20 first 2 s), then clip 10 (Alonso, frame-1 echo) | end card in the last 1.2 s | none |

Counts: 13 lines, 95 spoken words, 15 clip files from 12 moments (m10 x3, m13 x2, m20 x2), 1 SFX (ding), 6 cover transitions + the quiz hourglass window, total 57.41 s. Beats used: 1..8 (beat 6 has two lines).

## Text pipeline checks (done with Whisper word times from the real voice, script in the fix-lane scratchpad)
- Hero starts (s): 10.95, 17.24, 23.23, 26.83, 33.46, 37.42, 41.71. All at least 2.5 s apart (smallest 3.60 s between 23.23 and 26.83).
- No hero starts or ends inside a cover window: L8 hero ends 39.42, the L9 hourglass window opens at 39.51; L4 hero ends 19.24, the L5 dot_wipe window opens at 19.73; L3 hero starts 10.95, the L3 dot_wipe window closes at 10.90.
- Cover cuts at 10.60, 16.38, 20.03, 25.92, 30.86, 40.01 s: smallest spacing 3.65 s (rule 3.5 s). The quiz hourglass is a window, not a cut.
- Kickers are 2-3 words, subs are source + date from the ledger. Dot grammar: the red full stop closes the claim and the answer; no other dots.
- Hero trigger tokens all resolved in the Whisper words ("bottom", "ninety-sixth", "four-one", "five-to-two", "ninth", "twelve", "Unbeaten").
- Slots vs clips (builder rules): L3 slot 5.78 s from a 4.4 s clip (about 0.76x), L4 3.64 s from 3.4 s, L6 4.95 s from 3.42 s (0.72x + freeze under 1 s), L7 5.72 s from 4.8 s, L8 3.43 s from 2.6 s, L11 2.5 s from 1.7 s (0.72x + freeze 0.14 s). Re-check when the clips are prepped.

## What each shot proves (picture must match the words)
- m10 (L1, L10, closer end): Alonso, the subject of the claim. No fact claimed by the picture.
- m11 (L2): stand atmosphere under the card, no result visible (scorebug cropped out).
- m13 (L3, L11): Alonso. Supports "Unbeaten champion... Sacked by Real Madrid" only as a portrait; the hero card and sub carry the claim. Think shot is neutral (calm profile, no scoreline).
- m15 (L4): Chelsea v Palace at 0-0, wide, atmosphere for "Palace were bottom". Cut before the keeper spill.
- m17 (L5 "Palace led."): replay of Mateta's 49' goal (0-1). Proves "Palace led."
- m03 (L5 "Colwill levelled late."): Colwill #6 equaliser. Scorebug 1-1 must be cropped out (equals option B).
- m09 (L5 "Estevao won it"): Estevao #41 strikes.
- m21 (L6): Leeds #9 (CALVERT-LEWIN on the shirt) penalty in the Chelsea 1-4 Leeds game. Shows a Leeds goal in that match, not the final score or the booing; the hero card carries 1-4. Scorebug 1-2 cropped out.
- m07 (L7): Alonso. Does not prove the odds; it shows the subject of "Alonso: second favourite".
- m08 (L8): Chelsea players hugging. Neutral b-roll for "Chelsea were ninth". No Liverpool picture exists in the pool.
- m06 (L9): generic Stamford Bridge celebration. Weakest match (nothing about City or the fixture). Lean risk: celebration footage at the end of the story could be read as "Chelsea won". It is cut from the Dec 2 Palace game; no scoreline is visible. If a neutral shot (a pitch or crowd without celebration) is found, swap it in.
- m20 (L12, L13): Chelsea 3-0 Liverpool scorebug. Reveal and closer only.

## Forecast (L9) and its basis
- Spoken: "My read: City away, twelve December, matters more." Hero 12 DEC, sub "My read - fixture per SI - may change".
- Market snapshot spoken in L7 with source and day ("Betano, Friday") and dated in the hero sub (4 Dec 2026). The prices pre-date the Liverpool game. The forecast does not name a result.
- It is opinion (hypothesis), not a probability, a tip or advice.

## Deviation: word count (needs an owner decision)
- 95 spoken words against the 115-135 spec. At speed 1.1 the 95 words fill 57.41 s of the 58 s cap. A speed 1.3 test run of the same 13 lines gave 50.86 s, so about 115 words would land near 59-60 s even at 1.3 (extrapolated, not run) and the voice would be rushed. Nobody has listened to either speed. Options: (a) owner waives to about 95-105 words for this voice (recommended); (b) change voice or engine; (c) cut footage-heavy lines and still fall short. Do not pad.
- The 0.59 s slack means any lead/gap or voice change must be re-measured with voice13 before the final build.

## Self-check
- Would a fan keep watching? One famous manager and a number; a score to guess; clues (Liverpool third, Chelsea ninth, a Leeds thrashing, a 96th-minute escape) that make A, B and C all defensible; silence; reveal; callback to frame 1.
- Answer not given early: "three-nil" appears only inside option A before the reveal; m20 and the 3-0 scorebug are after the reveal; the pinned comment and description name no letter or score. Verified by a grep of the story file.
- Every sentence traced to a fetched page (facts.md). Soft spots: "Blame Leeds" (interpretation), 90+6 vs NBC headline 97th, 12 Dec fixture from one source, Palace "20th, 7 points" from NBC only.
- Not verified: voice and music never heard by a human; the clips are not prepped yet (crop windows for m03, m09, m21 must be checked on frames); no gfx overlay rendered in this lane.

## Story fix lane r2, 7 Dec 2026
- L7 picture: the clip 07 hug (Chelsea keeper, Chelsea players, Alonso from behind) under "Sunderland's Le Bris" is gone. New clip 25 (m22, neutral wide of the Palace game at 0-0, small players, no identifiable face) runs under "Friday's odds: Sunderland's Le Bris, five-to-two"; new clip 26 (m23, Alonso frontal close-up after the final whistle) starts at 34.57 s, 0.2 s before the word "Alonso" (34.77). Both clips come from existing downloads of the official Chelsea upload (no new download).
- L7 graphics: hero 5/2 (which stayed over "Alonso" because of the 2.4 s hero minimum) replaced by prob_bars 31.50-34.55 s, both names with prices; it exits before "Alonso". L7 `show` re-worded so the caption "ALONSO SECOND-FAVOURITE" starts at 34.585 (char-proportional timing of `show`).
- Beats: 1 1 2 3 3 4 5 5 6 6 7 8 8. Each beat boundary now has a transition (dot_wipe, streak, halftone, streak, hourglass, think-window start, think-window end pinch); the 20.11 and 43.74 hard cuts are in-beat.
- L5 Colwill lead (low): tried and reverted, see clips_log. The caption/picture still lead the spoken name by about 0.55 s.
