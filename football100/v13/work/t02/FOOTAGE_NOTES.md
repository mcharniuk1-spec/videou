# t02 footage notes - "From 33/1 to sack-race favourite - then Estevao saved Alonso"

Hunter run 2026-12-05/06. Raw moments: `raw/mNN.mp4` (H.264 CRF10, 1920x1080, 25 fps, no audio). Index: `moments.json` (20 moments, ~118 s total, ~112 s inside the suggested in/out). All moments were checked by looking at extracted frames (contact sheets in `sheets/`, tracker frames in `peek/`).

## Sources (all official Chelsea FC YouTube channel, 1080p25 max, the best the platform offers; no 1440p/2160p exist)
- Chelsea 2-1 Crystal Palace | HIGHLIGHTS - Extended, https://www.youtube.com/watch?v=KiKsF7pZyp0 (uploaded 2026-12-04, 594 s) - main source, m01-m17. A 129 s official cut (4n0TIK2XJ3Q) was used only to locate moments.
- ESTEWOW! Chelsea 2-1 Liverpool (4 Oct 2025), https://www.youtube.com/watch?v=VGGa-scpPrk - m18, m19 (backstory).
- Chelsea 3-0 Liverpool | HIGHLIGHTS (2026-12-05), https://www.youtube.com/watch?v=rnMOttMTmdw - m20 ("what happened next").
- Chelsea 1-4 Leeds United | HIGHLIGHTS, https://www.youtube.com/watch?v=yD6SLduQ1PA - m21.
Download method: yt-dlp, format 137 (1080p avc1, ~3.3 Mbit/s) with --download-sections windows (<=64 s each), then frame-accurate re-encode at CRF10. No whole match downloaded. Only video was kept (audio dropped).

## Moment map (story beats -> clips)
| Story moment | Clips | Verified by |
| Colwill equaliser 90+4' | m01 live wide (goal ~5.0s), m03 close replay (Colwill #6 pokes in at 4.45s, net 5.3s), m04 behind-goal angle, m02 Colwill celebrating (COLWILL 6 on shirt) | shirt number/name read in frames |
| Estevao winner 90+6' | m05 live wide (strike 4.2s, #41), m09 HERO replay tight angle (strike 4.7s, shirt 41), m06 slide/pile-on, m08 close-up hug (ESTEVAO/ROGERS 17/COLWILL 6), m12 pointing to the sky portrait | shirt/name in frames |
| Alonso reaction / "saved" | m07 Alonso hugs a Chelsea player, m10 Alonso crouched on touchline, m13 Alonso close-up (silent cutaway) | face |
| Stamford Bridge reaction | m11, m06 (fans in background) | frames |
| Mateta goal 49' after Martinez spill | m17 close replay (Martinez fumbles ~5.4s, Mateta taps in 7.7s), m15 live wide, m16 Mateta celebrating (14 MATETA) | frames |
| Backstory (Estevao earlier) | m18 acrobatic volley v Liverpool Oct 2025, m19 celebration | video title; goal scorer shirt number not readable |
| What happened next | m20 Estevao drives and shoots v Liverpool 5 Dec 2026 (clip ends at the end-card) | shirt ESTEVAO 41 |
| Leeds 1-4 | m21 Leeds #9 penalty-style goal | shirt no.; NOT named |

## Best clips for the editor (subject track + blur + slow-mo)
m09 (single clear subject, strike at 4.7 s, use 4.5-5.2 s for slow-mo), m03 (Colwill strike 4.45 s), m17 (keeper error 5.4 s, goal 7.7 s), m06/m08/m12 (emotion portraits). Wide live shots (m01, m05, m15) have a tiny subject (~60 px): use them only as a quick establishing cut or with a tracker; the replays carry the visual weight.

## Honest gaps
- No footage of the Leeds 22 Nov booing of Alonso, Emegha opener or Okafor/Aaronson goals as individual moments (the 114 s Leeds cut was sampled only for 44-100 s; m21 is one goal and its scorer is unverified). Upload date of the Leeds video is 2026-11-21 (UTC) while the research says 22 Nov - check before using a date lower-third.
- Barco's assist pass is only partly visible at the start of m09 (shirt not read); do not name Barco on screen over that frame without another source.
- Scorebug (small, top-left) and the club crest (top-right) are burned in; a centre 9:16 crop of the shots excludes them but wide crops will show them. No big watermarks/lower-thirds over the action in any clip.
- Subject bboxes in `moments.json` are Apple Vision boxes only where noted ("Apple Vision id"); the rest are coarse hand estimates, run the tracker.
- t_event values are accurate to about +-0.15 s (replays) and +-0.3 s (live wide shots). The source is 25 fps (not 30); retime to 30 fps in the prep stage.
- No ASR was used to place moments (commentary is third-party audio and was dropped); placement is by frames, scoreboard and shirt numbers. A 129 s ASR check of the official cut agreed with the minute order (Mateta -> Colwill -> Estevao).
- Intermediate downloads are kept in `dl/` (about 330 MB, safe to delete).

## Rights
Uncleared third-party broadcast footage (Chelsea FC / Premier League). Needs clearance or a counsel decision before publishing. Record each src_url in provenance.json with rights "uncleared - third-party broadcast footage; needs clearance or counsel decision".
