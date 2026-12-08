# Episode 163 delivery check

**Finished locally.** Mbappé’s real final-night portrait opens the Short. The camera cuts from his face and the trophy to Hossam Ouda’s independently licensed street footage. The football hinge is his 65th-minute goal and the 60 years since Pelé became the previous teenage scorer in a men’s final. A separate photograph dates the team’s parade to 16 July 2018. [Master](export/163-mbappe-paris.mp4) · [Sources](SOURCES.md)

| Check | Result |
| --- | --- |
| Format | 30.875 seconds, 741 frames, 1080 × 1920, CFR 24 fps, H.264 yuv420p and stereo AAC at 44.1 kHz. Full video and audio decode and fast-start passed. [Verification](qa/verification.json) · [SHA-256](export/163-master.sha256) |
| Moving image | Nine different extracts and 21.67 seconds of real Paris crowds, 70.18% of the edit. The review found no broadcast insert in the selected intervals. Pixel comparison matched every final camera window to its source. The other five shots use actual photographs from the final and the parade. [Timeline](163-edl.json) · [Encoded contact sheet](qa/final-contact.jpg) |
| Cover | Use **0.35 seconds** for the embedded cover. The canonical AboutFootball.uk badge sits below separately credited photographs of Mbappé and the France squad from the final. [1080 poster](export/poster-1080x1920.jpg) · [4K poster](export/poster-2160x3840.jpg) · [Thumbnail frame](qa/embedded-cover.jpg) |
| Captions and sound | Twenty-five all-caps SRT cues, every narrated word represented. On-screen captions show one active word or a score at a time. British synthetic narration, original 112 BPM music and local Foley mixed at −14.66 LUFS and −3.23 dBTP. Automatic speech readback matched 88% of written tokens and transcribed the main facts. It rendered Pelé as “Apele”. The caption spelling follows FIFA. [SRT](export/163.srt) · [Speech readback](qa/voice.log) |
| Release | Uppercase title, detailed description, source credits, UK English, search tags and AboutFootball.uk link. [Metadata](metadata.txt) |

The street camera and dated photographs supply the visual evidence. The 65th-minute goal is described in the narration and the Paris camera never depicts it. No Studio action took place.

## Rebuild

```sh
env HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 ../video_build/kvenv/bin/python v10/production/163/voice.py 0.94
python3 v10/production/163/render.py
python3 v10/production/163/sound.py
python3 v10/production/163/verify.py
```
