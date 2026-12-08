# t01 script notes (FIX lane, review 1) - 2026-12-06

Story file: v13/stories/t01.json (previous: t01.json.bak_review1). Validator: `build13.py stories/t01.json --validate --today 2026-12-06` -> "story 't01' valid (13 lines)", no ERROR, no warning (word band 105-140 passes with 119).
Facts: v13/work/t01/facts.md. Voice: bm_george, speed 1.15 (was 1.10). Music: dot-tech-house-vibes, start_s 2.488 (unchanged).
Spoken words: 119 (all lines; spec 115-135). Measured with voice13.py (Kokoro + Whisper, scratch dir, not saved in v13/voice): per-line voice durations 3.86, 9.34, 5.13, 6.17, 4.98, 2.49, 4.41, 1.94, 2.60, 1.31, (think 2.50 silent), 4.01, 3.41 s = 52.1 s; with lead 0.06 s, gap 0.12 s and a 1.2 s closing gap the timeline is about 55.4 s (target 48-56, cap 58). Real pace is about 2.3 words/s including the fixed sentence pauses (0.30 s per full stop), not 2.7. Speed 1.10 would give about 57.3 s, over the 56 s target, so 1.15 is used. Not listened to: nobody has heard the voice or the music with this script.

## Review disposition (every high and med point)
| Review point | Decision | What changed |
|---|---|---|
| HIGH: clip 12 (Bruno, Ipswich) under "Cunha scored twice", no label, scorebug risk | Fixed | Clip 12 removed from the story and from clips_plan. Beat 5 now says "By the tenth minute, Cunha had scored twice." over clip 13 (Bruno long-range strike, Sporting) alone, with an ARCHIVE lower third "25 NOV 2026 / Sporting 2-2 Man Utd" from the first frame and the hero "10'" carrying the fact. The picture does not claim to be Cunha or Saturday. No Ipswich footage with the 3-1 scorebug is used anywhere near the Coventry 3-1 line (clip 11 is the hat-trick celebration, crop removes the scorebug). |
| MED: quiz fairness (no clue, B = 41 % = Opta) | Fixed | New fair clue line L7 from the same Opta article: "History: sixty-nine percent of teams under nine points at this stage went down." (hero 69 %). Distractors changed to A 5 of 17, B 8 of 17, C 10 of 17. Question now says "Seventeen Premier League teams" and the card source says "PL, 38-game seasons". Correct answer stays C. |
| MED: missing why/backstory beat | Fixed | Beat 2 = "Carrick was sacked after ten games. Pochettino lost his first three league games." plus lower third "Appointed 13 Nov after Carrick's sacking" (Sky 13 Nov). "Captain Bruno added the third" removed. The 95-minute protest delay (Sky 5 Dec) is verified but cut for time. |
| MED: 109 words, 56.1 s, long quiz block | Fixed (partly) | 119 words, about 55.4 s. L2 is now 9.3 s (was 9.4 s) because "Premier League" was added for fairness and the question got shorter elsewhere; the review's 7 s target for hook plus question is not reachable with a 4.0 s claim and three read options at this voice (fixed 0.3 s pause per full stop). Total length is the binding limit and it is met. |
| MED: closer "The model is polite. History is not." | Fixed | "One win, and Opta relaxed a little. Did you pick C?" (true: 41.3 % to about 35 %). Dry humour also in the kickers: "Opta said 41" / "18 %", "Winless in 11" / "3-1", "Down from 41" / "1 in 3", "Time, but not" / "SAFETY". |
| MED: "Worst start since 1921" overstated | Fixed | Hero kicker "First since", word "1921" (equals Chapman 1921, Yahoo). Voice says only "lost his first three league games". |
| MED: hero 18 % / odds wording | Fixed | Voice: "about eighteen percent implied. TSN snapshot, third of December." Sub: "From +450 (implied) · TSN · 3 Dec 2026, pre-Coventry". |
| MED: unlabelled archive footage | Fixed | Every shot has an ARCHIVE lower third with match and date (see lower-third table below), including the claim (beat 1), history (beat 6), reveal and closer. The beat-6 "Still bottom three" over furious Pochettino is gone; the furious clip now sits under the history line with its label. The Coventry result is carried by hero "3-1" and a lower third that says "the last league win" over Ipswich footage. Open: no Coventry footage and no ESPN scoreline card exist (GAP). |
| LOW: Brentford goals under the odds line | Kept | Mood shots, labelled ARCHIVE 28 NOV, 3.0 s plus a short second shot. The review's optional prob_bars alternative would collide with the hero block (both start at y 330); not adopted. |
| LOW: "since August" source weak | Fixed | Wikipedia season page, Sky standfirst and ESPN 11-match run now all in sources. |
| LOW: "Captain" unsourced | Fixed | Dropped. |
| LOW: "1 in 3" sub implies Opta published it | Fixed | Sub: "Opta Analyst live table (18th-20th) · 6 Dec 2026". |
| LOW: forecast generic; hero holds | Partly | Forecast unchanged (labelled hypothesis). Hero holds: 2.2, 2.2, 2.0, 2.0, 2.2, 2.0, 2.0 s; the beat-2 hero holds 1.6 s on purpose (a cover cut follows at about 19.2 s; a 2.0 s hold would run through it). |
| LOW: halftone at beat 5 | Fixed | halftone now at beat 2 (backstory); dot_wipe at beat 4 (twist); streak at beats 3 and 6; hourglass at beat 7; none at beat 5 and none at the second beat-6 line. |
| LOW: MARKET pill | Not changed | PLAYBOOK section 2 puts model values under MARKET, there is no MODEL tag. Recorded as open. |
| LOW: publish text "commentary/news reporting" | Fixed | Replaced by PLAYBOOK section 7 wording (uncleared third-party broadcast footage, credits and takedown on request). |
| LOW: music not verified | Verified | Mixkit tech listing page shows "Tech House vibes" (1:42). Per-track URLs redirect to a search page (known, MUSIC.md). |
| LOW: validator | Re-run | valid, no warnings. |

