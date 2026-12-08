# 145 · Release checks

**ZIDANE WON THREE STRAIGHT. FIVE DAYS LATER HE QUIT.**  
`2018-05-31-zidane-real-madrid-resigns-three-champions`

- Master `145-zidane-left-after-three.mp4`. 28.250 seconds, 678 frames, 1080×1920 H.264 `yuv420p`, CFR 24 fps and 44.1 kHz AAC stereo. Fast-start and complete error-free decode. Audio measured −14.1 LUFS integrated and −1.5 dBTP.
- 21 contiguous picture windows, including 13 tighter vertical or partial-height native framings at natural geometry. Every frame’s unmasked central picture matched its stated native Real Madrid source window. The original source-crest region is verified against the encode independently of the face region. Native media ranges did not repeat. The unedited source audio is absent.
- 627 of 678 frames (92.478%) are conservatively counted as clean moving real footage after excluding the 14 opening hook frames and all 37 illustrated frames. The original source itself moves underneath all overlays. No still-only frames or near-identical clean output frames. Generated illustration covers 37 frames (5.457%). The three separately animated cups and Zidane cel appear under real training. The layered original pack also has standalone Pérez and stadium-tunnel art, and a 37-frame transparent sequence.
- Opening has the actual Zinédine Zidane, a 14-frame cover hook, and film movement from frame 0. Thumbnail sample frame 10 at 0.417s. The 1080 and 4K covers use the dated authentic January 2016 appointment of Zidane with Florentino Pérez, an uncropped camera picture with intact crest, separately layered editorial tunnel and cups, and the registered About Football logo.
- Read 35 uppercase British English SRT cues back against timed speech. Titles, causal sequence, 3–1 result and five days were checked against FIFA, UEFA and the club. The original match broadcast is absent. The exact resignation and reappointment press camera reuses were not licensed. The date labels identify Madrid’s 31 May club tribute and March 2019 welcome and make the pictured January 2016 appointment distinct. No reused frames with the 158 Bale/Kyiv package.
- `metadata.txt` has the uppercase title, audience-facing editorial description, original licensed-source credits, public links and `AboutFootball.uk`. `preview.html` links to both cover sizes, the playable vertical film, captions and the source review. No external publication took place from this package.

`qa/verification.json` provides measured stream, cue and per-shot pixel comparisons. `motion-coverage.json` provides the verified frame counts and version digest.

SHA-256 `74f591253bf32c3dad216b4c6fc88c012aa8a1219126f10030ef47e7f928c627`.

## Release picture revision

- The entire original Codere shot was replaced at 19.958–21.375 s with a wide Real Madrid camera angle. Its full original image and club mark stay visible. A separate black interruption was replaced with a running player. The two welcome-compilation boundaries now retain only the correct January 2016 presentation and the 2019 montage portrait. No match or unrelated celebration entered either window.
- `qa/clean-native-audit-1.jpg` through `qa/clean-native-audit-5.jpg` check five native source samples for each of the 21 windows. `qa/revised-encoded-windows.jpg` shows the start, midpoint and end of all four revised export ranges. The final visual review found no readable sportsbook mark. Adjoining illustrative or editorial textures are as sourced.
- All frame presentation timestamps advance at exactly 24 fps. Decoded soundtrack matches the earlier version (PCM MD5 `bd33ffbd8d52b8799b1efbc00bf63d83`), and the SRT matches byte for byte. `SHA256SUMS` and the canonical release coverage revalidated, including the two cover images.
