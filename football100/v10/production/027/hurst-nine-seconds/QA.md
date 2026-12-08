# 027 Geoff Hurst 1966 winning final release QA

Frozen title **9 SECONDS LEFT. GEOFF HURST MADE WORLD CUP HISTORY.**

Canonical event `1966-07-30-geoff-hurst-world-cup-final-hat-trick`. Event-key SHA-256 `275d3e264d2af55aa8c09ca2ba2e11523ce8f14d2890df4b10fc5eb5501d8cb8`. Master SHA-256 `edcb4e2140c15b0046cb821fb132383063a8f36e06d88c324e953eecaaad9f15`.

## Production checks

- `027-hurst-nine-seconds.mp4` is 30.958333 seconds, 743 frames, 1080 × 1920, CFR 24 fps H.264 and 44.1 kHz stereo AAC. Full FFmpeg `-xerror` decode passed. Measured −15.5 LUFS integrated and −1.5 dBTP.
- 22 non-overlapping native camera windows. All 743 master pictures matched sampled patches from the underlying native frames. 709 of 721 within-shot pairs cleared the visible-delta threshold. One frame was additionally excluded from the canonical count for its near-zero central patch motion.
- The canonical checker reports **690/743, 92.8668% authentic moving footage** and **26/743, 3.4993% generated pixels**. Counts exclude 26 frames that carry the independent 2018 portrait inset, all 26 original illustration frames and the one low-motion frame. Native 2016 camera continues throughout the overlays. All 26 exported alpha cels have distinct digests. The generated graphics are visibly distinct from the original camera.
- `027-en-GB.srt` contains 31 timed uppercase cues, one to three words per cue, a minimum duration of 300 ms and no overlaps. It includes two real Hurst speech excerpts. Exact source intervals and the clean delivery stem are in `edl.json` and `qa/quote-readback.json`. The remaining voice is British English narration. Original music recedes under the real Hurst speech. No source match commentary, soundtrack or historic broadcast audio is used.
- The final narration and captions explicitly say that Mbappé matched Hurst in the 2022 final, 56 years later. His photo inset and cover are both visibly marked 2018. Hurst’s cover picture comes from the actual 2016 event camera. The two authentic photos, 4–2 and 1966 labels, film-inspired background, 9-second hook and About Football logo are present in both cover sizes.
- Visual readback of source Hurst, the red shirt and display ball, live interview staff, gestures during the original quote, and the final close-up passed. Promo transitions, historic third-party photographs and readable borrowed match television are outside the edit. The authentic stage microphone mark stays visible in relevant windows. The native source emits a seek-time H.264 warning in a few old archive windows. The re-encoded master fully decodes cleanly and the source geometry comparisons passed.
- Embedded 30.458s frame presents the 1966 result with native Hurst camera. The opening alternative at 0.417s contains Hurst on Carnaby Street. Standalone JPEGs are 1080 × 1920 and 2160 × 3840.

## Editorial, attribution and duplication

- FIFA confirms the 4–2 result, first men’s World Cup final hat-trick, left-foot finish and nine seconds remaining. The drama is Hurst’s conditional logic of going over the bar into the crowd to use up time. His original recorded words and native face set up the story. The exact action is conveyed through facts and a brief original illustration. The video dates his recap to London 2016 and the final to 1966.
- `SOURCES.md` and the public copy credit the official organiser’s public CC BY 3.0 source and Anton Zaitsev’s CC BY-SA 3.0 original photograph. Candidate FIFA/Pathé/in-ground film was held because public reuse was not established. Official full match and highlights supply audience evidence only.
- Duplicate queries covered 104 current `QUEUE.tsv` rows, 100 legacy stories, V9 plan/beats/story, public channel snapshot, V9/V10 publication records, prior YouTube metadata and current newsroom slates. Searches returned no Geoff Hurst 1966 final hat-trick, canonical key or Pro:Direct camera ID. Slot 026 concerns England–Brazil in 2002. The former 027 Ferroviária archival proof is intact.

Machine evidence is in `qa/verification.json`, `qa/quote-readback.json`, `edl.json` and the decoded `qa/final-frame-contact.jpg`. Canonical `motion-coverage.json` was checked using `../../check_motion_coverage.py`. No Studio or publication edits in this lane.
