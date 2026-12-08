# 025 · Ronaldinho and Donati · Editorial QA

**The complete editorial proof renders and decodes. Public release awaits clearance or replacement of the four SVMM excerpts.** Current public metadata identifies the exact upload and uploader. It supplies neither an applicable licence nor underlying-footage ownership. No upload occurred.

| Check | Result |
| --- | --- |
| Master | 53.666667 s. Full 1,288-frame video and audio decode passed. H.264 yuv420p 1080 × 1920 at 24 fps. Stereo AAC 44.1 kHz. Fast-start check passed. [File](025-editorial-proof.mp4) · [FFprobe](qa/ffprobe.json) |
| Authentic film | Four exact-match and match-day windows. 245 frames, 10.208333 s. Entire 16:9 source rectangle preserved with all visible source marks. SSIM 0.9778–0.9930 across selected image regions. All marked as editorial review. [Edit decision list](025-edl.json) · [Verification](qa/verification.json) |
| Main picture | Documentary stills and video cover 83.15%. Licensed real portraits of both players appear on both posters and in the edit. [1080 poster](poster.png) · [4K poster](poster-4k.jpg) |
| Animation | 74 corner frames, 83 passing-sequence frames, 60 bow frames. All 217 distinct intra-sequence PNGs decoded at 1080 × 1920. The corner, goal build-up and bow appear as labelled illustrations. [Artwork](art/README.md) |
| Editorial | Club confirms fixture and result. Rai, Sky, FIFA and El País corroborate the main narrative. The throwback identifies Donati as the debutant in 2010. Zero exact-event public matches in the audited channel list. [Sources and rights](SOURCES.md) |
| Captions | All 122 narration words match in 43 sequenced, non-overlapping ALL CAPS cues. Local ASR token alignment was 81%, with proper names accounting for several differences. No human listening pass recorded by this producer. [SRT](025.srt) |
| Music and effects | Measured −14.06 LUFS and −1.63 dBTP. Original 118 BPM synth, bass and rhythm with individual corner, header, passing, score and interval cues. [Loudness](qa/loudness.txt) · [Audio cues](audio/cues.json) |
| Picture review | Reviewed all 23 midpoints. Sportsbook boards in other source sections were excluded. The poster uses full names in the readable central rectangle. [Contact sheet](qa/final-contact.jpg) · [Upload metadata draft](metadata.txt) |

## Rebuild or update

The editable [story](render-plan.json) is separate from the [picture recipe](picture-recipe.json), which attaches the original path, metadata, hash, release state and selected source times. Replace only the named clips or descriptive labels if a licensed source becomes available. The crop-free picture path and validation stay the same.

Run `voice.py` and `mix_audio.py` with `../../../../video_build/kvenv/bin/python`. Run `python3 render.py` with Pillow, `zsh finalize.sh`, then `python3 verify.py`. The latter checks source identity, reuse labels, captions, geometry, master and art-frame integrity, and compares all moving source pixels against the active part of the finished render.
