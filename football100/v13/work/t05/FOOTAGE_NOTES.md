# t05 footage notes - Haaland / City 115 charges / Madrid rumour (footage hunter)

Verdict: **ok**. Footage strength score: **8 / 10**.
All raw clips: `<VIDEO_OPS>/research/football100/v13/work/t05/raw/mNN.mp4` (H.264 CRF 10, no audio, native resolution and fps, from the best YouTube stream). Metadata: `moments.json` (same folder).

## What was found (every clip below was inspected frame by frame with contact sheets and Apple-Vision peek frames)

| id | what | source (official channel) | res / fps | key time | quality |
| --- | --- | --- | --- | --- | --- |
| m01 | Leeds goal, live wide angle (through ball, Haaland past keeper) | Man City, 2-0 Leeds, 2 Dec 2026 | 3840x2160 / 25 | strike ~3.4 s | 3 (small subject) |
| m02 | HERO Haaland goal v Leeds (40'), run onto pass, finish, ball in net, behind-goal angle | same | 3840x2160 / 25 | strike 3.94 s | 5 |
| m03 | Same goal, side/high angle, shot into empty net | same | 3840x2160 / 25 | strike 3.85 s | 4 |
| m04 | Haaland celebration from behind (HAALAND 9) + face close-up | same | 3840x2160 / 25 | 1.0 s | 5 |
| m05 | Ball in the net, goal-line camera | same | 3840x2160 / 25 | 1.5 s | 3 |
| m06 | HERO Haaland header v PSG (UCL 2026/27 league phase, 1-3), clean picture | Man City, 2-4 PSG, video 15 Oct 2026 | 3840x2160 / 25 | header 3.2 s | 4 |
| m07 | HERO Haaland low finish v PSG (2-4), behind-goal angle, keeper sprawled | same | 3840x2160 / 25 | strike 1.9 s | 5 |
| m09 | HERO Haaland slide-poke winner v Arsenal, 2-1 (PL 2025/26 Golden Boot season, 19 Apr 2026) | Man City, 2-1 Arsenal | 3840x2160 / **50** | poke 5.3 s | 4 |
| m10 | Haaland close-up reaction after the Arsenal winner (smirk, looks up, hand to chin) | same | 3840x2160 / 50 | 0.9 s | 4 |
| m11 | Haaland close-up, walking back, official nameplate "Haaland 9" | same | 3840x2160 / 50 | 0.7 s | 3 |
| m12 | Bernabeu stands B-roll, Real Madrid home match (v PSV, 24 Nov 2026) | Real Madrid (official) | 1920x1080 / 30 | none | 2 |

Totals: 11 clips, 51.3 s of footage; 47.8 s of suggested usable range (see `in`/`out` per clip). 10 clips feature Haaland, 5 clips feature a clear goal with a verified strike frame (m02, m03, m06, m07, m09). Moments needed by the researcher:
1. Leeds goal "through on Ndiaye pass, past Trafford": covered (m01 live wide, m02/m03 replays, m04 celebration). The pass is by a City #7; the names "Ndiaye" and "Trafford" are from the research brief and are NOT verifiable from the picture (burned-in lower third only says "HAALAND - 40'").
2. Two best Champions League league-phase goals 2026/27: covered by m06 (header) and m07 (low finish), both v PSG at the Etihad.
3. 2025/26 Premier League Golden Boot-season goal: covered by m09/m10/m11 (Arsenal winner, 50 fps). No hat-trick clip was taken (see leads below).
4. Real Madrid Bernabeu B-roll, official only: m12 is official but weak (see quality notes).

## Burned-in graphics and crop notes (9:16 = crop width 0.316 of the 16:9 frame at full height)
- m02/m03/m04/m05/m01: official small scorebug top-left (x 0.05-0.24, y 0.10-0.20). m02 also has the lower third "HAALAND - 40'" (nice but not ours): crop left edge x >= 0.30 removes both. The strike subject sits at x 0.40-0.77, so a crop of x 0.42-0.74 works.
- m07: burned-in YouTube "Subscribed" pill + cursor top-right (x 0.76-0.94). Keep the crop at x 0.38-0.70.
- m10: full-time banner "Man City 2-1 Arsenal" at y 0.80-0.90: punch in >= 1.4x on the face or cover with our HUD.
- m06 is the only clip with no burned-in graphics.
- m12: Real Madrid crest watermark top-right, plus an ad board with political text; weak crop.

## Quality caveats (honest)
- Clips m02 and m10 start with a 0.1-0.2 s dissolve from the previous shot: use `in` from moments.json (0.15 / 0.25).
- Highlights are 25 fps (m09-m11: 50 fps). Slow motion on the 25 fps strike clips needs optical-flow interpolation (ffmpeg minterpolate or a Palmier speed ramp with frame blending); do not use plain frame duplication.
- Source is YouTube VP9 at about 17-19 Mbps (2160p). A 9:16 crop is about 1215x2160, so no upscaling is needed for the 4K clips. m12 is 1080p: a 9:16 crop is about 608x1080 and would be upscaled 1.8x.
- m01 is a wide shot: Haaland is about 100 px tall in 4K; needs a punch-in and a tracker seed (bbox in moments.json is a manual estimate, shirt number not legible).
- The Haaland subject boxes come from Apple Vision person boxes (peek.py) that I looked at; they are single-frame hints at `subject_hint.t`, not a tracked path.
- Official highlight videos contain broadcast cuts and replays: the Leeds goal exists live (wide, m01) and as replays (m02/m03). The close-up replays carry the post-goal scoreboard (2-0), so do not use them under a sentence that says the score is 1-0.
- The PSG goals are goals 1-3 and 2-4 of a heavy home defeat (2-4). Use the framing "Haaland scored both", not "City won".
- m12: do not use if the voice says anything about a specific Real Madrid player or the rumour; it is generic atmosphere.

## What is missing
- No tunnel / entrance / press-conference / Perez / Etihad exterior footage. Not searched in depth; a still photo with depth-blur would do for Perez (Real Madrid site / federation press photo, credited).
- No footage for the legal story itself (hearing, commission, charges): none exists as moving picture. Use HUD cards (charges 114 of 115, hearing mid-December, ruling 2027) over the Etihad/crowd shots.
- No 2025/26 hat-trick. Leads found, not downloaded: Man City 4-0 Liverpool FA Cup quarter-final hat-trick, 5 Apr 2026, 2160p25 (https://www.youtube.com/watch?v=TZwdH14f1fI, Man City official; FA Cup not Premier League); Man United 0-1 Man City, 13 Sep 2026, Haaland winner, 2160p25 (https://www.youtube.com/watch?v=NLfa3K9ro5Y); Man City 1-0 Coventry, 5 Sep 2026, Haaland header, 2160p25 (https://www.youtube.com/watch?v=RGIaEvC1XZE); Liverpool 0-3 Man City, 11 Oct 2026, 2160p25 (https://www.youtube.com/watch?v=i_BqweuiZhg). The Leeds source also has a 512 s extended highlights video (https://www.youtube.com/watch?v=3W3EpuqvUyk, 2160p25) with more build-up if needed.
- Overlap warning from the brief: Haaland's 100th Etihad goal (the Leeds goal) is already published. m02-m05 show that exact goal; the editor should use the Leeds goal only briefly (or skip it) and lead with PSG (m06/m07) and Arsenal (m09-m11) so the B-roll set differs.

## Rights note
All footage is **uncleared third-party broadcast footage** (Premier League / UEFA / club-produced highlights uploaded to the official YouTube channels of Manchester City and Real Madrid). We hold no licence. Every clip must be listed in `provenance.json` with `rights: "uncleared - third-party broadcast footage; needs clearance or counsel decision"`. Nothing here is licensed for commercial reuse.

## Method / reproducibility
- Search with `yt-dlp ytsearch` and the Man City / Real Madrid channel listings (flat playlist), then metadata (`-J`) for upload date and best format. Low-res (480p) scouting copies were used to build timestamped contact sheets; only the needed windows (34-62 s each) were then downloaded at 2160p with `--download-sections`, and cut frame-accurately with ffmpeg (x264 CRF 10).
- Scripts: `csheet.py` (timestamped contact sheet), `peekall.sh` (Apple Vision boxes via `v13/tools/peek.py`), `build_moments.py` (writes `moments.json`). Intermediate source windows and scouting files are in `scratch/` (about 450 MB of windows; safe to delete after the edit).
- yt-dlp warned that its JavaScript "n challenge" solver failed; the 2160p/1080p formats used (itag 625/628/616/270) still downloaded fine.
