# 026 · Ronaldinho and Seaman · Production QA

**Editorial master is ready for independent picture and audio review.** It contains the intended 2002 match archive excerpts. The original source uploader is unknown and a separate licence is unavailable. The project Brief permits short pre-existing local clips with commentary. No upload or outreach took place.

## Final package

- [Match edit](026-match-edit.mp4) · [1080 poster](poster.png) · [4K poster](poster-4k.jpg) · [42 uppercase caption cues](026.srt) · [Title, description and 12 tags](metadata.txt).
- [Sources and exact archive windows](SOURCES.md) · [Frame-accurate edit](026-edl.json) · [Artwork and sprites](art/README.md) · [Audio cues](audio/cues.json).

## Verification

| Item | Result |
| --- | --- |
| Master | 47.416667 s. Full 1,138-frame video and AAC stream decoded. H.264 yuv420p 1080 × 1920 at 24 fps. Stereo AAC 44.1 kHz. Fast-start atom precedes media data. [FFprobe](qa/ffprobe.json) |
| Authentic film | Four unique ranges from `footage/026/c0.mp4`, 238 frames in the master, for 9.916667 s. Score reaction and celebration shown with dated archive labels. Every frame of the source retained black pillars around the 4:3 image. The stored picture and master compared at SSIM 0.9850–0.9905 within the active picture across all four ranges. [Film comparison](qa/active-picture-comparison.json) · [Encoded sample sheet](qa/decoded-archive-windows.jpg) |
| Authenticity share | 693 real portrait, stadium and poster frames, plus 238 moving archive frames. Combined documentary main picture covers 81.81%. Illustrations cover 18.19%. Exact-match Beckham stadium-screen photo licensed CC BY 2.0. |
| Illustrations | Actual 1080 × 1920 PNG sequences with 77 flight frames, 61 aiming-diagram frames and 69 red-card frames. All 207 decoded at expected dimensions and all differed within their sequence. The goal flight and aim explicitly carry schematic and AI labels. Red shows a timeline and symbol. |
| Picture review | Midpoint sample from each of 19 shots was visually checked. Replaced unsupported minute symbols and added a documentary highlight around the Beckham stadium screen. Final picture includes genuine Ronnie and Seaman in separate archive panels over clearly illustrated scenery. [Shot sheet](qa/final-contact.jpg) |
| Captions | All 118 words matched the final script in uppercase across 42 non-overlapping caption cues. Whisper aligned 90% of exact tokens including proper-name differences and numerals. Spoken timing acquired from dry British Kokoro output. [Caption file](026.srt) |
| Audio | Measured −14.12 LUFS and −1.60 dBTP. Original 106 BPM arrangement under voice with separately generated boot, air, net, whistle and brand cues. No independent listening review was recorded in this producer pass. [Loudness](qa/loudness.txt) |
| Fact and duplicate check | Official FIFA retrospective, Brazilian government archive, DFB results and contemporary Guardian report corroborate narrative. No exact event in the 49-item channel audit or the newer release ledger. [Evidence](SOURCES.md) |

## Reproduce

Run `voice.py` and `mix_audio.py` in the project’s cached `../../../../video_build/kvenv/bin/python` environment. Run `python3 render.py` in the Pillow environment, then `zsh finalize.sh`, `python3 verify.py`, and `python3 check_archive.py`. The latter runs an objective active-picture comparison across the whole duration of each used clip. A replay upload remains subject to Studio checks and independent viewing under the project gate. [Machine summary](qa/verification.json)
