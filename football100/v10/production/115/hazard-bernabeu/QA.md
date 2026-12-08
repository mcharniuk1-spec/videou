# 115 · Hazard at the Bernabéu

**Full master rendered and verified locally.** Title `50,000 CAME TO SEE HAZARD. HE PLAYED 76 GAMES FOR MADRID.` Event `2019-06-13-eden-hazard-real-madrid-bernabeu-unveiling`.

| Check | Result |
| --- | --- |
| Master | `export/115-hazard-bernabeu.mp4` · H.264 · 1080 × 1920 · 24 fps CFR · 762 decoded frames · 31.750 s |
| Sound | 44.1 kHz AAC stereo · −14.53 LUFS integrated · −2.71 dBTP · British narration, original crowd bed, percussion and football foley, crowd total and career appearances accents. |
| Actual motion | 752/762 frames (98.6877%) from 21 independent cut ranges of the club’s exact unveiling video. All 731 within-window adjacent picture pairs change luminance. |
| Graphic | 21/762 frames (2.7559%) contain one original illustrated football ticket accent over uninterrupted moving original camera. The illustration stays outside the camera and captions. |
| Cover | Both 1080 × 1920 and 2160 × 3840 standalone JPEGs. Embedded clean cover at 0.35 s. Close Hazard portrait, actual kiss of the badge and genuine unveiling crowd, all taken from the club’s camera. |
| Captions | 31 uppercase timed English cues with 1–3 tokens per cue. 50,000 fans is a rounded contemporary crowd estimate. 110 Chelsea goals and 76 Madrid appearances are exact club totals. |
| Rights and accuracy | Exact verified first-party CC BY footage original upload. All final cut windows preserve full camera geometry and native mark and none uses a stage screen, out-of-event match footage, source music or other native audio. |

I visually checked the earliest, middle and latest frame from every used camera range and the final vertical contact sheet. Timing aligns the real kiss and ball handling to the voice. The opening dates the source pictures as the 2019 unveiling. Final narration adds context about the end of his actual spell and October 2023 retirement.

`python3 verify.py` checked source intervals, full error-free decode, CAPS timing, sound, dimensions and hashes. [Source review](SOURCE-REVIEW.md) · [Window samples](qa/source-window-endpoints.jpg) · [Final contact sheet](qa/final-story-contact.jpg) · [Canonical motion evidence](export/motion-coverage.json) · [Decoded motion readback](qa/decoded-motion.json).
