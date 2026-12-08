# p02 footage notes - Salah / Trabzonspor (hunter lane), 2026-12-06

Verdict: OK. Score 8/10. 16 moments, about 102 s usable, 10 of them clearly feature Salah. All 1080p (max available for these uploads, 1920x1080), 25 fps (beIN, Liverpool-Brugge) or 50 fps (Liverpool-Sunderland). No 1440p/2160p stream exists for any of them (checked with yt-dlp -F: 1080p AVC is the top).

## Sources (all official broadcaster / club channels, downloaded as video-only format 137 or 299, then re-cut CRF 10, no audio)
- beIN SPORTS Turkiye (Super Lig rights holder): ROGrIc015To (hat-trick, 2026-09-19), 0XlMUgJc-ao (Muci goal from Salah assist, 2026-11-30), sK6wKmGCRLE (Goztepe highlights, 2026-11-30), 9eNepSg6YO8 (goal v Besiktas, 2026-10-19), -xOTEPSYDFg (first Trabzonspor goal v Basaksehir, 2026-08-23).
- Liverpool FC official: VKA8pnZ0Mic (Liverpool 2-1 Sunderland, 2026-12-03, 50 fps), p2GSrlfy3X4 (Club Brugge 0-3 Liverpool, 2026-11-26).
- Full source files are kept in work/p02/scratch/dl/ (about 490 MB) if the editor wants a different in/out. Contact sheets that were viewed are in work/p02/scratch/cs/.

## Moment map (what each shows, what it is good for)
Hero player, strong:
- m01 hat-trick goal 3: close tracking cam run, round defender 42 and keeper, ball in net (5/5). Shirt back reads 10 / SALAH. Best for track-and-blur plus slow-mo on the strike at 7.0 s.
- m03 goal 2 replay: medium shot, rounds sliding keeper, rolls in (5/5). Strike ~3.3 s.
- m08 Besiktas goal: two angles (strike 1.1 s, replay finish 8.2 s) (5/5).
- m09 ear-cup / arms-wide celebration, face sharp (5/5). Best reaction close-up.
- m11 arms-wide celebration (5/5).
- m02 shirt-off celebration, crowd (4/5). m04 sujood then points to sky (4/5). m07 post-match smile with full-time scoreboard GOZTEPE 0-1 TRABZONSPOR Muci 47' (4/5). m12 fan banner "Ya Allah Bismillah Mohammed Salah!" (4/5, atmosphere).
Weaker:
- m05 goal 1 (wide for 3 s, then close celebration), m16 long solo-run replay with big beIN "Mohamed Salah Nm" tracking graphic (burned-in), m10 first goal scramble (messy), m06 Goztepe cross/goal (wide only).
Counter-cut (club he left): m13 Wirtz celebration (Sunderland, 50 fps), m14 Isak goal and celebration (Brugge), m15 Liverpool celebration (scorer not confirmed).

## Verification (what was actually looked at)
- Contact sheets at 1-4 s steps for every source, then 0.5 s steps around each goal, all opened with the image reader. Output cuts were re-checked as 6-frame strips per moment.
- Player identity: shirt back "10 / SALAH" visible (m01); number 10 on back/sleeve (m03, m04, m08, m10); bearded face matches in the celebrations (m02, m09, m11); beIN's own on-screen "Mohamed Salah" tracking label (m16). Match identity: kit colours, beIN titles/dates, full-time scorebug in m07.
- Subject boxes (peek.py, Apple Vision, 0-1 normalized in the SOURCE 1920x1080 frame, top-left origin) checked visually for m01, m02, m03, m09; m10, m13, m14 are visual estimates, labelled as such in moments.json.

## Not verified / gaps (be honest)
- m06 (Salah cross for Muci, 47'): the crosser is confirmed only by beIN commentary (faster-whisper, Turkish, 'Muhammed Sala ... iceri gonderdi. Sut gol.') and the clip title. The camera is wide (players ~25 px tall); no close replay exists in the beIN clips I found. Do not put a tracking blur on it. The m07 scorebug does prove the match and the 1-0 Muci 47'.
- Goal minutes (4', 44', 80') are not shown on screen in the beIN clips; the order is inferred from the highlight sequence. m03 may be the replay of the 44' goal rather than a separate goal; m05/m16 are the 4' goal (m16 is the beIN solo-run replay that ends in the same celebration).
- m10: first Trabzonspor goal is a scramble followed by a referee review; the goal is attributed by the beIN title and the celebration (m11, m04). Treat as "first goal" only together with those.
- Wirtz chip (9') is visible only in a wide shot; only the celebration (m13) is usable. m15 scorer unconfirmed. Isak 13' goal not isolated; m14 is the second Isak goal by order in the highlights.
- Not found: tunnel/entrance, press-conference footage, Salah in Liverpool kit archive (not searched: story is about Trabzonspor), Trabzonspor v Corum (6 Dec, not yet played at search time).
- Audio: none kept (clips are silent). Commentary exists only in the beIN sources; only used for ASR check.

## Editor tips
- 25 fps sources: for 30 fps timelines use frame blending or hold; slow-mo on the strike is best on m01 (7.0 s) and m03 (3.3 s). m13 is 50 fps.
- m07 after 2.5 s has the beIN scorebug in the lower third; use 0.9-2.4 s for a clean frame or accept the scorebug as the "result" proof.
- m16 carries large third-party graphics; prefer m05 for the 4' goal.
- Small beIN logo (top-right of 1080p frame, about 140x30 px) sits inside the 9:16 centre crop only if the crop is wide; with a centre crop of x 0.30-0.70 it is outside. Liverpool crest is top-right as well.

## Rights
Uncleared third-party broadcast footage (beIN SPORTS Turkiye, Liverpool FC). No licence held; needs clearance or a counsel decision. Record each source in provenance.json with rights: "uncleared - third-party broadcast footage; needs clearance or counsel decision". Nothing was published; no accounts were used; yt-dlp ran without cookies.
