# 178 · Carli Lloyd at the White House · Motion-first master

**Final local master verified.** 32.708 seconds, 785 frames, 1080 × 1920, CFR 24 fps, H.264 yuv420p and stereo AAC at 44.1 kHz. Full decode passed. Measured −14.7 LUFS and −1.5 dBTP. SHA-256 `1469246515baf4e7050208c1ac835db4aec80d3c98832dddfec312e00cfb38be`. [Master](178-carli-lloyd-motion-first.mp4) · [Verification](qa/verification.json)

| Picture | Frames | Duration | Percent |
| --- | ---: | ---: | ---: |
| Pure, authentic original White House motion | 710 | 29.583 s | 90.446% |
| The same moving picture with a ball and hoop in its blurred surround | 20 | 0.833 s | 2.548% |
| Labelled original halfway-goal illustration | 37 | 1.542 s | 4.713% |
| Dated photograph from the actual July final | 18 | 0.750 s | 2.293% |

The first frame shows Carli Lloyd at the October ceremony. The real source remains visible in 730 frames. The stricter count treats every frame containing illustration, animation or a still as part of the 9.554% allowance. Every frame with a real source window was compared against its full original rectangle, upper-right White House mark and lower podium-seal region. The source windows are non-overlapping. The animated hoop sits below the authentic picture and the July score cut uses a dated real trophy photo. [Cut list](edl.json) · [Encoded contact sheet](qa/master-contact.jpg) · [July score frame](qa/score-18.750s.jpg) · [Hoop cue](qa/two-pointer-15.875s.jpg)

The White House audio is original and synchronous at 12.500–16.000 seconds and 22.333–32.708 seconds. Windowed AAC checks correlated **0.9917** and **0.9926** with the corresponding government source. The score stem is silent during both quotes. 44 CAPS EN-GB cues preserve both quotes and the original aside’s brief repetition. [Captions](178-en-GB.srt) · [Audio readback](qa/voice-readback.json) · [Official speech transcript](https://obamawhitehouse.archives.gov/the-press-office/2015/10/27/remarks-president-honoring-us-national-womens-soccer-team)

The two standalone covers combine the genuine July Lloyd photograph and the exact October image of Lloyd and Obama. Choose **8.458 s** for the embedded cover with the “3 BY 16′” hook, or **0.625 s** for the real ceremony frame with Carli’s name. [1080 cover](poster.jpg) · [4K cover](poster-4k.jpg) · [Numeric embedded frame](qa/thumb-8.458s.jpg) · [Name embedded frame](qa/thumb-0.625s.jpg)

The audited event key remains `2015-10-27-carli-lloyd-white-house-wikipedia-president`. The source and older master matched their prior hashes. The 104-slot queue has only slot 178 for this event. Checks returned zero matches across the 100 legacy stories, 50 public metadata rows and 10 v10 release log entries. [Sources and rights](../SOURCE-REVIEW.md) · [Metadata](metadata.txt) · [Dedupe](qa/dedupe.json)

## Rebuild

```sh
env HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 ../video_build/kvenv/bin/python v10/production/render_narration.py v10/production/178/motion_first/story.json --speed 1.03 --duration 19 29
../video_build/kvenv/bin/python v10/production/178/motion_first/mix.py
python3 v10/production/178/motion_first/render.py
python3 v10/production/178/motion_first/verify.py
```
