# 132 · Release QA

**Master** `export/132-rooney-200.mp4`. The embedded thumbnail is at **0.35 seconds**. Both standalone JPGs, uppercase SRT, complete description, and SHA-256 manifest are adjacent. Event key `2017-08-21-rooney-200-premier-league-goals-manchester-city`.

## Release checks

- 1080 × 1920, CFR 24 fps, H.264, stereo AAC 44.1 kHz, 28.917 seconds and 694 picture frames. Full master decode and checksum verification.
- 20 distinct nonoverlapping camera windows from three Everton originals, after 10 photographic cover frames. All camera frames are inspected against the expected uncropped source band. `qa/native-panel-motion.json` is the all-window luma motion and picture-match readback. 684/694 = 98.5591% visible authentic moving camera. Original Rooney camera leads 557 frames, exact City matchday 88, and the credited Calvert-Lewin interview 39.
- 22/694 = 3.1700% generated accent while the real Rooney picture keeps moving. The original stitched-ball animation drops in the margin for the 200th-goal beat, outside any source mark, portrait and subtitle. No fabricated replay.
- 27 all-caps subtitle bursts, all one to three words. The speech readback contains the complete 50/150/200 chronology, same 9 December dates and correct names. Matchday venue footage and separately dated club interview footage are visually identified where the 2017 pictures could otherwise be mistaken for old match recordings.
- Native signing camera and club interview preserve Rooney's crest. Exact venue and October Calvert-Lewin context use full camera geometry. Source audio muted throughout. Original rhythm, separate milestone impact accents and stylised kick. -14.59 LUFS integrated and -2.78 dBTP on decoded master.
- Photo cover text remains readable in the actual vertical master. Genuine 2017 Rooney and Calvert-Lewin with club portrait credit, club colours and the correct AboutFootball.uk badge. Dark photographic backdrop comes from Everton's exact Etihad team tunnel scene.
- Original first-party camera, licence, exact source time windows and broadcast exclusions are in `SOURCE-REVIEW.md`, `132-rooney-edl.json` and source audits. Correct official dates, matches, assist and second-player status from Premier League.

## Release metadata

Use `metadata.txt` as the exact title, description and hashtag source, and upload the `.srt` as English (United Kingdom). Read the checksum from `export/SHA256SUMS.txt`. This local package contains no publication record.
