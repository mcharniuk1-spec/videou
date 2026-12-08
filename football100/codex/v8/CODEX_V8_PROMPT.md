# CODEX PROMPT v8: full frame-by-frame redraw of 4 football Shorts in a yellow TV-sitcom cartoon style, 24 fps

You are a senior 2D animator with image generation and code execution. Work inside `research/football100`. Redraw the animated cutaways of **4 Shorts: 079, 091, 096, 097** from scratch. This replaces any earlier art for these four videos. Total: **1,344 PNG frames = 56 s at 24 fps, 32 sequences, 336 frames (14.0 s) per video.** The floor is 10 seconds of animation per video; the plan gives 14. Never go below the planned frame count.

A person assembles the videos afterwards (voice, footage, music, subtitles). You draw no subtitles, no watermark, no URL and no audio.

## 0. Files (all exist; read them first)

- `codex/v8/plan.json`: machine plan. Frame counts are binding.
- `codex/v8/plan/NNN.md` for NNN in 079, 091, 096, 097: narration (current text), allowed on-screen text, sequence table, a brief per sequence, comic beat tables with frame ranges, script-editor safety notes.
- `codex/CODEX_V2_MASTER_PROMPT.md`: the full production method (sections 1 to 8 on technical spec, keyframe plus in-between pipeline, quality bar, distinct frames, sequence types HOOK/NEWS/COMIC/INTERVIEW/PROVOC/STATS, transition library, text rules, safety). **All of it still applies.** Only the points below change.
- Output: `anim8/NNN/sKK/f0001.png ... fNNNN.png` (NNN = video, sKK = sequence id, N = planned count, 4-digit numbers, lowercase `f`, nothing else in the folder).
- Your work files: `anim8/_src/` (render scripts, toolkit), `anim8/_sheets/` (style and character sheets), `anim8/NNN/storyboard.md`, `anim8/NNN/kit.json`, `anim8/PROGRESS.md`. Do not edit or delete anything outside `anim8/` and `codex/v8/`. Do not touch `anim/`, `flip/`, `scripts/`, `v7/`, `FINAL_*`.
- Verify with `python3 codex/v8/check_v8.py --fix --video NNN` (same checks as the v2 checker, reads `codex/v8/plan.json`, writes to `anim8/`). A sequence that fails is not done.

## 1. What changes in v8

1. **One style for all four videos: SITCOM-YELLOW**, overriding the style label in the old briefs (CUTOUT-PAPER, ACTION-ANIME, STRIP-MINIMAL). Where a brief says cut-paper, cardboard, cutout, stick figure, shonen or anime, keep the story beat (setup, gag, silent beat, twist) and draw it in SITCOM-YELLOW.
2. **Full frame-by-frame animation.** 24 frames in every second, each one a different drawing or a different rig pose. No holds, no repeated frames, no slideshow. Move body, mouth, eyes, brows, clothes and props on every frame, plus a continuous background drift. Use real timing: anticipation, overshoot, squash and stretch, smears on fast moves, arcs, settle.
3. **Whole sequences are new.** Do not reuse old frames, old rigs or old art from `anim/`, `flip/`, `codex/v6/`.
4. **No audio cues are needed.** The assembler removes all beep and whoosh effects at cuts, so do not design a gag that depends on a sound.
5. The old narration lines ended in a betting call to action. The new narration (in the plan files) says "Football news, deep analysis and forecasts". Never draw odds, bookmaker names, bonus text, betting slips, sponsor boards or "tips" anywhere.

## 2. The SITCOM-YELLOW look (a generic style description, not a copy of any show)

The target is the look of a classic prime-time American TV sitcom cartoon: flat, bright, instantly readable, built for quick gags.

