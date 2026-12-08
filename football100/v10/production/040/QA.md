# 040 · Local QA · 1 December 2026

The full-length archive cut is ready for independent review. Public release awaits clearance for moving footage from Barcelona v Aston Villa on 3 November 2026. Recorded public releases for 040 remain at zero. [Archive cut](040-archive-proof.mp4) · [Edit decision list](040-proof-edl.json) · [Sources](sources.json)

| Check | Result |
| --- | --- |
| Source verification | Matched goals, chronology and final score against the reports from both sides and UEFA. Excluded the contested identities of the player who misplaced the pass and the player who deflected the second goal. [Editorial record](EDITORIAL.md) |
| Real material | 1,061 of 1,239 frames are dated, licensed archive photographs. There are nine photo sources in picture and one further source in the poster. All ten original files match their SHA-256 records. Cleared seconds of moving material from the fixture currently total zero. |
| Generated cuts | Three finished 3.000 s sequences. Each has 72 unique 1080 × 1920 RGB PNGs at 24 fps and six drawn character poses, plus separate football and background layers. The current edit uses 166 generated frames, equal to 13.40%. The first 12 frames are the hybrid poster, equal to 0.97%. [Prompts](art/imagegen-prompts.json) |
| Picture | All 22 shots sampled for framing, photo identity, readable credits and captions. The first render showed a prohibited sideline sponsor in the full 2025 archive photo. Replaced that image in the timed cut and checked the existing sponsor-free poster portrait crop. [Shot review](qa/040-shot-review.jpg) |
| Timing | 51.625 s of picture, 51.700 s container. 127 words across ten beats, recorded dry voice 51.016 s. No shot holds past 3.5 s. |
| Captions | 46 SRT groups, up to three words. Every group uses the approved spelling. The local ASR engine aligned 87% of tokens exactly and timed the rest in the corresponding recorded beat. [Captions](040.srt) |
| Sound | Integrated loudness −14.13 LUFS, true peak −1.43 dBTP. Local Kokoro British voice with name pronunciation overrides and ducked CC0 stems. Manual listening and independent full watch-through still required. |
| Technical | Full file decoded without errors. 1080 × 1920, H.264 yuv420p at 24 fps, AAC stereo at 44.1 kHz. Fast-start atom ordering verified. Both poster sizes passed dimensional checks and are below 50 MB. [1080 poster](poster.png) · [4K poster](poster-4k.jpg) |

## Rebuild

From the `football100` project root. Use the existing Kokoro/Whisper environment `../video_build/kvenv` and a Python with Pillow. The generated originals are already in `art/`.

1. Run `python3 v10/production/040/assemble_plan.py` to rebuild the render plan and source inventory.
2. Run `v10/production/040/animate.py all --png` with Python and Pillow to rebuild the three complete sequences.
3. Run `record_voice.py` then `align_voice.py` with the established Kokoro/Whisper Python and cached models.
4. Run `render_archive_proof.py` with Python and Pillow. Use the measured edit decision list for real-footage replacements. The output name deliberately identifies the archive cut.
