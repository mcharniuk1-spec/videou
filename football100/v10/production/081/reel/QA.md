# Episode 081 · Realistic Reel

**Finished locally and verified.** Pau Cubarsí’s actual portrait opens the clip. His July World Cup footage begins at 0.458 seconds. A standalone **475 / 500** pulse presents the November Golden Boy result. The opening July context and the separate Best Young Player cue identify what the archive camera recorded. [Master](export/081-cubarsi-golden-boy.mp4) · [Rights and facts](../SOURCES.md)

| Check | Result |
| --- | --- |
| Format | 30.0417 seconds, 721 frames, 1080 × 1920 and CFR 24 fps. H.264 and stereo AAC at 44.1 kHz. Full video and audio decode and fast-start passed. [Probe evidence](qa/verification.json) · [SHA‑256](export/081-master.sha256) |
| Picture | 651 frames and 27.125 seconds of first-hand World Cup ceremony footage, 90.2913% of the edit. Real stills account for 70 frames. An original illustrated ballot drops and bounces in the lower margin for 21 frames (0.875 seconds, 2.9126%) when the narration mentions the jurors. The moving source remains visible in full on those frames. All eleven camera intervals are mutually exclusive and do not overlap 167’s windows. [Edit decision list](edl.json) · [Additional source review](qa/additional-source.jpg) · [Encoded sample sheet](qa/final-contact.jpg) |
| Context | The camera shows the July pre-presentation pitch, medal ceremony and FIFA award. A short July cue appears across the opening vote discussion and after the return to jury facts. No November vote ceremony or gameplay appears in the source. The ending labels De Ligt's actual portrait as a 2019 photo and the voice dates his win to 2018. |
| Poster | Authentic portraits of Cubarsí and De Ligt. The canonical AboutFootball.uk badge and the 475 / 500 headline are in both sizes. Use **0.35 seconds** for the embedded cover. [1080 poster](export/poster-1080x1920.jpg) · [4K poster](export/poster-2160x3840.jpg) · [Embedded frame](qa/embedded-cover.jpg) |
| Voice and captions | British Kokoro narration, 23 uppercase one-to-three-word cues. All 63 words match the final script. The isolated score appears from 2.583 to 4.167 seconds. The speech readback rendered the two surnames phonetically and retained the numerical claims. The 112 BPM arrangement and original effects are mixed at −14.53 LUFS and −3.27 dBTP. [SRT](export/081.srt) · [Speech readback](qa/voice.log) |
| Lineage and release | The 46.54-second master SHA‑256 still matches the previous delivery. This is a new edit of the same unpublished programme slot. The existing channel and queue duplicate check returned zero candidates for a separate event. [Previous master](../081-golden-boy.mp4) · [Duplicate evidence](../qa/dupcheck.json) · [Metadata](metadata.txt) |

## Rebuild

```sh
env HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 ../video_build/kvenv/bin/python v10/production/081/reel/voice.py .955
python3 v10/production/081/reel/render.py
../video_build/kvenv/bin/python v10/production/081/reel/sound.py
python3 v10/production/081/reel/verify.py
```