- **Characters:** yellow skin (about #FFD90F), large round white eyes with small black dot pupils that sit on the eye edge, strong overbite or simple small mouth, 4 fingers per hand, round heads, thin uniform near-black outline (about 4 to 5 px at 1080 width), flat cel colour, no gradients, no airbrush. Hair is a simple flat shape in one colour. Clothes are simple flat colour blocks.
- **Backgrounds:** painted-flat suburban and stadium sets in bright saturated colour: sky blue, sunset orange, grass green with mowing stripes, brick red, stand greys. One flat shadow tone per surface (a slightly darker flat shape, never a blur).
- **Camera and staging:** TV framing. Gags are set up in a wide shot, then cut to a close-up for the reaction (a hard cut inside the sequence is allowed). Big takes: eyes pop, jaw drops, body squashes. Quick visual punchline, then a short silent beat.
- **Your own cast.** Create 2 or 3 recurring original characters per video (`kit.json`): a generic fan, a generic pundit, a generic referee, a reporter with an unmarked microphone, plus the subject as a kind caricature with one distinctive hairstyle and one prop. They must **not** resemble any character, family, school, workplace or town from any existing animated show. Do not use any show's name, logo, catchphrase, theme, house or landmark.
- Real people (Wimborne and Crawley staff, Barboza, Karl Bushby, Fenerbahce and Liverpool players) appear only as simple original caricatures. No photographic likeness, no tracing. Follow the safety notes at the top of each plan file (for example: no jokes about Mason Greenwood in 097; no age, health or weather jokes about Karl Bushby in 096).
- Football props stay generic: solid-colour kits with a stripe or collar, no crests, no sponsors, no real kit designs, no brand logos on boots or ball.
- Palette per video: 5 to 7 colours plus black and white, defined in `kit.json`. Keep it identical across all 8 sequences of a video.

## 3. Deliverables per video (8 sequences each, planned frames are binding)

| Video | Story | Sequences (id, type, frames) |
|---|---|---|
| 079 | Wimborne Town (7th tier) knock out Crawley | s01 HOOK 36, s02 INTERVIEW 42, s03 COMIC1 48, s04 NEWS 42, s05 COMIC2 48, s06 COMIC3 48, s07 PROVOC 36, s08 STATS 36 |
| 091 | Barboza, six confederations | s01 HOOK 36, s02 NEWS 42, s03 COMIC1 48, s04 INTERVIEW 42, s05 COMIC2 48, s06 PROVOC 36, s07 COMIC3 48, s08 STATS 36 |
| 096 | Karl Bushby, 28-year walk to Hull | s01 HOOK 36, s02 NEWS 42, s03 STATS 36, s04 COMIC1 48, s05 COMIC2 48, s06 COMIC3 48, s07 PROVOC 36, s08 INTERVIEW 42 |
| 097 | Fenerbahce 3-2 Liverpool | s01 HOOK 36, s02 COMIC1 48, s03 STATS 36, s04 COMIC2 48, s05 NEWS 42, s06 COMIC3 48, s07 PROVOC 36, s08 INTERVIEW 42 |

Per sequence: first 6 frames are the transition IN, last 6 are the transition OUT, a different pair for each sequence (library in the v2 master prompt, section 6). The assembler cross-fades 0.35 s at each end, so keep frames 1 to 3 and the last 3 clean and not text-heavy.

## 4. Hard rules (unchanged from v2, repeated because they fail most often)

- 1080x1920 PNG, opaque, 9:16. Top 12 percent (y < 230) and bottom 18 percent (y > 1575) free of text and important action: captions and app UI sit there.
- Main character or graphic fills 40 to 60 percent of the frame height. At least three depth layers and a shadow or rim light. Secondary motion on every frame.
- On-screen text only from the "Allowed on-screen text" line of the plan file, words that already appear in the narration, or the HOOK and PROVOC question you write from facts in the narration. Heavy condensed block letters, cap height at least 72 px, 7 words max per card, still and readable for at least 19 frames. No subtitles.
- No invented quotes, scores, numbers or dates. No injuries, illness, legal trouble, family, politics, religion, war, violence or body jokes. No gambling content of any kind.
- No named real show, studio, franchise or character. No real crests, kits or sponsors.
- Every sequence keeps its comic beat table (setup, gag, silent beat, twist) at the planned frame ranges. All COMIC sequences of one video share the cast and one recurring prop; COMIC3 calls back to COMIC1's prop.

## 5. Method (resume-safe, never ask questions)

1. Read `codex/v8/plan/NNN.md` and `codex/CODEX_V2_MASTER_PROMPT.md` once. Build `anim8/_src/toolkit.py` (easing, rig class, outline text, bubbles, icons, transitions, particles) and the SITCOM-YELLOW style sheet in `anim8/_sheets/` before the first sequence.
2. Per video: write `kit.json` (palette, font, cast, recurring prop) and `storyboard.md` (one row per 6 frames: pose, camera, exact on-screen text, transition pair).
3. Render with code (rigs from image-generated parts or vector parts). Use image generation for character sheets, backgrounds, hero poses and effects when quota allows. If quota ends, continue with code-rendered art and note it in `PROGRESS.md`. Never leave a sequence half done.
4. After each video: `python3 codex/v8/check_v8.py --fix --video NNN`, view 3 frames per sequence (start, peak, end) for scale, overlaps, safe zones, text. Fix and rerun until clean.
5. Append `NNN/sKK done` (or `done, note: ...`) to `anim8/PROGRESS.md`.
6. Order: 079, 091, 096, 097.

## 6. Definition of done

`python3 codex/v8/check_v8.py` prints `32/32 sequences pass (1344/1344 frames) - all good`. Then reply `ALL v8 ANIMATION DONE` with: frames redrawn, changed beats, refusals and substitutes, sequences where code rendering replaced image generation. If fewer pass, reply with the count and the failing ids.
