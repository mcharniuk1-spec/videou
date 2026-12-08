# p03 footage notes (Yamal / Barcelona v Man City story)

Hunter run 2026-12-06 (task dated 2026-12-05). Score: 7/10. Verdict: ok.

## Sources (all official channels, 1920x1080, best available; YouTube offers no 1440p/2160p for these uploads)
| key | video | channel | fps | note |
|---|---|---|---|---|
| atm_laliga | https://www.youtube.com/watch?v=PdN0apYhzys "FC BARCELONA 2 - 1 ATLETICO DE MADRID, RESUMEN LALIGA EA SPORTS" (2026-12-02) | LALIGA | 50 | live graphics (lower-thirds, score bug) |
| atm_fcb | https://www.youtube.com/watch?v=lajmOdxotDQ (2026-12-02) | FC Barcelona | 25 | no lower-thirds, small score bug only, extra close angles |
| dep_laliga | https://www.youtube.com/watch?v=vs2MdiqjJkM "RC DEPORTIVO 1 - 5 FC BARCELONA, RESUMEN LALIGA EA SPORTS" (2026-11-29) | LALIGA | 50 | live graphics |
| dep_fcb | https://www.youtube.com/watch?v=Oc5YPaVODYU (2026-11-29) | FC Barcelona | 25 | no lower-thirds |
Also downloaded (not cut): Atletico de Madrid official cut Y95EIe-hl-4 (dl/atm_atleti.mp4). Full highlight reels (about 3 min each) were downloaded as locator sources in `dl/`; only short windows were cut to `raw/`.
ASR (faster-whisper) was started but killed: the machine was busy and the lower-third graphics plus contact sheets located every moment without it.

## Raw moments (`raw/mNN.mp4`, re-encoded x264 CRF 10, original resolution/fps, no audio; 49.3 s total in/out ranges, 28.3 s of Yamal footage)
- m01 (q5, 50 fps) Yamal run past Koke and others, fouled for the penalty (~26-27'). t_event foul 4.1 s. BEST for slow-mo and tracking.
- m02 (q4, 25 fps) same foul, FCB side-on angle, foul 2.2 s.
- m03 (q4, 25 fps) Yamal goal 51' replay angle, close low shot then finish; ball in net 5.5 s.
- m04 (q2, 50 fps) Yamal goal live wide tracking camera; strike 3.2 s, goal 4.0 s. Small subject.
- m05 (q4) Yamal celebrates opener at Deportivo, back of shirt LAMINE YAMAL 10.
- m06 (q2) wide of the Deportivo opener build-up (celebration ~4.5-5.0 s, not frame-verified).
- m07 (q4, 50 fps) Yamal dribbling on the right touchline before Raphinha's 50' goal; use in=1.0 s.
- m08 (q2) wide, Raphinha 50' goal.
- m09 (q4) Yamal close-ups, hand on head, leaving the pitch (substitution) - see caution.
- m10 (q3) Camp Nou tunnel walk-out. m11 (q3) Raphinha captain walks on. m12 (q4) Raphinha close-up applauding.
Everything was checked by contact sheets (frames looked at) and Apple Vision person boxes (`tools/peek.py`) for the hero bboxes. Bboxes are normalized to the SOURCE 16:9 frame, top-left origin; see moments.json.

## What matches the story and what does not
Verified on screen: Yamal's run and fall for the penalty (clock 25:42-25:48, 0-0); Yamal credited with the goal at MIN. 51' (LaLiga lower-third, clock 50:5x, BAR 2 ATM 0); Yamal celebrating Deportivo opener (DEP 0 BAR 1, 01:30); Yamal running before the 50' Raphinha goal (clock 49:36, DEP 1 BAR 2).

Discrepancies to respect in the script:
1. The goal at 51' is a low finish through a scramble beside the keeper in both angles (m03, m04). We could NOT see a "left-foot curler into the far corner" or a cut inside Grimaldo. Do not narrate it as a curler unless another source shows it. LaLiga labels it 51', the researcher said ~50'.
2. The researcher's "Yamal cross for Raphinha header at 50'" is not visible as a cross: m07 shows only the run; m08 is wide and shows the ball in the net. Safe wording: "Yamal set up Raphinha" without showing a cross, or use m07 only.
3. The Deportivo opener (2'): the scorer and the Olmo deflection are not visible in the footage we have (wide only). Use m05 celebration (clock 01:30 BAR 1).
4. m09: Yamal was substituted (graphic "SALE LAMINE / ENTRA ADEYEMI" in the FCB cut); minute and reason unverified. Do not use under "fit/unhurt" claims.
5. The FCB goal clip (m03) shows BAR 2 on the clock overlay, so it is a replay.

## Missing
- Yamal's own "Man City" or UCL archive moments (no season UCL clips were pulled; search was limited to the two matches named). No tunnel clip with Yamal himself. No press-conference cutaways. No 4K and no 60 fps source exists on these uploads.
- A clean close-up of the strike itself (foot hitting the ball) for a punch-in; m04 has the strike only in a wide.
- Hero close-ups of Pedri/Olmo for the opener.

## Graphics in sources
All clips carry a small LaLiga score bug top-left and LaLiga logo plus club crest top-right (FCB cuts) and a #hashtag watermark bottom-right. LaLiga cuts add a lower-third bottom-left (m04, m07, m08). A centre 9:16 crop (about x 0.34-0.66) removes the corner bugs; lower-thirds sit on the left edge and are cropped out too when the subject is in the centre.

## Rights
Uncleared third-party broadcast footage (LaLiga / FC Barcelona official YouTube uploads); needs clearance or a counsel decision before publication. No licence is held or claimed.

## Addendum 2026-12-06 (script lane p03): moments m13-m15, m17 added
Cut from the FC Barcelona reel `dl/atm_fcb.mp4` (same source as m02/m03/m09-m11) because the script needed the substitution and the post-foul close shot: m13 (src 114.0-120.0, Yamal substituted, clock 61:38-61:43, graphic SALE LAMINE / ENTRA ADEYEMI), m14 (27.9-29.62, Yamal seated after the run, clock 25:13), m15 (89.8-94.0, Yamal jogging as the score flips to 2-0), m17 (2.0-4.2, referee with match ball, Camp Nou). All frame-checked (peek PNGs in `peek/`). Backup of the previous list: `moments.json.bak_script_lane`.

Addendum 2 (script lane): m16 (162.3-163.5, Raphinha with armband close-up, clock 81:1x, no name caption), m18 (43.2-47.6, Raphinha penalty, shirt RAPHINHA 11 legible, score bug already 1-0 at 27:33), m19 (177.0-182.6, squad huddle with KOUNDE 200 shirt, atmosphere only). All from the FC Barcelona reel `dl/atm_fcb.mp4`, frame-checked. Backup: `moments.json.bak_script_lane2`.
