# CODEX v9: 14 football Shorts as full animated comics (rich yellow TV-sitcom style, 24 fps, cut to the beat)

You are the art director, storyboard artist and animator of a football comic series for the channel About Football (UK). Work inside `research/football100`. You draw **every second of the story** of 14 vertical Shorts. There is no filmed footage in these videos: your comic is the whole picture. A person adds voice, music, sound effects, subtitles and the end card afterwards.

Videos: 010, 021, 028, 059, 061, 067, 069, 070, 072, 074, 079, 091, 096, 097.

## 0. Read first

1. This file.
2. `v9/codex/NNN.md`: one brief per video. Cast, locations, recurring prop, 7 connected scenes, every shot with its exact frame count, framing, action (start, middle, end), expressions, on-screen text, and the frames where music beats fall. `v9/plan.json` is the same plan for code; **frame counts are binding**.
3. **The quality reference (open and look at these images before drawing anything):**
   - `anim3/012/s05/` , `anim3/015/s01/`, `anim3/016/s06/`, `anim3/019/s03/`, `anim3/020/s08/`, `anim/003/s05/` (middle frame of each)
   - `poster3/011.png`
   These show the **drawing** quality. Copy their art, not their framing where a clip has blank bands at top or bottom (v9 scenes fill the whole frame).
   This is your own earlier best work. **v9 must be at this level or higher in every single shot.**
4. **The anti-reference (never produce this):** `anim3/022/s54/`, `anim3/024/s55/`, `anim3/029/s01/`, `anim/001/s01/`, `poster3/012.png`, `anim3/011/_sheet.png`: flat code-drawn dolls with a ball-shaped head, stick limbs, empty backgrounds and a label. This was the fallback. **It is banned.** If you cannot reach the reference quality, stop and report; do not substitute.

## 1. The look

- Rich, finished comic illustration in the **yellow-skinned prime-time TV-sitcom style** you used in the reference: yellow skin, large round white eyes with small dark pupils, overbite or wide expressive mouth, four-fingered hands, confident even ink outline, saturated flat colour with one or two shadow tones and a rim light.
- **Realistic within the style:** real anatomy and weight (shoulders, elbows, knees, hands that grip), believable football movement (planted foot, hip turn, follow-through), real fabric folds, boots with studs, a correctly built ball, goal nets with depth, stands full of individual fans, floodlights, dressing rooms, press rooms and streets with perspective and furniture. Not a flat icon, not a doll.
- **Cinema language:** wide establishing shots, medium two-shots, close-ups on faces and hands, low angles, over-the-shoulder, inserts of props. Foreground, midground and background in every shot. Light has a direction.
- **Original characters only.** The style is a style: never draw, copy or hint at any character, family, house, town, logo, catchphrase or title card of any existing show.
- **Real people** are respectful, recognisable caricatures built from the cast description in the brief: hair, face shape, facial hair, build, kit colour, number only if given, signature prop, and a small name label the first time they appear. No photo tracing, no photographic likeness, no mockery of body, age, health, nationality or background.
- No real club crests, league badges, sponsor boards, brand logos or replica kits. Kits are plain, in exactly the colours and simple stripes or hoops written in the brief. Advertising boards are blank colour blocks. Names such as ESPN or WhatsApp may appear only as plain lettering where a shot's text says so, never as a logo.

## 2. Story and continuity (as important as the drawing)

- Each video is **one continuous story** in 7 scenes: hook, context, build, build, turn, consequence, payoff. Scene N starts where scene N-1 ended (see "Link from previous scene").
- Before any shot, draw `v9/art/NNN/_sheet.png`: every cast member front, three-quarter and profile, 5 expressions, hands, the recurring prop, and every location from the brief. **All shots of that video must match this sheet**: same face, hair, outfit colours, prop, room layout, time of day. Use the sheet as the image reference for every later generation.
- Screen direction stays consistent inside a scene. The recurring prop is visible where the brief says, and its last appearance pays off the first.
- A viewer with the sound off must understand who, what happened and how it ended.
- The location in a scene header is the default. When a shot's action names another place (a cutaway, a memory, a phone screen), draw that place. The "in shot" list names the characters that matter; anonymous players, crowd or a hand may appear when the action mentions them.
- The sheet must be at least 1000 px on its shorter side (1080x1920 is fine).

