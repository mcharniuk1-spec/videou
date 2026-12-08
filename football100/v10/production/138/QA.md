# Episode 138 production QA · 1 December 2026

| Check | Result |
| --- | --- |
| Event identity | `2016-11-07-ronaldo-madrid-contract-extension`. The original signing and “2021” shirt lead to the July 2018 transfer. UEFA records the two intervening Champions League titles. Juventus confirms €100 million before extra charges. [Editorial sources](EDITORIAL.md) |
| Original source | Official 7 November 2016 Real Madrid camera, CC BY 3.0. Original source SHA-1 matches Commons. The local full original passed FFmpeg decode. Nine sampled final picture panels match their complete source frame with a mean absolute difference of 1.98–2.53 on an 8-bit channel, consistent with resize and encoding. The source crest is visible. [Source provenance](SOURCE-REVIEW.md) |
| Live edit | Nine authentic sequences total 31.292 seconds. The film shows both men signing, their handshake, the actual “2021” shirt and the commemorative stadium. Each clip states the original 2016 recording date. |
| Poster and artwork | Two full native stills retain team marks on both 1080 × 1920 and 2160 × 3840 covers. Six separate RGBA actor/prop cels were derived from the supplied atlas and inspected. Four comic sequences contain 409 individually verified frames. [Cels](qa/isolated-cels.jpg) · [Final contact sheets 1](qa/edit-contact-1.jpg) and [2](qa/edit-contact-2.jpg) |
| Subtitles | 42 uppercase timings passed monotonicity and export bounds. The timed words agree exactly with the existing Kokoro narration word file. The cut includes timed word emphasis. Full-audio ASR recovered the dates, both ages, the club names, the fee and the interval. Its spelling of Pérez differs from the verified captions. [Audio check](qa/final-audio-asr.txt) |
| Technical master | 52.875 seconds, 1,269 frames, 1080 × 1920 H.264 CFR 24 fps and 48 kHz stereo AAC. Full FFmpeg decode with `-xerror` passed. −14.0 LUFS, −1.9 dBTP. Original 102 BPM cue with eight timed pen, calendar, deal and trophy accents. SHA-256 `703c964ded5277f917482543baf84d5caf47ce0a12f6c1843d6abf474668118c`. |
| Release files | [MP4](138-upload.mp4) · [Preview](preview.html) · [Title and description](metadata.txt) · [Captions](138.srt) · [Poster](poster.jpg) · [4K poster](poster-4k.jpg). Preview links resolved. |

A separate continuous human listening pass is unrecorded. Studio processing and public readback remain in the publication operator’s lane.
