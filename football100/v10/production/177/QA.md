# Episode 177 delivery check

**Final upload master supplied for release.** 49.417 seconds, 1,186 frames, vertical 1080 × 1920, CFR 24 fps. H.264 limited-range picture and AAC stereo at 48 kHz. Final mix measured −15.0 LUFS integrated and −3.5 dBTP. [Master](export/177-master.mp4) · [Verification](export/verification.json)

| Image source | Frames | Duration |
| --- | ---: | ---: |
| Real moving footage from this 23 November 2022 match | 822 | 34.250 s |
| Actual photographs and opening poster | 214 | 8.917 s |
| Original animated illustrations | 150 | 6.250 s |

The ten moving sections use distinct, non-overlapping source stretches and retain the whole 16:9 image and Mehr mark. The 69.3% genuine match footage shows celebrations, stadium and play context. The edit uses labelled original illustrations to explain both goal contacts. No strike contact is confirmed in the footage used. [Timeline and trim ranges](render-plan.json) · [Visual check](qa/final-contact.jpg)

The thumbnail features a real same-match photograph of Takuma Asano and a clearly dated Ritsu Dōan archive photograph. The two score steps identify the precise eight-minute interval. Credits, substitution times, goal times, 25 versus 10 attempts and event date were checked against the source ledger. [Source ledger](SOURCES.md) · [1080 × 1920 poster](export/poster-1080x1920.jpg) · [2160 × 3840 poster](export/poster-2160x3840.jpg)

All 16 uppercase caption cues were matched to the approved script and checked for order and timing. Speech recognition read back the decisive minutes and numbers. Its English transcription of some personal names differs from the credited spellings in the captions. British English narration, original 128 BPM score and football effects are present. [Captions](export/177.srt) · [Publication metadata](export/177-metadata.txt) · [Speech readback](export/177-asr-readback.json)

The local 49-item channel audit and 104-item queue contain no second story on this 2022 Germany–Japan match. The Japan–Brazil friendly is a separate event.

## Rebuild

```sh
env HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 ../video_build/kvenv/bin/python v10/production/177/voice.py 1.01
python3 v10/production/177/build.py
python3 v10/production/177/verify.py
```
