Work in the folder <VIDEO_OPS>/research/football100

You are drawing ALL the animation for 14 vertical football Shorts as a full comic: 318 shots, 13,249 frames, 24 fps, 1080x1920 PNG.

Read before drawing anything:
1. v9/CODEX_V9_MASTER_PROMPT.md - the binding rules: style, story continuity, animation method, scene transitions, frame layout, safety, workflow. Follow all of it.
2. The quality reference images named in section 0 of that file. Open them and look. Your work must match or beat them. The flat code-drawn dolls named as anti-reference are banned.
3. v9/codex/NNN.md - one brief per video: cast, locations, recurring prop, 7 scenes, every shot with its exact frame count, action, expressions, on-screen text, music beat frames.

Non-negotiable:
- Real frame-by-frame animation. For every shot generate at least 3 key drawings (5 to 8 for fast actions), separate character, prop and background layers, and compose every 24 fps frame so that bodies, faces, hands and props really move. A pan or zoom on one still picture is a failed shot. So is a cross-dissolve between two poses.
- Rich yellow-skinned TV-sitcom comic art with realistic anatomy, original characters, respectful recognisable caricatures of the real people. Same face, outfit, prop and location for the whole video: draw v9/art/NNN/_sheet.png first and use it as the reference for every generation.
- One connected story per video, cuts on the music beats, the six drawn scene-to-scene transitions from the master prompt.
- Keep the frame zones free as written (app UI, subtitles, logo and text cards are added later). Do not draw the About Football logo, subtitles or an end card.

Output: v9/art/NNN/sXkY/f0001.png ... fNNNN.png, plus v9/art/NNN/_sheet.png and v9/art/NNN/cover.png. Write only inside v9/art/.

Order: 079, 097, 091, 096, 010, 021, 028, 059, 061, 067, 069, 070, 072, 074.

Per video: brief -> _sheet.png -> storyboard.md -> cover.png -> shots in order -> run: python3 v9/check_art.py NNN --fix -> compare the middle frame of every shot with the reference images and redo weak shots -> note it in v9/art/PROGRESS.md.

Do not ask me questions and do not stop after one video. Continue until every video is done. If you run out of image generation or context, finish the current shot, write v9/art/PROGRESS.md and tell me exactly what is done; when started again, read PROGRESS.md and the checker output and continue. Never fill gaps with simple code-drawn figures or moved still images.

Finished means python3 v9/check_art.py prints "all good". Then reply "ALL v9 ART DONE" with the list of videos, shots, frames and any shot below reference quality.
