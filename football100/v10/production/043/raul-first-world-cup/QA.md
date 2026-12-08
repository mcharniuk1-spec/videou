# 043 release QA

**Verified local release master** `043-raul-first-world-cup.mp4`.

**Title** RAÚL JIMÉNEZ’S FIRST WORLD CUP GOAL WAS FOR HIS DAD.

**Final SHA-256** `623b2e60c90be1683a1f347ececfbddeb3130cefffd423b2b1f4076022fbc40e`.

**Event key** `2026-06-11-raul-jimenez-first-world-cup-goal-south-africa`. Event key SHA-256 `b7b6c6ef140b067940b91521fd4820ed405116be67b35112b24d355457af4154`.

- Master decoded from start to finish with `ffmpeg -v error -xerror`. H.264 1080×1920, CFR 24 fps, 697 frames, 29.041667 s. AAC stereo at 44.1 kHz. Measured −14.5 LUFS and −1.5 dBTP.
- Canonical moving range `[0,697)`. Eligible full-frame original Mexican federation cameras retain their whole picture in all 697 frames. Validated every frame against the corresponding source window. Of 678 within-shot adjacent steps measured outside the caption, context and graphic apertures, 652 (96.16519%) visibly changed above the verification threshold. Cuts and quieter adjacent frames remain part of continuously playing original camera shots. No repeated camera windows. No still-only frames.
- Original illustrated ball layered over the real stadium at `[345,370)`, 25 of 697 frames (3.5868%). The other 672 (96.4132%) contain no generated pixels. Generated cel files, individual props and full transparent atlas are included.
- Visual review covered both shirt number transitions, the exact stadium sightlines, the live Fan Fest cameras and the closing athlete shot. The final accepted interview windows exclude third-party picture inserts. The isolated Fan Fest text marks the correct place of the fan reaction. No screens with match video, borrowed camera angles, broadcast graphics, borrowed music or copyrighted commentary are used. The result and the gesture are narrated while the camera shows reactions and Raúl’s interview.
- FIFA match report corroborates attendance of 80,824, date, two-nil, the 67th-minute goal and Alvarado assist. Concacaf corroborates age 35, first start, first World Cup goal and the far-post header. The FMF post-match account verifies fourth World Cup, the request to Alvarado for a far-post cross and dedication to his late father and family. The film paraphrases his earlier remarks, and the original audio was removed.
- `043-en-GB.srt` has 31 uppercase one-to-three-word cues. Minimum duration 320 ms. The final cue ends at 27.673 s. Suggested in-video cover `28.541667 s`, clear original portrait. Standalone JPGs at 1080×1920 and 2160×3840 use an authentic Raúl frame with team crest and original opener stadium background. All source frames carry attribution in `metadata.txt`.
- Scoped metadata dedupe found no same-event entry across 104 current release slots, 100 legacy stories, 50 public channel metadata rows and the two publication ledgers with 10 entries each at check. Existing Mexico team stories use two different event dates and narratives.
- [Per-frame checks](qa/verification.json), [normalised coverage](motion-coverage.json), [source timing](edl.json), [cover frame](qa/thumbnail.jpg), [source and rights ledger](SOURCES.md), [title and description](metadata.txt).
