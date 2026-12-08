# 162 · Ajax and Madrid · Verified Short

**The 47.54-second neo-synthwave release master renders and decodes in full.** It uses licensed Real Madrid footage and a licensed exact-match Benzema photo. The on-field VAR incident is shown as a labelled schematic. Local production did not upload the master.

| Check | Result |
| --- | --- |
| Master | 1,141 frames, 17 cuts, 1080 × 1920 at 24 fps, H.264 yuv420p and stereo AAC at 44.1 kHz. Full video and audio decode and fast-start passed. [Master](162-match-edit.mp4) · [FFprobe](qa/ffprobe.json) |
| Authentic motion | Seven windows from 13 February 2019, 460 frames and 19.166667 seconds. All active source frames checked inside the encoded vertical export. Whole picture and club crest retained. SSIM 0.9689–0.9886 against the decoded source. Match-day context includes the arena, fans, tunnel, warm-up and Benzema. [EDL](162-edl.json) · [Verification](qa/verification.json) |
| Documentary picture | 73.01% authentic motion or photography, including the dated real photos in the covers and exact licensed photo of Benzema scoring. The three second-half goals appear in a separate score graphic. [1080 poster](poster.png) · [4K poster](poster-4k.jpg) |
| Animation | 75 header, 80 interference and 80 monitor frames. All 235 distinct PNGs decoded at 1080 × 1920. Nine isolated character/action/prop sprites remain editable. [Layered art](art/README.md) |
| Text and evidence | UEFA and match reports confirm the decision, restart, referee and three scoring minutes. No corresponding event in 49 Studio audit rows or 50 public metadata rows, and the production key occurs once in the queue. [Sources and rights](SOURCES.md) · [Dedup check](qa/dupcheck.json) |
| Captions and voice | 114 authored ALL CAPS words match across 40 ordered, non-overlapping SRT cues. The in-video captions use word emphasis after the opening cover. Local ASR token alignment was 83%, with proper names accounting for several differences. No human listening pass recorded by this producer. [SRT](162.srt) · [Word alignment](voice-words.json) |
| Audio | Measured −14.07 LUFS and −1.61 dBTP. Original 114 BPM synth arrangement, crowd and individual football accent effects. [Loudness](qa/loudness.txt) · [Audio cues](audio/cues.json) |
| Visual and release check | Viewed all encoded cut midpoints. The file photos carry their original dates. The exact action is credited as a still. The licensed windows avoid prominent sportsbook graphics. The media source author, licences and changes are listed in the upload description. [Contact sheet](qa/final-contact.jpg) · [Upload metadata](metadata.txt) |

## Rebuild

Run `voice.py` and `mix_audio.py` with `../../../../video_build/kvenv/bin/python`. Run `python3 render.py` with Pillow, `zsh finalize.sh`, then `python3 verify.py`. The latter checks all burned visual cuts, all authored subtitle words, aspect, frame timing, source and portrait hashes, and the complete active picture of every moving source window. [Story plan](render-plan.json) · [Picture recipe](picture-recipe.json)
