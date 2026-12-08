# t03 footage notes - Bruno Fernandes / Ornstein "very good chance he goes in 2027"

Footage hunter output, 2026-12-05. Raw cuts: `raw/m01.mp4` ... `raw/m13.mp4` (x264 CRF 10, original 1920x1080, original fps, no audio). Index: `moments.json`. Full source downloads (with info.json) are in `cand/`, contact sheets in `sheets/`.

## What was found (all looked at frame by frame)
All sources are official club/league/broadcaster uploads, best available format is 1080p (no 1440p/2160p exists on these uploads; checked with yt-dlp -F). Ipswich reel is 1080p50, the rest 1080p25 (Sky interview 1080p23.976).

| id | moment | source | event time in file | quality |
|---|---|---|---|---|
| m01 | Goal vs Ipswich, first-half equaliser (0-1 to 1-1) + kneel-slide celebration | Man Utd "A Bruno Hat-Trick!" 2026-08-30 | goal ~9.8 s, celebration 10-13 | 4 |
| m02 | Fernandes run + close-up strike (NOT a goal, score stays 1-1) | same | strike 3.2 s | 5 |
| m03 | Penalty goal (3-1): ref points, wide pen, celebration close-ups | same | strike 3.0 s | 4 |
| m04 | Long-range goal (4-1): wide, then run-to-corner close-up | same | shot 2.6 s | 4 |
| m05 | Penalty v Sporting (1-1) | Man Utd "Sporting 2-2 Man Utd" (UCL) 2026-11-26 upload | strike 3.4 s | 3 |
| m06 | Long-range goal v Sporting (1-2): close strike + goal-side keeper view | same | strike 3.7 s | 5 |
| m07 | Penalty v Aston Villa (1-2) + Fernandes grabs ball from net | Man Utd "Man Utd 4-4 Aston Villa" 2026-11-08 | strike 3.0 s | 3 |
| m08 | Goal that gave Fernandes the record 21st assist (Dorgu) + hug | Man Utd "Make That Twenty One" 2026-05-24 | goal ~7.0 s | 3 |
| m09 | Captain close-up by touchline photographers + framed shirt presentation | Premier League "Season Of Bruno Fernandes" 2026-05-26 | n/a | 4 |
| m10 | Serious close-up, slow-zoom B-roll | same | n/a | 5 |
| m11 | Hands-on-head reaction (match at 4-1) | Ipswich reel | n/a | 4 |
| m12 | Full-time shot, caption "Fernandes(pen 48), Fernandes(50)" | Sporting reel | n/a | 3 (burned-in graphic) |
| m13 | Post-match Sky interview cutaway, muted | Sky Sports PL 2026-05-25 | n/a | 3 |

Usable footage after in/out trims: about 70 s (13 clips). 8 clips (m01-m08) are the exact goals/assist; 5 are personality B-roll.

