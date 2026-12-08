# Episode 102 delivery check

**Final local master.** 47.583 seconds, 1,142 frames, vertical 1080 × 1920, CFR 24 fps. H.264 limited-range picture and AAC stereo at 44.1 kHz. Final mix measured −15.0 LUFS integrated and −3.8 dBTP. [Master](export/102-master.mp4) · [Verification](export/verification.json) · [SHA-256](export/102-master.sha256)

| Image source | Frames | Duration |
| --- | ---: | ---: |
| Real Soudi fan-camera video from the exact match and incident | 794 | 33.083 s |
| Actual photographs and opening and closing poster | 243 | 10.125 s |
| Original animated illustrations | 105 | 4.375 s |

All seven moving sections use distinct source intervals. The complete native portrait frame is preserved on every insert with CC attribution outside the picture. The clip’s 32–45 second stadium replay stretch is excluded. The real referee is visibly at the monitor, then appears in the booking action around 28.28 seconds of the master. The opening spot signal and separately sourced card sequence also have labelled illustrations. [Timeline](render-plan.json) · [Original camera details](SOURCES.md) · [Visual check](qa/final-contact.jpg)

**Seven timed graphics switches.** New score, review, booking and appeal cards advance the story during the seven uninterrupted fan-camera windows. The resulting graphic intervals run from 1.833 to 3.208 seconds. Pixel checks on decoded frames confirmed every switch. All 14 overlay masks leave the complete fan-camera aperture transparent. Original trims, narration and total running time are intact. The effects stem adds a short tick at each switch. [Before and after frames](qa/graphic-cuts.jpg)

The two-person poster uses an authentic and dated England–Ghana Bellingham portrait and a still of César Soto Grado from the same match camera. It shows 1–2 and the confirmed 88′ booking. The opening poster is clear at 0.25 seconds. The closing poster starts at 43.042 seconds and is subtitle-free from 46.260 seconds. **Use 46.90 seconds for the closing thumbnail.** [1080 × 1920 poster](export/poster-1080x1920.jpg) · [2160 × 3840 poster](export/poster-2160x3840.jpg) · [Closing thumbnail frame](qa/closing-cover.jpg)

All 14 uppercase caption cues were matched to the production script and checked for order and duration. Independent local speech readback recognises the names, 74′ and 88′, and the reported contact claim. The British voice, original 112 BPM soundtrack and independent football effects are present. [Captions](export/102.srt) · [Publication metadata](export/102-metadata.txt) · [Speech readback](export/102-asr-readback.json)

The audio and graphics attribute simulation to the referee and contact to Bellingham’s account. The RFEF public decision index had no confirmed outcome at 15:42 UTC on 1 December 2026.

## Rebuild

```sh
python3 v10/production/102/prepare_sources.py
env HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 ../video_build/kvenv/bin/python v10/production/102/voice.py 1.01
python3 v10/production/102/build.py
python3 v10/production/102/verify.py
```
