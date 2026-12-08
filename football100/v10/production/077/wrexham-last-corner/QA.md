# 077 Wrexham release QA

**Verified local release master** `077-wrexham-last-corner.mp4`.

**Title** WREXHAM LOST A 3–1 LEAD. THEN CAME THE 96TH MINUTE.

**Master SHA-256** `5cc671fa64f9cfe43c91f5e167ddb589b5c94549e886b98250baadcabfb4ba92`.

**Event key** `2023-02-18-aldershot-wrexham-dalby-96th-minute-winner`. Event key SHA-256 `b142064520122a512ad34919e5e0e94f314ad57e80613043f3c8338ebd360001`.

- Master decoded from start to finish with `ffmpeg -v error -xerror`. H.264 1080×1920, CFR 24 fps, 676 frames, 28.166667 s. AAC stereo at 44.1 kHz. Measured −14.5 LUFS and −1.5 dBTP.
- Canonical authenticated camera range `[0,676)`. All frames retain a 1080×608 full-width view of the club’s original 16:9 picture including the original scoreboard, club crest and BMW dealer mark. Compared every master frame and both visible attribution regions to its EDL source window. Of 661 within-shot adjacent steps in the source aperture, 657 (99.39486%) exceed the variation threshold. Cuts and quieter adjacent frames remain part of the continuous real camera. No still-only frames or repeated windows.
- The 24 original comic overlay frames `[438,462)` make up 3.5503% of the video. The other 652 frames (96.4497%) have solely live camera picture and ordinary captions. Original camera stays unobscured. The artist made the transparent prop and character pose sheets separately, and the 24 RGBA frames are included individually.
- Full original corner delivery, finish and immediate reaction at source `[580.05,585.841667)` are preserved in one view. 89th-minute own goal, score change and celebration are in separate verified shots. The final clean frame at 27.833333 s comes from the actual Sam Dalby celebration. Factual check covers 3–1 lead, half-time 3–2, Mullin’s first two, 86′ sub, 89′ equaliser and 96′ winner. Different credits for Wrexham’s third goal are documented in `SOURCES.md`.
- The official host publicly lists the exact Shots TV film under Creative Commons Attribution. The club production identifiers align with the host match preview and the league’s 2022–23 rules. The recorded radio audio was replaced completely. Metadata credits the club, source title, URL, CC BY 3.0 and adaptations.
- `077-en-GB.srt` contains 32 uppercase cues, each one to three words. Minimum duration 280 ms. Last cue ends 26.447 s. Standalone covers 1080×1920 and 2160×3840 use genuine exact-match Paul Mullin and Sam Dalby camera frames. Dalby’s live close-up has the source’s motion softness. His identity follows his number 18 and the continuous post-goal camera pan. Cameras and portraits use the same release grant.
- No same-event hits across 104 current release slots, 100 legacy stories, 50 public channel metadata rows and two publication ledgers with 10 entries each at check. This fixture is distinct from the initial Wrexham–Wolves brief and the Wrexham promotion clinchers.
- [Per-frame checks](qa/verification.json), [normalised coverage](motion-coverage.json), [source timing](edl.json), [thumbnail frame](qa/thumbnail.jpg), [source and rights ledger](SOURCES.md), [title and description](metadata.txt).
