# 091 replacement · Cristiano Ronaldo at Belém · Release QA

**The 48.21-second master is complete.** It uses first-hand LUSA ceremony and interview coverage, with an original Portuguese clip and its English translation. No upload occurred in this production lane.

| Check | Result |
| --- | --- |
| Master | 1,157 frames, 17 cuts, 1080 × 1920 H.264 yuv420p at 24 fps, AAC stereo 44.1 kHz. Fast-start and full FFmpeg decode passed. The AAC track hash matches the previous cut after the opening retime. [Master](091-ronaldo-belem.mp4) · [Probe](qa/ffprobe.json) |
| Authentic motion | Eleven distinct Belém camera excerpts, 754 frames and 31.416667 seconds. Every resized source frame is compared with the active rectangle of the final video. Original Portuguese name straps remain present. [Edit decision list](091-edl.json) · [Verification](qa/verification.json) |
| Original audio | Ronaldo’s source audio is retained from 19.500–22.500 s of the LUSA original and starts at output frame 565. Mechanically checked against the dry dialogue and the encoded audio with a separate nonmatching control. Music and effects are silent during his quote. The labelled English translation reads “That would be a dream.” [Portuguese source alignment](qa/lusa-pt-readback.json) · [Quote frame](qa/original-quote.jpg) |
| Posters and real stills | Actual 20 January LUSA frames of Ronaldo, Cavaco Silva and their handshake. Independently checked 1080 × 1920 and 2160 × 3840. The clean opening cover occupies frames 0–13. Belém motion starts at frame 14. The cover returns from 45.0 seconds for 3.208 seconds. [1080 cover](poster.png) · [4K cover](poster-4k.jpg) · [Clean embedded cover at 0.35 seconds](qa/embedded-cover.jpg) |
| Art | 235 distinct PNGs across trophies, Ghana winner and opening defeat. All decode at 1080 × 1920. Athlete sheets and seven separated sprites remain editable. [Layers](art/README.md) |
| Captions | 43 ALL CAPS cues cover all 126 authored English words, including the translation, with ordered timing. The English guide aligned at 87%. The actual Portuguese source was independently transcribed offline. [Caption track](091.srt) |
| Music and effects | Original 119 BPM score, speech ducking, medal and score accents, impact, crowd and whistle. [Audio cues](audio/cues.json) · [Measured loudness](qa/loudness.txt) |
| Editorial | FIFA and UEFA verify the January honour and match outcome. The Portuguese Presidency verifies the Belém ceremony. 104 queue rows, 100 legacy stories, two v9 manifests, the 49-entry Studio audit and 50 public entries were searched without a matching event. [Claims and rights](SOURCES.md) · [Dedup](qa/dupcheck.json) |
| Visual and preview | Checked actual encoded shots, cover safe area, source-name marks, separated date labels, group table and all local preview links. [Contact sheet](qa/final-contact.jpg) · [Preview](preview.html) |

## Reproduce

Run voice.py and mix_audio.py with the existing kvenv Python. Run render.py with the project Pillow Python, then finalize.sh and verify.py. The project keeps the LUSA original, source checksums, timings, portraits, original assets, frame sequences and audio stems inside this folder. [Story plan](render-plan.json) · [Picture recipe](picture-recipe.json) · [Upload metadata](metadata.txt)
