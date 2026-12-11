# t14_01 footage notes - Mbappe needed 4 minutes (Arsenal 2-4 Real Madrid, UCL MD6, 9 Dec 2026)

Hunter run 2026-12-11. Silent re-encodes (x264 CRF 10, 1920x1080, 25 fps, all <= 14.5 s) cut from official channels. All clips were looked at as contact sheets (full source sheets plus 0.04-0.25 s sheets around events). peek.py boxes were not run; bboxes are by eye (marked approximate).

## Verdict: ok (score 7/10)
12 of 15 clips are from the match; hero strike frame-checked (m04 Mbappe 19', t=5.26 s). The 2' opener is a wide scramble, not a clean strike frame.

## Moments
| id | what | source | quality | t_event (s in file) |
|---|---|---|---|---|
| m01 | Mbappe 2' opener, scramble + close celebration | RM highlights | 4 | 2.8 (+-0.15, ball in net) |
| m02 | Camavinga run replay + Diomande tap-in + celebration | RM highlights | 4 | 3.9 (+-0.3, small) |
| m03 | Odegaard 12' wide + captain close-up | RM highlights | 3 | - |
| m04 | Mbappe 19' run past Konsa (#15), strike (hero) | RM highlights | 5 | 5.26 (+-0.04) |
| m05 | Gyokeres 37' scrum + close shot | RM highlights | 3 | - |
| m06 | Bellingham 45+ goal: scramble, celebration, replay | RM highlights | 3 | - |
| m07 | Full time: Mourinho-Arteta handshake, Mbappe smile | RM highlights | 4 | - |
| m08 | Walkout, line-up, huddle (pre-match) | RM Diaries | 4 | - |
| m09 | Valverde (#8) gesture, Mbappe run alt angle | RM Diaries | 3 | - |
| m10 | Mbappe Player of the Match trophy, clean | RM Diaries | 5 | - |
| m11 | Arsenal players standing after goal (weak) | RM Diaries | 2 | - |
| m12 | Mbappe close face, freeze candidate (1.3 s) | RM highlights | 5 | - |
| m13 | Mourinho TNT interview (lower-third from 2 s) | TNT Sports Football | 3 | - |
| m14 | Arteta touchline fists/hug (Spurs 1-1 Arsenal, NOT this match) | Arsenal bench cam | 4 | - |
| m15 | Gabriel equaliser v Spurs, Rice, celebration (weak) | Arsenal highlights | 2 | - |

Source URLs: RM highlights https://www.youtube.com/watch?v=ijx6_HKCjB4 (9 Dec, 77 s, 1080p25, chapters list all six goals); RM Diaries https://www.youtube.com/watch?v=x1hV5lG5yaM; TNT https://www.youtube.com/watch?v=unHjBUqFpFo; Arsenal bench cam https://www.youtube.com/watch?v=Lsqi_3bCvM8; Arsenal highlights https://www.youtube.com/watch?v=GS6lpBFoaK0. Files: raw/mNN.mp4; sources and sheets in scratch/.

## Story mapping
1. "Mbappe needed four minutes" -> m01 (celebration clip 3.0-4.8) then m04 as hero strike. Do not claim the 2' goal as a clean strike.
2. Quiz / heads down after 2nd goal -> m02 replay + m11 (weak) or m05 close. No clear Arsenal heads-down shot after the 2nd goal found.
3. Arteta touchline -> m14 (other match, label carefully) or m07 handshake.
4. "Arsenal arrived top of the league" -> m15 (weak) / m14; "Madrid arrived" -> m08.
5. Camavinga run + Diomande -> m02. Valverde ball + Mbappe -> m09 + m04. Mourinho -> m13 (muted). Odegaard/Gyokeres -> m03/m05. Bellingham -> m06. Full time -> m07, m10. Freeze -> m12.

## Fact cross-check
- Score 2-4 confirmed (bug, board). Scorers all match: Mbappe 0-1, Diomande 0-2, Odegaard 1-2, Mbappe 1-3, Gyokeres 2-3, Bellingham 2-4. Mbappe scored twice (brace) - the brief names only the opener.
- Minutes: Real Madrid Diaries captions: Mbappe 2', Diomande 4', Mbappe 19', Bellingham 48'. Broadcast bug in the highlights reads MIN.1, 3, 18, 47 (elapsed-minute style); Odegaard MIN.12 and Gyokeres MIN.37 are broadcast bug only. Brief "~2', ~4', ~19'" matches the club; "Bellingham first-half stoppage" matches (47/48 with added time).
- Defender in the 19' goal wears #15; stadium line-up board (Diaries 137 s) lists KONSA 15 -> matches the brief.
- "Not since 1963" (ESPN) not checkable from footage.

## Honest gaps
- Mbappe 2' strike not isolated (scramble, ball-in-net only). Odegaard, Gyokeres, Bellingham goals: wide or scrum shots, no frame-verified strike times (t_event null).
- Valverde's long ball is not shown in the highlights or Diaries; only Valverde seen just after (m09) and the run (m04).
- No Arteta on the touchline from the Madrid game; m14 is the Spurs match 6 Dec. No clear Arsenal heads-down after the 2nd goal (m11 weak).
- Arsenal 'top of the league' celebration is weak (m15, Spurs draw not a win).
- Only extended highlights by non-official reuploaders (Footballia etc.) exist beyond these; not used. RM highlights has no 1440p; 25 fps.
- Burned-in graphics: RM crest on all RM clips, bugs/lower-thirds in m01-m07, m09, m12, m13, m15.

## Rights
Uncleared third-party broadcast footage (Real Madrid, TNT Sports, Arsenal). No licence held; needs clearance or counsel decision. Nothing uploaded or published.