## Hook
- Claim (frame 1 title + L1, 0-4 s): "OPTA HAD MAN UTD AT 41 % TO GO DOWN." (red full stop). Opta supercomputer 41.3 %, The Analyst, 3 Dec 2026. Pill MARKET.
- Quiz question (L2): "Eight points after thirteen games. Seventeen Premier League teams. How many went down? A, five. B, eight. C, ten." Card: "17 TEAMS. HOW MANY WENT DOWN?", pill "17 PL TEAMS ON 8 PTS". Card enters on "Seventeen", options on A / B / C.
- Answer C ("10 of 17", 58.8 %) is spoken only in the reveal.

## Beat table (times from the real Kokoro + Whisper measurement at speed 1.15; hero time = trigger word minus 0.05 s; builder will refine)
| Beat | Line, role | Start / len (s) | VO | Picture (clip: moment) | Hero / kicker / sub | Transition into the line |
|---|---|---|---|---|---|---|
| 1 | L1 claim | 0.00 / 4.04 | Opta had Manchester United forty-one percent to go down. | 01: m09 Pochettino fists (2.4 s), 02: m10 Pochettino furious | frame-1 hook title; LT 0.15-3.95 ARCHIVE 25 NOV / Pochettino, Sporting 2-2 | none |
| 1 | L2 quiz_q | 4.04 / 9.52 | Eight points after thirteen games. Seventeen Premier League teams. How many went down? A, five. B, eight. C, ten. | 03: m02, 04: m01, 05: m02 (Shaw, Newcastle 2-1, 2 Dec) under the dark quiz card | LT 4.1-13.4 ARCHIVE 2 DEC / Newcastle 2-1 Man Utd, Shaw 88' | none (quiz card enters) |
| 2 | L3 story | 13.55 / 5.31 | Carrick was sacked after ten games. Pochettino lost his first three league games. | 06: m14 Pochettino face (4.0 s), 07: m11 Brentford goal replay | Hero 17.34 s: "First since" / 1921 / Pochettino, 3 league defeats · Yahoo Sports · 3 Dec 2026 (hold 1.6). LT 13.65-16.15 MAURICIO POCHETTINO / Appointed 13 Nov after Carrick's sacking; LT 16.35-18.75 ARCHIVE 28 NOV / 0-4 Brentford | halftone |
| 3 | L4 story | 18.87 / 6.34 | The market disagreed: about eighteen percent implied. TSN snapshot, third of December. | 08: m13 Schade goal (3.0 s), 09: m12 Brentford striker celebrating | Hero 20.56 s: "Opta said 41" / 18 % / From +450 (implied) · TSN · 3 Dec 2026, pre-Coventry. LT 19.17-22.57 ARCHIVE 28 NOV | streak ODDS |
| 4 | L5 story | 25.21 / 5.16 | Then Saturday. Coventry, three-one. First league win since August. | 15: m03 Bruno kneeling (1.8-2.0 s), 11: m05 Bruno hat-trick celebration (both Ipswich, 30 Aug) | Hero about 27.1 s: "Winless in 11" / 3-1 / v Coventry · ESPN · 5 Dec 2026. LT 25.41-30.21 ARCHIVE 30 AUG / Man Utd 5-2 Ipswich, the last league win | dot_wipe (anchor clip 15) |
| 5 | L6 story | 30.37 / 2.67 | By the tenth minute, Cunha had scored twice. | 13: m08 Bruno strike, window 2.4-4.3 s (slow-mo at the strike) | Hero 30.58 s: "Two goals by" / 10' / v Coventry · ESPN · 5 Dec 2026. LT 30.47-32.87 ARCHIVE 25 NOV / Sporting 2-2 | none |
| 6 | L7 story | 33.03 / 4.59 | History: sixty-nine percent of teams under nine points at this stage went down. | 02: m10 Pochettino furious (1.8 s), 07: m11 Brentford replay | Hero 33.62 s: "Below 9 points" / 69 % / relegated, after 13 games · Opta Analyst · 3 Dec 2026. LT 33.13-34.83 ARCHIVE 25 NOV; LT 35.03-37.33 ARCHIVE 28 NOV | streak HISTORY |
| 6 | L8 story | 37.62 / 2.12 | Opta now: about one in three. | 06: m14 Pochettino face | Hero 38.53 s: "Down from 41" / 1 in 3 / Opta Analyst live table (18th-20th) · 6 Dec 2026. LT 37.67-39.57 ARCHIVE 28 NOV | none |
| 7 | L9 story (forecast) | 39.74 / 2.78 | My read: one win buys time, not safety. | 14: m14 Pochettino embracing Brentford's coach | Hero 41.69 s: "Time, but not" / SAFETY / My read · hypothesis, not advice. LT 39.84-42.44 ARCHIVE 28 NOV | hourglass |
| 8 | L10 lock_in | 42.52 / 1.49 | Lock in your answer. | 10: m08 Bruno close-up | LT 42.57-43.87 ARCHIVE 25 NOV | none (quiz pill) |
| 8 | L11 think | 44.01 / 2.50 | (silent 2.5 s, hourglass window added by the builder) | 01: m09 Pochettino fists, slow 0.55x | none (no label: behind the hourglass) | hourglass window (builder) |
| 8 | L12 reveal | 46.51 / 4.19 | It's C. Ten of seventeen. Fifty-nine percent. | 11: m05 (2.4 s), 13: m08 | reveal card "10 of 17", source "Opta Analyst, 3 Dec 2026 (PL, 38-game seasons)"; ding -6 dB. LT 46.61-48.91 ARCHIVE 30 AUG; LT 49.11-50.61 ARCHIVE 25 NOV | none |
| 8 | L13 closer | 50.70 / 4.67 | One win, and Opta relaxed a little. Did you pick C? | 15: m03 (1.8 s), 01: m09 (loops to frame 1) | LT 50.75-52.35 ARCHIVE 30 AUG; LT 52.6-53.9 ARCHIVE 25 NOV | none |
Total about 55.4 s. Cover cuts at about 13.8, 19.2, 25.5, 33.3, 39.9 s (all >= 3.5 s apart; first line none; none inside a beat) plus the quiz hourglass window at 44.0 s. Hero starts (estimates from Whisper, trigger minus 0.05 s): 17.3, 20.6, 27.1, 30.6, 33.6, 38.5, 41.7 s: gaps 3.3, 6.5, 3.5, 3.0, 4.9, 3.2 s (>= 2.5 required; the tightest is L7 to L6 at 3.0 s). No hero spans a cover cut (the beat-2 hero ends about 18.9 s, the streak cover starts about 19.1 s). Lower thirds do not overlap each other (checked with a script on the line starts). Real times come from the build; Whisper misheard "Cunha", "Pochettino" and "Opta" (builder aligns script text to the ASR timings).

