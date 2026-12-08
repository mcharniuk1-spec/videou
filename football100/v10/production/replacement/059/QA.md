# Slot 059 release check

**Full 49.417-second master assembled and verified locally.** 1,186 frames at 24 fps. 1080 × 1920, H.264, AAC stereo at 44.1 kHz, fast-start MP4. Both streams decoded in full. Integrated loudness was −14.0 LUFS, with a −2.1 dBTP maximum. Master SHA-256 `4ec7eff40dba31083f26bea9b8e9832d4993a333549c5edbc5ed84ff6f086854`. [Master](059-upload.mp4) · [Verification](qa/verification.json) · [Loudness](qa/loudness.log)

- **Picture.** The 16-cut edit contains 743 frames of genuine exact-event film, 30.958 seconds on screen, across 11 archive sections. This includes slow-motion excerpts and a second view of the same trophy lift. The full active source picture passed the frame-by-frame comparison. The opening holds the full same-day photo composite for frames 0–13, then wipes into the real opening shot over frames 14–21. The original source starts at frame 22. The photo composite returns at closing. The three explicitly labelled comic scenes explain the 22′, 30′ and 43′ moves across 331 distinct frames. The original film shows match context, not the three confirmed goal contacts. [Timeline](059-edit-timeline.json) · [Contact sheet](qa/final-contact.jpg) · [Source log](SOURCE-REVIEW.md)
- **Cover.** Cole Palmer with his Golden Ball, João Pedro on the pitch, and Reece James lifting the trophy with Donald Trump in the authentic wide frame. All three are from the same match date. The new title and poster name the unexpected moment. Select the cover section at 00:00.417 if the publishing UI offers frame selection. [Opening check](qa/opening-transition.jpg) [1080 × 1920](poster.jpg) · [2160 × 3840](poster-4k.jpg)
- **Sound and subtitles.** 37 uppercase, monotonic British English cue ranges matched all 110 timed text tokens. Local speech recognition recovered the final score, the two-goal interval, the 22nd minute, Golden Ball, trophy-lift explanation and site CTA. It rendered some French and Portuguese names phonetically and spelt Reece differently. The captions retain the verified names. Nine original sound effects accompany the football moments, with the original 108 BPM music bed. [SRT](059.srt) · [Speech readback](qa/voice-asr.json) · [Sound cues](059-sound-cues.tsv)
- **Dedupe.** Checked the 104 existing queue positions, 80 planned stories, 100 legacy stories, the v9 publishing sheet and 49 local prior public-video records. The nearest text hits are a 2026 women’s Champions League fixture and a story about Estêvão’s playing time. The 2025 men’s Club World Cup final is distinct. The exact trophy-lift reference had about 796,000 views at review. [Dedupe evidence](qa/dedupe.json) · [Audience reference](https://www.youtube.com/watch?v=-8VkeUcYiVU)
- **Handoff.** The publication step remains with the project owner. [YouTube title and description](metadata.txt) · [Keywords](keywords.txt) · [Pinned comment](pinned-comment.txt) · [Local preview](preview.html)

## Rebuild

From the `football100` project root. Regenerate narration only if the story changes. Rebuild uses the stored ImageGen assets and local media.

```sh
env HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 ../video_build/kvenv/bin/python v10/production/render_narration.py v10/production/replacement/059/story.json --speed .97
/opt/homebrew/bin/python3 v10/production/replacement/059/render.py
/opt/homebrew/bin/python3 v10/production/replacement/059/verify.py
```
