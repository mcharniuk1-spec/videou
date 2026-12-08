# Episode 173 delivery check

**Local Short rendered and verified.** 33.500 seconds, 804 frames, 1080 × 1920, CFR 24 fps, H.264 yuv420p and stereo AAC at 44.1 kHz. Full audio and video decode completed successfully. Integrated loudness is −14.0 LUFS and true peak is −2.2 dBTP. [Master](export/173-master.mp4) · [Verification JSON](qa/verification.json)

SHA-256 `c8e7033b9d2fb170544ff205780553a82834ca963f90c694806792c0c525baac`

| Picture | Frames | Duration |
| --- | ---: | ---: |
| Exact-day pre-match video from outside Workers’ Stadium | 593 | 24.708 s |
| Dated real Lionel Messi archive portrait | 128 | 5.333 s |
| Dated real Mat Ryan archive portrait | 43 | 1.792 s |
| Original shot diagram | 40 | 1.667 s |

The first frame opens on moving match-day camera footage. Every authentic crowd frame was compared to the full 16:9 camera picture. Geometry, red China News Service mark and source text outside the caption area passed. The wider image is framed by a blur from the same material. All nine excerpt windows were checked visually across the source and final contact sheets. The schematic arrow visualises the reported curl into the corner. The master’s historical evidence consists of the match-day forecourt footage, dated public archive pictures and both associations’ written reports. [Cuts and source offsets](beats.json) · [Source contact sheet](qa/beijing-source-contact.jpg) · [Final visual contact sheet](qa/master-contact.jpg) · [Sources](SOURCES.md)

Twenty-six timed UK English SRT cues match the authored narration exactly in uppercase. The final-audio speech readback retains all factual anchors, including the two minutes, two hours, record at the time, score and corrected attendance. It renders German Pezzella’s name phonetically as “Herman Pacella” in the machine transcript. The authored captions and publication metadata use the player’s correctly accented name. [SRT](export/173-en-GB.srt) · [ASR](qa/voice-readback.json)

The corrected last beat states “more than fifty thousand” and shows **50,000+**, based on the organisers’ statement and their parent operator’s exact count of 51,385. [Encoded attendance frame](qa/attendance-frame.jpg) · [Organisers’ statement](https://xinwen.bjd.com.cn/content/s648f12f7e4b042ca9e8dfd84.html)

The stand-alone cover puts both actual archive faces over an original stadium illustration, with the respective years visible. Use **3.417 s** for the in-video YouTube Shorts cover choice. The alternate clean Messi image appears within the same cut with no active hook word around 3.2 s. [1080 × 1920 poster](export/poster-1080x1920.png) · [2160 × 3840 poster](export/poster-2160x3840.jpg) · [Encoded cover choice](qa/studio-thumb-at-3.417.jpg)

The event search returned zero matches across the 104-row release queue, 100 legacy stories and 50 public channel metadata rows. The coverage and current-source boundaries are documented in the source ledger. [Publication text](export/173-metadata.txt) · [Tags](export/173-tags.txt)

## Rebuild

```sh
env HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 ../video_build/kvenv/bin/python v10/production/render_narration.py v10/production/173/story.json --speed 1.07 --duration 28 34
../video_build/kvenv/bin/python v10/production/173/mix.py
python3 v10/production/173/render.py
python3 v10/production/173/verify.py
```
