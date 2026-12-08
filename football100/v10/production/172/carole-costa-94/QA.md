# 172 · Release verification

**Complete local production.** 32.208 seconds. Vertical 1080 × 1920 H.264 at constant 24 fps with 44.1 kHz stereo AAC. Full clean audio and video decode. Integrated loudness −14.6 LUFS, true peak −2.7 dBFS.

- 18 actual camera cuts and a ten-frame photo hook. All 763 source frames were compared against the independently decoded camera windows. Mean luminance error 1.7758, maximum 2.1664 on an 8-bit scale. 703 within-shot transitions show measured change above 0.1. The source window remains visible and undisturbed through all 763 matched frames, **98.7063%** of the timeline.
- 28 generated football-accent frames and 14 inset photo frames were counted together as **5.4334%** of the timeline. The penalty cue stays outside the camera window, as does the portrait inset. The 26 timed CAPS cues have increasing, valid ranges and match the narrated match sequence. The visual pass checked the authentic lead portrait, identifying dates, cut timing and accents for 89′, 90+4′, 2–1 and 188.
- Both photo poster files open and match their 1080 × 1920 and 2160 × 3840 delivery sizes. Embedded exact design cover appears at 0.250 s. The Portugal reception group and both players are photographs, archived with location/year cues. Agency and club source marks remain intact in each full moving frame. The description includes original credits, sources, hashtags and AboutFootball.uk.
- Narration places the match sequence in February 2023 and the record-setting cap in March 2026. Every contextual picture is identified as the actual Lisbon reception or its year’s Benfica archive. The cut communicates the penalty with sound, number and comic accent.

SHA-256 `f6cf7c7193e2231a0e2ec1f14e1026f0d883f7f9a188c4641e9e991cc84345e6`. Evidence in `qa/verification.json`, `export/motion-coverage.json`, `172-edl.json` and `SOURCES.md`.