## What each shot proves (picture must match the spoken words)
- Beat 1: Pochettino shots are mood under the claim; labelled ARCHIVE 25 NOV. The hook number is on the title card.
- L2 Shaw shots: all Newcastle 2-1 Man Utd, 2 Dec (the 13th league game), labelled for the whole line.
- L3: Pochettino face + name lower third at the line start; the Brentford goal replay is one of the three defeats (0-4, 28 Nov), labelled.
- L4: Brentford shots from the 0-4 game, labelled; no scorer captioned.
- L5: NO Coventry footage exists. The result is carried by hero "3-1". Ipswich 30 Aug footage sits under "first league win since August" and is labelled as the last league win, which is what the line says.
- L6: Cunha is not in the footage set. The Bruno strike is labelled Sporting 25 Nov, and the hero "10'" carries the fact. This is a mood shot, not proof; the review's alternatives (ESPN scoreline card, typographic hero) are available if the render looks wrong.
- L7/L8/L9: Pochettino shots are mood; L7's fact is the hero 69 % with its source.
- Reveal/closer: Bruno shots are mood, labelled; the card carries the source.
- Self-check of moments: every clip comes from moments.json m01-m05, m08-m14. Clips used: 01-11, 13-15 (12 dropped). Clip 13 window changed to 2.4-4.3 s after a contact sheet of m08 (close and tracked until 4.0 s, wide with a FollowScores.com board from 4.4 s). Clips 01, 02, 06, 07, 10, 11, 13, 14, 15 are reused on purpose (the pool has about 71 s of usable footage).

## Deviations and open points
- 119 words is inside the 115-135 band but the voice runs at 1.15 (spec about 1.04). Slightly fast: listen once.
- The 2.5 s hero spacing and the hero holds depend on Whisper times: re-check after the real build with `cuts.mjs` and the validator.
- The beat-2 hero "1921" is not spoken (it extends the line on screen). If the overlay lane dislikes a hero without its trigger word in the voice, change the voice to "Not since nineteen twenty-one." (+4 words, about +1.6 s: the total would be about 57 s).
- MARKET pill for an Opta model value (PLAYBOOK allows it, a MODEL tag would be better).
- The quiz answer and the Opta "one in three" figure must be re-checked on publish day; the TSN price is a 3 Dec snapshot.
- The think shot has no ARCHIVE label (behind the hourglass window).
- Quiz clue wording ("at this stage" = after 13 matchdays) is an inference from the article's context.
