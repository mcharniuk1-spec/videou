# 109 · Götze’s winning two touches

**Full master rendered and verified locally.** Title `GÖTZE NEEDED TWO TOUCHES TO WIN THE WORLD CUP.` Event `2014-07-13-wc-final-germany-argentina-gotze-113`.

| Check | Result |
| --- | --- |
| Master | `export/109-gotze-113-berlin.mp4` · H.264 · 1080 × 1920 · 24 fps CFR · 715 decoded frames · 29.792 s |
| Sound | 44.1 kHz AAC stereo · −14.63 LUFS integrated · −2.83 dBTP · British narration, original bass and crowd tones, two timed foley impacts. |
| Actual motion | 705/715 frames (98.6014%) in 20 first-party Berlin street cuts. 621 frames cover 15 July and 84 cover 13 July. All 685 within-window adjacent picture pairs change luminance. |
| Graphic | 21/715 frames (2.9371%) contain one original illustrated boot-and-ball accent over uninterrupted moving street footage. The independently licensed real goal still has a separate 38-frame inset and the moving camera remains visible at full native aspect ratio. |
| Cover | Both 1080 × 1920 and 2160 × 3840 standalone JPEGs. Embedded clean cover at 0.35 s. Authentic Götze shot from the final, post-final Schürrle portrait, separately dated 15 July Berlin inset. |
| Captions | 32 uppercase timed English cues with 1–3 tokens per cue. Visible match numbers 88′, 113′ and 1–0. |
| Rights and accuracy | Three different exact-event CC BY first-party camera uploads from open city streets. Title and descriptions distinguish 13 July in Rio, same-night Berlin celebrations and 15 July Berlin homecoming. The 500,000 is a UEFA estimate for the wider homecoming. No rebroadcast, stadium footage, event sound or visible broadcast screens. |

Every source window’s first, middle and last frame, the full public camera sheets and the rendered final edit contact sheet were inspected. The on-screen goal inset is a genuine match photograph with date and location. The edit’s motion follows public street sources even during the account of the goal.

`python3 verify.py` checked source intervals, full error-free decode, CAPS timing, sound, dimensions and hashes. [Source review](SOURCE-REVIEW.md) · [Window samples](qa/source-window-endpoints.jpg) · [Final contact sheet](qa/final-story-contact.jpg) · [Canonical motion evidence](export/motion-coverage.json) · [Decoded motion readback](qa/decoded-motion.json).
