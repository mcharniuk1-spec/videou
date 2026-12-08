# Episode 160 release verification

**Final local master.** Event `2025-09-18-mourinho-benfica-25-year-return`. The story uses Benfica’s first-hand motion of both the presentation and the first training session. The prior 160 fixture remains part of the production history. A search of the saved episode records found no previous Mourinho homecoming story. [Preview](preview.html) · [Rights and match evidence](SOURCE-REVIEW.md)

| Check | Result |
| --- | --- |
| Master | 31.708333 s, 761 frames, 24 fps CFR. H.264, 1,080 × 1,920, yuv420p. Stereo AAC at 44.1 kHz. Fast-start and full audio and picture decode passed. [MP4](160-mourinho-benfica-25-years.mp4) |
| Original camera | The intact central source window of all 761 encoded frames matched 18 non-overlapping selections from the two verified 18 September 2025 Benfica cameras. Maximum average per-frame RGB error was 2.05582 points on an 8-bit scale. Mourinho, Rui Costa, the scarf and the first session are shown directly. The original BTV and training camera marks remain present. [Edit list](160-edl.json) · [Encoded contact](qa/encoded-contact.jpg) |
| Motion split | 715/761 clean moving frames, 93.9553%, after excluding the 14 opening hook overlays and 32 comic overlay frames. All underlying picture remains moving for both. The generated accent covers 4.2050%. There were zero still-only frames and zero near-identical clean source frames. [Motion report](motion-coverage.json) · [Frame proof](qa/verification.json) |
| Captions | All 34 uppercase cues match the English UK voice script, with ordered timing and no overlap. The screen highlights 11 games, 25 years, the 3–0 derby and the two Champions League wins. The footage during the 2000 scores is visibly from the 2025 presentation. [SRT](160.srt) · [Editorial check](qa/editorial-fix-contact.jpg) |
| Audio | Measured −14.0 LUFS and −2.8 dBTP. Original 121 BPM bed, press shutter, score accent, football impact and short sweep. Offline ASR of the delivered MP4 recovered the facts and scarf question, with phonetic spelling of Benfica and Boavista. [Foley cues](160-sound-cues.tsv) · [Encoded audio readback](qa/final-audio-asr.tsv) |
| Covers | Genuine Mourinho and Rui Costa in date-matched stills, the red scarf, the Benfica crest, the About Football badge and 11/25 hook. Both dimensions rendered and checked. [1080p](poster-1080x1920.jpg) · [4K](poster-2160x3840.jpg) · [Embedded thumbnail 10](qa/thumbnail-frame.jpg) |
| Release text | Uppercase exact title, English UK description, hashtags, AboutFootball.uk, both video credits and primary fact links. [Metadata](metadata.txt) |
| SHA-256 | `8abf16035c5f142e0d03427f3397923c3324867fe3061de296cb215dd3c0989a`. [Delivery digests](SHA256SUMS) |

Use the existing offline Kokoro interpreter for `voice.py`. Use the project’s Pillow and FFmpeg tools for `render.py` and `verify.py`. [Art prompt and provenance](art/prompt.txt)
