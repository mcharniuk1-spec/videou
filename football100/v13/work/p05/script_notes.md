# p05 script notes (fix lane, 2026-12-06)

Voice bm_george speed 1.15; 116 spoken words; estimated runtime about 55.5 s from the scratch Kokoro run (53.0 s speech + 2.5 s think). Production voice13 run must be re-timed (target total <= 58 s, ideally <= 56).

## Beat table (estimated line starts from scratch voice)
| Line | Role / beat | Start s | VO | Picture | Overlay |
|---|---|---|---|---|---|
| 1 | claim b1 | 0.0 | Vinicius: ninety days without a Madrid goal. | clip 01 (m10, 26 Aug goal aftermath, rate 0.55) | lower_third "LAST MADRID GOAL, 26 Aug 2026" |
| 2 | quiz_q b1 | 3.0 | Then he tied a legend. A, Raul. B, Puskas. C, Dee Stefano. | clips 02, 03 | quiz card |
| 3 | story b2 | 9.0 | Signed at sixteen, first Champions League goal at nineteen. | clip 04 (UEFA compilation, Brugge goal) | halftone in; lower_thirds SIGNED 23 MAY 2017 / ARCHIVE 11 DEC 2019 |
| 4 | story b3 | 12.5 | Last season: twenty-two goals in fifty-three games. This season: three in seventeen. | clips 05, 06 | hero "22" at about 13.5 s; lower_third THIS SEASON 3 GOALS 17 GAMES |
| 5 | story b4 | 18.1 | Minute eighty-seven against PSV: Bellingham lobbed it through, Vinicius finished. | clip 07 (one continuous tracking shot, strike on "finished") | dot_wipe in; ball_marker; hero "87" at 18.4 s |
| 6 | story b5 | 23.0 | Champions League goal thirty-five: only four Madrid players have more, Ronaldo and Benzema among them. | clips 08, 09 | hero "35"; lower_third RONALDO 105 / BENZEMA 78 |
| 7 | story b6 | 29.2 | Opta's model: Madrid ten point seven percent to win the Champions League, Arsenal eighteen point six. | clip 10 (wide) | streak in; prob_bars 30.5-34.5 s, "not betting advice" |
| 8 | story b7 | 35.4 | Wednesday, they meet. My read: he scores again. | clip 11 (2 Dec Sociedad goal) | hourglass in; lower_thirds ARSENAL v REAL MADRID, HIS LAST GOAL; hero SCORES (37.9-40.3) |
| 9 | lock_in b8 | 38.9 | Lock in your answer. | clip 12 | |
| 10 | think b8 | 40.3 | silence 2.5 s | clip 12 freeze | hourglass window |
| 11 | reveal b8 | 42.8 | It's B. Puskas needed thirty-nine games for thirty-five goals. Vinicius took eighty-seven. Different era. | clips 09, 03 | ding on "It's"; full-bleed answer card first ~3 s |
| 12 | closer b8 | 50.8 | Ninety days, then Puskas. Does he score at Arsenal? | clip 13 (ends on clip 01 first frame: loop) | end card from about 54.3 |

Music: dot-digital-clouds (Mixkit, Digital Clouds), start 18.736 s. SFX: ding only (1 of max 2). Transitions only at beat boundaries: halftone (L3), dot_wipe (L5), streak (L7), hourglass (L8), all >= 4 s apart. Heroes: 4, all >= 2.4 s and >= 2.5 s apart.

## Reviewer issue dispositions (14 issues)
- Mourinho cutaway and its claim: removed, replaced by real Vinicius goal footage (clip 11).
- Expectation and "why" beats were thin: rebuilt with last-season v this-season numbers, the PSV goal context (Madrid already 4-1 up) and the Champions League scorers list.
- Opta/odds line: rewritten as dated model snapshot, source named, "not betting advice", Arsenal 18.6 added for context.
- Quiz fairness: question now "WHO DID HE TIE IN EUROPE?" style with scope Champions League and a hint (only four have more). answer_source fixed. correct stays B.
- Reviewer's "only four Madrid players have more in Europe": NOT adopted, false (Santillana 47 in all European competitions). Script says Champions League.
- Reviewer's beat-numbering objection: kept; the story uses the QUIZ_HOOK 8-beat convention (claim and question share beat 1, lock_in/think/reveal/closer share beat 8). Validator accepts it.
- Transitions/overlays crossing covers, hero overlap with think window: fixed by shortening items (lower_third 1.8 s, hero SCORES 2.4 s).
- Runtime too long (126-136 word drafts = 60-64 s): cut to 116 words, speed 1.15.
- Dead / unverifiable sources: replaced by the fetched ones in `sources`; footage credits and publish block rewritten (no licence claim, AI voice disclosure, odds disclaimer, <= 3 hashtags).
- Low issues (SRT spelling, closer wording, pinned comment): closer now "Does he score at Arsenal?" and the pinned comment asks A/B/C; SRT spelling kept as an open issue.

## Open issues
1. Re-time with the production voice13 run; confirm total <= 58 s and heroes/overlays against real whisper times.
2. Puskas pronunciation unverified (ASR heard Puskers/Poscaz). Ear check; fallback respell "Pushkash" for TTS with SRT post-edit.
3. SRT is built from vo and reads "Dee Stefano".
4. Facts 2-5 are Wikipedia single-source; 90 days is computed.
5. Clips m03, m04, m11 are soft, m02 is wide; PSV-night pool is small so m01/m03/m04/m05 windows are reused on purpose.
6. Footage is uncleared third-party broadcast footage: clearance or counsel decision before publish.
7. Publish before Arsenal v Madrid (9 Dec 2026, 20:00 UK); if he scores a UCL goal there, "tied" becomes false. Re-verify on publish day.
8. Peek boxes for new windows were only partly re-run (m01 0.8 verified, others reused from earlier peeks).

## Round 1b (2026-12-07) dispositions
- prob_bars: hero variant now draws rows in spoken order (core G7): Madrid 10.7 % is the hero on "ten"; Arsenal 18.6 % is the second row (visible ~2.3 s before it is spoken: accepted, one card cannot be split before the hourglass cover).
- Card enters on "Then" (core default, 3.49 s); captions show until the card.
- Hero "HE SCORES" on "he" (kicker "My read:"), so the caption under it reads "AGAIN" instead of the broken "HE AGAIN".
- Line 6: clip 09 only (rate 0.5). Reveal: 09 (0-1.7 s under card) -> 09 (2.3-3.0 s hug) -> 03.
- Voice unchanged since the 04:35 respelt run (words identical).
