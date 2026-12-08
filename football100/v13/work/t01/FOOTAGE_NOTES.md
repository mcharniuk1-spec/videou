# t01 footage notes ("41%": Man Utd relegation risk) - footage hunter

Date of work: 2026-12-05/06. Source tool: yt-dlp, official club channels only. All 15 raw moments were cut with ffmpeg (libx264 CRF 10, no audio, original 1920x1080 and original fps) into `raw/mNN.mp4`. Index: `moments.json`.

## What was found (all verified by looking at frame contact sheets)
| id | content | source (channel, date) | fps | usable | quality |
|---|---|---|---|---|---|
| m01 | Shaw header, Newcastle 2-1 Man Utd, 88' (wide tactical cam, then Shaw with ball) | Newcastle United, 3 Dec | 50 | 8.0 s | 3 |
| m02 | Shaw close-ups after the goal (SHAW 23) | Newcastle United extended, 4 Dec | 50 | 11.0 s | 4 |
| m03 | Bruno equaliser v Ipswich + celebration | Manchester United, 30 Aug | 50 | 4.7 s | 3 |
| m04 | Bruno penalty v Ipswich + celebration close-ups | Manchester United, 30 Aug | 50 | 6.2 s | 4 |
| m05 | Bruno hat-trick goal v Ipswich + knee-slide | Manchester United, 30 Aug | 50 | 5.0 s | 4 |
| m06 | Behind-goal replay of the 4-1 goal (shooter not identified) | Manchester United, 30 Aug | 50 | 4.2 s | 3 |
| m07 | Bruno penalty at Sporting (rear cam, B.FERNANDES 8) | Manchester United, 26 Nov | 25 | 4.2 s | 4 |
| m08 | Bruno long-range (divot-assisted) goal at Sporting, close and tight | Manchester United, 26 Nov | 25 | 6.7 s | 5 |
| m09 | Pochettino touchline, fists clenched (Sporting) | Manchester United, 26 Nov | 25 | 1.4 s | 4 |
| m10 | Pochettino furious, arms out (Sporting) | Manchester United, 26 Nov | 25 | 0.85 s | 3 |
| m11 | Wilson goal 1 v Man Utd + celebration + close replay | Brentford FC, 28 Nov | 50 | 3.9 s | 4 |
| m12 | Wilson goal 2 + laughing celebration | Brentford FC, 28 Nov | 50 | 6.2 s | 3 |
| m13 | Schade 4th goal (shirt 7), rounds keeper | Brentford FC, 28 Nov | 50 | 3.1 s | 4 |
| m14 | Pochettino post-match, face and handshake/embrace | Brentford FC, 28 Nov | 50 | 3.85 s | 5 |
| m15 | Pochettino at St James' Park pre-match | Manchester United, 3 Dec | 25 | 1.7 s (0.4 s clean) | 2 |

Total usable: about 71 s. Moments with the hero player Bruno Fernandes verified in frames: m03, m04, m05, m07, m08 (five; plus m06 as unverified replay). Shaw: m01, m02. Pochettino: m07 (first 0.4 s), m09, m10, m14, m15. Wilson: m11, m12. Schade: m13.

Match from the brief covered: Newcastle 2-1 (Shaw 88'), Ipswich 5-2 (Bruno 3 goals), Sporting 2-2 (Bruno penalty plus long-range goal), Brentford 0-4 (Wilson 2, Schade; Ajer not cut).

## Resolution and fps
Maximum stream on all six videos was 1080p (no 1440p/2160p offered). Club channels give 1080p50 for Newcastle United, Brentford and the Man Utd Ipswich video; the Man Utd Sporting and Newcastle videos are 1080p25 (25 fps). A 9:16 crop of 1080p is 608x1080, so 1080x1920 output means a 1.78x upscale for full-height crops and more for punch-ins. Plan for soft punch-ins on wide shots (m01, m04, m07 strikes).

## Key timings (seconds inside each raw file)
- m01: header contact 3.45 (src 132.05, Shaw bbox 0.342,0.507,0.031,0.091); ball over line about 4.05.
- m04: Bruno strikes 2.9; m05: strike 2.1; m03: strike 2.7.
- m07: ball leaves foot 2.9. m08: strike 3.72, ball bounces off the turf just before (3.55-3.6).
- m11: ball in net in replay 8.8. m12: finish 3.3. m13: ball over line 2.2-3.1.

## Gaps and honest limits
- The Shaw header itself exists only in the high tactical camera (club cut, same camera in the Man Utd cut). No close replay of the header was found in the 140 s cuts or the extended cut. The Shaw subject is about 3% of frame width, so background blur and tracking will be rough; the close-ups afterwards (m01 5.8 s onward, m02) are the strong Shaw visuals.
- Mbeumo's cross and the build-up (Bruno passing to Mbeumo around src 128-131) are in the wide cam only and were not cut separately; m01 starts at src 128.6 and includes the build-up in a small view.
- Bruno's goal at 40' from the brief: the first Ipswich goal (m03) shows a 1-1 scoreboard, consistent but the minute is not on screen. The brief says 40', 61', 68'; I did not read the match clock, I matched on scoreboard states.
- Ratcliffe / Old Trafford exterior / press-conference cutaways: not searched deeply, none cut. The Brentford and Newcastle cuts give Pochettino. Add a still or skip.
- Ajer goal at Brentford (src 96-98) was seen but not cut.
- m06: shooter in the replay not identified; do not caption as Bruno without re-checking.
- Burned-in graphics: Man Utd channel cuts have a scorebug top-left (x<0.25) and a round MU badge top-right (x>0.9); Brentford cuts have a small match-clock bug top-left and a faint league watermark bottom-right; the Newcastle club cut (m01, m02) has none. A centred 9:16 crop removes the corner graphics. m15 has a lower-third across the bottom from 0.4 s.
- No audio saved with the raw clips. ASR on the commentary was used only to locate moments (Newcastle and Ipswich cuts have English commentary; the Sporting and Brentford cuts have none).
- The Palmier Pro tools and the tracker were not used in this lane.

## Rights note
All footage is uncleared third-party broadcast footage taken from official club YouTube channels (Newcastle United, Manchester United, Brentford FC), which still carries Premier League / UEFA rights. We hold no licence. Record every source in `provenance.json` with `rights: "uncleared - third-party broadcast footage; needs clearance or counsel decision"`. Source URLs and titles are in `moments.json`. Never describe this footage as licensed.

## Files
- <VIDEO_OPS>/research/football100/v13/work/t01/raw/m01.mp4 ... m15.mp4
- <VIDEO_OPS>/research/football100/v13/work/t01/moments.json
- Source downloads and verification sheets: <VIDEO_OPS>/research/football100/v13/work/t01/cand/ (full highlight files, cs/*.jpg sheets), peek frames in <VIDEO_OPS>/research/football100/v13/work/t01/peek/
