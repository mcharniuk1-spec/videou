# Slot 116 delivery QA

**Title** PEP LEFT NASRI OUT. THEN HE ASKED HIM TO STAY.

**Event key** `2016-08-31-guardiola-samir-nasri-man-city-sevilla-loan`

**Master** `export/116-nasri-pep.mp4`, SHA-256 `bd0808b2c33ae8833430fe2914c61c66064549fd7e420b613f9b037b5369b19c`. The clean embedded cover is at 00:00.35. Separate 1080×1920 and 2160×3840 photo covers. The upload metadata contains only the exact TITLE and DESCRIPTION sections. `operator.json` holds delivery fields. The English CAPS SRT has 30 one- to three-word cues.

- 28.041667 s, 673 frames, portrait H.264 1080×1920 at constant 24 fps, BT.709, stereo AAC 44.1 kHz. Full decode ran with `ffmpeg -xerror`. All 673 video timestamps lie on the exact frame grid. Audio measured −14.94 LUFS integrated and −2.19 dBTP.
- 24 distinct native camera windows. 663 moving frames including the accent. Canonical coverage excludes the initial 10 photo cover frames and every one of the 20 illustrated frames, giving 643/673 (95.5423%) strict real moving imagery and 20/673 (2.9718%) animation. No additional still insert. The strict canonical checker validated numbers, exact schema and SHA.
- Every source panel is decoded from the finished export and compared to its original image. The lowest mean intra-shot motion read was 0.089 luma units at 96×54 downsampling. All 24 camera windows passed optical and source readback. The editor reviewed the all-shot thumbnail contact and both portrait-source photos, then chose the unobstructed Bayern-era Guardiola photo and labelled it 2014. The retained studio frame keeps the ZACK producer mark. The 2021 Etihad location and April 2023 interview are dated to distinguish them from the narrated 2016 events.
- Exact original line from Nasri from 2:05:33.201–2:05:35.066 in the original full 2023 interview. The licensed 1.865-second French quote has English subtitles in three sync groups. Post-mux checks confirm the original-camera comparison within 6 ms at three intervals and a processed voice-to-master correlation above 0.999 at zero shift. Original audio and VO lead the separately composed music and foley.
- Source windows omit the creator’s third-party photo montage, sponsor segments, and all non-cleared film. Story facts and grants are in `SOURCE-REVIEW.md`. The original Romário TV and Mumbai camera holds are separately documented in `scout/SOURCE-SCOUT.md` with licensed alternatives inspected.

Reproduce the edited picture and audio with `voice.py`, `render.py` and `sound.py`. Recheck with `verify.py`, `check_native_motion.py`, `verify_delivery.py`, and `../../check_motion_coverage.py`. Preview frame contact and verification evidence are saved in `qa/`. The source and release package is ready for the channel owner’s release queue.