## Facts the footage CORRECTS (editor must use these, not the researcher text)
All verified from the persistent on-screen scorebug (I read it every second of the Ipswich, Villa and Sporting reels) and from the full-time captions.
1. **Ipswich 5-2, 30 Aug.** Bruno goals visible: the equaliser (0-1 to 1-1), a penalty (2-1 to 3-1) and a long shot (3-1 to 4-1). Official title says hat-trick. The 1-1 / 3-1 / 4-1 order fits the researcher's 40' / 61' / 68', but the reels carry no match clock, so the **minutes are not verified by the footage**.
2. **The researcher's "Greaves own goal 56'" is not supported.** Score goes 2-1 (a goal celebrated by a United defender at src 46-48; name not readable on screen, a third-party reel title says Maguire) straight to 3-1 (Fernandes penalty). No own goal appears between them. Do not mention an own goal. The 5th goal (5-1, src ~104) shows a bald, bearded United player making an ear gesture; the on-screen name is not readable, so name no scorer for it.
3. **The "break-away goal" is a counter-attack equaliser, not obviously a break-away by Bruno from his own half.** The finishing shot is a wide high camera, so the scorer is identified by the celebration only.
4. **Aston Villa 4-4: Fernandes scored a PENALTY in the 16th minute** (caption "Fernandes(pen 16), Tielemans(44), Zirkzee(90+2), Dorgu(90+6)"). United were 0-2 down, it made it 1-2. It was NOT a goal "before half-time". Tielemans made it 2-2 at 44'. The reel was uploaded 2026-11-08; the matchday date is not shown.
5. **Sporting 2-2 (Champions League):** caption confirms "Fernandes(pen 48), Fernandes(50)". Score path 1-0 Sporting, then 1-1 (pen), 1-2 (long shot), 2-2 (Sporting). A later United goal (2-3) was reviewed and disallowed. Upload date 2026-11-26 UTC, consistent with the 25 Nov match; the date is not on screen.
6. **m02 is not a goal.** It is the best close-up strike but the scoreboard stays 1-1. Do not describe it as a goal in narration.
7. **Record 21st assist (24 May, Brighton 0-3 Man Utd):** the official reel title "Make That Twenty One" and the Dorgu celebration with Fernandes confirm it, but the delivery is in a wide shot. Use celebration + a stat card, do not claim to show the pass.
8. **Manager name.** The touchline coach in the Sporting reel (m05, first 0.9 s) and in the Villa reel has no on-screen name. The Villa-reel figure wears a poppy armband and I could not match it to the researcher's "Pochettino". Do not put a name caption on any coach clip.

## What is missing
- No close-up footage of the 21st-assist pass itself, and no clock-bearing footage that proves the 40'/61'/68' minutes. The extended highlights (e.g. Man Utd "This Is Old Trafford!", 11 min) might carry minute captions; not downloaded.
- No Ornstein / The Athletic FC podcast visuals, no Saudi/European club footage. Use cards/graphics for those.
- No tunnel/entrance clips found in the checked reels. No stable 2160p/1440p source exists on these uploads.
- No audio kept (not needed). ASR was not run: the official reels are music-only, and the scorebug plus captions located every event, so no commentary exists to align to.

## Framing / quality notes for the editor
- Sources are 16:9 1080p. A 9:16 crop is 607x1080 and must be upscaled about 1.78x to 1080x1920. Close-ups (m02, m03 celebration, m04, m06 close part, m09, m10, m11, m13) hold up. Wide shots (m01 build-up, m03 penalty, m05, m07, m08 build-up) have 20-40 px players: do not crop them tight; use a fit-width frame with a blurred copy behind, or a short push-in only.
- Best tracking/blur/punch-in candidates: m02 (strike 3.2 s), m06 (strike 3.7 s, then goal-side view 4.5-7 s), m04 close celebration (4.5-6.5 s), m03 celebration (4-8.5 s).
- Burned-in graphics: every match reel has a scorebug at top-left (about x 0.05-0.13, y 0.07-0.17 of the frame) and a small Man United badge at top-right (x 0.89-0.96, y 0.03-0.11). Both fall outside a centred 9:16 crop of the subject in most close-ups but not in wide shots; check each crop. The PL season reel shows only a small PL logo, except a red "Best of Bruno Fernandes" lower-third at src 0-5.5 s (not used).
- Frame rate: m01-m04 and m11 are 50 fps (can be slowed 2x to 25 fps smoothly); the rest are 25 fps. Prepped clips must be conformed to 30 fps by the editor.

## Rights note
All footage is **uncleared third-party broadcast footage** from Manchester United, Premier League and Sky Sports YouTube channels. We hold no licence. Every clip is recorded in `moments.json` with `rights: "uncleared - third-party broadcast footage; needs clearance or counsel decision"`. Nothing was published or posted.

## Score
Footage strength 8/10: four exact goals plus a Champions League brace, a Villa penalty, the record-assist goal and clean close-ups of the player; minus 2 for wide-only finishing shots in the Ipswich goals, no 4K, and no close footage of the assist pass.
