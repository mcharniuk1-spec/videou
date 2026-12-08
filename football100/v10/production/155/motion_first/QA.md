# 155 · Ronaldo’s decision and cap 197 · Motion-first master

**Final local master verified.** 30.000 seconds, 720 frames, 1080 × 1920, CFR 24 fps, H.264 yuv420p and stereo AAC at 44.1 kHz. Full decode passed. Measured −12.9 LUFS and −1.4 dBTP. SHA-256 `b6e03f274f08004cb1eee0eb0a0862d846d2f8f3413f755e2a9cca2a3e7afab2`. [Master](155-ronaldo-cap197-motion-first.mp4) · [Verification](qa/verification.json)

| Picture | Frames | Duration | Percent |
| --- | ---: | ---: | ---: |
| Pure first-hand LUSA camera picture | 687 | 28.625 s | 95.417% |
| LUSA camera with original scales animation below the full source rectangle | 33 | 1.375 s | 4.583% |
| Illustration-only and still-only frames | 0 | 0 s | 0% |

The first image is real Ronaldo from the licensed press camera. The source begins with a black frame, and the 0.083-second lead trim ends before the Portuguese phrase. The complete picture and original LUSA/name marks remain visible throughout the edit. The 13 non-overlapping trims passed frame-by-frame geometry with minimum picture luma correlation **0.9989**. The pre-match press and training are dated 22 March 2023. The next-day 197th cap, two goals and 4–0 result are reported facts. [Timeline](edl.json) · [Camera review](qa/master-contact.jpg) · [Published rights evidence](../SOURCE-REVIEW.md) · [Factual and source lineage](../EDITORIAL.md)

The genuine quote is synchronous from 0.000 to 4.875 seconds and comes from source 0.083–4.958. Encoded audio correlated 0.9913 with the native speech. The score is silent during his remarks. The scales animation sits entirely below the source picture. Separate 104 BPM score cues mark the record and score at 20.400 and 28.062 seconds. 25 uppercase EN-GB cues cover the translated introduction and authored narration. [SRT](155-en-GB.srt) · [Audio readback](qa/voice-readback.json) · [Audio cues](155-sound-cues.tsv) · [Animated frame](qa/scale-4.333s.jpg)

Both standalone covers use a genuine 22 March 2023 Ronaldo frame and Bryan Berlin’s separate dated 31 March 2026 portrait of Roberto Martínez. The cover’s adapted portrait retains CC BY-SA 4.0. Select **0.458 s** for the embedded cover with real Ronaldo and the first line of the quote. [1080 poster](poster.png) · [4K poster](poster-4k.jpg) · [Embedded cover](qa/thumb-0.458s.jpg) · [Cap 197 accent](qa/cap-21.875s.jpg)

The event search found the intended 155 in the queue, the existing private 155 ID `PlEry-cNGGE` in the local release record, and zero matches in the 100 legacy stories and 50 public snapshots. The cut is staged locally. The older `155-upload.mp4` retains its verified SHA-256 `dafb65e25df26d0c9166cb2229239a58b3d1743b22c101423b126d8988872071`. [Programme and catalog check](qa/dedupe.json) · [Release metadata](metadata.txt) · [Older master](../155-upload.mp4)

## Rebuild

```sh
env HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 ../video_build/kvenv/bin/python v10/production/render_narration.py v10/production/155/motion_first/story.json --speed 1.03 --duration 23 30
../video_build/kvenv/bin/python v10/production/155/motion_first/mix.py
python3 v10/production/155/motion_first/render.py
python3 v10/production/155/motion_first/verify.py
```
