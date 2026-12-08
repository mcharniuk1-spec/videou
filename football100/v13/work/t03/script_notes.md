# t03 script notes (FIX pass 1) - Fernandes reportedly extended, Ornstein sees a very good chance he goes

Story file: `v13/stories/t03.json` (validated: `story 't03' valid (12 lines)`, no ERROR, no warning). Backups of the pre-fix files: `stories/t03.json.bak_review1`, `facts.md.bak_review1`, `script_notes.md.bak_review1`. Date 2026-12-06. Status: REPORTED.
Hook (frame 1): FERNANDES REPORTEDLY EXTENDED. ORNSTEIN: VERY GOOD CHANCE HE LEAVES.
Voice: bm_george 1.0. Music: dot-loner, start 2.78 s, level 0. Style: dot, drift 0.03. Quiz correct: **B** (NEXT SUMMER), unchanged. Question card: WHEN IS HIS EXIT MORE LIKELY?

## What changed after the independent review (verified myself first)
| Review point | Verdict | What I did |
|---|---|---|
| HIGH quiz not fair (A vs B) | **Correct.** I re-read F365 2 Dec (Ornstein: "Whether that be January, I don't know of any moves right now", then "more likely in the summer") and F365 4 Dec (Football Insider: January deal "likely ruled out", he is key to Pochettino). "Knows of no move" does not exclude January 2027, and "2027" does not exclude it either | Line 8 now: "Football Insider says January is unlikely. My read: he stays through January." Clue is sourced (F13), no word "summer" before the reveal. Rumour card and facts.md section 2 updated. C is eliminated by line 5 ("twenty twenty-seven") |
| MED question implies a single Ornstein date | **Correct** (hedged "more likely") | Question "WHEN IS HIS EXIT MORE LIKELY?". I did NOT use "ORNSTEIN'S EXIT": it reads as Ornstein leaving. Ornstein is named in the claim, the pill ("ORNSTEIN: WHEN HE GOES"), and the reveal ("Ornstein says summer is more likely.") |
| MED forecast unsupported general rule | **Correct** | "My read: he stays through January." Falsified if he leaves by 31 Jan 2027. Label HYPOTHESIS, "Not odds . not betting advice". No market snapshot: GAP (search budget exhausted) |
| MED hero 1G+2A before "one" | **Correct** | trigger_word "one" (first and only "one" in the line since "three-one" was cut). Hero starts 34.88 s, whisper "one" at 35.06 s |
| MED claim too long, quiz card late | **Partly.** Claim cut from 12 to 9 words, but the spoken time barely moved (5.27 s vs 5.2 s earlier) because "reportedly" is kept and the colon pause is 0.6 s. Quiz card enters at 5.35 s, not 2.2 s | See "Open points". I kept the hedge "very good chance" (Ornstein's own words) and "reportedly" (PLAYBOOK: rumours never in the first claim as fact) instead of the reviewer's "sees him leaving" |
| MED ARCHIVE date labels | **Half right.** 25 May is the YouTube upload date: label is now "ARCHIVE . MAY 2026". The Ipswich date is NOT only an upload date: Wikipedia lists Man Utd 5-2 Ipswich on 30 Aug 2026 and Villa 4-4 on 8 Nov 2026 (F14), so "30 AUG 2026" stays | Sky labels changed to MAY 2026; Villa label now "8 NOV 2026 . a draw in the run" |
| MED picture = words (clips 07, 08, 10, 11, 12, 09) | **Correct** | Removed the Sporting goal and keeper (old 07, 08), hands on head (old 10), and Ipswich celebrations under the Coventry line (old 11, 12). Villa clip kept as "a draw in the run": F7 table shows Villa 4-4 is game 8 of the 11 winless games. Line 5 now: neutral Sky close-up + hero 2027 + date line "27 NOV -> 2 DEC". Line 6 second shot: captain walking (old 14). Line 7: Sky smile (neutral) + 1G+2A hero, label "Sky Sports interview . not Coventry footage" |
| MED repeated m13 / m10 | **Correct** | m13 now three DIFFERENT windows, each once (line 4 eyes down 6-8 s, line 5 3-6 s, line 7 0-3 s); no smile under "he leaves" or the reveal. m10 serious close-up opens the claim, think-time and closer (designed loop to frame 1). m06 close-up appears twice (line 3 and the 1.5 s lock-in) |
| LOW claim states extension as fact | **Correct** | "reportedly extended". No official statement found (GAP) |
| LOW backstory thin | **Not done.** "Captain since 2023" would add about 0.5 s and a year number next to the 2027/2028 clue words, taking the runtime to about 56.4 s. Backstory stays "Captain, signed from Sporting, with a league-record twenty-one assists last season" |
| LOW humour light | Kept: kicker "FIVE DAYS LATER" vs 2027, closer "Extended, but perhaps not for long." Not adding words |
| LOW ding gain -6 | **Not changed, with reason.** SCHEMA/build13: `gain` is dB relative to the VOICE RMS (default -5), peak-capped at 0.7; QUIZ_HOOK's "-18 dB" has no stated reference. The ding is a 1.5 s decay, so -6 rel voice is a soft chime. Whole v13 batch uses -6 (10 of 10 stories). Flagged in Open points for the audio lane to check by ear |
| LOW streak label 2028 + hero 2028 | **Correct** | Labels now "FIRST" (line 4, spoken first word) and "SATURDAY" (line 7, spoken second word); the old "3-1" label showed before "three-one" was said |
| LOW clip 04 / 05 edges | **Correct** | m06 close-up now starts at 1.0 s (was 0.5), m08 hug ends at 12.0 s (was 12.5) |
| LOW publish.description legal phrase | Kept the owner's required disclosure line "used for commentary and news reporting" and added "no licence held". Counsel to decide whether to keep the phrase |

Other change: the hourglass cover transition at the start of line 8 was removed. Reason: after the line 7 and line 8 edits the 1G+2A hero (34.88 s) and the new rumour card cannot both fit before an hourglass cover at 36.4 s, and the cover spacing was only 4.6 s. DOT_STYLE section 4 says one transition per beat boundary at most, so none is allowed. Line 8 now uses a dissolve inside the line.

## Timing basis
Real Kokoro run (`voice13.py`, bm_george 1.0, Whisper word times) into a scratch dir, then `build13.py --stage gfxjson` with stub clips of the planned lengths: **55.87 s total** (target 48-56, cap 58), speech 53.7 s with the 2.5 s think line, **113 spoken words** (spec 115-135; "twenty twenty-seven/-eight" count as one token each in this count, about 118 as words said). Story-level lead 0.04 s, gap 0.05 s, closer gap 1.2 s (defaults were 0.05 / 0.06). Quiz card enters 5.35 s, options at 7.89 / 9.01 / 10.27 s, pill 11.94 s, think 43.95 s, reveal 46.45 s. No plan warnings.

## Beat table
| # | Beat / role | s (start-end) | VO | Picture (clip = moment) | Hero / kicker / sub | Items | Transition in |
|---|---|---|---|---|---|---|---|
| 1 | 1 claim | 0.0-5.4 | Fernandes reportedly extended. Ornstein: very good chance he leaves. | 01 = m10 PL reel close-up, slow 0.45x then 0.5 s hold | none (frame-1 hook title + REPORTED pill) | lower_third ARCHIVE PL season reel (match not identified) | none |
| 2 | 1 quiz_q | 5.4-12.0 | When is his exit more likely? A, this January; B, next summer; C, summer twenty twenty-eight. | 02 = m03 Ipswich celebration, 0.58x, behind the quiz card | quiz card at "When" (5.35 s); A 7.89, B 9.01, C 10.27 s | lower_third ARCHIVE 30 Aug 2026 Man Utd 5-2 Ipswich | none (card enters) |
| 3 | 2 story | 12.0-17.4 | Captain, signed from Sporting, with a league-record twenty-one assists last season. | 03 = m06 Sporting close-up (from 1.0 s), dissolve to 04 = m08 Brighton hug (to 12.0 s) | "LAST SEASON / 21 / Assists . Premier League record . ESPN . 24 May 2026" at "twenty-one" (14.91 s, 1.8 s) | lower_third ARCHIVE 25 Nov 2026 Sporting 2-2; ARCHIVE 24 May 2026 Brighton v Man Utd | dot_wipe (anchor clip 03) |
| 4 | 3 story | 17.4-22.0 | First, twenty twenty-eight: Reuters reports United took up his option. | 05 = m13 Sky interview, eyes down (6-8 s) at 0.5x | "NEW END DATE / 2028 / REPORTED . Reuters . 27 Nov 2026" at "twenty-eight" (18.26 s, 2.0 s) | lower_third ARCHIVE MAY 2026 Sky interview | streak, label "FIRST" |
| 5 | 4 story | 22.0-26.7 | But twenty twenty-seven is the year Ornstein names, five days later. | 06 = m13 Sky interview (3-6 s) at 0.68x. No goal footage | "FIVE DAYS LATER / 2027 (dot letter:1) / Ornstein . The Athletic FC podcast via Football365 . 2 Dec 2026" at "twenty-seven" (22.35 s, 2.2 s) | lower_third ARCHIVE MAY 2026; lower_third "27 NOV -> 2 DEC, Reuters report, then Ornstein's podcast" at "five" | dot_wipe (anchor clip 06) |
| 6 | 5 story | 26.7-32.3 | Eleven winless league games; Football Insider reports he is increasingly unhappy. | 07 = m07 Villa, runs into the net (3.0 s); dissolve to 08 = m09 captain walking | "WINLESS IN / 11 / Premier League games . ESPN . 5 Dec 2026" at "Eleven" (26.72 s, 1.9 s) | lower_third ARCHIVE 8 Nov 2026 Villa 4-4 "a draw in the run"; rumour_card REPORTED "Increasingly unhappy at United", Football Insider via Football365, 4 Dec 2026, at "Football"; lower_third ARCHIVE PL season reel | none |
| 7 | 6 story | 32.3-36.4 | Then Saturday, Coventry: Fernandes scored one, set up two. | 09 = m13 Sky interview smile (0-3 s), neutral | "REPORTEDLY UNHAPPY / 1G+2A / 3-1 v Coventry . The Analyst (Opta) . 5 Dec 2026" at "one" (34.88 s, 1.6 s) | lower_third ARCHIVE MAY 2026 "Sky Sports interview . not Coventry footage" | streak, label "SATURDAY" |
| 8 | 7 forecast | 36.4-42.4 | Football Insider says January is unlikely. My read: he stays through January. | 10 = m04 Ipswich 4-1 celebration (0.68x), dissolve to 11 = m01 run to the camera | rumour_card at "January" (37.76 s): "Football Insider: January exit unlikely", 4 Dec 2026. Hero "HYPOTHESIS / MY READ / Not odds . not betting advice" at "read" (39.98 s, 1.9 s) | lower_third ARCHIVE 30 Aug 2026 | none (dissolve inside the line) |
| 9 | 8 lock_in | 42.4-43.9 | Lock in your answer. | 03 = m06 close-up | none | none | none |
| 10 | 8 think | 43.9-46.4 | (silent 2.5 s) | 01 = m10 slow push-in at 0.55x under the hourglass window | none | none (builder adds the hourglass window) | hourglass window |
| 11 | 8 reveal | 46.4-50.9 | It's B: next summer. Ornstein says summer is more likely. | 12 = m02 close-up strike at 0.5x (1.8 s), then 04 = m08 hug | quiz reveal: NEXT SUMMER, source "Ornstein via Football365, 2 Dec 2026 (REPORTED)"; sfx ding at first word, gain -6 | lower_thirds ARCHIVE 30 Aug 2026 "a Fernandes strike"; ARCHIVE 24 May 2026 | reveal opens the hourglass |
| 12 | 8 closer | 50.9-55.9 | Extended, but perhaps not for long. Did you pick B? | 13 = m01 kneel-slide at 0.6x (2.2 s), then 01 = m10 (same crop as frame 1, loop) | none; end card in the last 1.2 s | lower_third ARCHIVE 30 Aug 2026; ARCHIVE PL season reel | none |

Hero spacing (start to start): 14.9 / 18.3 / 22.4 / 26.7 / 34.9 / 40.0 s (rule 2.5 s). Cover cuts (builder): 12.03, 17.37, 21.97, 32.3 s (gaps 5.3, 4.6, 10.3; the gfx validator warns below 6 s but errors only below 4 s). No hero starts inside a cover window: the 2027 hero (22.35 s) opens 0.1 s after the dot_wipe closes. The rumour card (37.76-39.96 s) ends 0.02 s before the MY READ hero (39.98 s) and starts after the 1G+2A hero ends (36.48 s), so cards never overlap at y 330.

## What each shot proves (picture = words)
| Clip | Moment | It shows | Line | What it proves / does not prove |
|---|---|---|---|---|
| 01 | m10 | Fernandes serious close-up, PL season reel (kit and match not identified) | 1, 10, 12 | Mood only. Asserts nothing. Label says match not identified |
| 02 | m03 | Fernandes celebrating at Ipswich, 30 Aug 2026 | 2 | Atmosphere under the quiz card. Not tied to a spoken fact |
| 03 | m06 | Fernandes with armband, away kit at Sporting, 25 Nov 2026 | 3, 9 | "Signed from Sporting": the captain playing his old club that night |
| 04 | m08 | Hug after Dorgu's goal, Brighton, 24 May 2026 | 3, 11 | The record-assist match. The 21st assist was the pass for this goal. The pass is not shown |
| 05 | m13 | Sky interview, eyes down | 4 | Neutral talking head. Labelled ARCHIVE MAY 2026 |
| 06 | m13 | Sky interview, smile then eyes down | 5 | Neutral close-up. The hero and the date line carry the fact. Not a reaction to the news |
| 07 | m07 | Fernandes runs into the net after his 16' penalty, Villa 4-4, 8 Nov 2026 | 6 | A draw inside the winless run. The label says so |
| 08 | m09 | Captain walks past photographers | 6 | Neutral. The rumour card carries the claim. Does not prove unhappiness |
| 09 | m13 | Sky interview smile | 7 | Neutral. Label: not Coventry footage. The hero carries 1G+2A |
| 10 | m04 | Celebration after the 4-1 goal, Old Trafford, 30 Aug 2026 | 8 | Fernandes in United kit at home under "stays". Label states the match |
| 11 | m01 | Run toward the camera at Ipswich | 8 | Same label |
| 12 | m02 | Close-up strike, keeper diving | 11 | A strike, not a goal (scoreboard 1-1). Window ends before a Betway board enters at 3.5 s |
| 13 | m01 | Kneel-slide finishing | 12 | Closer mood. The frame-1 echo (clip 01) follows |

## Forecast
"My read: he stays through January." HYPOTHESIS, labelled on screen. Dated and falsifiable by 31 Jan 2027. No market or model snapshot for a Fernandes exit exists in our notes (GAP), none is shown. Details in `facts.md` section 3.

## Humour and tone
Dry, aimed at the situation, never at the player: the kicker "FIVE DAYS LATER" sets up the 2027 hero against the 2028 hero from the line before; the closer "Extended, but perhaps not for long." No insults, no rumour stated as fact: every rumour is attributed to its outlet and dated.

## Self-check (done on the final JSON and the real voice run)
1. **Read as prose:** "Fernandes reportedly extended. Ornstein: very good chance he leaves. When is his exit more likely? A, this January; B, next summer; C, summer twenty twenty-eight. Captain, signed from Sporting, with a league-record twenty-one assists last season. First, twenty twenty-eight: Reuters reports United took up his option. But twenty twenty-seven is the year Ornstein names, five days later. Eleven winless league games; Football Insider reports he is increasingly unhappy. Then Saturday, Coventry: Fernandes scored one, set up two. Football Insider says January is unlikely. My read: he stays through January. Lock in your answer. It's B: next summer. Ornstein says summer is more likely. Extended, but perhaps not for long. Did you pick B?" Longest sentence 11 words (limit 18).
2. **Answer not given early:** the validator rule passed. "Summer" is spoken only in the option text (line 2) and at the reveal.
3. **Quiz fairness (reviewer's main point):** an informed viewer can reach B from lines 5 and 8: 2027 removes C, "Football Insider says January is unlikely" argues against A. It is a lean, not a proof (Ornstein himself left January open), which is stated honestly in `facts.md` section 2.
4. **Every sentence true:** each maps to a fact in `facts.md` (F1-F14). Attribution is explicit on lines 1, 2 (via line 1), 4, 5, 6, 8, 11.
5. **Every shot exists and shows what is said or is labelled as neutral archive.** All 13 clips come from moments m01-m04, m06-m10, m13 of `moments.json` using windows already viewed (the m06 and m08 windows were tightened by the reviewer's frame findings). New windows were not cut: **clips are not re-cut yet**, the production lane runs `prep_clip.py` from `clips_plan`. m11 and m05, m12 are unused.
6. **Constants:** quiz.correct B; music dot-loner 2.78 / level 0; voice bm_george 1.0; style dot / drift 0.03; sfx count 1 (ding, first word of the reveal, gain -6).
7. **Validator:** `build13.py t03.json --validate` printed `story 't03' valid (12 lines)`. With real Kokoro voice and stub clips, `--stage gfxjson` (scratch work dir, nothing in `work/t03` overwritten) gave 55.87 s, no plan warnings, contract check OK.

## Open points for later lanes
- **H1 timing (QUIZ_HOOK 0-2.2 s):** the card enters at 5.35 s. The claim is 9 words, 5.3 s, because of "reportedly", the hedge "very good chance", and the colon pause. To reach about 2.2 s the claim would have to drop one of those (overclaim). Owner decision, or let the plan lane tighten the claim pause.
- **gfx validator (`gfx_dot`) on the scratch run reported errors that are not story-file fields:** hero_word len < 2.4 s on all six heroes (all v13 stories use 1.6-2.4 s; here a hero cannot be longer without hitting a cover or the next card), the quiz window hourglass `end` prop (builder emits the "open" length 3.1 s, validator expects `cover`), and the auto `source_card` (props author/text missing, len 2.5 s). The hero lengths match the other v13 stories (checked t01, t02, t04, p02); the other two I did not compare. They belong to the gfx/builder lane.
- **Clips must be cut** from `clips_plan` and each new window peeked (windows m06 1.0-2.8 s, m08 9.5-12.0 s are new; m13 6-8, 3-6, 0-3 s and the rest were viewed before). I also looked at frames of m13 (0.3-7.0 s), m09, m06, m10, m11 in this pass.
- **Ding level:** check by ear (-6 rel voice vs QUIZ_HOOK -18).
- **Re-verify on publish day:** the answer, F13, and whether Reuters' extension has an official club statement.

## Fix round 1, 7 Dec 2026

- Reveal voice now "The answer is B: next summer. Ornstein says summer is more likely." (core reveal wording, TTS "Ornstine"). Closer: "Extended, but perhaps not for long. Did you get it right?" (letter removed: Whisper base.en hears "pick me").
- Line 7 hero 1G+2A now triggers on "one"; line 7 gap 1.0 s and clip 09 at 0.60x so the 2.4 s hero ends before the cut into line 8. Line 8 hero triggers on "My" (no orphan "MY" caption).
- Line 2 lower third moved to y 1040 (below the quiz rows); line 1 lower third starts after the hook title (2.1 s); line 3 first lower third starts after the quiz pill.
- quiz_q gap 0.7 -> 0.5 s and closer tail 1.2 -> 1.0 s to stay under 58 s without compressing pauses.
- Pinned comment no longer names the answer.

## Fix round 1, second pass, 7 Dec 2026
- Reveal line: single shot clip 02 (Ipswich celebration, 0.60x) instead of Brighton hug + Ipswich. Reason: the Brighton lower third (48.0-50.0 s) sat between the large reveal card and the A/B/C rows. Now the only reveal label (ARCHIVE 30 AUG 2026) starts at 50.31 s, after the card exits (50.21 s). The shot under the card is dimmed atmosphere, tied to no spoken name.
