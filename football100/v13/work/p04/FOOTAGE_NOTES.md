# p04 footage notes - Wirtz run (7 goals in 7 games), then Chelsea 3-0 Liverpool

Hunter run: 2026-12-06 (task dated 2026-12-05). Verdict: ok. Footage strength 8/10.
All clips are raw, no audio, CRF 10 re-encode of the original resolution/fps. Source windows were downloaded with yt-dlp `--download-sections` (never a full match); the downloaded windows are in `dl/hd_*.mp4`, low-res scouting copies in `dl/lo_*.mkv`, review sheets in `scratch/`.
Every moment below was checked by looking at extracted frames (contact sheets and peek.py boxes). Identification was done by shirt number/name print, scorebug and source-video title, not by commentary (the official highlights have no commentary, so ASR was not useful).

## Found (hero = Florian Wirtz)
| id | file | what | fps | q |
|---|---|---|---|---|
| m01 | raw/m01.mp4 | Wirtz chips keeper Roefs for the opener v Sunderland (2 Dec). Live pitch-side cinematic angle, strike at 3.4 s. Wirtz partly behind defender #4. | 50 | 5 |
| m02 | raw/m02.mp4 | Wirtz close-up run + arms-out celebration + hug with Munoz (same goal). | 50 | 5 |
| m03 | raw/m03.mp4 | Wirtz volley for 2-0 v Man Utd (22 Nov, 13'); Ngumoha build-up; strike at 6.0 s. | 50 | 5 |
| m04 | raw/m04.mp4 | Wirtz plays the pass for Munoz's 82' goal (replay, 4-0 scorebug); pass 0.9 s, Munoz shot 2.3 s. | 50 | 4 |
| m05 | raw/m05.mp4 | Wirtz beats Mainoo/#4 on the touchline v Man Utd ("10 chances created" visual). | 25 | 4 |
| m06 | raw/m06.mp4 | Club Brugge goal, wide camera, players tiny (context only). | 25 | 2 |
| m07 | raw/m07.mp4 | Wirtz back view "WIRTZ 7" ear-cup salute after the Brugge goal (nameplate shot). | 25 | 4 |
| m08 | raw/m08.mp4 | Chelsea 1-0: Caicedo header (crowded, header not visible) + Van Dijk reaction + Caicedo celebration. | 50 | 3 |
| m09-m10 | raw/ | Barcola #29 foul/flag build-up and lonely touchline walk. | 50 | 3 |
| m11 | raw/m11.mp4 | Barcola close-up protest. | 50 | 4 |
| m12 | raw/m12.mp4 | Yellow then red card in the Liverpool group (recipient inferred). | 50 | 3 |
| m13 | raw/m13.mp4 | Estevao #41 run + strike for 3-0 (replay, ends at strike). | 25 | 3 |
| m14 | raw/m14.mp4 | Chelsea 2nd goal wide + scorer close-up (scorer number not visible). | 25 | 2 |

Totals: 14 clips, 65.7 s. Seven clips feature Wirtz identified by shirt (m01-m05, m07; m06 is only the context for m07). Three clear action moments with identifiable subject: m01 (chip), m03 (volley), m04 (pass). Source: official Liverpool FC channel (6 clips), Chelsea FC official (2 clips). Resolution 1080p for all (YouTube serves nothing above 1080p for these uploads); 50 fps where the upload offers it (most Liverpool FC uploads), 25 fps for Brugge, the extended Man Utd video and Chelsea FC.

## Story-fit notes for the editor
- The story twist (Liverpool the 2.00 favourites lose 3-0) is best shown with m08 (Caicedo), m12 (red card), m13 (Estevao 3-0). Wirtz does not appear in any Chelsea clip I found; he did not score and the Liverpool FC and Chelsea FC highlights show no Wirtz action. Do not put a Wirtz voice line over a Chelsea clip unless it is about the team.
- "Last seven games": m01/m02 (Sunderland), m03/m04/m05 (Man Utd), m07 (Brugge) cover three of the matches in the sequence. Other games (e.g. the national team) were not sourced.
- Sunderland goal: Wirtz's chip was VAR-checked ("possible ball out of play", graphic visible in the highlights). The pitch-side angle in m01 shows a scramble, so the keeper beaten is Roefs (#22) over whom the ball is lifted.
- Subject boxes in `subject_hint` are normalized to the 1920x1080 source frame (x,y,w,h, top-left). For m01 and m03 the Apple Vision boxes merged Wirtz with a defender, so those two are hand-estimated; the 9:16 crop should follow the point estimate, not the merged box. In m01 the defender occludes Wirtz at the strike, so a blur-around-subject effect will mask him partly: use the punch-in on the ball/keeper instead or start the blur after the contact.
- Slow-motion: 50 fps clips (m01, m03, m04) give clean 2x slow-mo; 25 fps clips (m05, m07) need frame blending/optical flow.

## Missing / weaker
- No footage of the Chelsea match with Wirtz in it, no tunnel/entrance shot of Wirtz, no press-conference cutaway (sound-less) found. The extended highlights contain player walk-out and line-up cards (e.g. Man Utd extended `SC-a4uZlt70` 4-23 s walks out; line-up graphics ~82-86 s) but Wirtz was not identified in them, so they were not cut.
- Chelsea 3-0 final-score graphic: only the small scorebug (CHE 3-0 LIV, top-left) exists in the broadcast; the editor should generate its own graphic.
- Unscouted leads that may hold more Wirtz material: Liverpool FC `9GpxiFdCxAM` (Inside Anfield: Liverpool 4-0 Man Utd, 21 min), Stan Sport `31EahtorIKo` (Wirtz interview, third party), Club Brugge `0r4rxSe5DMg` (home-side highlight, other angles of the Wirtz goal), Chelsea 3rd goal live (src 100-109 s of `rnMOttMTmdw`, only the replay was cut).
- Chelsea second-goal scorer and the red-card recipient are not verified from the pictures (see m14, m12).
- Burned-in graphics: every clip carries the broadcaster scorebug (top-left) and a small LFC or Chelsea badge (top-right); m01 only a small sponsor logo. They sit in the outer 20% of the 16:9 frame so a centred 9:16 crop (about 31.6% of the width) removes them if the crop follows the subject toward the middle. Stadium LED boards (Betway, TNT Sports, Workwear, Expedia) are in some shots; they are in-stadium advertising, not overlays.

## Rights
Uncleared third-party broadcast footage, downloaded from the official YouTube channels of Liverpool FC and Chelsea FC. No licence is held. Record every source in provenance.json with `rights: "uncleared - third-party broadcast footage; needs clearance or counsel decision"`; a clearance or counsel decision is needed before publication. Nothing was published or posted.

## Source list
- Inside Anfield: Liverpool 2-1 Sunderland, Liverpool FC, 2026-12-04, https://www.youtube.com/watch?v=6KT6G7dpt1Q (m01)
- Extended Highlights: Liverpool 2-1 Sunderland, Liverpool FC, 2026-12-03, https://www.youtube.com/watch?v=e0OCuntUIPo (m02)
- Highlights: Liverpool 4-0 Man Utd, Liverpool FC, 2026-11-22, https://www.youtube.com/watch?v=9bLh_lq4SrI (m03, m04)
- Extended Highlights: Liverpool 4-0 Man Utd, Liverpool FC, 2026-11-24, https://www.youtube.com/watch?v=SC-a4uZlt70 (m05)
- Highlights: Club Brugge 0-3 Liverpool, Liverpool FC, 2026-11-26, https://www.youtube.com/watch?v=p2GSrlfy3X4 (m06, m07)
- Highlights: Chelsea 3-0 Liverpool, Liverpool FC, 2026-12-05, https://www.youtube.com/watch?v=S69BGpOPjXU (m08-m12)
- Chelsea 3-0 Liverpool Highlights, Chelsea Football Club, 2026-12-05, https://www.youtube.com/watch?v=rnMOttMTmdw (m13, m14)
