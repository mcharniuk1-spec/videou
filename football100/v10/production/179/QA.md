# Episode 179 delivery check

**Final upload master supplied for release.** 45.708 seconds, 1,097 frames, vertical 1080 × 1920, CFR 24 fps. H.264 limited-range picture and AAC stereo at 48 kHz. The final mix measured −15.0 LUFS integrated and −3.5 dBTP. [Master](export/179-master.mp4) · [Verification](export/verification.json)

| Image source | Frames | Duration |
| --- | ---: | ---: |
| Real official moving footage of the 5 March 2026 ceremony | 831 | 34.625 s |
| Actual photographs and opening poster | 135 | 5.625 s |
| Original animated illustrations | 131 | 5.458 s |

The nine authentic moving sections use distinct source intervals. The opening includes the handoff roughly 30:36–30:40 in the public video. Every motion insert displays the entire 16:9 picture and its original source insignia and lower third. The event audio is muted. Original narration discusses the football win and the ceremony and uses the dated picture labels to distinguish the two events. [Timeline and trim ranges](render-plan.json) · [Handoff evidence](qa/handoff-detail.jpg) · [Visual check](qa/final-contact.jpg)

The two assists from the 6 December 2025 final are illustrated. The final contributes zero match frames. MLS confirmed Miami’s first MLS Cup and 3–1 score, the 71′ and 90+6′ assists, and the final’s MVP. [Source ledger](SOURCES.md)

Opening poster is encoded from frame 0 until 0.625 s. Use about **0.25 s** for the opening thumbnail frame. Both genuine foreground photographs are stills from the actual official ceremony. They were cropped for the face and ball panels. [1080 × 1920 poster](export/poster-1080x1920.jpg) · [2160 × 3840 poster](export/poster-2160x3840.jpg)

All 16 uppercase captions were compared to the narration script and checked for order and timing. Speech recognition read back the key score, the dates, both assists and the participants. The British voice, original 117 BPM score and football cue effects are present. [Captions](export/179.srt) · [Publication metadata](export/179-metadata.txt) · [Speech readback](export/179-asr-readback.json)

## Rebuild

```sh
python3 v10/production/179/prepare_sources.py
env HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 ../video_build/kvenv/bin/python v10/production/179/voice.py 1.01
python3 v10/production/179/build.py
python3 v10/production/179/verify.py
```
