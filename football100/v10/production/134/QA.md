# Episode 134 delivery check

**Final upload master supplied for release.** 46.417 seconds, 1,114 frames, vertical 1080 × 1920, CFR 24 fps. H.264 limited-range picture and AAC stereo at 48 kHz. Final mix measured −15.1 LUFS integrated and −3.4 dBTP. [Master](export/134-master.mp4) · [Verification](export/verification.json) · [Master SHA-256](export/134-master.sha256)

| Image source | Frames | Duration |
| --- | ---: | ---: |
| Real China News Service motion from the 9 July 2025 Shanghai finals | 776 | 32.333 s |
| Actual photographs and opening and closing poster | 219 | 9.125 s |
| Original animated illustrations | 119 | 4.958 s |

The ten moving sections use distinct source intervals. They preserve the entire source image and embedded China News Service mark in a 16:9 panel with visible CC BY 3.0 attribution. The save beat includes the actual shot and Wang’s dive. The shirt exchange is confirmed by reporting and explained with labelled original illustration. All included CNS ranges exclude the product-table interview images. [Timeline and trim ranges](render-plan.json) · [Save-source views](qa/goalie.jpg) · [Visual check](qa/final-contact.jpg)

The two-person poster pairs Yamal’s sharp July event still with Wang’s separately dated 19 April 2025 CC0 archive portrait. The same-event Wang action still remains in the save beat. The poster identifies the location, date, Yamal’s age and crowd figure. The design holds for the first 0.750 seconds, with a clean opening thumbnail at 0.25 seconds. The alternate closing thumbnail opens at 43.125 seconds, with its subtitle-free part after 45.061 seconds. **Use 45.70 seconds for the alternate.** [1080 × 1920 poster](export/poster-1080x1920.jpg) · [2160 × 3840 poster](export/poster-2160x3840.jpg) · [Sources](SOURCES.md)

All 18 timed uppercase captions were compared to the narration script. The local speech readback recognises the key ages, crowd, debut, club appearance count and save. Its romanisation of Wang Dalei’s name differs from the credited spelling. The British voice, independent 123 BPM score and original football effects are present. [Captions](export/134.srt) · [Publication metadata](export/134-metadata.txt) · [Speech readback](export/134-asr-readback.json)

The 49-item historical channel audit and all 104 current event keys contain no other July 2025 Shanghai school-finals story.

## Rebuild

```sh
python3 v10/production/134/prepare_sources.py
env HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 ../video_build/kvenv/bin/python v10/production/134/voice.py 1.01
python3 v10/production/134/build.py
python3 v10/production/134/verify.py
```
