# 025 Inter derby second star release QA

Frozen title **INTER WON THEIR SECOND STAR IN AC MILAN’S HOME DERBY**.

Canonical event `2024-04-22-inter-milan-derby-second-star`. Event-key SHA-256 `fb0a006d22269fbd2e13a2a65cbb0213917bf2eae7401175f44f6550a41ec1ba`. Master SHA-256 `1eac5bc09cd971d04e4f5fb6d161436df3b6a728352f979ddfd90c07ac00191b`.

## Production checks

- `025-inter-derby-second-star.mp4` is 28.833333 seconds, 692 frames, 1080 × 1920, CFR 24 fps H.264 and 44.1 kHz stereo AAC. Full FFmpeg `-xerror` decode passed. Measured −14.5 LUFS integrated and −1.5 dBTP.
- 21 non-overlapping native camera windows. All 692 encoded picture patches matched the corresponding source camera. 659 of the 671 within-shot frame pairs cleared the visible-delta threshold. Four central-patch near-duplicates were also conservatively excluded from the canonical real-motion frame count.
- The canonical checker reports **625/692, 90.3179% authentic moving footage** and **26/692, 3.7572% generated pixels**. Counts exclude 37 frames carrying two genuine portrait insets (5.3468%), all 26 original illustration frames and the four low-motion source frames. The native camera remains visible throughout those portrait and art overlays. All 26 exported alpha cels have distinct digests, including athlete body movement and football motion.
- `025-en-GB.srt` has 30 timed uppercase cues, one to three words per cue, a minimum duration of 360 ms and no overlaps. Narration was transcribed for alignment and spot-read against the script. It uses standard British English pronunciation approximations of the players’ names. Both original archive pictures include date labels. An original local beat and football whistle/contact accents support the payoff. The licensed camera’s original audio is wholly excluded.
- Visual readback of the opening location, original top-left source mark on the wide Piazzale Lotto shot, flags, fans, bus, illustrative inset and last score frame passed. The source faces on the bus are too distant for individual names. Both named scorers who receive visual emphasis are independently identified in their genuine archive photos.
- The 1080 × 1920 and 2160 × 3840 cover JPEGs have the original Thuram and Acerbi photographs, contextual archive dates, score, two stars and About Football logo. Frame-selection alternatives are **0.417s** for the opening face/hook and **28.333s** for the clean moving crowd and result.

## Editorial, attribution and duplication

- Official match centre and report confirm the scorer sequence and first-ever derby scudetto. The second star came from title No. 20. The independent camera shows the April 28 bus and crowd in public streets. The game was on April 22. Inter’s report supports the seven-hour journey to the Duomo. The edit gives both dates, covers the public street part of the procession and sources the goals as match facts.
- Screen behaviour, actor identification and individual reuse are documented in `SOURCES.md`. One native independent CC BY 3.0 camera provides all moving background. Each picture is separately CC BY-SA 4.0, photographer credited and changes listed. The club’s official audience proof is reference only.
- Deduplication covered the 104-row current programme, 100 legacy stories, V9 plan/beats/story, public channel snapshot, V9/V10 publication records, old YouTube metadata and current newsroom slates. Searches for the canonical key, camera ID, title and goalscorer combination produced zero matches. The old Kaká Hall of Fame video also mentions a Milan derby, but its story is a 3–1 Milan win and a different event. Slot 137 follows PSG’s European final in 2025, while 071 and 113 cover Napoli titles. The old 025 Ravenna proof and all of its files were preserved.

`qa/verification.json` contains the frame-level readback, caption/cover checks, envelope measurements and digests. Canonical `motion-coverage.json` was checked using `../../check_motion_coverage.py`. `edl.json` shows actual source windows and overlay frame bounds. No Studio or publication edits in this lane.
