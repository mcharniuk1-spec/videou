# t04 footage notes - Olise (v13, hunter lane)

Verdict: OK (score 8/10). 11 raw clips, 85.9 s total, 8 of them verified to feature Olise (m01, m03-m09). Verified by contact sheets and peek.py frames that were looked at.

## Found (all in work/t04/raw/, no audio, x264 CRF10, source res/fps)
| id | what | source | res/fps | key time |
|---|---|---|---|---|
| m01 | Paderborn goal live (wide) + Olise celebration close-up | Bundesliga official, MD12 highlights | 1080p50 | goal t=2.0 |
| m02 | same goal, wide replay | Bundesliga official | 1080p50 | filler only |
| m03 | Olise first-time finish after Karl #36 / Baack #6 (low-angle replay) | ge tv (sportv feed) | 1080p30 | strike t=1.6 |
| m04 | Olise #17 carries and goes 1v1 with keeper (back view, name OLISE) | ge tv | 1080p30 | t=3.9; NOT the goal |
| m05 | Olise points/hugs Karl and #11 | ge tv | 1080p30 | - |
| m06 | Hertha cup goal (2nd min) + arms-out run + finger-to-lips close-up | FC Bayern official | 2160p50 | goal t=3.5 |
| m07 | Hertha goal replay close-up, Olise near-post finish | FC Bayern official | 2160p50 | strike t=3.4 |
| m08 | Olise shush close-up, CL v Bodo/Glimt | FC Bayern official | 2160p50 | - |
| m09 | CL v Bodo/Glimt, Olise shot/goal replay (shooter partly occluded) | FC Bayern official | 2160p50 | t~2.8 |
| m10 | WC third place, Mbappe goal 1-4 (Olise assist context) | FIFA official | 1080p30 | goal t=10.4 |
| m11 | WC third place, Mbappe "historic" goal 3-4 | FIFA official | 1080p30 | goal t=3.4 |

Best material for a 40-58 s Short: m06 + m07 (4K50, official, clean), m08 (4K close-up), m03 (the Paderborn goal itself, strike frame verified), m04 (large subject, good for tracking + background blur), m01 tail (clean Bundesliga celebration).

## Facts the footage changes or confirms (tell the editor / script lane)
- CONFIRMED: Olise scored v Paderborn (11th min). Match clock in the Bundesliga feed is 10:38-10:46 before the goal. Scoring move seen in m03: Karl (#36) wins the ball off Baack (#6) and Olise (#17) finishes first time; keeper (yellow) dives, ball rolls in.
- CORRECTION to the researcher: Olise also PLAYED AND SCORED in the 1 Dec DFB-Pokal 6-1 at Hertha, early (score bug 01:15, FCB 1-0). FC Bayern's own title: "Early Olise goal and Pavlovic hat-trick". So "injured until this week" must not be implied for the cup game; at most "back from injury, scored in consecutive games". Check before writing the line.
- m04 is an Olise chance that ends in a save/missed finish, not a goal; do not caption it as a goal.
- Olise's two World Cup assists to Mbappe (third-place match, FIFA highlights) are only in wide shots; the pass cannot be seen with Olise identifiable. Commentary (ASR) at the first goal: play "into Olise", then Mbappe. For the "7 assists record" beat use a text/stat card; if a picture is needed, m10 as match context only. A fan compilation (MiaSanMoments CBqwpkpQ9uo) has the same wide angles; not used.
- Champions League: m08/m09 come from FC Bayern v Bodo/Glimt (5-0). The YouTube upload date is 2026-09-10; I did not confirm the match date or that it is in the "2026-27 league phase" (the brief's wording). Arsenal-Bayern (FC Bayern 4K video jM_bVGPowhA, uploaded 2026-10-21) exists but I did not look through it for Olise.

## Missing
- Tunnel/entrance, press-conference cutaways (Hainer, Perez): not searched beyond one pass; no clean official clip found.
- Close angle of the goal inside the Bundesliga official feed (it only has wide + a different replay). The only close angle is the ge/sportv replay (m03) with small logos.
- Clean look at the WC assists.

## Rejected sources (checked by looking at frames)
- Dollar VFX uYuW1Cnvwt8 and Antonionne Football MR894GuEPNE: stadium fan phone footage.
- UPires Futebol F8oMz7I9y34: photo slideshow with a logo intro.
- FC 26 / "Sim Mode" game footage (pKl4Z5XXGow, PKgEb3MB8D4): video games, rejected by rule.
- Reaction/compilation channels (SC Football, ScoutNation, MiaSanMoments): not used.

## Practical editing notes
- m03/m04/m05 have burned-in ge + sportv logos and a Bundesliga score bug. A 9:16 crop that keeps x in about 0.30-0.72 drops the bottom-left ge logo and the top-right sportv logo but also loses the score bug; the HUD lane draws its own scorebug anyway.
- m06-m09 are 3840x2160 at 50 fps: a 1080x1920 crop is a ~2.0x downscale of the cropped area, so 2x punch-ins stay sharp. m01/m02 1080p50 and m03-m05 1080p30 will be soft beyond about 1.5x zoom.
- Source files and the 4K sections used are kept in work/t04/scratch/ (src/, sec/, ~700 MB) for re-cuts; delete when the edit is final.

## Rights
Uncleared third-party broadcast footage (Bundesliga/DFL, ge tv/Globo/sportv, FIFA, FC Bayern, DFB-Pokal feed). No licence held. provenance.json must carry rights: "uncleared - third-party broadcast footage; needs clearance or counsel decision". Nothing here may be called licensed.

## What I did not do
No publication, no Studio, no messages, no key files. I did not run subject tracking over a whole clip (only single-frame peek boxes at the times listed). The wide shots (m01 goal, m02, m10, m11) were identified by score bug, clock and commentary, not by seeing Olise's face.

## Round 2 fix, 7 Dec 2026
- m12 (new in t04): Raphinha back close-up (RAPHINHA 11, captain's armband), Deportivo 1-5 Barcelona, FC Barcelona official channel, uploaded 29 Nov 2026 (https://www.youtube.com/watch?v=Oc5YPaVODYU). Copied from v13/work/p03/raw/m12.mp4; no new download. Rights: uncleared.
- clip 13 re-prepped from m12 (0.0-1.7 s, slow-mo 0.6 with VT interpolation, 2.73 s). Old Olise clip 13 kept in the session scratchpad only.
- line 7 shots: clip 12 (Mbappe) 34.20-35.93, clip 11 (Mbappe, in 0.5) 35.93-37.00, clip 13 (Raphinha) 37.00-40.20. Cut frame 1110 = first frame of the 'RAPHINHA IS FOURTH' caption (frame-checked 1107-1111).
