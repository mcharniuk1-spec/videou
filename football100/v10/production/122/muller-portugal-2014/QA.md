# QA · 122

Frozen `export/122-muller-portugal.mp4`, 1080 × 1920, CFR 24 fps, 31.333 s, stereo AAC 44.1 kHz. Dated real-photo covers are 1080 × 1920 and 2160 × 3840. Album: comic realism. Usable Studio frame at 0.30 s.

- Compared the native Lisbon picture to all 743 camera frames in the 752-frame master, throughout all 20 distinct cuts. Max camera-panel average luma error 2.37 levels. 717 within-cut adjacent frame pairs changed above the verification threshold. Final video and audio decoded from start to finish with `ffmpeg -xerror`. The nine introduction frames are a real-photo composition.
- 98.8032% true moving footage. Thirty frames carry the original comic Müller portrait and three footballs, 3.9894%. The animation sits below the original moving panel. Every chosen source interval is non-overlapping.
- Inspected the still cover and final visual samples. The archived photo dates and Lisbon live date are explicit. Source review spotted a public screen at the end of one proposed window and a frame blending transition in another. Both windows were removed before final render. Text shows story, dates, scores and timed caps only. The football effects and brief silence leaving the score are original. Audio readback −14.6 LUFS, −2.7 dBTP.
- 26 indexed uppercase SRT phrases checked against the narration word alignment and master duration. All four hashes cover the exact exported assets.

[Exact source and licence](SOURCES.md) · [Final visual contact](qa/final-story-contact.jpg) · [Machine evidence](qa/verification.json) · [SHA-256](export/SHA256SUMS.txt)