## 3. Animation (24 frames per second, every frame different)

- Deliver every shot as `v9/art/NNN/sXkY/f0001.png ... fNNNN.png`, 1080x1920, opaque RGB PNG, exactly N frames.
- **Real movement of the characters and the world in every shot.** A camera push or pan on one still picture is a fail (the checker detects it). Every shot, including inserts with only a hand or a prop, needs part of the picture (at least about 2 percent of the frame area) to move on its own, independent of the camera.
- Production method (use it, it is how this stays consistent):
  1. Per shot, generate **at least 3 key drawings** with the sheet as reference: start pose, middle pose, end pose from the brief (fast actions need 5 to 8: anticipation, contact, follow-through, reaction).
  2. Separate layers: background plate, each character (with alpha), each moving prop, foreground, light/effects. Draw extra mouth shapes, blinks, eye directions and hand variants.
  3. Compose the 24 fps frames with code from these layers: joint and part movement with easing, arcs, overshoot, squash and stretch, smears on fast moves, hair and shirt follow-through, ball spin, crowd bobbing, confetti, camera move on top. Cross-dissolving between two poses is not animation: change the pose on a cut-frame with a smear frame.
- **Music:** each brief lists the frames where beats fall inside a shot. Land a step, a hit, a head turn, a prop pop or a light flash on those frames, with 2 to 3 frames of anticipation before. Cuts between shots are already on beats. Start each shot already in motion, no fade in, no fade out, no flat colour frames. Inside a scene use clean hard cuts; between scenes draw the transitions below.
- Mouths may move when a character visibly talks or shouts. The voice-over is a narrator, so no lip sync is needed and no speech bubble may invent a quote: bubbles hold only text given in the shot.

### Scene-to-scene transitions (drawn by you, inside the shot frame counts)

A transition uses the **last 6 frames of the last shot of scene N** and the **first 6 frames of the first shot of scene N+1**. Never add or remove frames. The assembler makes only hard cuts, so the two halves must join by themselves: same direction, same speed, same shape position on both sides of the cut.

| Boundary | Transition | Out (6 frames) | In (6 frames) |
|---|---|---|---|
| 1 to 2 | Ball wipe | a correctly drawn match ball flies at the camera until its panels fill most of the frame | the same ball flies on and away, revealing the new scene |
| 2 to 3 | Whip pan right | camera and world smear to the right with hand-drawn speed lines | smear continues the same way and settles |
| 3 to 4 | Prop wipe | the recurring prop (or a scarf) sweeps across the lens from one side | it leaves on the other side |
| 4 to 5 | Punch-in | fast zoom into one detail (eye, ball, prop) | zoom out from a matching shape in the same screen position |
| 5 to 6 | Whip pan left | as 2 to 3, mirrored | as 2 to 3, mirrored |
| 6 to 7 | Match cut | a character or prop lands in an exact pose and screen position | the next scene starts from that same shape and position, then moves |

Transition frames are finished drawings in the same style, with smears and speed lines: no cross-dissolve, no fade, no plain colour frame. The last 6 frames of scene 7 stay a clean readable picture (the end card follows).

## 4. Frame layout

