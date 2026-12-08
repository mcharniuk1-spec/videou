# 169 · Messi’s 90+1′ winner against Iran

**Local verified master.** The 32.000-second Short starts with moving supporters outside the Mineirão and a source-marked photograph of Lionel Messi. The spoken story explains the Iranian chance saved by Sergio Romero before Messi’s left-footed winner. The award and arrival footage found for other possible stories stayed outside this edit. [MP4](169-messi-iran-90-plus-1.mp4) · [Publication copy](metadata.txt) · [Primary facts and permissions](SOURCES.md)

| Final-frame classification | Frames | Screen time | Share |
| --- | ---: | ---: | ---: |
| Unadorned Télam motion, with the editorial word captions where applicable | 698 | 29.083 s | 90.885% |
| Télam motion with a same-fixture still added in the margin | 46 | 1.917 s | 5.990% |
| Télam motion with the original illustrated ball curl in the margin | 24 | 1.000 s | 3.125% |
| Total | 768 | 32.000 s | 100% |

The new illustration occupies one second. Counting both photo overlays and the illustration against the 10% limit gives 9.115%. Authentic moving picture remains visible in all 768 frames. The verification checks all 13 non-overlapping source windows and all 755 within-window frame transitions. It compares each encoded frame with the corresponding camera rectangle and top-right mark. The largest mean mark-region pixel delta is 3.262 points on an 8-bit scale. [Edit decision list](edl.json) · [Machine verification](qa/verification.json) · [First frame](qa/first-frame.jpg) · [Final contact sheet](qa/contact.jpg) · [Illustrated accent](qa/curve-19.500.jpg)

Decoded H.264 frames are 1080 × 1920, CFR 24 fps and `yuv420p`. The file is fast-start MP4 and two-channel 44.1 kHz AAC. The encoded mix reads −14.1 LUFS integrated, 2.5 LU range and −2.2 dBTP. Original closing crowd audio correlates **0.98793** with Télam’s matching waveform. The local 109 BPM score ducks around the illustrated strike and exits before the original crowd outro. The 21 external EN-GB cues run in order, carry the complete authored narration in uppercase and match the timed script. Local audio readback preserves the main names, action and final score. The recogniser approximates Belo Horizonte and runs “stoppage” together. The attached captions spell both correctly. [Uppercase captions](169-en-GB.srt) · [Sound cues](qa/audio-cues.json) · [Encoded audio readback](qa/169-messi-iran-90-plus-1.json)

The standalone posters use original photographs of Messi and Alireza Haghighi from the 21 June 2014 match. Their photographer’s credit remains in both panels. The central 90+1′ is the verified goal time. If Studio offers only a frame, choose **00:00.417**, where Messi’s real portrait and the authentic moving crowd both appear beneath the numeric hook. [1080 poster](poster.jpg) · [4K poster](poster-4k.jpg) · [Frame to select](qa/thumbnail-0.417.jpg)

Duplicate check found the intended slot 169 in the full 104-slot queue. It found no competing story in the 100 legacy episodes, 50 public-channel snapshot records or 10 release entries. The key stays `2014-06-21-wc-argentina-iran-late-goal`. The upload and exact Studio readback remain with the integrator.

**Master SHA-256** `f6d5e5991527ebc76dc636c9de9dd6bfef6d6522f8baca09ae68f197e62006f4`

```sh
env HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 ../video_build/kvenv/bin/python v10/production/render_narration.py v10/production/169/story.json --speed 1.03 --duration 23 32
../video_build/kvenv/bin/python v10/production/169/mix.py
python3 v10/production/169/render.py
python3 v10/production/169/verify.py
```
