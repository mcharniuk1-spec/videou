# 091 · Ronaldo at Belém · Short reel

**Final local master verified.** 28.125 seconds, 675 frames, 1080 × 1920, CFR 24 fps, H.264 yuv420p and stereo AAC at 44.1 kHz. Whole-file decode passed. Final audio measured −14.1 LUFS and −1.5 dBTP. SHA-256 `0c577c2228cf774fa7a913d6bf7041cf237c501bf82e5f1f31f18f031c780f41`. [Master](091-ronaldo-belem-reel.mp4) · [Verification](qa/verification.json)

| Picture | Frames | Duration | Percent |
| --- | ---: | ---: | ---: |
| Original LUSA moving coverage of Ronaldo at Belém | 612 | 25.500 s | 90.667% |
| Labelled original trophy and Ghana goal illustrations | 63 | 2.625 s | 9.333% |
| Photography-only frames | 0 | 0 s | 0% |

The first image is Ronaldo straight from the ceremony camera. The first second has 24 distinct picture/caption frames. All 612 video frames from the 11 documentary windows were compared with the full source picture and original lower-left name region. The visual check includes the two ceremony participants and the handshake. The trophy illustration is marked 13 January. The dated real Belém picture is 20 January. The Ghana illustration depicts the reported goal result and is marked as an illustration. [Final contact sheet](qa/master-contact.jpg) · [Edit decisions and picture geometry](edl.json)

The 3.000-second cut of original Portuguese audio starts at 16.667 seconds and comes from LUSA source 19.500–22.500. The mix fully removes music and effects in that segment. The final AAC correlation with the native voice is **0.9881**, and the unrelated control correlation is below 0.001. The translation appears in two short pulses. All 20 uppercase EN-GB cues match the authored script and ordered timing. [Quote frame](qa/quote-18.083s.jpg) · [Captions](091-en-GB.srt) · [Final audio readback](qa/voice-readback.json)

Both standalone covers use genuine 20 January source portraits of Cristiano Ronaldo and President Cavaco Silva. The football illustration remains in the video for 32 frames. Select **3.208 s** in Shorts Studio for the closer real Ronaldo and the seven-day hook. [1080 poster](poster.png) · [4K poster](poster-4k.jpg) · [Embedded frame](qa/thumb-3.208s.jpg)

The audited event key remains `2014-01-20-cristiano-ronaldo-belem-world-cup-wish`. The current 104-slot queue contains the event only in 091. Search returned zero matches across the 100 legacy stories, 50 public metadata rows and 10 v10 release log entries. The longer master was preserved and still matches `a016e3c0ea9f8699cb9ee53396270d3e11e407fec1666eaabd12176207fc1e2f`. [Metadata and public credits](metadata.txt) · [Source claims, footage grant and asset lineage](../SOURCES.md) · [Long master](../091-ronaldo-belem.mp4)

## Rebuild

```sh
env HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 ../video_build/kvenv/bin/python v10/production/render_narration.py v10/production/replacement/091/ronaldo/reel/story.json --speed .97 --duration 23 35
../video_build/kvenv/bin/python v10/production/replacement/091/ronaldo/reel/mix.py
python3 v10/production/replacement/091/ronaldo/reel/render.py
python3 v10/production/replacement/091/ronaldo/reel/verify.py
```
