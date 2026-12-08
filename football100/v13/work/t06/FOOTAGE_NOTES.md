# t06 footage notes (Isak, Golden Boot snapshot)

Hunter run 2026-12-06. All sources: official Liverpool FC YouTube highlights (plus one Everton FC highlight), 1080p (best available H.264 stream; 1080p50 for Ipswich and Everton, 1080p25 for Brugge and Bournemouth). No 1440p/2160p exists for these uploads. Raw cuts: `raw/m01..m12.mp4` (x264 CRF 10, original resolution and fps, no audio). Source full highlight files (80-142 s each) remain in `scratch/` (`*_v.mp4`); delete after the edit.

## Moments (all looked at via contact sheets / peek.py frames)
| id | what | source | key time (in file) | Isak identified by |
|---|---|---|---|---|
| m01 | Brugge goal 1 (scramble), Isak celebration close-up | LFC, 25 Nov | ball in 1.9 s | #9 on shirt |
| m02 | Brugge goal 3 live, Isak points / celebrates | LFC | ~3.8 s (approx) | #9 |
| m03 | Brugge goal 3 replay behind goal, chip over keeper | LFC | ~7.0 s | context only (tiny) |
| m04 | Isak celebration close-up | LFC | - | face/shirt |
| m05 | Ipswich goal 1 live + 'ISAK 9' celebration | LFC, 4 Sep | 3.1 s | name+number |
| m06 | Ipswich goal 1 close replay, strike + keeper dive | LFC | strike 2.2 s | name+number |
| m07 | Isak standing close-up, Ipswich | LFC | - | #9 |
| m08 | Bournemouth winner live + celebration | LFC, 20 Sep | ~1.8 s | #9 |
| m09 | Bournemouth winner, goal-line replay | LFC | strike ~2.2 s | #9 + name |
| m10 | Isak reaction in derby (EVE 1-1) | LFC, 29 Nov | - | face |
| m11 | Isak hands on head, Everton feed | Everton FC | - | face |
| m12 | Szoboszlai goal celebration (context, not Isak) | LFC | - | 'SZOBOSZLAI 8' |

Usable Isak footage between suggested in/out points: about 45 s (m01-m11). Best clips for the tracked-blur / punch-in / slow-mo treatment: m06 (strike, 50 fps, subject ~15% of frame width), m09 (goal-line contact), m05 and m08 (celebration, subject large). Closest to the requested 'chip over the keeper': m03 (wide, low subject size).

## Differences from the researcher brief (honest)
- Brugge: the 3 goals in the official highlight are Isak (0-1), Wirtz (0-2), Isak (0-3). The first goal is a goal-mouth scramble. The brief's 'slotted after a Szoboszlai pass' and 'chip after an Alisson pass' were NOT visible/verifiable (no commentary, wide camera). The chip is visible only on the replay (m03), at low subject size. The Wirtz goal (source 38-44 s) was not cut.
- Ipswich: both goals are in the source (0-1 at ~7.5 s, 0-2 before 37.6 s). Only goal 1 is isolated and verified. Goal 2 is wide play at source 28-37 s followed by celebrations 38-41 s where the scorer's number is not visible, so it was not cut as 'verified'.
- Everton: the actual Isak missed chances were NOT isolated. Only post-chance reactions (m10, m11). The moment of the miss is probably in the wide play before source 61 s of the Everton FC video, but Isak cannot be told apart at that size.
- Brugge date: 25 Nov 2026 per researcher; video published 2026-11-26. Ipswich/Bournemouth match dates are inferred from upload dates (2026-09-04 and 2026-09-20), not from the scoreboard.

## Burned-in graphics
All clips carry the broadcaster scorebug at top-left (x < ~0.32, y < ~0.10 of the 16:9 source) and the LFC crest at top-right (x > 0.93, y < 0.12). A 9:16 crop that is centred on Isak removes them if the crop window starts at x > 0.32 of the source; check m05/m06 (subject at x ~0.3-0.5, tight margin) and m11 (large Everton scorebug at top-left). Replays (m03, m04) have the crest only.

## Rights
Uncleared third-party broadcast footage (Liverpool FC / Everton FC / UEFA-produced match feed). Not licensed to us. Needs clearance or a counsel decision before publication. Record each `src_url` in provenance.json with `rights: "uncleared - third-party broadcast footage; needs clearance or counsel decision"`.

## Not done / gaps
- No ASR (the audio streams of the highlights were not downloaded; official highlights have no commentary naming scorers).
- No 1440p/2160p source exists. A 9:16 crop from 1080p wide shots gives roughly 608 px width, so the wide shots (m01 strike, m02, m03, m08 strike) are upscaled and soft. Close shots (m04-m07, m09-m11) hold up better.
- Rejected sources (not used): reaction/commentary videos, fan compilations, game-play footage.
