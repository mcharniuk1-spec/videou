# 027 · Local QA · 1 December 2026

[Full archive cut](027-archive-proof.mp4) · [Edit decision list](027-proof-edl.json) · [Source and licence registry](sources.json) · [Editorial claims](EDITORIAL.md)

| Check | Result |
| --- | --- |
| Facts | Source facts match CBF standings and Article 20. Both sides finished with seven points, one win and zero goal difference. The 11–10 goals-scored comparison decided second place. The 19 October investor agreement appears after the promotion section and uses a separate date banner. |
| Authentic image coverage | 1,110 of 1,304 frames are dated authentic archive pictures, 85.12%. The six originals match the asset registry hashes. The 12 initial frames show the v2 hybrid poster, 0.92%. |
| Original animation | Three complete 72-frame sequences, 216 distinct 1080 × 1920 RGB PNGs. The animation cells use separate scoreboard, football, stadium and fabric layers. Six generated scarf poses support the promotion reveal. The final timeline uses 182 generated frames, 13.96%. [Image generation prompts](art/imagegen-prompts.json) |
| Visual sample | All 22 cuts sampled at their centres. Cut lengths, dates, source labels, legibility, photo identities and protected safe area checked. The shirt visible in the 2023 Roberto Carlos archive carries the Striver football social app mark. [Visual check](qa/027-shot-review.jpg) · [Striver profile](https://striver.football/about) |
| Narration and captions | 131 words across ten beats, 53.728 s dry speech, Brazilian name pronunciation overrides in a UK voice. 46 caption cues of at most three words. Alignment matched 91% of source tokens and timed the rest in the corresponding recorded beat. [SRT](027.srt) |
| Technical | Full file decoded without errors. 1080 × 1920, H.264 yuv420p at 24 fps with 1,304 frames, AAC 44.1 kHz stereo. Picture 54.333 s, container 54.400 s. Fast-start atom ordering verified. Both poster files under 50 MB. [1080 poster](poster.jpg) · [4K poster](poster-4k.jpg) |
| Audio | Measured −14.12 LUFS and −1.55 dBTP. Original 112 BPM synth bed and effects. Main review still needs the required full watch-through and manual listening. |
| Release | Zero cleared seconds of moving footage from either 11 October fixture. This archive version remains local. Exact event replacement candidates and rightsholders are recorded in the editorial file. |

## Rebuild

Run `assemble_plan.py`, then `animate.py` with the existing Pillow environment. Run `narrate.py` through `../video_build/kvenv` and the cached local voice models, then run `render.py` with Pillow and NumPy. The built-in image assets are already saved in `art/`. The rightsholder leads require separate permissions before a documentary cut.
