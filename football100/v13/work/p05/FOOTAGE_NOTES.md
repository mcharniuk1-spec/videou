# p05 footage notes - Vinicius Junior is back (PSV 5-1, Real Sociedad 0-4)

Hunter run 2026-12-06 (task dated 2026-12-05). All clips are silent re-encodes (x264 CRF 10, original resolution/fps) of short windows (<= 33 s each) cut from official channels. Every clip was looked at as contact sheets; subject boxes come from tools/peek.py or the peek grid (see moments.json `how_identified`).

## Verdict: ok (score 7/10)
Four-plus distinct verified hero moments, three clear goal actions with a frame-checked strike (m01 PSV 87', m06/m08 Sociedad 76', m09 Aug goal), about 47 s of usable Vinicius footage plus 19 s of Mourinho.

## Moments
| id | what | source | fps | quality | strike t (s in file) |
|---|---|---|---|---|---|
| m01 | Vini 87' goal v PSV, close tracking shot (hero) | Real Madrid highlights 24 Nov | 30 | 5 | 4.17 (+-0.04) |
| m02 | build-up wide v PSV | same | 30 | 2 | - |
| m03 | PSV goal, low side angle (strike blocked by linesman flag) | RM extended cut | 25 | 3 | ~1.9 approx |
| m04 | PSV goal reaction + caption VINI JR. MIN.87 5-1 | RM extended cut | 25 | 3 | - |
| m05 | Post-match smile, trophy, Mbappe hug (clean) | RM extended cut | 25 | 5 | - |
| m06 | Sociedad 76' counter, clean RM cut | Real Madrid highlights 2 Dec | 25 | 4 | 4.25 (+-0.08) |
| m07 | Sociedad build-up wide | same | 25 | 2 | - |
| m08 | Same goal, LaLiga 50 fps (slow-mo), lower-third burned in | LALIGA highlights 2 Dec | 50 | 4 | 4.0 (+-0.04) |
| m09 | Last goal before drought, Aug 26 v Sociedad (rebound finish) | Real Madrid highlights 26 Aug | 25 | 4 | ~4.8 (+-0.2) |
| m10 | Celebration Aug 26: Bellingham hug, close-up smile, point to sky | same | 25 | 5 | - |
| m11 | 2019 first UCL goal (backstory, dated) | UEFA compilation | 25 | 3 | ~4.8 approx, not frame-verified |
| m12 | Vini 34th UCL goal celebration (dark away kit) | UEFA compilation | 25 | 4 | - |
| m13 | Mourinho press-conference cutaway, 19 s, sound-less | Sky Sports News | 25 | 3 | - |

Files: <VIDEO_OPS>/research/football100/v13/work/p05/raw/mNN.mp4 ; metadata: .../p05/moments.json. Downloaded source windows and scouting contact sheets stay in .../p05/scratch/.

## Story mapping (picture must match words)
- "11 games without a goal / 90 days" -> m09 (last goal, 26 Aug, with scorebug) then m13 or m07 as drought texture. Do not show a goal clip under "no goals".
- "87th minute v PSV" -> m01 (punch-in/slow-mo on 4.17 s) then m04/m03 and m05 reaction.
- "then Real Sociedad" -> m06 (strike 4.25 s) or m08 for slow-mo (strike 4.0 s at 50 fps).
- Backstory/"35th UCL goal level with Puskas" -> m11 (2019 first goal, dated lower-third added by the editor) and m12.
- "Mourinho's Real Madrid need him" -> m13 only with a neutral sentence (he is shown at the PSV press conference; no quote matching).

## Missing / honest gaps
- No footage found of Vinicius' denied one-on-one earlier in the PSV game (checked Real Madrid short + extended cuts and PSV TV highlights, 2:05). Not in any official highlight reel found; the editor must change the sentence or skip it.
- No Mourinho touchline/tunnel footage; only the press-room cutaway (m13).
- No frame-confirmed Vinicius arrival/tunnel shot: the Real Madrid extended cut has "Arrival" tunnel shots (about 0:30-0:33), a candidate player looks like Vinicius but could not be identified without a caption, so it was dropped.
- A tattooed player praying after the Sociedad goal appears in the LaLiga cut (about 3:00-3:06) - NOT identified as Vinicius (could be a teammate); not used.
- Arda Guler free kick (71') exists in both Sociedad highlight videos (Real Madrid 0:55-1:16; LaLiga about 1:35-1:55) but was not cut; fetch if the story needs it.
- No 1440p/2160p stream exists on any of these uploads: all are 1080p (25 or 30 fps; LaLiga cut 50 fps). A 9:16 crop is 608x1080, so it is upscaled about 1.8x to 1080x1920; punch-ins of more than ~1.3x will look soft. m03 and m11 (small subject) are weakest.
- Real Madrid/UEFA/LaLiga cuts carry a small crest or UEFA.tv/LaLiga logo in a corner; m06/m07/m09/m10 carry a small scorebug top-left; m08 has a LaLiga lower-third bottom-left; m04 a small caption bottom-left. These sit outside a Vini-centred crop in most frames but check.
- yt-dlp warned that the YouTube n-challenge solver failed under Node 22, but 1080p progressive-DASH formats still downloaded fine.

## Fact cross-check from sources (not from the researcher brief)
- RM chapter list: "5-1 Vini Jr." at 1:01; PSV match 24 Nov 2026 (video dated 2026-11-24). Extended cut caption: VINI JR. MIN.87 5-1.
- LaLiga lower-third and scorebug: Vinicius, MIN.77 in the Sociedad game (scorebug read 76:46 at the counter), 0-4 final; 2 Dec 2026. The brief says 76'; the broadcast shows 77' on the graphic - use "76th/77th" cautiously or just "late in the game".
- Aug 26 game: scorebug RMA 3-1 RSO at 67:56, i.e. the brief's 68'. Real Madrid's own description says Vinicius finished after Bellingham's play (rebound).
- UEFA compilation (published 2026-06-19) counts 34 CL goals before the PSV goal, consistent with "35th".

## Rights
Uncleared third-party broadcast footage (Real Madrid TV, LaLiga, UEFA, Sky Sports News). No licence held. Needs clearance or a counsel decision before publication; record every source in provenance.json (`rights: "uncleared - third-party broadcast footage; needs clearance or counsel decision"`). Nothing was published or posted.
