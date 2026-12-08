# 081 · Golden Boy 2026 · Short verification

**The 46.54-second Neo-synthwave master is complete.** The film uses the public-domain July World Cup ceremony and depicts the November Golden Boy result with separately dated graphics. Production did not upload this file.

| Check | Result |
| --- | --- |
| Video | H.264 yuv420p, 1080 × 1920 and 24 fps. Stereo AAC at 44.1 kHz. 1,117 frames across 18 shots. Full video and audio decode and fast-start passed. [Master](081-golden-boy.mp4) · [FFprobe](qa/ffprobe.json) |
| Authentic motion | Six intact 16:9 ceremony excerpts with Cubarsí on 19 July. 382 frames and 15.92 seconds. Pixel-level comparison of all footage windows yielded SSIM 0.9601–0.9853, with lower values for the one-frame-shifted controls. Source trims match the previous master. No overlap with 167’s source windows. [Shots](081-edl.json) · [Verification](qa/verification.json) |
| Cover and photos | 74.93% of the edit uses live-action camera footage or authentic photography. The original clean cover occupies the first 14 frames, through 0.583 seconds, and returns from 43.208 to 46.542 seconds. Use **0.35 seconds** for the opening thumbnail. From frames 14 through 68 the camera pushes in on the dated July photo as a separate November voting card fills to 95%. The original six ceremony excerpts begin from frame 69. [1080 poster](poster.png) · [4K poster](poster-4k.jpg) · [Encoded opening and closing](qa/opening-comparison.jpg) |
| Animation | 68 defending, 81 ballot count and 70 historic-defender frames. All 219 PNGs are distinct and decode at 1080 × 1920. Separate character, ball, cards and shield PNGs remain editable. [Layers](art/README.md) |
| Fact and overlap check | Golden Boy vote 475/500, 50 jurors, second defender and fifth Barça winner. FIFA youth award and trophy appearance always dated as July. Zero Cubarsí/Golden Boy title or description candidates across 49 Studio and 50 public entries. One queue key. [Sources](SOURCES.md) · [Overlap](qa/dupcheck.json) |
| Voice and captions | Forty all-caps SRT cues cover all 109 narrated words, in order, within the video. Automatic word alignment was 74.3%. Names and numbers account for several differences. No human listening pass recorded by this producer. [Subtitles](081.srt) |
| Audio | −14.13 LUFS and −1.58 dBTP. Original 112 BPM arrangement, synthetic narration, original football boot, crowd, whistle, ballot, tally and ident cues. SHA-256 checks confirmed the AAC stream and caption file match the previous master. [Loudness](qa/loudness.txt) · [Cue list](audio/cues.json) |
| Picture inspection | All shots inspected via encoded stills. Source-related titles and dates from July appear outside the intact archive picture. Analytic graphics explicitly identify November and the Golden Boy jury total. [Final contact sheet](qa/final-contact.jpg) |

## Rebuild

The picture recipe links directly to the consolidated, checksummed 167 source. Keep its file at the referenced location. The 081 folder holds its own asset photos, generated images, sprites, art frames, captions, audio and render metadata. Rebuild voice and audio with the installed kvenv Python. Use the project’s Pillow Python for render.py and verify.py and zsh for finalize.sh.

[Preview](preview.html) · [Timeline plan](render-plan.json) · [Picture recipe](picture-recipe.json) · [Upload metadata](metadata.txt)
