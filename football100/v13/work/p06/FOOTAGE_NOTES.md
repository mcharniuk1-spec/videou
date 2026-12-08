# p06 footage notes (Dembele back from injury / PSG 2-2 Roma) - 2026-12-06

Verdict: ok, footage strength 7/10. 15 raw moments, 52.7 s usable in total, 21 s of them show Dembele with a verified identity
(name/number on shirt or face): m02, m03, m05, m09, m10, m11, m13. All files: no audio, 25 fps, H.264 CRF 10 (m13 is 4K, rest 1080p).
Raw files: raw/m01..m15.mp4, metadata: moments.json (times in seconds inside each file).

## Sources (all official YouTube channels, downloaded with yt-dlp, best stream available)
| Source | Channel | Max res / fps available | Used for |
| wVxDDEYlgbY "PSG 2-2 ROMA | UCL HIGHLIGHTS 2026-27" | AS Roma | 1080p / 25 (no 4K) | m04-m08 (59' attack, card, top-down penalty, VAR review, Malen penalty) |
| t44GB6UeeDM "Match nul face a l'AS ROMA - Le resume" | PSG | 1080p / 25 | m01-m03, m14, m15 (Dembele penalty, celebration, replay, reactions) |
| Xd_qKvnCJso Strasbourg v PSG 1-3 (Ligue 1, W7) | Ligue 1 McDonald's | 1080p / 25 | m09-m12 (Dembele penalty and celebration, 17 Oct 2026) |
| GiK8cwvu9BE Man City 2-4 PSG highlights | Man City | 2160p / 25 (VP9, 16 Mbps) | m13 (Dembele goal, 4K) |
Highlight packages of 95-136 s were small enough to take in full (Roma, PSG) or in 14-26 s windows (Strasbourg, City). No whole match was downloaded.
Rejected: ~40 other hits (AI/Lego/cartoon/PES gameplay, tactics channels, re-uploads with ads, reaction videos).

## What was found (each moment was looked at frame by frame via contact sheets)
- Dembele penalty v Roma: live wide (m01), close/celebration with name+number (m02), replay with run-up, strike, keeper dive, ball in net (m03, best). Strike frame ~63.04 s of the PSG source.
- Dembele on the pitch at 59' (face, beside the carded Roma defender, m05) - confirms the "came on" beat.
- Malen penalty after VAR: VAR review screens + referee (m07), Malen close-up, behind-goal cam, side replay with Dembele #10 watching (m08).
- Dembele archive: 4K goal at Man City (m13), Strasbourg penalty with name+number (m09/m10), celebration with Doue (m11), PSG bench (m12).
- Reactions after the 2-2: Hakimi (m14), PSG players heads down (m15).

## What is missing / not verified (GAPS)
1. The foul on Hakimi that produced the penalty is not in either official highlight reel (the reels jump from the 59' attack straight to the spot). Do not caption m04 as "Hakimi fouled".
2. "Dembele solo chance saved by Svilar": m04 shows a PSG ball carrier alone against the keeper in yellow at 59:00-59:05 and a foul/yellow card after it, with Dembele next to the booked player at 59:14 (m05). The carrier is too small to identify, and no frame shows a save by name. Treat as probable, unverified.
3. No footage of Dembele entering as substitute, no tunnel/entrance, no Luis Enrique press-conference cutaway. m12 shows the PSG bench; the man who looks like Luis Enrique is not verified.
4. Hakimi in m14 is identified by face only; ZAIRE-EMERY is readable on a shirt (m14, 1.0-1.36 s). Malen (m08) = Roma #14, bald; no name printed.
5. Resolution: Roma/PSG/Ligue 1 clips are 1080p25 only (YouTube offers nothing higher); only the City clip is 2160p. Frame rate is 25 fps everywhere.
6. Match-clock graphics in the feeds do not match the "62'" in the brief (penalty shows as 61:24-61:31 on the PSG feed). Use the brief's minute or leave the clock out.
7. Different matches: m09-m13 are Oct 2026 (Strasbourg, Man City). Label them with a dated lower-third ("Oct 2026"), not as the Roma game.

## Burned-in graphics (for the editor)
Roma feed: "Presented by EUROBET.live" watermark top-right (x 0.80-0.95, y 0.02-0.09) on every Roma clip plus the UCL scorebug top-left: a centre 9:16 crop removes the watermark unless the subject is at the far right.
PSG feed: small PSG crest top-right and scorebug top-left (m03 has only the crest). Ligue 1: small scorebug top-left. City 4K clip: none.

## Rights note
All footage is uncleared third-party broadcast material (UEFA/club/league feeds, Eurobet sponsor mark). Only the YouTube channel owners published it; no licence for re-use was obtained. Expect Content ID claims on Shorts. Keep clips short, transformative, credit the channels in provenance, and replace with licensed material if the channel is monetised.

## Cut method
Ranges were chosen on scene cuts (ffmpeg scene scores + contact sheets), re-encoded frame-accurately (libx264 CRF 10, yuv420p, no audio). subject_hint boxes come from Apple Vision person boxes (tools/peek.py) and visual estimates; they are normalised top-left x,y,w,h in the source frame.