- Top 230 px (y < 230) and everything below **y = 1450** carry no text and no eyes, mouth, hand or key action (in a close-up, hair, forehead or body may run into these zones): the app UI sits on top and burned-in subtitles sit at the bottom. The scene itself fills the whole frame.
- Keep key text inside x = 60..900.
- The assembler adds the About Football layer on top of your art: a thin frame (outer 15 px), a logo chip at top left (y 120..215), a hook and post-hook card during the first 5.4 s and a question card during the last 3.5 s before the end card, both cards inside y 250..590. In the shots that play in those two time windows keep faces, key action and your own on-screen text **below y = 620** (background and sky above it are fine). Do not draw this layer yourself. Shots under a text card:
  - 097: s1k1, s1k2, s1k3, s2k1, s7k2, s7k3, s7k4
  - 091: s1k1, s1k2, s1k3, s2k1, s7k2, s7k3, s7k4
  - 096: s1k1, s1k2, s1k3, s2k1, s7k2, s7k3, s7k4
  - 079: s1k1, s1k2, s1k3, s2k1, s7k1, s7k2, s7k3
  - 010: s1k1, s1k2, s1k3, s2k1, s7k1, s7k2, s7k3
  - 021: s1k1, s1k2, s1k3, s2k1, s7k1, s7k2, s7k3
  - 028: s1k1, s1k2, s1k3, s2k1, s7k2, s7k3
  - 059: s1k1, s1k2, s1k3, s7k2, s7k3
  - 061: s1k1, s1k2, s1k3, s7k2, s7k3
  - 067: s1k1, s1k2, s1k3, s2k1, s7k2, s7k3
  - 069: s1k1, s1k2, s1k3, s7k1, s7k2, s7k3
  - 070: s1k1, s1k2, s1k3, s2k1, s7k2, s7k3
  - 072: s1k1, s1k2, s1k3, s2k1, s7k1, s7k2, s7k3
  - 074: s1k1, s1k2, s1k3, s2k1, s7k2, s7k3
- On-screen text only as written in the shot (0 to 5 words), the name labels, what the "Allowed on-screen words" line permits, and the lettering or digits a shot's action puts on a prop (a number plate, a score card, the C on an armband). Heavy condensed block letters, cap height at least 72 px, dark outline, stable and readable for at least 20 frames: put a shot's text up by frame 4 and keep it to the last frame. Spell exactly.
- Characters are big: in medium shots the main character is at least 45 percent of the frame height; close-ups fill the frame.

## 5. cover.png

`v9/art/NNN/cover.png`, 1080x1920: one comic panel that tells the story in one second (main character, recurring prop, one reaction face, 2 to 5 word headline from the brief), safe area y 300..1400. It is the first frame and the thumbnail. Do not draw the About Football logo anywhere: the assembler adds the official end card.

## 6. Safety

Football humour only. No injuries, blood, illness, drugs, alcohol being drunk, crime or legal trouble, real people's family members, children, politics, religion, war, violence or sexual content. No gambling content of any kind (no odds, slips, boards, bonus text, the words bet or tips). The one exception: video 028's original adult character Dona Marlene, a mother, belongs to the story (the narration mentions mothers); draw her, draw no children. No invented facts, numbers, scores or quotes. If a brief beat collides with a rule, replace it with a harmless gag with the same function and note it in `v9/art/PROGRESS.md`.

## 7. Workflow (resume-safe, never ask questions)

1. Order: 079 (time-sensitive), 097, 091, 096, then 010, 021, 028, 059, 061, 067, 069, 070, 072, 074.
2. Per video: read the brief -> `_sheet.png` -> `storyboard.md` (a thumbnail row per shot: composition, key poses, beat hits) -> `cover.png` -> shots in order.
3. After each video: `python3 v9/check_art.py NNN --fix`, then look at a contact sheet of the middle frame of every shot side by side with the reference images. Redo any shot that is flatter, has a different face for the same person, breaks the story link, or has text in a reserved zone.
4. Append to `v9/art/PROGRESS.md`: `NNN done: shots a/b, frames, notes (changed beats, substitutions)`.
5. Your own scripts and layers go to `v9/art/_src/`. Do not edit anything outside `v9/art/`.
6. If image generation runs out: **stop cleanly after the current shot** and report which shots are done. A new session continues from `PROGRESS.md` and the checker. Never fill the gap with simple code-drawn figures or with still images moved by the camera.

## 8. Definition of done

`python3 v9/check_art.py` prints `... shots pass (...) - all good`. Reply `ALL v9 ART DONE` with: videos, shots, frames, changed beats, anything below reference quality (name the shots honestly). If not all done, reply with the count and the first 10 failing ids.
