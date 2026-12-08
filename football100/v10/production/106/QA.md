# Episode 106 archive review

**Finished archive master.** 52.083 seconds, 1,250 frames, 1080 × 1920, CFR 24 fps. H.264 limited-range picture and AAC stereo at 48 kHz. The final mix measured −14.0 LUFS integrated and −2.2 dBTP. Full decoding passed. [Master](export/106-archive-review.mp4) · [Verification](export/verification.json)

| Image source | Frames | Duration |
| --- | ---: | ---: |
| Real archive photographs, including the opening poster | 1,118 | 46.583 s |
| Original animated illustrations | 132 | 5.500 s |
| Featured PSV match footage | 0 | 0 s |

Independent visual review found a restriction on the licensed Juventus motion archive. The revised master excludes both motions by replacing the shots in full. The verify script checked ordered segment coverage, every caption, all three archive checksums, both poster dimensions and audio loudness. Visual review sampled the midpoint of all 17 shots of the revised MP4, including archive dates, player faces, illustrated clips, score counters and final question. [Visual check](export/contact-final.jpg) · [Edit decision list](render-plan.json)

Local speech recognition read back the team, player names and key numbers, including 75, 76 and 103. All 19 timed caption cues match the voice script in uppercase. The original score and football cue effects are available as separate stems. [Captions](export/106.srt) · [Speech readback](export/106-asr-readback.json) · [Description and credits](export/106-metadata.txt)

Posters use separate photos of Mbappé and Bellingham on the illustrated stadium plate with 75 → 76 as the central metric. Both retain real photo credits, a match-date label and About Football branding. [1080 × 1920](export/poster-1080x1920.jpg) · [2160 × 3840](export/poster-2160x3840.jpg)

The production is an archive review. Exact-event picture for 60′, 64′ and 84′ remains pending a documented licence. [Fact and rights ledger](SOURCES.md)

## Rebuild

From the project root, render narration with the cached local British English Kokoro model. Use Python with Pillow and NumPy for the picture and sound, then run the checks.

```sh
env HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 ../video_build/kvenv/bin/python v10/production/106/voice.py 1.02
python3 v10/production/106/build.py
python3 v10/production/106/verify.py
```
