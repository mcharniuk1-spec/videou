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

---

# APPENDIX: the 14 video briefs (same text as v9/codex/NNN.md; if they differ, the files in v9/codex win)

# 097: Liverpool led twice in Istanbul and lost

**Logline:** A Liverpool fan carries his PERFECT sign into Istanbul, raises it twice, and brings it home needing an amendment.
**Recurring prop:** A red cardboard sign on a stick reading PERFECT, with blank space underneath
**Music:** 120.0 BPM; one beat = 12.0 frames. Cuts below already sit on beats.
**Frames to deliver:** 888 (37.0 s) in 23 shots, plus cover.png and _sheet.png

## Cast (draw these exact people in _sheet.png first)
- **The travelling fan (original)** (`fan`, original character): Liverpool supporter whose sign carries the story. Look: Adult man, long yellow face, sandy quiff, big ears, thin and excitable Outfit: Plain red scarf and red bobble hat, grey coat Signature prop: The PERFECT sign
- **Trey Nyoni** (`nyoni`, real person: kind caricature): Liverpool scorer. Look: Young adult, yellow-sitcom caricature with a warm deeper-amber shade; short dark hair, soft oval face, clean-shaven, slim build Outfit: Plain all-red kit, no crest, no number Signature prop: A ball tucked under one arm
- **Alexander Isak** (`isak`, real person: kind caricature): Liverpool scorer. Look: Yellow-sitcom skin; warm deeper-amber shade; short dark hair, long narrow face, tall and slender Outfit: Plain all-red kit, no crest, no number Signature prop: Arms-wide celebration
- **Vedat Muriqi** (`muriqi`, real person: kind caricature): Fenerbahce substitute who scores. Look: Yellow-sitcom skin; short dark hair, strong square jaw, full dark beard, very tall and broad Outfit: Plain yellow-and-navy striped kit, navy shorts, no crest, no number Signature prop: A bright training bib he pulls off

## Locations
- `away_street`: Istanbul evening street leading to the stadium, harbour lights and a suspension bridge in silhouette, no religious buildings
- `away_end`: Upper corner of a packed floodlit stadium where the red-clad fan stands among yellow-and-navy seats
- `pitch`: Floodlit pitch with a goal and a wordless lamp scoreboard: red lamps and yellow lamps
- `bench`: Touchline bench area beside the same pitch
- `stadium_exit`: The same street outside the stadium after the match, litter-free pavement under a lamp post

## Allowed on-screen words
Only the text given in a shot, the card lines (Led twice, lost | Perfect start | Nyoni and Isak | Back both times | From the bench | First points | Perfect until Istanbul), words and numbers of the narration, and the name label of a real person.

## cover.png (first frame and thumbnail)
One comic panel that tells the story at a glance: the main character large, the recurring prop, one reaction face. Headline: **Led twice, lost** (2 to 5 words, huge). Safe area y 300..1400.

## Scene 1 (hook) 0.00-5.00 s, location `away_street`
Voice-over: "Liverpool went to Istanbul looking perfect, led twice, and still came home beaten." (voice starts 0.10 s)
Link from previous scene: Opening image.
What happens: The fan marches to the ground with his pristine PERFECT sign; a gust folds it over.

### s1k1: 36 frames -> `v9/art/097/s1k1/f0001.png ... f0036.png`
- Framing: close-up; camera: Tilt up with the sign; in shot: fan
- Action: START The fan polishes the red sign with his sleeve -> MIDDLE He kisses the top of it -> END He hoists it above his head
- Expressions: Adoring, then triumphant
- On-screen text: Perfect
- Beats inside the shot at frames: 1, 13, 25 (land a pose, a hit or a prop move on these)

### s1k2: 48 frames -> `v9/art/097/s1k2/f0001.png ... f0048.png`
- Framing: wide; camera: Track behind him, then crane up; in shot: fan
- Action: START He struts down the street towards the floodlights -> MIDDLE Yellow-and-navy scarves stream the same way around him -> END He stops at the gate, tiny under the stadium
- Expressions: Cocky, then a small gulp
- On-screen text: Istanbul
- Beats inside the shot at frames: 1, 13, 25, 37 (land a pose, a hit or a prop move on these)

### s1k3: 36 frames -> `v9/art/097/s1k3/f0001.png ... f0036.png`
- Framing: insert; camera: Quick push-in; in shot: fan
- Action: START The sign stands upright against the sky -> MIDDLE A gust bends its top corner -> END He slaps it flat but a crease stays
- Expressions: Eyes dart nervously
- On-screen text: Led twice, lost
- Beats inside the shot at frames: 1, 13, 25 (land a pose, a hit or a prop move on these)

## Scene 2 (context) 5.00-11.00 s, location `away_end`
Voice-over: "They had won their opening Champions League games, including a four-three against Villarreal. Calm? Not very." (voice starts 5.07 s)
Link from previous scene: Inside the gate he smooths the creased sign and remembers how it got its word.
What happens: Climbing to his seat, he relives the run: a wild Villarreal game plays as a memory bubble above the sign.

### s2k1: 48 frames -> `v9/art/097/s2k1/f0001.png ... f0048.png`
- Framing: medium; camera: Rise with him up the steps; in shot: fan
- Action: START He climbs the steps pressing the crease out -> MIDDLE He finds his spot and plants the sign -> END A thought bubble puffs up from it
- Expressions: Reassuring himself
- On-screen text: Perfect start
- Beats inside the shot at frames: 1, 13, 25, 37 (land a pose, a hit or a prop move on these)

### s2k2: 48 frames -> `v9/art/097/s2k2/f0001.png ... f0048.png`
- Framing: wide; camera: Whip pans end to end; in shot: fan
- Action: START In the bubble a ball ping-pongs between two goals, red against plain yellow-shirted opponents -> MIDDLE Goals fly in at both ends -> END The red side raises arms, exhausted
- Expressions: Memory players frazzled
- On-screen text: four-three against Villarreal
- Beats inside the shot at frames: 1, 13, 25, 37 (land a pose, a hit or a prop move on these)

### s2k3: 48 frames -> `v9/art/097/s2k3/f0001.png ... f0048.png`
- Framing: close-up; camera: Slow push-in; in shot: fan
- Action: START He has chewed his scarf during the memory -> MIDDLE He spits out a woollen thread -> END He forces a confident smile
- Expressions: Frayed, pretending to be calm
- On-screen text: Calm? Not very.
- Beats inside the shot at frames: 1, 13, 25, 37 (land a pose, a hit or a prop move on these)

## Scene 3 (build) 11.00-16.50 s, location `pitch`
Voice-over: "In Istanbul, Nyoni and Isak both scored, and twice Liverpool had their noses in front." (voice starts 11.23 s)
Link from previous scene: He looks down from his spot to the pitch as the match gets going.
What happens: Both Liverpool scorers celebrate; the red lamps show their side in front, twice, and the sign shoots up.

### s3k1: 48 frames -> `v9/art/097/s3k1/f0001.png ... f0048.png`
- Framing: wide; camera: Follow the ball into the goal; in shot: nyoni, isak
- Action: START Nyoni and Isak advance together in red -> MIDDLE The ball zips between them -> END A shot ripples the net, seen from behind so the scorer is not singled out
- Expressions: Intent, then delight
- On-screen text: Nyoni and Isak
- Beats inside the shot at frames: 1, 13, 25, 37 (land a pose, a hit or a prop move on these)
- A `net_swish` sound plays about 0.35 s into this shot: show the matching action then.

### s3k2: 36 frames -> `v9/art/097/s3k2/f0001.png ... f0036.png`
- Framing: medium; camera: Low tracking to them; in shot: nyoni, isak
- Action: START Nyoni slides on his knees -> MIDDLE Isak spreads his long arms beside him -> END They bump chests, Nyoni bouncing off
- Expressions: Joyful, laughing
- On-screen text: (none)
- Beats inside the shot at frames: 1, 13, 25 (land a pose, a hit or a prop move on these)

### s3k3: 48 frames -> `v9/art/097/s3k3/f0001.png ... f0048.png`
- Framing: low-angle; camera: Low tilt, step zoom on each raise; in shot: fan
- Action: START The fan raises the sign once -> MIDDLE He lowers it and it goes up again, higher -> END He balances on tiptoe, sign fully stretched
- Expressions: Smug turning unbearable
- On-screen text: led twice
- Beats inside the shot at frames: 1, 13, 25, 37 (land a pose, a hit or a prop move on these)

## Scene 4 (build) 16.50-21.50 s, location `away_end`
Voice-over: "But Fenerbahce came back both times, with Greenwood and Archie Brown among the scorers." (voice starts 16.63 s)
Link from previous scene: Each time the sign goes up, the home end answers and pushes it back down.
What happens: The yellow lamps catch the red ones twice; the sign sinks in two stages as the stand erupts around the fan.

### s4k1: 36 frames -> `v9/art/097/s4k1/f0001.png ... f0036.png`
- Framing: wide; camera: Pull back as the wave rises; in shot: fan
- Action: START The fan stands tall with sign aloft -> MIDDLE A yellow-and-navy wave of home fans rises around him -> END He is swallowed until only the sign shows
- Expressions: Alarm
- On-screen text: Back both times
- Beats inside the shot at frames: 1, 13, 25 (land a pose, a hit or a prop move on these)
- A `crowd_roar` sound plays about 0.35 s into this shot: show the matching action then.

### s4k2: 48 frames -> `v9/art/097/s4k2/f0001.png ... f0048.png`
- Framing: insert; camera: Snap zoom on each lamp; in shot: no characters
- Action: START Lamp board with one more red lamp than yellow -> MIDDLE A yellow lamp pings on to level it -> END A red lamp lights, then another yellow answers
- Expressions: No faces
- On-screen text: Greenwood and Archie Brown
- Beats inside the shot at frames: 1, 13, 25, 37 (land a pose, a hit or a prop move on these)

### s4k3: 36 frames -> `v9/art/097/s4k3/f0001.png ... f0036.png`
- Framing: close-up; camera: Camera slides down with the sign; in shot: fan
- Action: START He peeks over the sign -> MIDDLE The stick slides down through his mittens -> END The word is level with his nose, then below it
- Expressions: Hope draining
- On-screen text: (none)
- Beats inside the shot at frames: 1, 13, 25 (land a pose, a hit or a prop move on these)
- A `crowd_groan` sound plays about 0.35 s into this shot: show the matching action then.

## Scene 5 (turn) 21.50-26.50 s, location `bench`
Voice-over: "And one home scorer had not even started: substitute Vedat Muriqi, off the bench." (voice starts 21.59 s)
Link from previous scene: A replay frame opens over the stand as the fan thinks back to one of those home goals.
What happens: Inside a replay frame, with no scoreboard and no place in the goal order: Muriqi rises from the bench, comes on and scores; the fan's binoculars shake.

### s5k1: 24 frames -> `v9/art/097/s5k1/f0001.png ... f0024.png`
- Framing: low-angle; camera: Tilt up his full height; in shot: muriqi
- Action: START Inside a rounded replay border, Muriqi sits hunched on a bench too small for him -> MIDDLE He stands and the bench springs up -> END He towers over the dugout roof
- Expressions: Calm, ominous focus
- On-screen text: From the bench
- Beats inside the shot at frames: 1, 13 (land a pose, a hit or a prop move on these)

### s5k2: 36 frames -> `v9/art/097/s5k2/f0001.png ... f0036.png`
- Framing: medium; camera: Side track; in shot: muriqi
- Action: START He grips the bright bib -> MIDDLE He pulls it off over his head -> END He jogs across the touchline onto the pitch
- Expressions: Businesslike
- On-screen text: substitute
- Beats inside the shot at frames: 1, 13, 25 (land a pose, a hit or a prop move on these)

### s5k3: 36 frames -> `v9/art/097/s5k3/f0001.png ... f0036.png`
- Framing: wide; camera: Behind the net, shake on the bulge; in shot: muriqi
- Action: START He charges into the box as the ball arrives -> MIDDLE Seen from behind the goal, his large frame hides how he finishes -> END The net bulges and he clenches a fist
- Expressions: Roaring
- On-screen text: Vedat Muriqi
- Beats inside the shot at frames: 1, 13, 25 (land a pose, a hit or a prop move on these)
- A `net_swish` sound plays about 0.35 s into this shot: show the matching action then.
- A `crowd_roar` sound plays about 0.35 s into this shot: show the matching action then.

### s5k4: 24 frames -> `v9/art/097/s5k4/f0001.png ... f0024.png`
- Framing: insert; camera: Push-in through the lenses; in shot: fan
- Action: START The fan raises toy binoculars -> MIDDLE His hands tremble -> END He lowers them and stares
- Expressions: Eyes enormous
- On-screen text: (none)
- Beats inside the shot at frames: 1, 13 (land a pose, a hit or a prop move on these)

## Scene 6 (consequence) 26.50-32.00 s, location `pitch`
Voice-over: "It finished three-two, giving Fenerbahce their first points and ending Liverpool's perfect start." (voice starts 26.72 s)
Link from previous scene: The replay frame snaps shut and the lamp board shows the final count as the whistle goes.
What happens: Full time: Fenerbahce players celebrate first points; the red scorers stand still; the sign's stick cracks.

### s6k1: 48 frames -> `v9/art/097/s6k1/f0001.png ... f0048.png`
- Framing: insert; camera: Slow push-in; in shot: no characters
- Action: START Three yellow lamps and two red lamps glow -> MIDDLE The final whistle shakes the board -> END The red lamps dim
- Expressions: No faces
- On-screen text: three-two
- Beats inside the shot at frames: 1, 13, 25, 37 (land a pose, a hit or a prop move on these)
- A `whistle_full_time` sound plays about 0.35 s into this shot: show the matching action then.

### s6k2: 36 frames -> `v9/art/097/s6k2/f0001.png ... f0036.png`
- Framing: wide; camera: Crane up over both groups; in shot: muriqi, nyoni, isak
- Action: START Fenerbahce players turn to the home stand -> MIDDLE Muriqi and generic yellow-and-navy teammates form one happy huddle with nobody singled out -> END Nyoni and Isak stand apart, hands on hips
- Expressions: Joy against flat disbelief
- On-screen text: First points
- Beats inside the shot at frames: 1, 13, 25 (land a pose, a hit or a prop move on these)
- A `crowd_chant` sound plays about 0.35 s into this shot: show the matching action then.

### s6k3: 48 frames -> `v9/art/097/s6k3/f0001.png ... f0048.png`
- Framing: close-up; camera: Locked, let it flop; in shot: fan
- Action: START The fan holds the sign upright -> MIDDLE The stick creaks and bends -> END The sign flops over against his hat
- Expressions: Blank stare
- On-screen text: (none)
- Beats inside the shot at frames: 1, 13, 25, 37 (land a pose, a hit or a prop move on these)

## Scene 7 (payoff) 32.00-36.99 s, location `stadium_exit`
Voice-over: "So Liverpool's start really was perfect. Right up until the moment it met Istanbul." (voice starts 31.98 s)
Link from previous scene: He picks the flopped sign off his hat and trudges out to the street where he arrived.
What happens: Under the same lamp post he adds two words in the blank space, and the sign reads Perfect until Istanbul.

### s7k1: 24 frames -> `v9/art/097/s7k1/f0001.png ... f0024.png`
- Framing: wide; camera: Reverse of the arrival track; in shot: fan
- Action: START He shuffles out under the floodlights dragging the sign -> MIDDLE Home fans stroll past singing -> END He stops under the lamp post
- Expressions: Glum
- On-screen text: (none)
- Beats inside the shot at frames: 1, 13 (land a pose, a hit or a prop move on these)
- A `crowd_chant` sound plays about 0.30 s into this shot: show the matching action then.

### s7k2: 36 frames -> `v9/art/097/s7k2/f0001.png ... f0036.png`
- Framing: medium; camera: Slow arc around him; in shot: fan
- Action: START He sits on the kerb with the sign across his knees -> MIDDLE He uncaps a thick marker -> END He writes carefully under the first word, tongue out
- Expressions: Concentrating, slowly cheering up
- On-screen text: (none)
- Beats inside the shot at frames: 1, 13, 25 (land a pose, a hit or a prop move on these)

### s7k3: 24 frames -> `v9/art/097/s7k3/f0001.png ... f0024.png`
- Framing: insert; camera: Push-in on the words; in shot: fan
- Action: START His hand is already sliding off the new lettering -> MIDDLE By the fourth frame the whole sign is clear and reads Perfect until Istanbul -> END He gives the sign a resigned thumb tap while the words stay fully visible
- Expressions: Thumb gives a resigned tap
- On-screen text: Perfect until Istanbul
- Beats inside the shot at frames: 1, 13 (land a pose, a hit or a prop move on these)

### s7k4: 36 frames -> `v9/art/097/s7k4/f0001.png ... f0036.png`
- Framing: close-up; camera: Pull back and hold; in shot: fan
- Action: START He lifts the amended sign -> MIDDLE The bent stick wobbles -> END It folds once more and he shrugs
- Expressions: Wry half-smile
- On-screen text: (none)
- Beats inside the shot at frames: 1, 13, 25 (land a pose, a hit or a prop move on these)

# 091: One winger, six confederations, one full passport

**Logline:** A journeyman winger completes his sixth confederation in Tahiti, leans on a follower group chat, shines for five games and then meets the price of leaving.
**Recurring prop:** A fat red-brown passport that bulges with stamps and is held shut by a green elastic band
**Music:** 130.0 BPM; one beat = 11.1 frames. Cuts below already sit on beats.
**Frames to deliver:** 986 (41.1 s) in 25 shots, plus cover.png and _sheet.png

## Cast (draw these exact people in _sheet.png first)
- **Sergio Barboza** (`barboza`, real person: kind caricature): Brazilian winger, hero. Look: Yellow-sitcom caricature of an adult winger; close-cropped dark hair, oval face, thick straight brows, bright hopeful eyes, clean-shaven, lean wiry build, medium-warm yellow shading Outfit: Plain white football shirt with sea-blue trim and blue shorts at the pitch; green zip tracksuit top and jeans when travelling; no crest, no number Signature prop: The bulging passport
- **The group admin (original)** (`admin`, original character): One of the paying followers; runs the vote. Look: Round yellow face, curly ginger hair, thick square glasses, small adult Outfit: Purple hoodie, headphones round the neck Signature prop: A phone with an oversized screen and a thumb ready to tap
- **The check-in clerk (original)** (`clerk`, original character): Airline clerk who delivers the bill. Look: Tall narrow yellow face, grey-black hair in a high bun, half-moon glasses Outfit: Plain teal blazer, no airline badge Signature prop: A rubber stamp

## Locations
- `checkin_desk`: Small open-air airport check-in desk in Tahiti, palm trees and a big window onto the runway and sea
- `passport_pages`: A giant open passport used as a landscape: each page is a painted pop-up pitch the winger can step across
- `arrivals`: Arrivals hall next to the check-in desk, rattan benches, flower garlands on a rail
- `tahiti_pitch`: Sunny pitch in Tahiti with green mountains behind and a small wooden stand
- `admin_room`: The admin's cluttered bedroom at night, lit by the phone and a desk lamp

## Allowed on-screen words
Only the text given in a shot, the card lines (Six confederations | Sergio Barboza | Travel diary CV | Tahiti, no club | WhatsApp vote | Four and four | Africa still calling), words and numbers of the narration, and the name label of a real person.

## cover.png (first frame and thumbnail)
One comic panel that tells the story at a glance: the main character large, the recurring prop, one reaction face. Headline: **Six confederations** (2 to 5 words, huge). Safe area y 300..1400.

## Scene 1 (hook) 0.00-4.16 s, location `checkin_desk`
Voice-over: "Six confederations, one winger, and one passport that barely closes." (voice starts 0.10 s)
Link from previous scene: Opening image.
What happens: Barboza tries to shut his overstuffed passport at the desk; it springs open and drags us into its pages.

### s1k1: 33 frames -> `v9/art/091/s1k1/f0001.png ... f0033.png`
- Framing: insert; camera: Fast push-in on the passport; in shot: barboza
- Action: START Two hands press a bulging passport on the desk -> MIDDLE The green elastic band stretches and quivers -> END The band snaps and the passport leaps open
- Expressions: Hands tense, then flung apart
- On-screen text: Six confederations
- Beats inside the shot at frames: 1, 12, 23 (land a pose, a hit or a prop move on these)

### s1k2: 33 frames -> `v9/art/091/s1k2/f0001.png ... f0033.png`
- Framing: medium; camera: Tilt up following the pages; in shot: barboza, clerk
- Action: START Barboza stands proudly while the clerk lifts her stamp -> MIDDLE Pages fan upward between them like an accordion -> END The clerk is hidden behind a tower of stamped pages
- Expressions: Barboza grins; clerk raises one eyebrow above her glasses
- On-screen text: (none)
- Beats inside the shot at frames: 1, 12, 23 (land a pose, a hit or a prop move on these)

### s1k3: 34 frames -> `v9/art/091/s1k3/f0001.png ... f0034.png`
- Framing: wide; camera: Pull back, then swoop into the page; in shot: barboza
- Action: START Barboza peers into the open passport -> MIDDLE Six faint circle outlines hover above the pages, waiting for stamps -> END He tips forward and drops into the page
- Expressions: Delighted, then mildly surprised
- On-screen text: (none)
- Beats inside the shot at frames: 1, 13, 24 (land a pose, a hit or a prop move on these)

## Scene 2 (context) 4.16-9.69 s, location `passport_pages`
Voice-over: "Meet Sergio Barboza, a Brazilian who left Flamengo's youth ranks in twenty eleven." (voice starts 4.49 s)
Link from previous scene: He drops into the passport and lands on its first page.
What happens: On the first page a younger-career moment: he walks out of a red-and-black youth training ground with a kit bag and the new passport.

### s2k1: 44 frames -> `v9/art/091/s2k1/f0001.png ... f0044.png`
- Framing: wide; camera: Camera drops with him and settles; in shot: barboza
- Action: START Barboza falls from the top of frame towards a paper pitch -> MIDDLE He bounces on the page like a mattress -> END He lands on his feet, kit bag on shoulder
- Expressions: Wide eyes, then a confident smile
- On-screen text: Sergio Barboza
- Beats inside the shot at frames: 1, 12, 23, 34 (land a pose, a hit or a prop move on these)

### s2k2: 44 frames -> `v9/art/091/s2k2/f0001.png ... f0044.png`
- Framing: medium; camera: Side track with his walk; in shot: barboza
- Action: START He stands at a paper gate in a plain red-and-black striped training bib, adult build, thin new passport in hand -> MIDDLE He pulls off the bib and hangs it on the gate -> END He walks away through the gate with the passport raised
- Expressions: Nervous glance back, then determined
- On-screen text: twenty eleven
- Beats inside the shot at frames: 1, 12, 23, 34 (land a pose, a hit or a prop move on these)

### s2k3: 45 frames -> `v9/art/091/s2k3/f0001.png ... f0045.png`
- Framing: low-angle; camera: Low tilt as the page lifts; in shot: barboza
- Action: START His boot hovers over the page edge -> MIDDLE The next page rises like a drawbridge -> END He steps across onto it
- Expressions: Chin up
- On-screen text: (none)
- Beats inside the shot at frames: 1, 12, 24, 35 (land a pose, a hit or a prop move on these)

## Scene 3 (build) 9.69-15.70 s, location `passport_pages`
Voice-over: "Since then, football has taken him to Costa Rica, Laos, India, Nepal, Malta, Angola and more." (voice starts 9.68 s)
Link from previous scene: From that first step, page after page turns under his feet.
What happens: He sprints across turning pages collecting stamps; five of the six circles light and one stays stubbornly empty.

### s3k1: 44 frames -> `v9/art/091/s3k1/f0001.png ... f0044.png`
- Framing: wide; camera: Fast lateral track in step with the page turns; in shot: barboza
- Action: START Barboza runs with a ball across a page painted with palm hills -> MIDDLE Pages flip under him to temples, mountains, a walled harbour and red earth -> END A fresh stamp thumps onto each page behind him
- Expressions: Breathless, grinning
- On-screen text: Laos, India, Nepal, Malta
- Beats inside the shot at frames: 1, 12, 23, 34 (land a pose, a hit or a prop move on these)
- A `ball_kick` sound plays about 0.35 s into this shot: show the matching action then.

### s3k2: 55 frames -> `v9/art/091/s3k2/f0001.png ... f0055.png`
- Framing: insert; camera: Snap zoom on the empty circle; in shot: barboza
- Action: START Passport open in his hand with five coloured circles lit -> MIDDLE A sixth stamp swings down and stops short, with no ink -> END Five circles glow and the sixth stays dark
- Expressions: Thumb taps the empty circle
- On-screen text: Travel diary CV
- Beats inside the shot at frames: 1, 12, 23, 34, 45 (land a pose, a hit or a prop move on these)

### s3k3: 45 frames -> `v9/art/091/s3k3/f0001.png ... f0045.png`
- Framing: medium; camera: Slow orbit, then follow the jump; in shot: barboza
- Action: START He stands on the last page, panting -> MIDDLE He spots one more page far off, painted as a blue lagoon -> END He takes a running jump towards it, passport held overhead
- Expressions: Tired, then determined
- On-screen text: (none)
- Beats inside the shot at frames: 1, 12, 24, 35 (land a pose, a hit or a prop move on these)

## Scene 4 (build) 15.70-23.54 s, location `arrivals`
Voice-over: "The sixth was Tahiti, an outfield first in FIFA-affiliated leagues, ESPN says. But in September he arrived clubless." (voice starts 15.81 s)
Link from previous scene: His jump from the last page lands him in the Tahiti arrivals hall.
What happens: He lands in Tahiti with the sixth circle still dark: there is no club to play for. A follower's phone buzzes.

### s4k1: 44 frames -> `v9/art/091/s4k1/f0001.png ... f0044.png`
- Framing: insert; camera: Snap zoom on the dark sixth circle; in shot: barboza
- Action: START The passport lands open on a rattan bench with five circles lit and one dark -> MIDDLE A sixth stamp hangs above the dark circle, a hibiscus flower painted on its handle -> END The stamp stops just short of the page and stays there
- Expressions: Hand hovers, then drops
- On-screen text: an outfield first, ESPN says
- Beats inside the shot at frames: 1, 12, 23, 34 (land a pose, a hit or a prop move on these)

### s4k2: 44 frames -> `v9/art/091/s4k2/f0001.png ... f0044.png`
- Framing: wide; camera: Slow pull back to make him small; in shot: barboza
- Action: START He looks left and right for a club representative -> MIDDLE The bench beside him and the hall are empty -> END He sits on his kit bag, passport on knee
- Expressions: Hope fading into a shrug
- On-screen text: Tahiti, no club
- Beats inside the shot at frames: 1, 12, 23, 34 (land a pose, a hit or a prop move on these)

### s4k3: 56 frames -> `v9/art/091/s4k3/f0001.png ... f0056.png`
- Framing: close-up; camera: Push-in on the glasses reflecting the screen; in shot: admin
- Action: START Cutaway to the admin's bedroom: he lies half asleep with his phone on his chest -> MIDDLE The phone buzzes and he jolts upright -> END He holds it up as little avatar faces pop onto the screen
- Expressions: Sleepy, then fired up
- On-screen text: (none)
- Beats inside the shot at frames: 1, 12, 23, 35, 46 (land a pose, a hit or a prop move on these)

### s4k4: 44 frames -> `v9/art/091/s4k4/f0001.png ... f0044.png`
- Framing: medium; camera: Rise with him; in shot: barboza
- Action: START Barboza's own phone pings on the bench -> MIDDLE He reads as bubbles float out around his head -> END He looks up with a hopeful grin as the bubbles gather
- Expressions: Eyebrows up, big grin
- On-screen text: (none)
- Beats inside the shot at frames: 1, 12, 23, 34 (land a pose, a hit or a prop move on these)

## Scene 5 (turn) 23.54-29.08 s, location `admin_room`
Voice-over: "So about three hundred followers chipped in six dollars a month and voted on decisions by WhatsApp." (voice starts 23.54 s)
Link from previous scene: The bubbles on his phone turn out to be his followers, and they have a say.
What happens: About three hundred followers pay in and vote; Barboza waits for the count on which boots to wear (an illustrative decision), while the admin acts like his manager.

### s5k1: 33 frames -> `v9/art/091/s5k1/f0001.png ... f0033.png`
- Framing: insert; camera: Zoom out as faces multiply; in shot: admin
- Action: START A thumb taps a coin icon marked six -> MIDDLE Rows of tiny follower faces fill the screen -> END A group chat bubble swells and fills the frame
- Expressions: Thumb moves with ceremony
- On-screen text: about three hundred followers
- Beats inside the shot at frames: 1, 12, 23 (land a pose, a hit or a prop move on these)

### s5k2: 33 frames -> `v9/art/091/s5k2/f0001.png ... f0033.png`
- Framing: over-shoulder; camera: Slow push over the shoulder; in shot: admin
- Action: START Over the admin's shoulder, a poll with two plain arrow buttons -> MIDDLE Dozens of tiny avatars slide towards one arrow -> END The admin hits send with a flourish
- Expressions: Judge-like seriousness
- On-screen text: WhatsApp vote
- Beats inside the shot at frames: 1, 12, 23 (land a pose, a hit or a prop move on these)

### s5k3: 34 frames -> `v9/art/091/s5k3/f0001.png ... f0034.png`
- Framing: wide; camera: Locked wide, quick pan as he goes; in shot: barboza, admin
- Action: START On the admin's phone screen, Barboza stands in the arrivals hall, a blue boot in one hand and a white boot in the other -> MIDDLE His phone pings; he tosses the white boot over his shoulder -> END He hugs the blue boot and hops off pulling it on
- Expressions: Frozen patience, then relief
- On-screen text: (none)
- Beats inside the shot at frames: 1, 13, 24 (land a pose, a hit or a prop move on these)

### s5k4: 33 frames -> `v9/art/091/s5k4/f0001.png ... f0033.png`
- Framing: close-up; camera: Low push-in; in shot: admin
- Action: START The admin folds his arms in his chair -> MIDDLE He puts on a whistle lanyard like a manager -> END He points at the screen as if from a touchline
- Expressions: Smug, important
- On-screen text: six dollars a month
- Beats inside the shot at frames: 1, 12, 23 (land a pose, a hit or a prop move on these)

## Scene 6 (consequence) 29.08-34.62 s, location `tahiti_pitch`
Voice-over: "On debut he scored twice in a five-one win; five games brought four goals and four assists." (voice starts 29.10 s)
Link from previous scene: Boots chosen, he runs out onto a Tahiti pitch.
What happens: He delivers: two goals and an assist on debut, the sixth circle lights, and the tally reaches four and four over five games.

### s6k1: 33 frames -> `v9/art/091/s6k1/f0001.png ... f0033.png`
- Framing: wide; camera: Track and crash zoom to the net; in shot: barboza
- Action: START Barboza receives the ball on the wing in his white shirt -> MIDDLE He cuts inside past two generic defenders -> END He shoots and the net bulges
- Expressions: Focused, then roaring
- On-screen text: five-one
- Beats inside the shot at frames: 1, 12, 23 (land a pose, a hit or a prop move on these)
- A `net_swish` sound plays about 0.35 s into this shot: show the matching action then.

### s6k2: 33 frames -> `v9/art/091/s6k2/f0001.png ... f0033.png`
- Framing: medium; camera: Whip pan from shot to pass; in shot: barboza
- Action: START The ball returns to his feet for a second attack -> MIDDLE He strikes again, then later squares a pass to a generic teammate -> END He raises two fingers, then one
- Expressions: Joyful, generous
- On-screen text: (none)
- Beats inside the shot at frames: 1, 12, 23 (land a pose, a hit or a prop move on these)

### s6k3: 34 frames -> `v9/art/091/s6k3/f0001.png ... f0034.png`
- Framing: close-up; camera: Shake on the landing; in shot: admin
- Action: START The admin holds the phone inches from his nose -> MIDDLE He leaps and his headphones fly up -> END He lands hugging the phone
- Expressions: Ecstatic
- On-screen text: (none)
- Beats inside the shot at frames: 1, 13, 24 (land a pose, a hit or a prop move on these)
- A `crowd_roar` sound plays about 0.35 s into this shot: show the matching action then.

### s6k4: 33 frames -> `v9/art/091/s6k4/f0001.png ... f0033.png`
- Framing: insert; camera: Top-down, stickers hit one by one; in shot: barboza
- Action: START The hanging sixth stamp finally thumps down and all six circles glow -> MIDDLE Four ball stickers are slapped onto the facing page, then four boot stickers in a second row -> END The pages are so packed the passport bounces
- Expressions: Hands pat it fondly
- On-screen text: four goals and four assists
- Beats inside the shot at frames: 1, 12, 23 (land a pose, a hit or a prop move on these)

## Scene 7 (payoff) 34.62-41.08 s, location `checkin_desk`
Voice-over: "Unpaid bar a room, then a cyclone doubled his return flight to about three thousand dollars. Africa still calls." (voice starts 34.70 s)
Link from previous scene: He carries the stickered passport back to the desk where we began.
What happens: The clerk doubles the fare as a cyclone swirls outside; Barboza snaps the passport band on and points to Africa for later.

### s7k1: 44 frames -> `v9/art/091/s7k1/f0001.png ... f0044.png`
- Framing: medium; camera: Slow push to the window; in shot: barboza, clerk
- Action: START Barboza puts down a room key and empty pockets turned out -> MIDDLE He slides the fat passport across -> END The clerk looks past him at the window darkening
- Expressions: Hopeful, then wary
- On-screen text: (none)
- Beats inside the shot at frames: 1, 12, 23, 34 (land a pose, a hit or a prop move on these)
- A `whistle_full_time` sound plays about 0.35 s into this shot: show the matching action then.

### s7k2: 33 frames -> `v9/art/091/s7k2/f0001.png ... f0033.png`
- Framing: insert; camera: Tilt down the unfolding tag; in shot: clerk
- Action: START A ticket shows a fare while a grey swirl fills the window behind -> MIDDLE The clerk's stamp comes down twice -> END The price tag unfolds to double its length and reads about three thousand dollars
- Expressions: Clerk's hand perfectly calm
- On-screen text: about three thousand dollars
- Beats inside the shot at frames: 1, 12, 23 (land a pose, a hit or a prop move on these)

### s7k3: 45 frames -> `v9/art/091/s7k3/f0001.png ... f0045.png`
- Framing: close-up; camera: Push-in to the wink; in shot: barboza
- Action: START Barboza stares at the long tag -> MIDDLE He swallows, then opens the passport to one blank corner -> END He taps the corner and winks
- Expressions: Shock, then stubborn optimism
- On-screen text: Africa still calling
- Beats inside the shot at frames: 1, 13, 24, 35 (land a pose, a hit or a prop move on these)

### s7k4: 33 frames -> `v9/art/091/s7k4/f0001.png ... f0033.png`
- Framing: wide; camera: Pull back, mirroring the first shot; in shot: barboza, clerk
- Action: START He tries to close the passport on the desk again -> MIDDLE He stretches a new elastic band round it -> END It springs open once more and he laughs
- Expressions: Clerk finally cracks a smile
- On-screen text: (none)
- Beats inside the shot at frames: 1, 12, 23 (land a pose, a hit or a prop move on these)

# 096: He walked from Chile to Hull. No lifts.

**Logline:** Karl Bushby keeps a no-transport rule from Chile to Hull, swims the one gap left, and now hopes for nothing grander than a seat at the match.
**Recurring prop:** A fold-out paper route map with one thick red line that grows with the journey
**Music:** 128.0 BPM; one beat = 11.3 frames. Cuts below already sit on beats.
**Frames to deliver:** 889 (37.0 s) in 23 shots, plus cover.png and _sheet.png

## Cast (draw these exact people in _sheet.png first)
- **Karl Bushby** (`bushby`, real person: kind caricature): The walker, hero. Look: Yellow-sitcom caricature of an adult man; short mid-brown hair, long lean face, light stubble, calm squint, wiry build Outfit: Faded olive walking jacket, dark trousers, big rucksack; from the video on the phone in scene 6, shot 3, onwards an amber-and-black striped football shirt with no crest or sponsor Signature prop: The folded route map and a big rucksack
- **The lift man (original)** (`driver`, original character): Cheerful driver who keeps offering a lift and is always refused. Look: Wide yellow face, bald top with side tufts, bushy brown moustache, round belly Outfit: Mustard cardigan and flat cap Signature prop: A small mint-green car with the passenger door held open
- **The Hull fan (original)** (`fan`, original character): Welcomes him and shows him to a seat. Look: Adult woman, round yellow face, big dark ponytail, freckles Outfit: Amber-and-black scarf and a plain black coat Signature prop: A flask of tea and a spare scarf

## Locations
- `chile_road`: Windy coastal road at the southern end of Chile, snowy peaks behind, a wooden signpost
- `long_road`: One endless road whose scenery changes from desert to jungle to tundra in continuous bands
- `ice_strait`: Frozen sea of broken white ice plates under a pale sky, far shore visible
- `channel`: Grey-blue sea with white cliffs ahead and a ferry in the distance
- `city_hall`: A broad Hull city square with a grand domed City Hall and steps
- `stadium_seats`: A bright modern stand with plain seats overlooking a green pitch, no branding

## Allowed on-screen words
Only the text given in a shot, the card lines (28 years, no lifts | Chile, 1998 | Strict rules | 31,000 miles | The Channel swim | Hull shirt | A seat, finally), words and numbers of the narration, and the name label of a real person.

## cover.png (first frame and thumbnail)
One comic panel that tells the story at a glance: the main character large, the recurring prop, one reaction face. Headline: **28 years, no lifts** (2 to 5 words, huge). Safe area y 300..1400.

## Scene 1 (hook) 0.00-4.69 s, location `chile_road`
Voice-over: "One man walked from Chile to Hull under a no-lifts rule. It took twenty-eight years." (voice starts 0.10 s)
Link from previous scene: Opening image.
What happens: The lift man pulls up and is waved away; Bushby shakes open his route map and sets off.

### s1k1: 34 frames -> `v9/art/096/s1k1/f0001.png ... f0034.png`
- Framing: medium; camera: Backward track, snap stop on the door; in shot: bushby, driver
- Action: START Bushby strides at the lens as the mint-green car screeches up and its door swings open into frame -> MIDDLE The lift man pats the seat; Bushby stops it with one flat palm -> END He shuts the door with a firm push and strides on
- Expressions: Driver beaming then baffled; Bushby polite
- On-screen text: No lifts
- Beats inside the shot at frames: 1, 12, 24 (land a pose, a hit or a prop move on these)

### s1k2: 45 frames -> `v9/art/096/s1k2/f0001.png ... f0045.png`
- Framing: insert; camera: Fast push-in on the red dot; in shot: bushby
- Action: START Gloved hands shake a folded map open against the wind -> MIDDLE A red marker stabs a dot at the bottom tip of Chile -> END The paper snaps taut, a tiny Hull circled far away at the top
- Expressions: Hands deliberate
- On-screen text: 28 years
- Beats inside the shot at frames: 1, 12, 23, 35 (land a pose, a hit or a prop move on these)

### s1k3: 34 frames -> `v9/art/096/s1k3/f0001.png ... f0034.png`
- Framing: wide; camera: Crane up to show the endless road; in shot: bushby, driver
- Action: START Signpost points one way to Hull, far off -> MIDDLE Bushby hoists his rucksack and sets off -> END He shrinks up the road while the driver scratches his head
- Expressions: Bushby serene; driver stunned
- On-screen text: Chile to Hull
- Beats inside the shot at frames: 1, 12, 23 (land a pose, a hit or a prop move on these)
- A `boot_steps_tunnel` sound plays about 0.35 s into this shot: show the matching action then.

## Scene 2 (context) 4.69-9.38 s, location `chile_road`
Voice-over: "He is Karl Bushby, a former paratrooper, and he set off in nineteen ninety-eight." (voice starts 4.83 s)
Link from previous scene: The first steps up that road continue as we learn who is walking.
What happens: A closer portrait on the same road: a paratrooper's maroon beret goes into the rucksack, and he marches on.

### s2k1: 33 frames -> `v9/art/096/s2k1/f0001.png ... f0033.png`
- Framing: close-up; camera: Backward tracking, face centred; in shot: bushby
- Action: START Wind pushes at his face as he walks -> MIDDLE He glances at a plain maroon beret in his hand -> END He tucks it in the rucksack and faces forward
- Expressions: Calm squint, tiny nod
- On-screen text: Karl Bushby
- Beats inside the shot at frames: 1, 12, 23 (land a pose, a hit or a prop move on these)

### s2k2: 45 frames -> `v9/art/096/s2k2/f0001.png ... f0045.png`
- Framing: over-shoulder; camera: Push over shoulder to the map; in shot: bushby
- Action: START Over his shoulder, the route map flaps -> MIDDLE His finger finds the red dot in Chile -> END The finger traces north and runs off the edge of the paper
- Expressions: Concentration
- On-screen text: nineteen ninety-eight
- Beats inside the shot at frames: 1, 13, 24, 35 (land a pose, a hit or a prop move on these)

### s2k3: 34 frames -> `v9/art/096/s2k3/f0001.png ... f0034.png`
- Framing: low-angle; camera: Ground-level track; in shot: bushby, driver
- Action: START His boots stride towards the lens -> MIDDLE The mint car creeps alongside, door open -> END Bushby strides past it without looking
- Expressions: Driver hopeful, then drooping
- On-screen text: (none)
- Beats inside the shot at frames: 1, 13, 24 (land a pose, a hit or a prop move on these)

## Scene 3 (build) 9.38-14.53 s, location `long_road`
Voice-over: "His rules were simple: no transport, and no going back to Britain until he finished." (voice starts 9.46 s)
Link from previous scene: Further up the road, the lift man tests those rules again.
What happens: The rules appear as a roadside choice: the car door and a signpost back home are both refused as the scenery changes.

### s3k1: 45 frames -> `v9/art/096/s3k1/f0001.png ... f0045.png`
- Framing: medium; camera: Side track; in shot: bushby, driver
- Action: START The driver unrolls a red carpet from the car door to Bushby's boots -> MIDDLE Bushby steps carefully around the carpet -> END The driver rolls it back up, sighing
- Expressions: Hopeful, then deflated
- On-screen text: no lifts
- Beats inside the shot at frames: 1, 12, 24, 35 (land a pose, a hit or a prop move on these)

### s3k2: 34 frames -> `v9/art/096/s3k2/f0001.png ... f0034.png`
- Framing: insert; camera: Top-down, quick tilt; in shot: bushby
- Action: START At a fork he checks the route map beside a shortcut arrow pointing back -> MIDDLE His marker hovers over the turn -> END He draws the red line onward the long way and folds the map
- Expressions: Hand hesitates then commits
- On-screen text: (none)
- Beats inside the shot at frames: 1, 12, 24 (land a pose, a hit or a prop move on these)

### s3k3: 45 frames -> `v9/art/096/s3k3/f0001.png ... f0045.png`
- Framing: wide; camera: Continuous lateral glide; in shot: bushby
- Action: START He walks through yellow desert -> MIDDLE Behind him the bands turn to green jungle and then brown tundra -> END His boots gain patch after patch as he keeps the same pace
- Expressions: Steady, unbothered
- On-screen text: Strict rules
- Beats inside the shot at frames: 1, 12, 23, 35 (land a pose, a hit or a prop move on these)

## Scene 4 (build) 14.53-20.63 s, location `ice_strait`
Voice-over: "The route ran about thirty-one thousand miles over four continents, even across the frozen Bering Strait." (voice starts 14.44 s)
Link from previous scene: The tundra at the end of the road runs out into sea ice.
What happens: He crosses the frozen strait plate by plate; the car, absurdly, waits at the edge.

### s4k1: 45 frames -> `v9/art/096/s4k1/f0001.png ... f0045.png`
- Framing: wide; camera: Slow aerial pull-back; in shot: bushby
- Action: START Bushby stands where tundra meets jumbled ice -> MIDDLE He tests a plate with one boot -> END He steps out as the plate rocks
- Expressions: Wary, then resolute
- On-screen text: Bering Strait
- Beats inside the shot at frames: 1, 12, 23, 35 (land a pose, a hit or a prop move on these)

### s4k2: 56 frames -> `v9/art/096/s4k2/f0001.png ... f0056.png`
- Framing: low-angle; camera: Low tilt up; in shot: bushby
- Action: START A worn boot bites into snow -> MIDDLE He hauls himself over a ridge of ice -> END He stands on top and marks the red line on his map, breath clouding
- Expressions: Strained, then pleased
- On-screen text: four continents
- Beats inside the shot at frames: 1, 12, 23, 35, 46 (land a pose, a hit or a prop move on these)

### s4k3: 45 frames -> `v9/art/096/s4k3/f0001.png ... f0045.png`
- Framing: medium; camera: Pan following Bushby; in shot: bushby, driver
- Action: START On the far shore the frosted mint car idles -> MIDDLE The driver, wrapped in a vast scarf, opens the door -> END Bushby walks straight by, raising one mitten
- Expressions: Driver hopeful; Bushby friendly
- On-screen text: 31,000 miles
- Beats inside the shot at frames: 1, 12, 24, 35 (land a pose, a hit or a prop move on these)

## Scene 5 (turn) 20.63-26.72 s, location `channel`
Voice-over: "But then came the Channel. No ferry allowed, so on the fifth of October he swam, starting the final leg." (voice starts 20.73 s)
Link from previous scene: Many miles later, the road ends at one last stretch of water between him and home.
What happens: A ferry is the easy answer and the rule forbids it; he seals the map and boots in a dry bag and swims.

### s5k1: 34 frames -> `v9/art/096/s5k1/f0001.png ... f0034.png`
- Framing: wide; camera: Slow push towards the cliffs; in shot: bushby, driver
- Action: START Bushby reaches the water's edge; white cliffs shine across it -> MIDDLE The driver waves two ferry-shaped paper tickets towards a distant ferry -> END Bushby looks at ferry, tickets, then water
- Expressions: Driver certain this time; Bushby thoughtful
- On-screen text: (none)
- Beats inside the shot at frames: 1, 12, 24 (land a pose, a hit or a prop move on these)

### s5k2: 34 frames -> `v9/art/096/s5k2/f0001.png ... f0034.png`
- Framing: insert; camera: Close, slight orbit; in shot: bushby
- Action: START The route map lies on the shingle, red line ending at the water -> MIDDLE Hands slide it into a clear dry bag with the boots -> END The bag is sealed and clipped to a tow line
- Expressions: Hands brisk
- On-screen text: no lifts
- Beats inside the shot at frames: 1, 12, 23 (land a pose, a hit or a prop move on these)

### s5k3: 45 frames -> `v9/art/096/s5k3/f0001.png ... f0045.png`
- Framing: medium; camera: Water-level track; in shot: bushby, driver
- Action: START In a plain black wetsuit he wades in -> MIDDLE He dives and strokes away, the dry bag bobbing behind -> END The driver lets his tickets droop
- Expressions: Bushby set; driver open-mouthed
- On-screen text: The Channel swim
- Beats inside the shot at frames: 1, 12, 23, 34 (land a pose, a hit or a prop move on these)

### s5k4: 33 frames -> `v9/art/096/s5k4/f0001.png ... f0033.png`
- Framing: wide; camera: Crane in to the shore; in shot: bushby
- Action: START A tiny head and bag cross the swell -> MIDDLE The ferry passes behind in the other direction -> END He staggers upright onto the beach below the cliffs
- Expressions: Exhausted grin
- On-screen text: fifth of October
- Beats inside the shot at frames: 1, 12, 23 (land a pose, a hit or a prop move on these)

## Scene 6 (consequence) 26.72-31.88 s, location `city_hall`
Voice-over: "At last, Hull. The club urged fans to welcome him and posted his video in its shirt." (voice starts 26.74 s)
Link from previous scene: He opens the dry bag on the beach, checks the map, walks on, and arrives at the end of the road.
What happens: Boots back on, he reaches the City Hall square, where one fan has answered the club's call; her phone then shows him in the club shirt.

### s6k1: 45 frames -> `v9/art/096/s6k1/f0001.png ... f0045.png`
- Framing: wide; camera: Track in through the crowd; in shot: bushby, fan
- Action: START The fan checks the club's call on her phone as worn boots step onto the square -> MIDDLE She looks up, spots the rucksack and hurries over with a few scarf-wearing passers-by -> END She drapes her spare scarf round his neck
- Expressions: Bushby overwhelmed; fan beaming
- On-screen text: Hull
- Beats inside the shot at frames: 1, 13, 24, 35 (land a pose, a hit or a prop move on these)

### s6k2: 34 frames -> `v9/art/096/s6k2/f0001.png ... f0034.png`
- Framing: medium; camera: Gentle arc; in shot: bushby, fan
- Action: START He stands on the City Hall steps -> MIDDLE The fan pours tea from her flask and the small group claps -> END He lifts the cup politely towards them
- Expressions: Shy smile
- On-screen text: (none)
- Beats inside the shot at frames: 1, 13, 24 (land a pose, a hit or a prop move on these)
- A `applause` sound plays about 0.35 s into this shot: show the matching action then.

### s6k3: 45 frames -> `v9/art/096/s6k3/f0001.png ... f0045.png`
- Framing: insert; camera: Push into the phone; in shot: bushby
- Action: START A phone in the fan's hand starts a video -> MIDDLE On screen Bushby pulls on a plain striped shirt -> END He smooths it and gives a thumbs up
- Expressions: Proud on the little screen
- On-screen text: Hull shirt
- Beats inside the shot at frames: 1, 12, 24, 35 (land a pose, a hit or a prop move on these)

## Scene 7 (payoff) 31.88-37.04 s, location `stadium_seats`
Voice-over: "After twenty-eight years on his feet, he hopes to watch an MKM Stadium match sitting down." (voice starts 31.86 s)
Link from previous scene: The video ends on his thumbs up; his gaze lifts to the stadium floodlights beyond the square.
What happens: Drawn as his hope, inside a soft daydream border: a seat, boots off, and one last offer of a lift.

### s7k1: 34 frames -> `v9/art/096/s7k1/f0001.png ... f0034.png`
- Framing: wide; camera: Slow rising reveal; in shot: bushby, fan
- Action: START A dreamy cloud border opens on an empty stand; the fan points to a seat -> MIDDLE Bushby climbs the last steps -> END He stands before the seat as if it were a summit
- Expressions: Reverent
- On-screen text: MKM Stadium
- Beats inside the shot at frames: 1, 12, 24 (land a pose, a hit or a prop move on these)

### s7k2: 34 frames -> `v9/art/096/s7k2/f0001.png ... f0034.png`
- Framing: close-up; camera: Camera sinks with him; in shot: bushby
- Action: START He hovers above the seat -> MIDDLE He lowers himself very slowly -> END He lands and closes his eyes
- Expressions: Pure bliss
- On-screen text: A seat, finally
- Beats inside the shot at frames: 1, 12, 23 (land a pose, a hit or a prop move on these)

### s7k3: 22 frames -> `v9/art/096/s7k3/f0001.png ... f0022.png`
- Framing: insert; camera: Low side push along the red line; in shot: bushby
- Action: START The soft, patched route map already lies open on the next seat -> MIDDLE The red marker joins the line to the circle at Hull -> END Bushby's stockinged toes wiggle beside the finished map, boots already off
- Expressions: Toes wiggle happily
- On-screen text: (none)
- Beats inside the shot at frames: 1, 12 (land a pose, a hit or a prop move on these)

### s7k4: 34 frames -> `v9/art/096/s7k4/f0001.png ... f0034.png`
- Framing: medium; camera: Pull back from the seat; in shot: bushby, driver, fan
- Action: START The match plays below -> MIDDLE The lift man leans in from the row behind jingling car keys -> END Bushby, eyes on the pitch, shakes his head one more time
- Expressions: Driver hopeful; fan laughing; Bushby content
- On-screen text: no lifts
- Beats inside the shot at frames: 1, 12, 24 (land a pose, a hit or a prop move on these)
- A `whistle_short` sound plays about 0.35 s into this shot: show the matching action then.

# 079: Seventh-tier Wimborne knock out Crawley

**Logline:** Part-time Wimborne Town, fifty-seven places below Crawley, beat them two-nil in the FA Cup and earn a tie with Bradford City.
**Recurring prop:** Pat's tall wooden ladder with club name boards, showing the gap between the two clubs
**Music:** 130.0 BPM; one beat = 11.1 frames. Cuts below already sit on beats.
**Frames to deliver:** 875 (36.5 s) in 21 shots, plus cover.png and _sheet.png

## Cast (draw these exact people in _sheet.png first)
- **Yang Seung-woo** (`yang`, real person: kind caricature): Wimborne scorer of the first goal. Look: warm yellow skin; straight black hair with a flat fringe, smooth oval face, clean-shaven, slim build, slightly the shorter of the two scorers Outfit: plain black-and-white striped shirt, black shorts, no number, red wristband (art choice to tell the scorers apart) Signature prop: curling shot with arms spread for balance
- **Jackson King** (`king`, real person: kind caricature): scorer of the second. Look: warm yellow skin; short light-brown hair brushed up at the front, square jaw, clean-shaven, broader build, slightly taller than Yang Outfit: plain black-and-white striped shirt, black shorts, no number, white headband (art choice to tell the scorers apart) Signature prop: big swinging shooting pose
- **Kevin Blackwell** (`blackwell`, real person: kind caricature): Crawley interim manager. Look: warm yellow skin; very short grey hair, lined square face, grey brows, clean-shaven, solid stocky build Outfit: dark red padded coat, no badge Signature prop: three substitute number cards fanned like a hand
- **Vito Mannone** (`mannone`, real person: kind caricature): Crawley goalkeeper. Look: warm yellow skin; short dark hair, long face, strong nose, dark stubble, very tall rangy build Outfit: plain green goalkeeper kit, white gloves Signature prop: huge gloves raised to organise
- **Pat the part-time painter** (`pat`, original character): original Wimborne supporter who built the league ladder. Look: broad cheerful woman, grey bun under a black-and-white bobble hat, rosy yellow skin Outfit: paint-spattered dungarees and striped scarf Signature prop: paintbrush and two club name boards

## Locations
- `clubhouse`: Side wall of a small non-league clubhouse beside the pitch, with Pat's tall wooden ladder leaning on it
- `pitch`: Compact ground with a low rail, one small stand and floodlights; the clubhouse and ladder visible behind one goal
- `dugout`: Brick dugout on the touchline next to the clubhouse corner
- `draw_board`: Clubhouse porch under the same ladder, with a corkboard and a small portable TV on a crate showing a blank cup-draw screen

## Allowed on-screen words
Only the text given in a shot, the card lines (Part-timers do it | 57 places apart | Nine minutes | Three changes | Two-nil | Second straight season | Round two: Bradford), words and numbers of the narration, and the name label of a real person.

## cover.png (first frame and thumbnail)
One comic panel that tells the story at a glance: the main character large, the recurring prop, one reaction face. Headline: **Part-timers do it** (2 to 5 words, huge). Safe area y 300..1400.

## Scene 1 (hook) 0.00-4.62 s, location `pitch`
Voice-over: "A part-time side from Dorset knocked a League Two club out of the FA Cup." (voice starts 0.10 s)
Link from previous scene: opening image
What happens: Flash of the shock: striped players celebrate while the visitors in red stare.

### s1k1: 33 frames -> `v9/art/079/s1k1/f0001.png ... f0033.png`
- Framing: wide; camera: crane down into the celebration; in shot: yang, king
- Action: START Striped players sprint toward the small stand -> MIDDLE Yang and King leap into a shoulder-to-shoulder celebration -> END the whole stand tips forward over the rail
- Expressions: ecstatic
- On-screen text: Part-time
- Beats inside the shot at frames: 1, 12, 23 (land a pose, a hit or a prop move on these)
- A `whistle_full_time` sound plays about 0.35 s into this shot: show the matching action then.
- A `crowd_roar` sound plays about 0.35 s into this shot: show the matching action then.

### s1k2: 45 frames -> `v9/art/079/s1k2/f0001.png ... f0045.png`
- Framing: medium; camera: slow push in; in shot: mannone
- Action: START Mannone stands in his goal with the ball behind him -> MIDDLE he slowly lowers his huge gloves -> END he stares at the scarves waving beyond
- Expressions: stunned
- On-screen text: League Two
- Beats inside the shot at frames: 1, 12, 23, 34 (land a pose, a hit or a prop move on these)

### s1k3: 33 frames -> `v9/art/079/s1k3/f0001.png ... f0033.png`
- Framing: medium; camera: handheld, tilting up the ladder; in shot: pat
- Action: START Pat, brush in hand, jumps beside the clubhouse -> MIDDLE paint flicks everywhere -> END she lands and points up at a ladder leaning out of frame
- Expressions: overjoyed
- On-screen text: FA Cup
- Beats inside the shot at frames: 1, 12, 23 (land a pose, a hit or a prop move on these)

## Scene 2 (who/context) 4.62-10.16 s, location `clubhouse`
Voice-over: "Wimborne Town play in the seventh tier, fifty-seven places below Crawley, bottom of League Two." (voice starts 4.59 s)
Link from previous scene: The camera follows Pat's pointing brush up the ladder and back to before kick-off.
What happens: Pat hangs the two club names on the ladder to show the gap.

### s2k1: 44 frames -> `v9/art/079/s2k1/f0001.png ... f0044.png`
- Framing: low-angle; camera: tilt up following her; in shot: pat
- Action: START Pat hooks a board reading Wimborne on a low rung -> MIDDLE she climbs rung after rung with a second board -> END the ladder seems to stretch on above her
- Expressions: determined
- On-screen text: Seventh tier
- Beats inside the shot at frames: 1, 12, 23, 34 (land a pose, a hit or a prop move on these)

### s2k2: 44 frames -> `v9/art/079/s2k2/f0001.png ... f0044.png`
- Framing: wide; camera: pull back to show full ladder; in shot: pat
- Action: START She hangs the Crawley board near the top -> MIDDLE she measures the gap with a paint-marked string -> END the string unrolls all the way down to the Wimborne board
- Expressions: impressed whistle face
- On-screen text: 57 places
- Beats inside the shot at frames: 1, 12, 23, 34 (land a pose, a hit or a prop move on these)

### s2k3: 45 frames -> `v9/art/079/s2k3/f0001.png ... f0045.png`
- Framing: insert; camera: static; in shot: no characters
- Action: START A small sign below the Crawley board swings loose -> MIDDLE it flips round on its nail -> END it reads Bottom of League Two, so even that high board is last of its group
- Expressions: none
- On-screen text: Bottom of League Two
- Beats inside the shot at frames: 1, 13, 24, 35 (land a pose, a hit or a prop move on these)

## Scene 3 (build) 10.16-14.77 s, location `pitch`
Voice-over: "Then, after nine minutes, Yang Seung-woo scored, and that tall ladder started to wobble." (voice starts 10.05 s)
Link from previous scene: Kick-off beneath the ladder; the ball rolls past its foot into play.
What happens: Yang scores early and the shock wave shakes the ladder.

### s3k1: 33 frames -> `v9/art/079/s3k1/f0001.png ... f0033.png`
- Framing: medium; camera: low push, then follow the curl; in shot: yang
- Action: START Yang collects the ball just inside the penalty area -> MIDDLE he shapes his body and curls a strike -> END the ball bends away towards the top corner
- Expressions: intent
- On-screen text: Nine minutes
- Beats inside the shot at frames: 1, 12, 23 (land a pose, a hit or a prop move on these)

### s3k2: 44 frames -> `v9/art/079/s3k2/f0001.png ... f0044.png`
- Framing: wide; camera: behind-goal view; in shot: yang, mannone
- Action: START Mannone stretches up with his gloves -> MIDDLE the curling ball clears his fingertips -> END the net ripples in the top corner and Yang peels away
- Expressions: Mannone dismayed; Yang elated
- On-screen text: 1-0
- Beats inside the shot at frames: 1, 12, 23, 34 (land a pose, a hit or a prop move on these)
- A `net_swish` sound plays about 0.35 s into this shot: show the matching action then.

### s3k3: 34 frames -> `v9/art/079/s3k3/f0001.png ... f0034.png`
- Framing: insert; camera: shake, then settle; in shot: pat
- Action: START Behind the goal the ladder stands still -> MIDDLE the cheer rattles it and the top board starts swaying -> END Pat grips the bottom rung to steady it, grinning
- Expressions: delight with mock alarm
- On-screen text: (none)
- Beats inside the shot at frames: 1, 12, 23 (land a pose, a hit or a prop move on these)
- A `crowd_roar` sound plays about 0.35 s into this shot: show the matching action then.

## Scene 4 (build) 14.77-20.77 s, location `dugout`
Voice-over: "Crawley's interim boss, Kevin Blackwell, made three half-time changes, with Wimborne still one-nil up." (voice starts 15.02 s)
Link from previous scene: The wobble carries to the dugout beside the ladder as the half ends.
What happens: Blackwell plays three cards at once and sends three red shirts on.

### s4k1: 44 frames -> `v9/art/079/s4k1/f0001.png ... f0044.png`
- Framing: close-up; camera: slow push in; in shot: blackwell
- Action: START Blackwell studies the swaying top board of the ladder -> MIDDLE he fans out three number cards with no digits visible -> END he snaps them shut
- Expressions: furrowed, decisive
- On-screen text: Half-time
- Beats inside the shot at frames: 1, 12, 23, 34 (land a pose, a hit or a prop move on these)

### s4k2: 55 frames -> `v9/art/079/s4k2/f0001.png ... f0055.png`
- Framing: medium; camera: pan across the three; in shot: blackwell
- Action: START Three red-shirted substitutes seen from behind line up beside him -> MIDDLE he pats each shoulder in turn -> END all three jog onto the grass
- Expressions: urgent
- On-screen text: Three changes
- Beats inside the shot at frames: 1, 12, 23, 34, 45 (land a pose, a hit or a prop move on these)
- A `whistle_short` sound plays about 0.35 s into this shot: show the matching action then.

### s4k3: 45 frames -> `v9/art/079/s4k3/f0001.png ... f0045.png`
- Framing: wide; camera: static, two depth planes; in shot: blackwell, pat
- Action: START He folds his arms by the dugout -> MIDDLE above him Pat's flip scoreboard card still shows one-nil -> END Pat taps it with her brush and he looks away
- Expressions: Blackwell tense; Pat smug but friendly
- On-screen text: 1-0
- Beats inside the shot at frames: 1, 12, 23, 34 (land a pose, a hit or a prop move on these)

## Scene 5 (turn) 20.77-25.85 s, location `pitch`
Voice-over: "But about eleven minutes from time, Jackson King's shot went in off Cameron Munn: two-nil." (voice starts 20.91 s)
Link from previous scene: The three fresh runners push forward, leaving the ball to break to King at the other end.
What happens: King shoots, the ball hits team-mate Munn, wrong-foots Mannone, and it is two-nil.

### s5k1: 44 frames -> `v9/art/079/s5k1/f0001.png ... f0044.png`
- Framing: low-angle; camera: low angle, push with the swing; in shot: king
- Action: START The ball sits up for King outside the box -> MIDDLE he swings through it -> END it flies toward goal
- Expressions: all effort
- On-screen text: (none)
- Beats inside the shot at frames: 1, 12, 23, 34 (land a pose, a hit or a prop move on these)
- A `ball_kick` sound plays about 0.35 s into this shot: show the matching action then.

### s5k2: 33 frames -> `v9/art/079/s5k2/f0001.png ... f0033.png`
- Framing: insert; camera: slow-motion macro; in shot: no characters
- Action: START The ball travels straight -> MIDDLE it clips a teammate's leg in a black sock and black shorts, face out of frame -> END its path bends the other way
- Expressions: no face
- On-screen text: Off Munn
- Beats inside the shot at frames: 1, 12, 23 (land a pose, a hit or a prop move on these)

### s5k3: 44 frames -> `v9/art/079/s5k3/f0001.png ... f0044.png`
- Framing: wide; camera: behind-goal static; in shot: mannone, king
- Action: START Mannone dives toward the original line -> MIDDLE the ball rolls into the other corner -> END King raises both arms as Mannone looks back over his shoulder
- Expressions: Mannone helpless; King disbelieving joy
- On-screen text: 2-0
- Beats inside the shot at frames: 1, 12, 23, 34 (land a pose, a hit or a prop move on these)
- A `net_swish` sound plays about 0.35 s into this shot: show the matching action then.

## Scene 6 (consequence) 25.85-31.39 s, location `clubhouse`
Voice-over: "For Crawley, a second straight season losing to non-league opposition in the Cup, after Boreham Wood." (voice starts 25.95 s)
Link from previous scene: Full time; Blackwell walks past the ladder where Pat is swapping boards.
What happens: Pat adds a second tally to a Crawley column beneath last year's name card.

### s6k1: 45 frames -> `v9/art/079/s6k1/f0001.png ... f0045.png`
- Framing: medium; camera: side track; in shot: blackwell
- Action: START Blackwell trudges along the clubhouse wall -> MIDDLE he stops beside the ladder -> END he looks up at the Crawley board
- Expressions: deflated, composed
- On-screen text: Non-league
- Beats inside the shot at frames: 1, 12, 24, 35 (land a pose, a hit or a prop move on these)
- A `crowd_groan` sound plays about 0.35 s into this shot: show the matching action then.

### s6k2: 44 frames -> `v9/art/079/s6k2/f0001.png ... f0044.png`
- Framing: insert; camera: push in; in shot: pat
- Action: START A weathered card reading Boreham Wood is already pinned to the wall -> MIDDLE Pat pins a fresh Wimborne card beside it -> END she paints a second tally stroke under both
- Expressions: hands only
- On-screen text: Boreham Wood
- Beats inside the shot at frames: 1, 12, 23, 34 (land a pose, a hit or a prop move on these)

### s6k3: 44 frames -> `v9/art/079/s6k3/f0001.png ... f0044.png`
- Framing: wide; camera: tilt up; in shot: pat
- Action: START Pat unhooks the Wimborne board from its low rung -> MIDDLE she climbs past the Crawley board -> END she hangs Wimborne above it for the afternoon
- Expressions: cheeky triumph
- On-screen text: Second straight season
- Beats inside the shot at frames: 1, 12, 23, 34 (land a pose, a hit or a prop move on these)

## Scene 7 (payoff) 31.39-36.47 s, location `draw_board`
Voice-over: "Their reward: a round-two tie with League One Bradford City. Not bad for part-timers." (voice starts 31.60 s)
Link from previous scene: With her board at the top, Pat climbs down to the porch where the cup draw is on a small TV.
What happens: The next opponent comes up on the porch TV and goes on the ladder.

### s7k1: 45 frames -> `v9/art/079/s7k1/f0001.png ... f0045.png`
- Framing: close-up; camera: push in on the screen; in shot: yang, king
- Action: START Yang and King lean in toward the small porch TV -> MIDDLE a card reading Bradford City slides onto the screen -> END they turn to each other and clutch shoulders
- Expressions: nervous, then thrilled
- On-screen text: Round two
- Beats inside the shot at frames: 1, 12, 24, 35 (land a pose, a hit or a prop move on these)

### s7k2: 33 frames -> `v9/art/079/s7k2/f0001.png ... f0033.png`
- Framing: medium; camera: tilt following the board; in shot: pat, yang, king
- Action: START Pat paints Bradford City on a new board -> MIDDLE she passes it up the ladder hand to hand with the two players -> END it is hung beside the Wimborne board
- Expressions: all grinning
- On-screen text: Bradford City
- Beats inside the shot at frames: 1, 12, 23 (land a pose, a hit or a prop move on these)

### s7k3: 44 frames -> `v9/art/079/s7k3/f0001.png ... f0044.png`
- Framing: wide; camera: slow crane up the full ladder; in shot: pat, yang, king
- Action: START The three stand back at the foot of the ladder -> MIDDLE Yang and King strike their opening celebration again -> END Pat's brush adds the words part-timers under Wimborne
- Expressions: proud
- On-screen text: Not bad
- Beats inside the shot at frames: 1, 12, 23, 34 (land a pose, a hit or a prop move on these)
- A `applause` sound plays about 0.35 s into this shot: show the matching action then.

# 010: Benzema: from Formula One to the pit lane

**Logline:** Benzema called himself Formula One, backed it up with goals, then reportedly had a very expensive reason to stay behind a line.
**Recurring prop:** A detachable black steering wheel with a gold centre cap
**Music:** 145.0 BPM; one beat = 9.9 frames. Cuts below already sit on beats.
**Frames to deliver:** 973 (40.5 s) in 26 shots, plus cover.png and _sheet.png

## Cast (draw these exact people in _sheet.png first)
- **Karim Benzema** (`benzema`, real person: kind caricature): French striker, self-declared Formula One car. Look: Yellow-sitcom skin with warm tan shading; very short cropped black hair with a sharp hairline; full, dense, neatly trimmed black beard; thick straight brows; strong jaw; broad athletic build Outfit: Scenes 1-3: plain white racing overall with a navy collar; scene 4: yellow-and-black striped football shirt, black shorts; scene 5: blue football shirt, white shorts; scenes 6-7: navy tracksuit with a plain gold ambassador sash Signature prop: a black steering wheel with a gold centre cap, detached from any car
- **Olivier Giroud** (`giroud`, real person: kind caricature): The go-kart in Benzema's comparison. Look: Yellow-sitcom skin with light shading; thick dark hair swept up and back in a tidy quiff; short groomed dark beard; long face, square chin; tall, lean Outfit: plain blue football shirt, white shorts, open-face white kart helmet pushed back to show the quiff Signature prop: a tiny red go-kart with no markings
- **Mo the mechanic** (`mo`, original character): Original pit mechanic who reacts to every move. Look: Round yellow face, grey walrus moustache, bald crown with tufts over the ears, short and stocky Outfit: orange overall, grey flat cap Signature prop: a giant wooden-handled grease-free spanner he scratches his head with

## Locations
- `pit_lane`: A sunny, clean motor-racing pit lane beside a football pitch: striped red-white kerbs, a painted pit-exit line, plain tyre stacks, a garage with a roller door, goalposts visible past the fence. No logos.
- `studio_stage`: The garage interior dressed as an awards stage: roller door behind, gold confetti, spotlight, a tall plinth with a golden ball trophy.
- `amber_pitch`: Floodlit Saudi evening pitch reached straight through the garage back door; sand-coloured stands, palm silhouettes, plain boards.
- `blue_pitch`: A second floodlit pitch through a connecting tunnel, blue seats, plain boards, a large flip calendar on the touchline.

## Allowed on-screen words
Only the text given in a shot, the card lines (Formula One, parked | Kart vs Formula One | Ballon d'Or: 356 points | 21 goals, 28 games | Gone after six months | Paid, but there's a catch | Very comfy pit lane), words and numbers of the narration, and the name label of a real person.

## cover.png (first frame and thumbnail)
One comic panel that tells the story at a glance: the main character large, the recurring prop, one reaction face. Headline: **Formula One, parked** (2 to 5 words, huge). Safe area y 300..1400.

## Scene 1 (hook) 0.00-4.55 s, location `pit_lane`
Voice-over: "Karim Benzema once rated himself Formula One. So why the pit lane?" (voice starts 0.10 s)
Link from previous scene: Opening image.
What happens: Benzema sits proudly in a sleek white single-seater in the pit lane, holding the steering wheel, and the car is going nowhere.

### s1k1: 40 frames -> `v9/art/010/s1k1/f0001.png ... f0040.png`
- Framing: close-up; camera: Snap push-in on the wheel as it pops; in shot: benzema
- Action: START Hands grip the black wheel with the gold cap, knuckles tight -> MIDDLE He yanks it left and right as if cornering -> END The wheel pops off the column and stays in his hands
- Expressions: Race-face concentration turning to one raised eyebrow
- On-screen text: Formula One
- Beats inside the shot at frames: 1, 11, 21, 31 (land a pose, a hit or a prop move on these)

### s1k2: 30 frames -> `v9/art/010/s1k2/f0001.png ... f0030.png`
- Framing: wide; camera: Locked wide, slight side drift; in shot: benzema, mo
- Action: START The white car sits still, heat haze ahead, Benzema upright in the cockpit -> MIDDLE Mo walks into frame and slides a yellow wheel clamp onto the front wheel -> END The clamp clicks shut; the car rocks once and settles
- Expressions: Benzema stares down; Mo gives an apologetic shrug
- On-screen text: pit lane
- Beats inside the shot at frames: 1, 11, 21 (land a pose, a hit or a prop move on these)
- A `crowd_groan` sound plays about 0.35 s into this shot: show the matching action then.

### s1k3: 39 frames -> `v9/art/010/s1k3/f0001.png ... f0039.png`
- Framing: low-angle; camera: Tilt up fast, ending in a white flash into the past; in shot: benzema
- Action: START Benzema stands up in the cockpit, wheel at his hip -> MIDDLE He lifts the wheel high against the sky -> END He holds it like a trophy while a calendar-style flash wipes the sky backwards
- Expressions: Chin up, confident half smile
- On-screen text: (none)
- Beats inside the shot at frames: 1, 10, 20, 30 (land a pose, a hit or a prop move on these)

## Scene 2 (context) 4.55-10.35 s, location `pit_lane`
Voice-over: "In twenty twenty, the French striker compared Olivier Giroud to karting, and himself to Formula One." (voice starts 4.57 s)
Link from previous scene: The flash rewinds the same pit lane to twenty twenty; the car is unclamped and the wheel is back in Benzema's hand.
What happens: On a phone livestream in the pit lane, Benzema makes his comparison while Giroud putters up in a tiny go-kart.

### s2k1: 40 frames -> `v9/art/010/s2k1/f0001.png ... f0040.png`
- Framing: medium; camera: Handheld phone-frame framing that settles; in shot: benzema
- Action: START Benzema leans toward a phone on a tripod, wheel under one arm -> MIDDLE He points the wheel at his own chest, then at the gleaming car -> END He slaps the car's nose and poses beside it
- Expressions: Relaxed grin, one eyebrow cocked
- On-screen text: 2020
- Beats inside the shot at frames: 1, 11, 21, 31 (land a pose, a hit or a prop move on these)

### s2k2: 30 frames -> `v9/art/010/s2k2/f0001.png ... f0030.png`
- Framing: wide; camera: Pan with the kart, stop on the contrast; in shot: benzema, giroud
- Action: START A tiny red go-kart rattles into frame, Giroud's knees up by his ears -> MIDDLE Benzema aims the wheel down at the kart -> END Giroud brakes with a hop beside the huge white car, size difference obvious
- Expressions: Giroud deadpan, side-eye; Benzema pleased
- On-screen text: Karting
- Beats inside the shot at frames: 1, 11, 21 (land a pose, a hit or a prop move on these)

### s2k3: 39 frames -> `v9/art/010/s2k3/f0001.png ... f0039.png`
- Framing: insert; camera: Straight-on screen insert; in shot: no characters
- Action: START Two toy-sized silhouettes on the phone screen: a kart and a single-seater -> MIDDLE The single-seater silhouette swells to fill the screen -> END The kart silhouette is squeezed to a corner
- Expressions: No faces
- On-screen text: Kart vs Formula One
- Beats inside the shot at frames: 1, 11, 21, 31 (land a pose, a hit or a prop move on these)

### s2k4: 30 frames -> `v9/art/010/s2k4/f0001.png ... f0030.png`
- Framing: close-up; camera: Rack focus from Giroud to Benzema; in shot: giroud, benzema
- Action: START Giroud looks up at Benzema from the kart -> MIDDLE He flicks his helmet visor down -> END He drives off with a little puff, leaving Benzema holding the wheel and grinning at the lens
- Expressions: Giroud unbothered; Benzema smug
- On-screen text: (none)
- Beats inside the shot at frames: 1, 11, 21 (land a pose, a hit or a prop move on these)

## Scene 3 (build) 10.35-17.38 s, location `studio_stage`
Voice-over: "In twenty twenty-two he backed it up, winning football's top individual prize by three hundred and fifty-six points." (voice starts 10.63 s)
Link from previous scene: Benzema drives his words into the garage: the roller door rises on an awards stage two years later.
What happens: The claim looks justified: Benzema wins the golden ball trophy by a huge margin, with the wheel still under his arm.

### s3k1: 40 frames -> `v9/art/010/s3k1/f0001.png ... f0040.png`
- Framing: wide; camera: Crane down and push in; in shot: benzema, mo
- Action: START The roller door lifts, light spilling over Benzema in silhouette, wheel in hand -> MIDDLE He strides to the plinth as gold confetti drops -> END He plants a hand on the golden ball trophy
- Expressions: Calm certainty; Mo in the corner with mouth open
- On-screen text: 2022
- Beats inside the shot at frames: 1, 11, 21, 31 (land a pose, a hit or a prop move on these)

### s3k2: 50 frames -> `v9/art/010/s3k2/f0001.png ... f0050.png`
- Framing: medium; camera: Half orbit left to right; in shot: benzema
- Action: START Trophy on the plinth, Benzema beside it -> MIDDLE He lifts the golden ball with one hand and the wheel with the other -> END He holds both overhead, the wheel framing the trophy like a halo
- Expressions: Wide proud smile, eyes closed
- On-screen text: Ballon d'Or
- Beats inside the shot at frames: 1, 11, 21, 31, 41 (land a pose, a hit or a prop move on these)
- A `applause` sound plays about 0.35 s into this shot: show the matching action then.

### s3k3: 39 frames -> `v9/art/010/s3k3/f0001.png ... f0039.png`
- Framing: insert; camera: Tilt up with the bar; in shot: mo
- Action: START A plain two-bar scoreboard, both bars short -> MIDDLE One bar rockets upward past the top of the board, Mo climbing a ladder to chase it -> END Mo clings to the top of the tall bar, far above the other
- Expressions: Mo dizzy and impressed
- On-screen text: 356 points
- Beats inside the shot at frames: 1, 11, 21, 30 (land a pose, a hit or a prop move on these)

### s3k4: 40 frames -> `v9/art/010/s3k4/f0001.png ... f0040.png`
- Framing: medium; camera: Tracking alongside; in shot: benzema
- Action: START Benzema steps into the white car on stage, trophy in the passenger side -> MIDDLE He fixes the wheel back on the column with a twist -> END He drives a slow circle of honour, waving, toward the garage back door
- Expressions: Royal wave, closed-lip smile
- On-screen text: (none)
- Beats inside the shot at frames: 1, 11, 21, 31 (land a pose, a hit or a prop move on these)

## Scene 4 (build) 17.38-23.59 s, location `amber_pitch`
Voice-over: "Then in Saudi Arabia, one season brought twenty-one league goals in twenty-eight games and an Al-Ittihad double." (voice starts 17.42 s)
Link from previous scene: The lap of honour carries him out of the back door onto a Saudi evening pitch.
What happens: The car is still flying: goals pile up for Al-Ittihad and two trophies end up on the bonnet.

### s4k1: 40 frames -> `v9/art/010/s4k1/f0001.png ... f0040.png`
- Framing: wide; camera: Fast side track; in shot: benzema
- Action: START The white car skids to a stop at the edge of the pitch -> MIDDLE Benzema vaults out in a yellow-and-black striped shirt, tucking the wheel into the car seat -> END He sprints toward a rolling ball
- Expressions: Hungry, focused
- On-screen text: Al-Ittihad
- Beats inside the shot at frames: 1, 11, 21, 31 (land a pose, a hit or a prop move on these)

### s4k2: 40 frames -> `v9/art/010/s4k2/f0001.png ... f0040.png`
- Framing: low-angle; camera: Behind-the-ball follow into the net; in shot: benzema
- Action: START Benzema plants his left foot beside the ball -> MIDDLE He strikes it cleanly -> END The net bulges and the ball counter on the boards flips upward
- Expressions: Eyes locked, then a shout
- On-screen text: 21 goals
- Beats inside the shot at frames: 1, 11, 21, 31 (land a pose, a hit or a prop move on these)
- A `net_swish` sound plays about 0.35 s into this shot: show the matching action then.

### s4k3: 29 frames -> `v9/art/010/s4k3/f0001.png ... f0029.png`
- Framing: insert; camera: Overhead; in shot: mo
- Action: START Mo stands beside a row of footballs lined up on the touchline -> MIDDLE He drops balls into a net bag one per beat, faster and faster -> END The bag bursts and balls roll everywhere
- Expressions: Mo delighted then overwhelmed
- On-screen text: 28 games
- Beats inside the shot at frames: 1, 10, 20 (land a pose, a hit or a prop move on these)

### s4k4: 40 frames -> `v9/art/010/s4k4/f0001.png ... f0040.png`
- Framing: medium; camera: Push-in then follow into the tunnel; in shot: benzema, mo
- Action: START Benzema returns to the car carrying two plain silver cups -> MIDDLE He sets one on each side of the bonnet -> END He pops the wheel back on and revs toward a tunnel marked by blue light
- Expressions: Satisfied grin; Mo salutes with the spanner
- On-screen text: double
- Beats inside the shot at frames: 1, 11, 21, 31 (land a pose, a hit or a prop move on these)
- A `crowd_chant` sound plays about 0.35 s into this shot: show the matching action then.

## Scene 5 (turn) 23.59-28.96 s, location `blue_pitch`
Voice-over: "Next, Al-Hilal: a debut hat-trick in a six-nil win. But six months later, he was gone." (voice starts 23.64 s)
Link from previous scene: He drives through the tunnel and out onto a blue-seated pitch, the next club.
What happens: A flying start at Al-Hilal, then the calendar pages race by and the car stalls out of the club.

### s5k1: 30 frames -> `v9/art/010/s5k1/f0001.png ... f0030.png`
- Framing: medium; camera: Whip pan ball to ball; in shot: benzema
- Action: START In a blue shirt, Benzema steps from the car as three balls roll to him -> MIDDLE He strikes all three in quick succession -> END Three balls sit in the net; he raises three fingers
- Expressions: Roaring delight
- On-screen text: Al-Hilal
- Beats inside the shot at frames: 1, 11, 21 (land a pose, a hit or a prop move on these)
- A `net_swish` sound plays about 0.35 s into this shot: show the matching action then.

### s5k2: 40 frames -> `v9/art/010/s5k2/f0001.png ... f0040.png`
- Framing: insert; camera: Slight zoom out; in shot: benzema
- Action: START A scoreboard shows a blank home and away panel -> MIDDLE The digits spin -> END They stop at six and nil as Benzema leans into frame holding the match ball
- Expressions: Cheeky wink
- On-screen text: 6-0
- Beats inside the shot at frames: 1, 11, 21, 31 (land a pose, a hit or a prop move on these)

### s5k3: 29 frames -> `v9/art/010/s5k3/f0001.png ... f0029.png`
- Framing: close-up; camera: Static, pages fly past lens; in shot: mo
- Action: START Mo stands at the big flip calendar with a full stack of pages -> MIDDLE A gust from the car flips pages in a blur -> END Six pages litter the grass and Mo clutches the last one
- Expressions: Mo's eyebrows climbing in alarm
- On-screen text: Six months
- Beats inside the shot at frames: 1, 11, 20 (land a pose, a hit or a prop move on these)

### s5k4: 30 frames -> `v9/art/010/s5k4/f0001.png ... f0030.png`
- Framing: wide; camera: Pull back and keep the car centred; in shot: benzema
- Action: START Benzema in the car turns the wheel, engine coughing -> MIDDLE The car rolls back out of the stadium gate in reverse -> END It coasts back into the original pit lane and stops; the gate shutter drops behind
- Expressions: Puzzled, looking over his shoulder
- On-screen text: gone
- Beats inside the shot at frames: 1, 11, 21 (land a pose, a hit or a prop move on these)
- A `crowd_groan` sound plays about 0.35 s into this shot: show the matching action then.

## Scene 6 (consequence) 28.96-36.00 s, location `pit_lane`
Voice-over: "The catch: his reported twenty-three million dollar yearly ambassador deal is cancelled if he plays for non-Saudi clubs." (voice starts 28.97 s)
Link from previous scene: The reversing car arrives back in the pit lane where a contract-shaped welcome is waiting.
What happens: A very comfortable arrangement with one painted line he may not cross.

### s6k1: 40 frames -> `v9/art/010/s6k1/f0001.png ... f0040.png`
- Framing: medium; camera: Slow push-in; in shot: benzema, mo
- Action: START Benzema climbs out; Mo waits with a gold sash and a plush armchair -> MIDDLE Mo drapes the sash on him and Benzema sinks into the armchair -> END A footrest swings up; the wheel rests on his lap
- Expressions: Surprised, then thoroughly cosy
- On-screen text: ambassador
- Beats inside the shot at frames: 1, 11, 21, 31 (land a pose, a hit or a prop move on these)

### s6k2: 40 frames -> `v9/art/010/s6k2/f0001.png ... f0040.png`
- Framing: insert; camera: Top-down; in shot: benzema
- Action: START A fat plain contract lies on the armrest -> MIDDLE Gold coins stack themselves beside it in tidy towers -> END A red stamp hovers over the page without touching
- Expressions: Only his hand, drumming
- On-screen text: reported twenty-three million
- Beats inside the shot at frames: 1, 11, 21, 31 (land a pose, a hit or a prop move on these)

### s6k3: 49 frames -> `v9/art/010/s6k3/f0001.png ... f0049.png`
- Framing: low-angle; camera: Low on the painted line; in shot: benzema
- Action: START He spots a football pitch beyond the painted pit-exit line, stands and walks toward it -> MIDDLE One boot rises over the line -> END The red stamp swoops in toward the contract and he freezes mid-step
- Expressions: Hopeful, then wide-eyed
- On-screen text: cancelled
- Beats inside the shot at frames: 1, 11, 20, 30, 40 (land a pose, a hit or a prop move on these)
- A `whistle_short` sound plays about 0.35 s into this shot: show the matching action then.

### s6k4: 40 frames -> `v9/art/010/s6k4/f0001.png ... f0040.png`
- Framing: wide; camera: Locked wide; in shot: benzema, mo
- Action: START Frozen on one leg at the line -> MIDDLE He draws the foot back inch by inch; the stamp retreats -> END He drops back into the armchair behind the line
- Expressions: Sheepish; Mo nods slowly
- On-screen text: (none)
- Beats inside the shot at frames: 1, 11, 21, 31 (land a pose, a hit or a prop move on these)

## Scene 7 (payoff) 36.00-40.55 s, location `pit_lane`
Voice-over: "So that's the pit lane: very comfy, and driving abroad would be very expensive." (voice starts 36.06 s)
Link from previous scene: Same armchair, same line, moments later: the opening picture rebuilds around him.
What happens: Back to the hook: the clamped single-seater and Benzema holding the loose wheel in comfort, while the mechanic's little go-kart sails past the line he would pay to cross.

### s7k1: 40 frames -> `v9/art/010/s7k1/f0001.png ... f0040.png`
- Framing: wide; camera: Match framing of beat 1 shot 2; in shot: benzema, mo
- Action: START Mo pushes the clamped white car up behind the armchair -> MIDDLE Benzema carries a cushion into the cockpit and settles in -> END The scene matches the opening shot, now with slippers and a footrest
- Expressions: Resigned comfort
- On-screen text: Formula One
- Beats inside the shot at frames: 1, 11, 21, 31 (land a pose, a hit or a prop move on these)

### s7k2: 30 frames -> `v9/art/010/s7k2/f0001.png ... f0030.png`
- Framing: medium; camera: Pan with the kart; in shot: mo
- Action: START Mo squeezes into the tiny red go-kart left in the garage -> MIDDLE He putts across frame, waving his cap -> END He rolls clean over the painted line and off down the open road
- Expressions: Mo blissfully happy
- On-screen text: kart
- Beats inside the shot at frames: 1, 11, 21 (land a pose, a hit or a prop move on these)

### s7k3: 39 frames -> `v9/art/010/s7k3/f0001.png ... f0039.png`
- Framing: close-up; camera: Slow push-in to the gold cap on the wheel; in shot: benzema
- Action: START Benzema watches the kart go, wheel in hands -> MIDDLE He turns the loose wheel toward the exit as if steering after it -> END Nothing moves; he lets the wheel drop into his lap and leans back
- Expressions: Longing, then a dry look straight to camera
- On-screen text: very comfy pit lane
- Beats inside the shot at frames: 1, 10, 20, 30 (land a pose, a hit or a prop move on these)
- A `crowd_groan` sound plays about 0.35 s into this shot: show the matching action then.

# 021: Nedvěd: zero points, thumb still up

**Logline:** Czechia keep losing, their general manager keeps backing the coach, and the ranking does not.
**Recurring prop:** A giant red foam thumbs-up hand
**Music:** 140.0 BPM; one beat = 10.3 frames. Cuts below already sit on beats.
**Frames to deliver:** 926 (38.6 s) in 25 shots, plus cover.png and _sheet.png

## Cast (draw these exact people in _sheet.png first)
- **Pavel Nedvěd** (`nedved`, real person: kind caricature): General manager of the Czech national teams. Look: Yellow-sitcom skin with soft peach shading; thick straw-blond hair worn long and loose, falling over the ears to the collar (his classic playing-era look, kept as the recognisable signature); lean face with a strong jaw; light eyes; lean upright build Outfit: dark navy suit, white shirt, plain red tie, no badge Signature prop: a giant red foam thumbs-up hand
- **Santi Denia** (`denia`, real person: kind caricature): Czech head coach. Look: Yellow-sitcom skin with light shading; short dark brown hair parted on the left; clean-shaven oval face, straight dark brows, small straight nose; compact trim build, a head shorter than Nedvěd Outfit: plain dark tracksuit top zipped to the chin, dark trousers Signature prop: a small white tactics board with magnets
- **Franta the kit man** (`franta`, original character): Original kit man who keeps the tally. Look: Yellow skin; pear-shaped, shiny bald head, huge brown walrus moustache, small round glasses, short legs Outfit: red polo, grey apron full of clothes pegs Signature prop: a wheeled laundry basket
- **Milada the fan** (`milada`, original character): Original loyal supporter in the stand. Look: Yellow skin; tall grey beehive hairdo, long chin, pointed cat-eye glasses, thin upright build Outfit: red-white-blue knitted scarf over a red raincoat Signature prop: a flask of tea, always closed

## Locations
- `office`: Nedvěd's glass-walled office high in the main stand, looking down on the pitch; a heavy wooden desk, a wall points counter with flip digits, a door to the tunnel.
- `pitch`: Floodlit national stadium pitch directly below the office window; Czech side in plain red shirts, white shorts, blue socks; opponents in plain white or navy. No crests.
- `press_room`: Small press room off the tunnel: long table, two microphones with plain foam covers, plain backdrop.
- `ranking_wall`: Corridor outside the press room with a tall brass rail on the wall holding a column of sliding name plates and numbers.

## Allowed on-screen words
Only the text given in a shot, the card lines (Six games, zero points | General manager Nedvěd | Three scored, fourteen conceded | Seven straight defeats | Change? Not on agenda | 53rd, behind Peru | Thumb still up), words and numbers of the narration, and the name label of a real person.

## cover.png (first frame and thumbnail)
One comic panel that tells the story at a glance: the main character large, the recurring prop, one reaction face. Headline: **Six games, zero points** (2 to 5 words, huge). Safe area y 300..1400.

## Scene 1 (hook) 0.00-4.71 s, location `office`
Voice-over: "Six games, zero points. So why does the man upstairs look so confident?" (voice starts 0.10 s)
Link from previous scene: Opening image.
What happens: Nedvěd thrusts a giant foam thumb into the lens while the points counter behind him lands on zero.

### s1k1: 41 frames -> `v9/art/021/s1k1/f0001.png ... f0041.png`
- Framing: medium; camera: Thumb fills frame, then snap pull-back to his grin; in shot: nedved
- Action: START Nedvěd beams behind his desk, one hand hidden underneath -> MIDDLE A giant red foam thumbs-up bursts up into the lens -> END He holds it high as the camera pulls back past it
- Expressions: Bright, unshakeable smile
- On-screen text: Full confidence
- Beats inside the shot at frames: 1, 11, 22, 32 (land a pose, a hit or a prop move on these)

### s1k2: 31 frames -> `v9/art/021/s1k2/f0001.png ... f0031.png`
- Framing: insert; camera: Whip tilt up from the thumb to the counter, push-in on the digit; in shot: no characters
- Action: START A wall counter with flip digits rattles -> MIDDLE Six small match flags drop beneath it one after another -> END The big digit lands on zero and wobbles
- Expressions: No faces
- On-screen text: zero points
- Beats inside the shot at frames: 1, 11, 22 (land a pose, a hit or a prop move on these)
- A `crowd_groan` sound plays about 0.35 s into this shot: show the matching action then.

### s1k3: 41 frames -> `v9/art/021/s1k3/f0001.png ... f0041.png`
- Framing: over-shoulder; camera: Rack focus from thumb to Franta; in shot: nedved, franta
- Action: START From behind Nedvěd, the window shows the pitch where Franta gathers red shirts -> MIDDLE Franta looks up, sees the thumb -> END Franta drops a shirt and scratches his bald head
- Expressions: Franta baffled
- On-screen text: six games
- Beats inside the shot at frames: 1, 11, 22, 32 (land a pose, a hit or a prop move on these)

## Scene 2 (context) 4.71-10.29 s, location `office`
Voice-over: "Meet Pavel Nedvěd, general manager of the Czech national teams, so every defeat lands on his desk." (voice starts 4.68 s)
Link from previous scene: We stay in the office as Franta climbs up from the pitch to deliver what just happened.
What happens: Results physically arrive on the desk of the general manager.

### s2k1: 41 frames -> `v9/art/021/s2k1/f0001.png ... f0041.png`
- Framing: close-up; camera: Slow push-in; in shot: nedved
- Action: START The foam thumb lowers out of frame revealing his face and blond mane -> MIDDLE He flicks his hair and taps a plain desk plate -> END He folds his hands on a spotless desk
- Expressions: Composed, courteous
- On-screen text: Pavel Nedvěd
- Beats inside the shot at frames: 1, 11, 22, 32 (land a pose, a hit or a prop move on these)

### s2k2: 52 frames -> `v9/art/021/s2k2/f0001.png ... f0052.png`
- Framing: wide; camera: Locked wide; in shot: nedved, franta
- Action: START The door bursts open, Franta pushing the laundry basket -> MIDDLE He tips out a heap of muddy red shirts and flat footballs onto the desk -> END The desk legs bow under the pile
- Expressions: Nedvěd blinks; Franta apologetic
- On-screen text: general manager
- Beats inside the shot at frames: 1, 12, 22, 32, 42 (land a pose, a hit or a prop move on these)

### s2k3: 41 frames -> `v9/art/021/s2k3/f0001.png ... f0041.png`
- Framing: medium; camera: Rise with the thumb, then look past him to the pitch; in shot: nedved
- Action: START Only Nedvěd's eyes and fringe show over the heap -> MIDDLE He pushes the foam thumb up through the middle like a periscope -> END The thumb stands on top of the pile as he peers through the window at the pitch
- Expressions: Determined
- On-screen text: every defeat
- Beats inside the shot at frames: 1, 11, 21, 32 (land a pose, a hit or a prop move on these)

## Scene 3 (build) 10.29-16.29 s, location `pitch`
Voice-over: "Then came the Nations League: six defeats, three goals scored, fourteen conceded, and relegation." (voice starts 10.59 s)
Link from previous scene: His gaze through the window takes us down onto the pitch.
What happens: The Nations League campaign in four pictures: goals fly in at the wrong end and the team drops down a level.

### s3k1: 41 frames -> `v9/art/021/s3k1/f0001.png ... f0041.png`
- Framing: wide; camera: Tracking the attack into goal; in shot: franta
- Action: START A Czech keeper in grey crouches as opponents break forward, Franta behind the goal with his basket -> MIDDLE Balls fly past the keeper from two sides -> END The net is stuffed with balls and the keeper sits among them
- Expressions: Franta wincing
- On-screen text: Nations League
- Beats inside the shot at frames: 1, 11, 21, 32 (land a pose, a hit or a prop move on these)
- A `net_swish` sound plays about 0.35 s into this shot: show the matching action then.

### s3k2: 31 frames -> `v9/art/021/s3k2/f0001.png ... f0031.png`
- Framing: insert; camera: Handheld close on the chalk; in shot: franta
- Action: START Franta stands at a chalk board with two columns -> MIDDLE He chalks three small marks on the left, then scribbles fast on the right -> END The right column overflows to fourteen and the chalk snaps
- Expressions: Franta puffing
- On-screen text: 3 scored, 14 conceded
- Beats inside the shot at frames: 1, 11, 22 (land a pose, a hit or a prop move on these)

### s3k3: 41 frames -> `v9/art/021/s3k3/f0001.png ... f0041.png`
- Framing: medium; camera: Step-down tilt matching each flag; in shot: milada
- Action: START Milada holds her scarf high in the stand -> MIDDLE Six defeat flags unroll one by one on the rail before her -> END Her arms sink lower with each until the scarf is in her lap
- Expressions: Hope draining to a flat stare
- On-screen text: six defeats
- Beats inside the shot at frames: 1, 11, 21, 32 (land a pose, a hit or a prop move on these)

### s3k4: 31 frames -> `v9/art/021/s3k4/f0001.png ... f0031.png`
- Framing: low-angle; camera: Tilt down following the basket; in shot: franta
- Action: START Franta stands at the top of a steep flight of stand steps, the plain red banner folded in his laundry basket -> MIDDLE The basket tips and clatters down one whole tier -> END It stops on the level below with the banner draped over it; Franta stares down after it
- Expressions: Franta's jaw drops
- On-screen text: relegation
- Beats inside the shot at frames: 1, 11, 22 (land a pose, a hit or a prop move on these)
- A `crowd_groan` sound plays about 0.35 s into this shot: show the matching action then.

## Scene 4 (build) 16.29-21.86 s, location `pitch`
Voice-over: "Add three red cards, and a losing run now at seven, the longest in Czech national team history." (voice starts 16.37 s)
Link from previous scene: Relegation is not the end of the damage; the camera stays on the pitch for the discipline and the run.
What happens: Cards go up, shirts pile into the basket, and the line of defeats grows longer than any before.

### s4k1: 31 frames -> `v9/art/021/s4k1/f0001.png ... f0031.png`
- Framing: close-up; camera: Sharp zoom on each card; in shot: no characters
- Action: START A referee's hand reaches into a chest pocket -> MIDDLE A red card snaps up, then a second, then a third fanned together -> END The three cards fill the frame against floodlights
- Expressions: Hand only
- On-screen text: three red cards
- Beats inside the shot at frames: 1, 11, 22 (land a pose, a hit or a prop move on these)
- A `whistle_short` sound plays about 0.35 s into this shot: show the matching action then.

### s4k2: 41 frames -> `v9/art/021/s4k2/f0001.png ... f0041.png`
- Framing: medium; camera: Dolly in on the basket; in shot: franta
- Action: START Franta waits at the tunnel mouth with an empty laundry basket as an anonymous Czech player's back disappears past him -> MIDDLE One red shirt flies into the basket, then a second, then a third -> END His basket wobbles, topped by three red shirts
- Expressions: Franta resigned
- On-screen text: (none)
- Beats inside the shot at frames: 1, 11, 21, 32 (land a pose, a hit or a prop move on these)
- A `boot_steps_tunnel` sound plays about 0.35 s into this shot: show the matching action then.

### s4k3: 31 frames -> `v9/art/021/s4k3/f0001.png ... f0031.png`
- Framing: wide; camera: Long lateral track along the flags; in shot: franta
- Action: START Franta lays defeat flags in a line along the touchline -> MIDDLE He adds a seventh, running out of touchline -> END The seventh flag trails over an old tape marker and into the tunnel
- Expressions: Franta on his knees, puzzled
- On-screen text: seven straight defeats
- Beats inside the shot at frames: 1, 11, 22 (land a pose, a hit or a prop move on these)

### s4k4: 31 frames -> `v9/art/021/s4k4/f0001.png ... f0031.png`
- Framing: insert; camera: Static macro; in shot: milada
- Action: START A dusty record plaque with a blank brass slot in the stadium corridor -> MIDDLE Milada's hand slides a number seven plate into it -> END She gives it a polish with her scarf and sighs
- Expressions: Deadpan
- On-screen text: longest losing run
- Beats inside the shot at frames: 1, 11, 21 (land a pose, a hit or a prop move on these)

## Scene 5 (turn) 21.86-27.43 s, location `press_room`
Voice-over: "Time to sack coach Santi Denia? Nedvěd says that is not on the agenda: full confidence." (voice starts 22.18 s)
Link from previous scene: The flags lead up the tunnel into the press room where everyone expects a decision.
What happens: Everyone expects a change; instead Nedvěd raises the thumb beside his coach.

### s5k1: 31 frames -> `v9/art/021/s5k1/f0001.png ... f0031.png`
- Framing: wide; camera: Slow creeping push-in; in shot: denia, milada
- Action: START Denia sits alone at the table holding his tactics board, an empty chair beside him -> MIDDLE The line of defeat flags slides in under the door; Milada peeks through it -> END Denia glances at the empty chair and gulps
- Expressions: Denia tense
- On-screen text: Santi Denia
- Beats inside the shot at frames: 1, 11, 21 (land a pose, a hit or a prop move on these)

### s5k2: 30 frames -> `v9/art/021/s5k2/f0001.png ... f0030.png`
- Framing: low-angle; camera: Low angle, slight tilt up; in shot: nedved, denia
- Action: START A shadow with a mane falls across Denia -> MIDDLE Nedvěd strides in, one arm behind his back -> END He stops over the chair as Denia shrinks, clutching the board
- Expressions: Nedvěd unreadable; Denia braced
- On-screen text: (none)
- Beats inside the shot at frames: 1, 11, 21 (land a pose, a hit or a prop move on these)

### s5k3: 42 frames -> `v9/art/021/s5k3/f0001.png ... f0042.png`
- Framing: medium; camera: Snap zoom on the thumb; in shot: nedved, denia
- Action: START Nedvěd's hidden arm tenses -> MIDDLE He swings out the giant foam thumb instead of bad news -> END He plants it between them and pats Denia's shoulder
- Expressions: Nedvěd serene; Denia astonished then relieved
- On-screen text: not on the agenda
- Beats inside the shot at frames: 1, 12, 22, 32 (land a pose, a hit or a prop move on these)

### s5k4: 30 frames -> `v9/art/021/s5k4/f0001.png ... f0030.png`
- Framing: insert; camera: Top-down; in shot: nedved
- Action: START A meeting agenda sheet with ruled blank lines, a coach's whistle lying on top of it -> MIDDLE Nedvěd's hand slides the whistle off the agenda, unharmed, and sets it safely aside -> END He stamps a thumbs-up on the sheet beside it
- Expressions: Hand only, steady
- On-screen text: full confidence
- Beats inside the shot at frames: 1, 11, 21 (land a pose, a hit or a prop move on these)
- A `whistle_short` sound plays about 0.35 s into this shot: show the matching action then.

## Scene 6 (consequence) 27.43-33.43 s, location `ranking_wall`
Voice-over: "But the FIFA ranking was less loyal: fifty-third, the lowest since twenty seventeen, and behind Peru." (voice starts 27.61 s)
Link from previous scene: He walks out of the press room, thumb on shoulder, and meets the ranking board in the corridor.
What happens: The ranking plate slides down the board and comes to rest underneath Peru.

### s6k1: 31 frames -> `v9/art/021/s6k1/f0001.png ... f0031.png`
- Framing: medium; camera: Track with Nedvěd then tilt up; in shot: nedved, franta
- Action: START Nedvěd strolls past the tall brass ranking rail, whistling -> MIDDLE Franta on a wooden crate grips the Czech name plate, plain red-white-blue -> END The plate slips from his fingers and slides down the rail
- Expressions: Franta panicked; Nedvěd not yet looking
- On-screen text: FIFA ranking
- Beats inside the shot at frames: 1, 12, 22 (land a pose, a hit or a prop move on these)

### s6k2: 41 frames -> `v9/art/021/s6k2/f0001.png ... f0041.png`
- Framing: insert; camera: Follow the plate down; in shot: no characters
- Action: START The plate slides past higher numbers -> MIDDLE It slows, bounces -> END It clicks into slot fifty-three
- Expressions: No faces
- On-screen text: 53rd
- Beats inside the shot at frames: 1, 12, 22, 32 (land a pose, a hit or a prop move on these)
- A `crowd_groan` sound plays about 0.35 s into this shot: show the matching action then.

### s6k3: 31 frames -> `v9/art/021/s6k3/f0001.png ... f0031.png`
- Framing: close-up; camera: Slow push-in; in shot: nedved
- Action: START Nedvěd stops and turns -> MIDDLE His eyes travel up one slot to a white plate with a red diagonal stripe -> END He reads it twice, fringe falling over one eye
- Expressions: Confidence flickering into a double take
- On-screen text: Peru
- Beats inside the shot at frames: 1, 12, 22 (land a pose, a hit or a prop move on these)

### s6k4: 41 frames -> `v9/art/021/s6k4/f0001.png ... f0041.png`
- Framing: wide; camera: Locked wide; in shot: nedved, franta, milada
- Action: START Milada joins them holding an old plate stack dated by year tabs -> MIDDLE She flips back through tabs to find a worse slot -> END She stops far back and holds up the tab
- Expressions: All three staring; Milada flat
- On-screen text: lowest since 2017
- Beats inside the shot at frames: 1, 12, 22, 32 (land a pose, a hit or a prop move on these)

## Scene 7 (payoff) 33.43-38.58 s, location `office`
Voice-over: "So there it is: zero points, fifty-third place, and one thumb still pointing firmly up." (voice starts 33.66 s)
Link from previous scene: From the board Nedvěd climbs back to his office, where the story began.
What happens: The opening picture returns with every consequence piled up, and the thumb goes up again.

### s7k1: 42 frames -> `v9/art/021/s7k1/f0001.png ... f0042.png`
- Framing: wide; camera: Match framing of beat 2 shot 2; in shot: nedved, franta
- Action: START The office as before: counter on zero, the shirt heap still on the desk -> MIDDLE Franta adds the Czech ranking plate to the top of the heap -> END The desk finally cracks in the middle and sags
- Expressions: Franta sheepish
- On-screen text: zero points
- Beats inside the shot at frames: 1, 12, 22, 32 (land a pose, a hit or a prop move on these)

### s7k2: 41 frames -> `v9/art/021/s7k2/f0001.png ... f0041.png`
- Framing: medium; camera: Push-in; in shot: nedved, denia
- Action: START Denia peers round the door with his board; Nedvěd sits in the sagging pile -> MIDDLE Nedvěd lifts the foam thumb, now bent and floppy -> END He props it upright with a ruler and holds it high
- Expressions: Nedvěd smiling exactly as at the start; Denia unsure, then half smile
- On-screen text: 53rd
- Beats inside the shot at frames: 1, 11, 21, 31 (land a pose, a hit or a prop move on these)

### s7k3: 41 frames -> `v9/art/021/s7k3/f0001.png ... f0041.png`
- Framing: close-up; camera: Hold, tiny final push-in; in shot: nedved
- Action: START Thumb and face in frame -> MIDDLE The thumb starts to droop -> END He flicks it back up without looking, eyes to camera
- Expressions: Calm, immovable
- On-screen text: Full confidence
- Beats inside the shot at frames: 1, 11, 21, 32 (land a pose, a hit or a prop move on these)
- A `applause` sound plays about 0.35 s into this shot: show the matching action then.

# 028: R9: the goals and the sorry haircut

**Logline:** Ronaldo's finishing won everything it needed to; his famous haircut later got an apology.
**Recurring prop:** A round barber's hand mirror with a green handle
**Music:** 125.0 BPM; one beat = 11.5 frames. Cuts below already sit on beats.
**Frames to deliver:** 1025 (42.7 s) in 24 shots, plus cover.png and _sheet.png

## Cast (draw these exact people in _sheet.png first)
- **Ronaldo Nazario (R9)** (`ronaldo`, real person: kind caricature): Brazilian striker, later club owner. Look: Yellow-sitcom skin with warm golden-brown shading; warm open face, broad grin with visible front teeth, dark brows, athletic powerful build. Hair by era: scenes 1 and 4 shaved head with one half-moon patch of short dark hair at the front hairline; scenes 2-3 close buzz cut; scenes 5-7 short neat dark hair Outfit: Scenes 1 and 7: plain pale blue polo; scene 2: plain yellow shirt with green collar, number 9; scene 3: blue-and-garnet striped shirt; scene 4: plain yellow shirt with green collar, number 9, blue shorts; scenes 5-6: charcoal suit, open white collar Signature prop: a round barber's hand mirror with a green handle
- **Beto the barber** (`beto`, original character): Original barber who made the haircut and follows him everywhere. Look: Skinny, tall pompadour of grey hair, pencil moustache, big ears, long neck Outfit: white barber's tunic, black comb behind one ear Signature prop: electric hair clippers with a coiled cord
- **Dona Marlene** (`marlene`, original character): Original mum waiting for an explanation. Look: Short, round, curly auburn hair in rollers, heavy lids, folded arms Outfit: green floral dress, pink slippers Signature prop: a handbag she swings onto her elbow

## Locations
- `barbershop`: A cosy retro barbershop: red leather chair, big mirror, checkered floor, a shelf for trophies, a back door that opens straight onto a pitch. No lettering or logos.
- `club_pitch`: Sunny Spanish stadium pitch through the barbershop back door; plain boards, blue-garnet crowd.
- `final_pitch`: Floodlit World Cup final stadium, gold confetti cannons, opposing keeper in plain dark kit, opponents in white shirts and black shorts.
- `boardroom`: Club president's office overlooking a stadium with violet-and-white seats; long table, leather chair, a big brass ground-floor-to-top-floor lift indicator.
- `lift_hall`: Two glass lifts beside the pitch: one in a violet-white shaft, one in a blue shaft.

## Allowed on-screen words
Only the text given in a shot, the card lines (Sorry, about the haircut | R9: two Ballon d'Or | 47 goals, 49 games | 2002: Golden Boot | Now he's the owner | Up, down, sold | One apology, no defenders), words and numbers of the narration, and the name label of a real person.

## cover.png (first frame and thumbnail)
One comic panel that tells the story at a glance: the main character large, the recurring prop, one reaction face. Headline: **Sorry, about the haircut** (2 to 5 words, huge). Safe area y 300..1400.

## Scene 1 (hook) 0.00-4.80 s, location `barbershop`
Voice-over: "One of football's great finishers once apologised. Not for a miss. For a haircut." (voice starts 0.10 s)
Link from previous scene: Opening image.
What happens: Under the barber's cape, Ronaldo sees the forelock haircut in a hand mirror while a mum waits at the window.

### s1k1: 35 frames -> `v9/art/028/s1k1/f0001.png ... f0035.png`
- Framing: close-up; camera: Fast pull-back from the clippers; in shot: ronaldo, beto
- Action: START Clippers buzz up the back of a head hidden by a white towel -> MIDDLE Beto whips the towel away -> END The shaved head with one half-moon forelock is revealed
- Expressions: Beto proud; Ronaldo eyes still shut
- On-screen text: (none)
- Beats inside the shot at frames: 1, 13, 24 (land a pose, a hit or a prop move on these)

### s1k2: 46 frames -> `v9/art/028/s1k2/f0001.png ... f0046.png`
- Framing: medium; camera: Over the mirror push-in, reflection sharp; in shot: ronaldo
- Action: START Ronaldo raises the green-handled mirror -> MIDDLE He opens his eyes and tilts it to see the forelock -> END He pats the patch and winces
- Expressions: Curious, then a wince
- On-screen text: a haircut
- Beats inside the shot at frames: 1, 12, 24, 35 (land a pose, a hit or a prop move on these)

### s1k3: 34 frames -> `v9/art/028/s1k3/f0001.png ... f0034.png`
- Framing: wide; camera: Pan from window to chair; in shot: ronaldo, beto, marlene
- Action: START Marlene marches up outside the shop window -> MIDDLE She taps the glass hard with one finger and points at his hair -> END Ronaldo slides down the chair behind the mirror
- Expressions: Marlene stern; Ronaldo guilty; Beto suddenly busy sweeping
- On-screen text: apologised
- Beats inside the shot at frames: 1, 12, 24 (land a pose, a hit or a prop move on these)

## Scene 2 (context) 4.80-11.04 s, location `barbershop`
Voice-over: "This is Brazil's Ronaldo, R nine, twice winner of the Ballon d'Or, football's top individual prize." (voice starts 4.81 s)
Link from previous scene: Hiding in the chair, he spins away from the window to the trophy shelf, which tells us who he is.
What happens: The chair spin introduces R9: two golden balls on the shelf and a number nine shirt.

### s2k1: 46 frames -> `v9/art/028/s2k1/f0001.png ... f0046.png`
- Framing: medium; camera: Rotate with the chair; in shot: ronaldo
- Action: START The red chair spins, cape flying, Ronaldo now with a buzz cut in a yellow shirt (a memory of earlier years) -> MIDDLE The cape flies off to show the number 9 -> END The chair stops with him facing camera, mirror in hand
- Expressions: Big open grin
- On-screen text: R9
- Beats inside the shot at frames: 1, 13, 24, 36 (land a pose, a hit or a prop move on these)

### s2k2: 58 frames -> `v9/art/028/s2k2/f0001.png ... f0058.png`
- Framing: insert; camera: Tilt up to the shelf; in shot: beto
- Action: START An empty shelf above the mirror -> MIDDLE Beto sets down one golden ball trophy, then a second -> END He buffs them with his tunic
- Expressions: Beto glowing
- On-screen text: two Ballon d'Or
- Beats inside the shot at frames: 1, 13, 24, 36, 47 (land a pose, a hit or a prop move on these)
- A `applause` sound plays about 0.35 s into this shot: show the matching action then.

### s2k3: 46 frames -> `v9/art/028/s2k3/f0001.png ... f0046.png`
- Framing: over-shoulder; camera: Follow him through the doorway; in shot: ronaldo, beto
- Action: START Ronaldo checks the mirror, which reflects the back door -> MIDDLE The door swings open on a sunlit pitch -> END He leaps from the chair, tosses the mirror to Beto and runs through
- Expressions: Eager; Beto fumbling the catch
- On-screen text: Brazil
- Beats inside the shot at frames: 1, 12, 24, 35 (land a pose, a hit or a prop move on these)

## Scene 3 (build) 11.04-17.76 s, location `club_pitch`
Voice-over: "In one Barcelona season, nineteen ninety-six to ninety-seven, he scored forty-seven goals in forty-nine games." (voice starts 10.93 s)
Link from previous scene: He runs through the barbershop door and comes out on a Barcelona pitch.
What happens: A blur of goals; Beto cannot keep count on his comb.

### s3k1: 34 frames -> `v9/art/028/s3k1/f0001.png ... f0034.png`
- Framing: wide; camera: Fast side track; in shot: ronaldo, beto
- Action: START Ronaldo in blue-and-garnet stripes collects the ball at halfway, Beto trailing with the mirror -> MIDDLE He bursts past two defenders -> END A third is left spinning as he reaches the box
- Expressions: Joyful concentration
- On-screen text: Barcelona
- Beats inside the shot at frames: 1, 12, 24 (land a pose, a hit or a prop move on these)

### s3k2: 47 frames -> `v9/art/028/s3k2/f0001.png ... f0047.png`
- Framing: low-angle; camera: Low track at boot height; in shot: ronaldo
- Action: START He steps over the ball in front of the keeper -> MIDDLE He slides past him -> END He rolls it into an empty net
- Expressions: Easy grin
- On-screen text: (none)
- Beats inside the shot at frames: 1, 13, 25, 36 (land a pose, a hit or a prop move on these)
- A `net_swish` sound plays about 0.35 s into this shot: show the matching action then.

### s3k3: 46 frames -> `v9/art/028/s3k3/f0001.png ... f0046.png`
- Framing: insert; camera: Overhead spin-down; in shot: beto
- Action: START Beto snips a mark into a long paper streamer for each goal -> MIDDLE The streamer pours faster than he can cut -> END He is wrapped head to foot in paper, only the pompadour showing
- Expressions: Beto overwhelmed
- On-screen text: 47 goals
- Beats inside the shot at frames: 1, 12, 24, 35 (land a pose, a hit or a prop move on these)

### s3k4: 34 frames -> `v9/art/028/s3k4/f0001.png ... f0034.png`
- Framing: medium; camera: Push into the mirror glass; in shot: ronaldo, beto
- Action: START Ronaldo jogs back with the ball -> MIDDLE Beto breaks out of the paper and holds up the mirror -> END Ronaldo looks in it, sees a yellow shirt reflected and runs into the reflection
- Expressions: Playful
- On-screen text: 49 games
- Beats inside the shot at frames: 1, 12, 24 (land a pose, a hit or a prop move on these)
- A `crowd_chant` sound plays about 0.35 s into this shot: show the matching action then.

## Scene 4 (build) 17.76-23.52 s, location `final_pitch`
Voice-over: "That haircut appeared at the two thousand and two World Cup, where he scored eight goals, two in the final." (voice starts 17.94 s)
Link from previous scene: Through the mirror reflection we land at the World Cup final, and the forelock from the opening is on his head.
What happens: The haircut from the hook is worn in glory: two goals past Germany's keeper and a golden boot.

### s4k1: 35 frames -> `v9/art/028/s4k1/f0001.png ... f0035.png`
- Framing: close-up; camera: Push-in on the forelock; in shot: ronaldo
- Action: START Buzzed head bowed -> MIDDLE He looks up and the half-moon forelock catches the floodlight -> END He sets his eyes on goal
- Expressions: Fierce focus
- On-screen text: 2002
- Beats inside the shot at frames: 1, 13, 24 (land a pose, a hit or a prop move on these)

### s4k2: 34 frames -> `v9/art/028/s4k2/f0001.png ... f0034.png`
- Framing: wide; camera: Track the rebound into the net; in shot: ronaldo
- Action: START The dark-kitted keeper parries a ball loose -> MIDDLE Ronaldo pounces and pokes it home -> END He wheels away wagging one finger
- Expressions: Elation
- On-screen text: two in the final
- Beats inside the shot at frames: 1, 12, 24 (land a pose, a hit or a prop move on these)
- A `net_swish` sound plays about 0.35 s into this shot: show the matching action then.

### s4k3: 35 frames -> `v9/art/028/s4k3/f0001.png ... f0035.png`
- Framing: low-angle; camera: Behind the ball into the corner; in shot: ronaldo
- Action: START Second ball rolls to him at the edge of the box -> MIDDLE He sweeps it low past the keeper -> END He raises two fingers as confetti cannons fire
- Expressions: Huge open shout
- On-screen text: eight goals
- Beats inside the shot at frames: 1, 13, 24 (land a pose, a hit or a prop move on these)
- A `crowd_roar` sound plays about 0.35 s into this shot: show the matching action then.

### s4k4: 34 frames -> `v9/art/028/s4k4/f0001.png ... f0034.png`
- Framing: medium; camera: Pan from boot to stand; in shot: ronaldo, beto, marlene
- Action: START Beto runs on holding a golden boot -> MIDDLE Ronaldo lifts it beside his forelock -> END In the stand Marlene lowers binoculars and stares at the hair, not the boot
- Expressions: Ronaldo beaming; Marlene deeply unimpressed
- On-screen text: Golden Boot
- Beats inside the shot at frames: 1, 12, 24 (land a pose, a hit or a prop move on these)

## Scene 5 (turn) 23.52-28.80 s, location `boardroom`
Voice-over: "Years later the finisher turned owner, buying fifty-one per cent of Spain's Real Valladolid." (voice starts 23.44 s)
Link from previous scene: The confetti settles into paperwork as the golden boot is set down on a boardroom table.
What happens: Boots off, suit on: he takes the owner's chair of a Spanish club, mirror and all.

### s5k1: 46 frames -> `v9/art/028/s5k1/f0001.png ... f0046.png`
- Framing: insert; camera: Overhead, slow push; in shot: no characters
- Action: START Golden boot lands on a polished table with the last confetti -> MIDDLE A plain contract slides beside it -> END A pen drops across the signature line
- Expressions: No faces
- On-screen text: Real Valladolid
- Beats inside the shot at frames: 1, 13, 24, 36 (land a pose, a hit or a prop move on these)

### s5k2: 35 frames -> `v9/art/028/s5k2/f0001.png ... f0035.png`
- Framing: medium; camera: Push-in on the slice; in shot: ronaldo, beto
- Action: START Ronaldo in a charcoal suit, short dark hair, stands by the leather chair -> MIDDLE Beto presents a round pie chart on a tray and slices just over half -> END Ronaldo takes the bigger piece with a flourish
- Expressions: Confident owner's smile
- On-screen text: fifty-one per cent
- Beats inside the shot at frames: 1, 13, 25 (land a pose, a hit or a prop move on these)
- A `applause` sound plays about 0.35 s into this shot: show the matching action then.

### s5k3: 46 frames -> `v9/art/028/s5k3/f0001.png ... f0046.png`
- Framing: wide; camera: Pull back to reveal the indicator; in shot: ronaldo
- Action: START He sits and swivels to the window over violet-and-white seats -> MIDDLE He holds up the mirror to admire the view behind him -> END The brass lift indicator on the wall begins to twitch
- Expressions: Contented, not noticing
- On-screen text: owner
- Beats inside the shot at frames: 1, 13, 24, 36 (land a pose, a hit or a prop move on these)

## Scene 6 (consequence) 28.80-35.52 s, location `lift_hall`
Voice-over: "Owning was less clinical: three relegations, two promotions. He also bought Cruzeiro, then sold it in twenty twenty-four." (voice starts 28.84 s)
Link from previous scene: The twitching indicator turns out to be a lift beside the pitch, and he steps in.
What happens: The owner's life as a lift ride: down, up, down; then a quick in-and-out of a second lift.

### s6k1: 35 frames -> `v9/art/028/s6k1/f0001.png ... f0035.png`
- Framing: wide; camera: Camera rides the shaft with the lift; in shot: ronaldo, beto
- Action: START Ronaldo and Beto stand in the violet-white glass lift, mirror under his arm -> MIDDLE It plunges a floor, shoots up one, plunges again -> END They end pressed to the floor, Beto's pompadour flattened
- Expressions: Alarm; Beto green around the gills
- On-screen text: Real Valladolid
- Beats inside the shot at frames: 1, 13, 24 (land a pose, a hit or a prop move on these)
- A `crowd_groan` sound plays about 0.35 s into this shot: show the matching action then.

### s6k2: 46 frames -> `v9/art/028/s6k2/f0001.png ... f0046.png`
- Framing: insert; camera: Static close, needle snaps on beat; in shot: no characters
- Action: START A brass indicator with a needle between two arrows -> MIDDLE The needle swings down three times and up twice, in alternation -> END It stops pointing down
- Expressions: No faces
- On-screen text: three relegations, two promotions
- Beats inside the shot at frames: 1, 12, 24, 35 (land a pose, a hit or a prop move on these)

### s6k3: 34 frames -> `v9/art/028/s6k3/f0001.png ... f0034.png`
- Framing: medium; camera: Whip pan from violet to blue; in shot: ronaldo
- Action: START Ronaldo steps out dizzy and sees a blue lift -> MIDDLE He hops in with a blue scarf and a handshake with a gloved doorman -> END The doors close behind him
- Expressions: Fresh optimism
- On-screen text: Cruzeiro
- Beats inside the shot at frames: 1, 12, 24 (land a pose, a hit or a prop move on these)

### s6k4: 46 frames -> `v9/art/028/s6k4/f0001.png ... f0046.png`
- Framing: medium; camera: Track out with them; in shot: ronaldo, beto
- Action: START The blue doors open again almost at once -> MIDDLE He hands the blue scarf to the doorman with a sold tag tied on -> END He walks off briskly toward a familiar barbershop door, Beto scurrying after
- Expressions: Businesslike nod
- On-screen text: sold 2024
- Beats inside the shot at frames: 1, 13, 24, 36 (land a pose, a hit or a prop move on these)
- A `whistle_full_time` sound plays about 0.35 s into this shot: show the matching action then.

## Scene 7 (payoff) 35.52-42.72 s, location `barbershop`
Voice-over: "In twenty twenty-one he called that haircut horrible, apologising to mothers whose sons copied it. Defenders got nothing." (voice starts 35.77 s)
Link from previous scene: He walks back through the barbershop door; the narration dates the apology to twenty twenty-one, and the same chair and window return.
What happens: The opening pays off: he turns the mirror on the old haircut, admits it was horrible and apologises to Marlene.

### s7k1: 58 frames -> `v9/art/028/s7k1/f0001.png ... f0058.png`
- Framing: medium; camera: Match framing of beat 1 shot 2; in shot: ronaldo, beto
- Action: START Ronaldo, short-haired, sits in the red chair and looks in the green mirror -> MIDDLE The reflection shows the old forelock staring back -> END He grimaces and turns the mirror face down
- Expressions: Honest cringe; Beto offended
- On-screen text: horrible
- Beats inside the shot at frames: 1, 13, 24, 36, 47 (land a pose, a hit or a prop move on these)

### s7k2: 58 frames -> `v9/art/028/s7k2/f0001.png ... f0058.png`
- Framing: wide; camera: Slow push-in; in shot: ronaldo, marlene
- Action: START He opens the shop door to Marlene, handbag on elbow -> MIDDLE He holds out the mirror with both hands and bows his head -> END She takes it, checks her own curlers and gives a small nod
- Expressions: Ronaldo sincere; Marlene softening
- On-screen text: apologised
- Beats inside the shot at frames: 1, 13, 24, 36, 47 (land a pose, a hit or a prop move on these)
- A `applause` sound plays about 0.35 s into this shot: show the matching action then.

### s7k3: 57 frames -> `v9/art/028/s7k3/f0001.png ... f0057.png`
- Framing: close-up; camera: Snap zoom to the plug; in shot: beto, ronaldo
- Action: START Beto lifts the clippers hopefully behind Ronaldo -> MIDDLE Ronaldo catches his wrist without looking -> END He pulls the plug and the buzzing cord drops
- Expressions: Ronaldo firm, half smile; Beto crushed
- On-screen text: haircut
- Beats inside the shot at frames: 1, 12, 24, 35, 47 (land a pose, a hit or a prop move on these)

# 059: Fleetwood: no practice, no problem

**Logline:** A fourth-tier side hold the champions, win on penalties, and the decisive kick comes from a man who had not practised penalties.
**Recurring prop:** Stan's clipboard penalty practice list with one unticked box
**Music:** 130.0 BPM; one beat = 11.1 frames. Cuts below already sit on beats.
**Frames to deliver:** 975 (40.6 s) in 21 shots, plus cover.png and _sheet.png

## Cast (draw these exact people in _sheet.png first)
- **Conor Haughey** (`haughey`, real person: kind caricature): Fleetwood's 19-year-old penalty taker. Look: Yellow-sitcom skin with light shading; short brown hair with a textured fringe; smooth oval face; lean young adult build Outfit: plain red shirt with white sleeves, white shorts Signature prop: a pair of bright boots he keeps looking down at
- **Jay Lynch** (`lynch`, real person: kind caricature): Fleetwood goalkeeper. Look: Yellow-sitcom skin with light shading; short dark-blond hair; square jaw, light stubble; tall broad build Outfit: plain green keeper kit Signature prop: big white gloves he claps together
- **Mikel Arteta** (`arteta`, real person: kind caricature): Arsenal manager. Look: Yellow-sitcom skin with warm olive shading; short neat dark hair with a side parting; slim face, dark brows, clean shaven or faint stubble; trim build Outfit: long black coat over a black jumper, no badge Signature prop: a pointing index finger aimed at the sky
- **Bruno Guimaraes** (`bruno`, real person: kind caricature): Arsenal penalty taker. Look: Yellow-sitcom skin with tan shading; dark hair short at the sides and fuller on top; trimmed dark beard; medium athletic build Outfit: plain dark navy shirt and shorts (art choice to separate the teams) Signature prop: the ball he places very carefully
- **Stan the kit man** (`stan`, original character): Original Fleetwood kit man with the practice list. Look: Short, round, huge white eyebrows, bobble hat, red nose from the cold Outfit: padded red coat, fingerless gloves Signature prop: a clipboard penalty practice list with a pencil on a string

## Locations
- `floodlit_ground`: Fleetwood's home ground at night, drawn as a small, tight floodlit English ground: low stands close to the pitch, plain red and white scarves, breath clouds, a low front rail with an upturned wooden crate. No signage or crests.
- `tunnel`: Narrow brick players' tunnel with a kit-room table, a long row of numbered coat pegs on the wall and a view of the floodlights.
- `dugout`: Touchline dugouts under the floodlights, fourth official's area.
- `penalty_box`: The penalty area and goal at the end where the shootout is taken, huddles of both teams on halfway.

## Allowed on-screen words
Only the text given in a shot, the card lines (No penalty practice | 18th versus champions | One-one | Arteta: drone, eight minutes | Lynch saves | Shootout: 5-3 | First time ever), words and numbers of the narration, and the name label of a real person.

## cover.png (first frame and thumbnail)
One comic panel that tells the story at a glance: the main character large, the recurring prop, one reaction face. Headline: **No penalty practice** (2 to 5 words, huge). Safe area y 300..1400.

## Scene 1 (hook) 0.00-5.54 s, location `penalty_box`
Voice-over: "A League Two club knocked out the Premier League champions, with a winner who hadn't practised penalties." (voice starts 0.10 s)
Link from previous scene: Opening image.
What happens: A young player stands over the decisive penalty while a kit man finds his name unticked on the practice list.

### s1k1: 44 frames -> `v9/art/059/s1k1/f0001.png ... f0044.png`
- Framing: close-up; camera: Rise from boots to face; in shot: haughey
- Action: START A ball sits on the spot; two bright boots step in beside it -> MIDDLE Haughey crouches and turns the ball as if unsure which way up it goes -> END He stands and puffs out his cheeks
- Expressions: Wide eyes, nervous half smile
- On-screen text: No penalty practice
- Beats inside the shot at frames: 1, 12, 23, 34 (land a pose, a hit or a prop move on these)

### s1k2: 45 frames -> `v9/art/059/s1k2/f0001.png ... f0045.png`
- Framing: insert; camera: Tight push-in on the empty box; in shot: stan
- Action: START Stan's gloved finger runs down a clipboard list full of ticks -> MIDDLE It stops at one row with an empty box -> END The pencil on its string drops and swings
- Expressions: Only eyebrows and finger
- On-screen text: penalties
- Beats inside the shot at frames: 1, 12, 23, 35 (land a pose, a hit or a prop move on these)

### s1k3: 44 frames -> `v9/art/059/s1k3/f0001.png ... f0044.png`
- Framing: wide; camera: Wide, then fast rewind zoom-out; in shot: haughey, stan
- Action: START Haughey at the spot, a whole small ground holding its breath, Stan on the touchline -> MIDDLE He starts his run-up -> END The frame freezes mid-stride and rewinds backwards
- Expressions: Stan hiding behind the clipboard
- On-screen text: League Two
- Beats inside the shot at frames: 1, 12, 23, 34 (land a pose, a hit or a prop move on these)
- A `whistle_short` sound plays about 0.35 s into this shot: show the matching action then.

## Scene 2 (context) 5.54-12.00 s, location `tunnel`
Voice-over: "Fleetwood sat eighteenth in the fourth tier; Arsenal were champions and last season's beaten League Cup finalists." (voice starts 5.75 s)
Link from previous scene: The rewind lands before kick-off in the tunnel, where Stan carries the same clipboard.
What happens: Two very different teams line up side by side before the cup tie.

### s2k1: 55 frames -> `v9/art/059/s2k1/f0001.png ... f0055.png`
- Framing: medium; camera: Handheld follow; in shot: stan, haughey
- Action: START Stan hands out red shirts from the kit table -> MIDDLE He offers Haughey the clipboard and mimes a kick -> END Haughey shrugs, pulls on his shirt and walks past
- Expressions: Stan's eyebrows up; Haughey relaxed
- On-screen text: Fleetwood
- Beats inside the shot at frames: 1, 12, 23, 34, 45 (land a pose, a hit or a prop move on these)

### s2k2: 45 frames -> `v9/art/059/s2k2/f0001.png ... f0045.png`
- Framing: insert; camera: Long lateral track along the pegs; in shot: stan
- Action: START A long row of numbered kit pegs runs down the tunnel wall -> MIDDLE Stan shuffles along it, counting pegs with his pencil -> END He stops far down at peg eighteen and proudly hangs his bobble hat on it
- Expressions: Stan proud anyway
- On-screen text: 18th, League Two
- Beats inside the shot at frames: 1, 12, 24, 35 (land a pose, a hit or a prop move on these)

### s2k3: 55 frames -> `v9/art/059/s2k3/f0001.png ... f0055.png`
- Framing: wide; camera: Low track behind the boots; in shot: arteta, bruno, haughey, lynch
- Action: START Two lines of players wait in the tunnel, navy on one side, red on the other -> MIDDLE Arteta strides past the navy line past a gleaming plain trophy -> END Both lines walk out toward the lights
- Expressions: Arteta brisk; Haughey peeking across; Lynch clapping gloves
- On-screen text: champions
- Beats inside the shot at frames: 1, 12, 23, 34, 45 (land a pose, a hit or a prop move on these)
- A `boot_steps_tunnel` sound plays about 0.35 s into this shot: show the matching action then.

## Scene 3 (build) 12.00-16.62 s, location `floodlit_ground`
Voice-over: "In the League Cup fourth round, the champions could not get past them: one-one." (voice starts 12.26 s)
Link from previous scene: The two lines walk out of the tunnel straight onto the pitch and kick off.
What happens: Fleetwood trade blows with the champions until the scoreboard reads level.

### s3k1: 33 frames -> `v9/art/059/s3k1/f0001.png ... f0033.png`
- Framing: wide; camera: Sweeping lateral track; in shot: haughey, lynch
- Action: START Navy shirts swarm forward toward Lynch's goal -> MIDDLE Red shirts throw themselves into a line; Lynch tips a shot over -> END The line springs up and clears it long
- Expressions: Lynch roaring; defenders gritted
- On-screen text: League Cup
- Beats inside the shot at frames: 1, 12, 23 (land a pose, a hit or a prop move on these)
- A `crowd_chant` sound plays about 0.35 s into this shot: show the matching action then.

### s3k2: 45 frames -> `v9/art/059/s3k2/f0001.png ... f0045.png`
- Framing: medium; camera: Slow push-in; in shot: arteta
- Action: START Arteta waves his side forward -> MIDDLE He sees the ball cleared again -> END He folds his arms tight
- Expressions: Impatient, then frowning
- On-screen text: fourth round
- Beats inside the shot at frames: 1, 12, 23, 35 (land a pose, a hit or a prop move on these)

### s3k3: 33 frames -> `v9/art/059/s3k3/f0001.png ... f0033.png`
- Framing: medium; camera: Push-in, then tilt as he wobbles; in shot: stan
- Action: START Stan climbs onto a crate behind the front rail, clipboard in his teeth -> MIDDLE He thrusts one gloved finger into the air, then one on the other hand -> END He shakes both fingers at the crowd and nearly topples off the crate
- Expressions: Disbelief turning to joy
- On-screen text: 1-1
- Beats inside the shot at frames: 1, 12, 23 (land a pose, a hit or a prop move on these)
- A `crowd_roar` sound plays about 0.35 s into this shot: show the matching action then.

## Scene 4 (build) 16.62-22.62 s, location `dugout`
Voice-over: "Arsenal's Max Dowman saw red in the eighty-fifth minute, and manager Arteta says a drone stopped play." (voice starts 16.61 s)
Link from previous scene: With the score level, the night turns strange on the same pitch.
What happens: A red card for Arsenal and, as Arteta tells it, a drone that stops the match (the source does not say which came first).

### s4k1: 44 frames -> `v9/art/059/s4k1/f0001.png ... f0044.png`
- Framing: medium; camera: Snap tilt to the card; in shot: arteta
- Action: START A referee's arm rises on the pitch, pointing the card away from the dugout; no booked player is shown -> MIDDLE The red card goes up into the floodlight while Arteta stands well back in his technical area, clearly not the one being booked -> END Arteta, small behind it, throws his head back
- Expressions: Exasperated
- On-screen text: 85th minute
- Beats inside the shot at frames: 1, 12, 23, 34 (land a pose, a hit or a prop move on these)
- A `whistle_short` sound plays about 0.35 s into this shot: show the matching action then.

### s4k2: 56 frames -> `v9/art/059/s4k2/f0001.png ... f0056.png`
- Framing: low-angle; camera: Look straight up, drone grows in frame; in shot: no characters
- Action: START Floodlights and night sky -> MIDDLE A small plain drone buzzes down into the beam -> END It hovers over the centre circle as players below point
- Expressions: No faces
- On-screen text: a drone
- Beats inside the shot at frames: 1, 12, 23, 34, 45 (land a pose, a hit or a prop move on these)
- A `crowd_groan` sound plays about 0.35 s into this shot: show the matching action then.

### s4k3: 44 frames -> `v9/art/059/s4k3/f0001.png ... f0044.png`
- Framing: wide; camera: Wide with a slow drift; in shot: arteta, stan
- Action: START The referee stands with arms out, players idle -> MIDDLE Arteta jabs his finger at the sky while Stan fills the pause by offering Haughey the practice list again -> END Haughey waves it off and ties a lace
- Expressions: Arteta animated; Stan hopeful; Haughey unbothered
- On-screen text: Arteta: eight minutes
- Beats inside the shot at frames: 1, 12, 23, 34 (land a pose, a hit or a prop move on these)

## Scene 5 (turn) 22.62-28.16 s, location `penalty_box`
Voice-over: "Level, it went to penalties, where Jay Lynch saved from Bruno Guimaraes, and the upset looked real." (voice starts 22.52 s)
Link from previous scene: The drone gone and time up, both teams move to the penalty area for the shootout.
What happens: The match swings: Lynch guesses right and keeps out Guimaraes.

### s5k1: 44 frames -> `v9/art/059/s5k1/f0001.png ... f0044.png`
- Framing: medium; camera: Alternating push-in across the line of sight; in shot: bruno, lynch
- Action: START Bruno places the ball with great care and steps back -> MIDDLE Lynch spreads his white gloves wide on the line -> END They lock eyes
- Expressions: Bruno composed; Lynch grinning
- On-screen text: Bruno Guimaraes
- Beats inside the shot at frames: 1, 12, 23, 34 (land a pose, a hit or a prop move on these)

### s5k2: 44 frames -> `v9/art/059/s5k2/f0001.png ... f0044.png`
- Framing: low-angle; camera: Low behind the net, follow the dive; in shot: lynch
- Action: START Lynch bounces on his toes -> MIDDLE He launches full stretch to his side -> END His gloves slam the ball away
- Expressions: Total effort, mouth open
- On-screen text: Lynch saves
- Beats inside the shot at frames: 1, 12, 23, 34 (land a pose, a hit or a prop move on these)
- A `ball_kick` sound plays about 0.35 s into this shot: show the matching action then.

### s5k3: 45 frames -> `v9/art/059/s5k3/f0001.png ... f0045.png`
- Framing: wide; camera: Fast pull-back to the whole pitch; in shot: lynch, bruno, arteta, stan
- Action: START Lynch springs up pumping both fists -> MIDDLE The red halfway huddle erupts; Bruno puts hands on head -> END Arteta stands frozen; Stan flings his bobble hat in the air
- Expressions: Ecstasy against dismay
- On-screen text: (none)
- Beats inside the shot at frames: 1, 13, 24, 35 (land a pose, a hit or a prop move on these)
- A `crowd_roar` sound plays about 0.35 s into this shot: show the matching action then.

## Scene 6 (consequence) 28.16-33.24 s, location `penalty_box`
Voice-over: "Up stepped nineteen-year-old Conor Haughey, who hadn't practised them. He scored. Five-three." (voice starts 28.08 s)
Link from previous scene: The save leaves the winning kick, and we catch up with the frozen run-up from the opening.
What happens: The opening moment resumes and the unpractised kick goes in.

### s6k1: 44 frames -> `v9/art/059/s6k1/f0001.png ... f0044.png`
- Framing: close-up; camera: Match framing of beat 1 shot 1; in shot: haughey, stan
- Action: START The frozen stride from beat 1 unfreezes -> MIDDLE Haughey glances once at Stan, who shows the empty tick box -> END Haughey smiles and keeps running
- Expressions: Calm; Stan peeking through fingers
- On-screen text: 19 years old
- Beats inside the shot at frames: 1, 12, 23, 34 (land a pose, a hit or a prop move on these)

### s6k2: 33 frames -> `v9/art/059/s6k2/f0001.png ... f0033.png`
- Framing: low-angle; camera: Behind-the-ball follow; in shot: haughey
- Action: START His boot swings back beside the ball -> MIDDLE He strikes it cleanly -> END The ball rockets past the keeper into the net
- Expressions: Eyes fixed, then bursting
- On-screen text: He scored
- Beats inside the shot at frames: 1, 12, 23 (land a pose, a hit or a prop move on these)
- A `net_swish` sound plays about 0.35 s into this shot: show the matching action then.

### s6k3: 45 frames -> `v9/art/059/s6k3/f0001.png ... f0045.png`
- Framing: wide; camera: Crane up over the celebration; in shot: haughey, lynch, stan
- Action: START Haughey turns away with arms out -> MIDDLE Lynch sprints the length of the box and scoops him up -> END Stan holds up two hand-painted number cards, a 5 and a 3, as red shirts pile around
- Expressions: Wild joy, everyone upright and safe
- On-screen text: 5-3
- Beats inside the shot at frames: 1, 12, 24, 35 (land a pose, a hit or a prop move on these)
- A `crowd_roar` sound plays about 0.35 s into this shot: show the matching action then.

## Scene 7 (payoff) 33.24-40.62 s, location `tunnel`
Voice-over: "ESPN says no Premier League champion had lost a League Cup tie to fourth-tier opposition before. Practice: overrated?" (voice starts 33.19 s)
Link from previous scene: As the celebration carries into the tunnel, Stan still has the unticked list.
What happens: History made; the kit man gives up on his practice list.

### s7k1: 55 frames -> `v9/art/059/s7k1/f0001.png ... f0055.png`
- Framing: medium; camera: Dolly back ahead of him; in shot: arteta
- Action: START Arteta walks down the tunnel past the row of numbered pegs -> MIDDLE He stops at peg eighteen and its bobble hat, then looks up at the sky for drones -> END He walks on, hands deep in coat pockets
- Expressions: Numb disbelief
- On-screen text: champions
- Beats inside the shot at frames: 1, 12, 23, 34, 45 (land a pose, a hit or a prop move on these)

### s7k2: 67 frames -> `v9/art/059/s7k2/f0001.png ... f0067.png`
- Framing: wide; camera: Locked wide; in shot: haughey, lynch, stan
- Action: START Red players march in singing, Haughey carried between them -> MIDDLE Stan blocks the way holding out the clipboard and pencil -> END Lynch gently takes the pencil off its string
- Expressions: Stan earnest; Lynch amused
- On-screen text: fourth-tier
- Beats inside the shot at frames: 1, 12, 23, 34, 45, 56 (land a pose, a hit or a prop move on these)
- A `crowd_chant` sound plays about 0.35 s into this shot: show the matching action then.

### s7k3: 55 frames -> `v9/art/059/s7k3/f0001.png ... f0055.png`
- Framing: insert; camera: Tight, then tilt up to the hat; in shot: stan, haughey
- Action: START The empty box beside the unticked row -> MIDDLE Haughey's finger hovers, then he folds the sheet into a paper hat -> END He sets it on Stan's bobble hat and Stan finally laughs
- Expressions: Stan surrendering happily
- On-screen text: First time ever
- Beats inside the shot at frames: 1, 12, 23, 34, 45 (land a pose, a hit or a prop move on these)
- A `applause` sound plays about 0.35 s into this shot: show the matching action then.

# 061: Reportedly on United's list, Hurzeler is staying

**Logline:** Reports put Hurzeler on Manchester United's list, United pick Pochettino, and Brighton's coach stays with a club that sat second on 20 November.
**Recurring prop:** a long red paper shortlist scroll on a wooden roller, carrying a ringed sketch of Hurzeler
**Music:** 130.0 BPM; one beat = 11.1 frames. Cuts below already sit on beats.
**Frames to deliver:** 964 (40.2 s) in 22 shots, plus cover.png and _sheet.png

## Cast (draw these exact people in _sheet.png first)
- **Fabian Hurzeler** (`hurzeler`, real person: kind caricature): Brighton head coach, the man on the list. Look: yellow-sitcom skin with warm ochre shading; short neat brown hair swept slightly up and to one side; oval youthful face; light brown stubble; slim athletic build Outfit: dark navy quarter-zip, black training trousers, white trainers Signature prop: silver stopwatch on a cord
- **Tony Bloom** (`bloom`, real person: kind caricature): Brighton chairman. Look: yellow-sitcom skin with light peach shading; short neat dark hair side-parted; clean-shaven oval face, straight brows; medium build, upright posture Outfit: blue-and-white striped scarf over a charcoal suit, no crest Signature prop: the striped scarf
- **Mauricio Pochettino** (`pochettino`, real person: kind caricature): the coach United appointed. Look: yellow-sitcom skin with tan shading; thick dark brown hair brushed back with grey flecks; broad square face; heavy dark eyebrows; short greying stubble; sturdy build Outfit: dark suit, white open-collar shirt Signature prop: a plain red-and-white scarf held up
- **Mr Pemberton** (`recruiter`, original character): original character: United's list keeper. Look: tall, thin, long nose, thinning ginger side parting, small round glasses Outfit: grey suit, plain red tie, no badge Signature prop: long red shortlist scroll on a wooden roller
- **Dot** (`dot`, original character): original character: Brighton kit woman who guards her coach. Look: yellow skin; short, stout, grey curly bun with a pencil through it, big expressive eyes, round cheeks Outfit: blue tracksuit top, dark tracksuit trousers, white towel over one shoulder Signature prop: armful of folded blue bibs

## Locations
- `office`: wood-panelled Manchester football office with red curtains, a long desk, a framed blank team photo and a side door to a small unveiling stage
- `brighton_ground`: sunny Brighton training ground, mown stripes, clear pale-blue sky, cones, a low clubhouse
- `press_room`: small Brighton press room with a plain blue backdrop, a table, microphones and rows of folding chairs
- `tunnel_pitch`: players' tunnel opening onto a bright stadium pitch where a wheeled chalk line-marker stands on the mown grass
- `pitchside`: touchline of the same stadium, home stand in blue and white, dugout and advertising-free boards

## Allowed on-screen words
Only the text given in a shot, the card lines (On United's list? | Brighton since 2024 | Pochettino appointed | Fully committed | Second on 20 November | Bloom will fight | Shortlist, shorter), words and numbers of the narration, and the name label of a real person.

## cover.png (first frame and thumbnail)
One comic panel that tells the story at a glance: the main character large, the recurring prop, one reaction face. Headline: **On United's list?** (2 to 5 words, huge). Safe area y 300..1400.

## Scene 1 (hook) 0.00-5.54 s, location `office`
Voice-over: "Reports say Manchester United considered Fabian Hurzeler to replace the sacked Michael Carrick." (voice starts 0.10 s)
Link from previous scene: Opening image: the shortlist scroll fills the frame.
What happens: The list keeper unrolls his red shortlist scroll and circles a drawing of Hurzeler.

### s1k1: 44 frames -> `v9/art/061/s1k1/f0001.png ... f0044.png`
- Framing: low-angle; camera: fast push-in onto the circled sketch; in shot: recruiter
- Action: START Pemberton holds a rolled red scroll marked SHORTLIST above his head -> MIDDLE He flicks it and the paper ribbon unrolls straight at the lens -> END He slaps a sketch of Hurzeler's face on it and circles it twice in red
- Expressions: eager, glasses flashing
- On-screen text: On United's list?
- Beats inside the shot at frames: 1, 12, 23, 34 (land a pose, a hit or a prop move on these)

### s1k2: 45 frames -> `v9/art/061/s1k2/f0001.png ... f0045.png`
- Framing: medium; camera: slow dolly right; in shot: recruiter
- Action: START Pemberton leans over the desk, glasses on his nose -> MIDDLE He lifts the scroll and compares the sketch with a window view -> END He hugs the roller to his chest and gives a slow nod
- Expressions: eyebrows raised, hopeful
- On-screen text: (none)
- Beats inside the shot at frames: 1, 12, 23, 35 (land a pose, a hit or a prop move on these)

### s1k3: 44 frames -> `v9/art/061/s1k3/f0001.png ... f0044.png`
- Framing: close-up; camera: push into the lens of the glasses; in shot: recruiter
- Action: START His glasses reflect the plain office light -> MIDDLE The reflection changes to the ringed sketch -> END His mouth curls into a small smile
- Expressions: scheming interest
- On-screen text: Reports say
- Beats inside the shot at frames: 1, 12, 23, 34 (land a pose, a hit or a prop move on these)

## Scene 2 (context) 5.54-11.54 s, location `brighton_ground`
Voice-over: "Hurzeler took over Brighton in twenty twenty-four, one of the youngest managers in Premier League history." (voice starts 5.72 s)
Link from previous scene: The reflection of the sketch in the glasses opens into a memory of 2024.
What happens: Flashback: Hurzeler arrives for work and takes charge of the training ground.

### s2k1: 33 frames -> `v9/art/061/s2k1/f0001.png ... f0033.png`
- Framing: wide; camera: tracking shot alongside; in shot: hurzeler, dot
- Action: START Hurzeler stands at the gate holding a kit bag; a wall calendar board reads 2024 -> MIDDLE He strides across the stripes as Dot hurries beside him with bibs -> END He plants the bag and claps once; cones ring him in a neat circle
- Expressions: Hurzeler focused; Dot sizing him up
- On-screen text: 2024
- Beats inside the shot at frames: 1, 12, 23 (land a pose, a hit or a prop move on these)

### s2k2: 33 frames -> `v9/art/061/s2k2/f0001.png ... f0033.png`
- Framing: medium; camera: half orbit; in shot: hurzeler, dot
- Action: START Dot holds out a stopwatch on a cord -> MIDDLE He bows his head and she loops it round his neck -> END He clicks it and she jumps at the speed of it
- Expressions: Dot impressed, Hurzeler brisk
- On-screen text: (none)
- Beats inside the shot at frames: 1, 12, 23 (land a pose, a hit or a prop move on these)

### s2k3: 45 frames -> `v9/art/061/s2k3/f0001.png ... f0045.png`
- Framing: low-angle; camera: tilt up from boots; in shot: hurzeler
- Action: START He looks at a ball at his feet -> MIDDLE He flicks it up, catches it under his arm and points to the pitch -> END He stands tall against the sky, in charge
- Expressions: calm confidence
- On-screen text: (none)
- Beats inside the shot at frames: 1, 13, 24, 35 (land a pose, a hit or a prop move on these)
- A `ball_kick` sound plays about 0.35 s into this shot: show the matching action then.

### s2k4: 33 frames -> `v9/art/061/s2k4/f0001.png ... f0033.png`
- Framing: insert; camera: pull back out of the memory; in shot: recruiter, hurzeler
- Action: START The same scene shrinks into a flat picture -> MIDDLE The picture becomes the sketch on the red scroll -> END Pemberton's thumb taps the sketch
- Expressions: only thumb visible
- On-screen text: (none)
- Beats inside the shot at frames: 1, 12, 23 (land a pose, a hit or a prop move on these)

## Scene 3 (build) 11.54-18.00 s, location `office`
Voice-over: "In the end, United appointed Mauricio Pochettino. Hurzeler, meanwhile, faced the rumours at a press conference." (voice starts 11.47 s)
Link from previous scene: Back in the office, the scroll that held the sketch gets a new picture.
What happens: Pochettino takes the stage; the scroll is filed away, and Hurzeler faces reporters at Brighton.

### s3k1: 55 frames -> `v9/art/061/s3k1/f0001.png ... f0055.png`
- Framing: medium; camera: whip pan from desk to stage; in shot: recruiter, pochettino
- Action: START The side door is shut; Pemberton holds the ringed sketch -> MIDDLE The door swings open and Pochettino walks onto the small stage -> END Pemberton pins Pochettino's sketch on top of Hurzeler's
- Expressions: Pochettino beaming, Pemberton relieved
- On-screen text: (none)
- Beats inside the shot at frames: 1, 12, 23, 34, 45 (land a pose, a hit or a prop move on these)

### s3k2: 45 frames -> `v9/art/061/s3k2/f0001.png ... f0045.png`
- Framing: wide; camera: steady push-in; in shot: pochettino, recruiter
- Action: START Pochettino stands with a rolled scarf -> MIDDLE He raises the scarf above his head as camera flashes pop -> END He holds the pose while Pemberton applauds with the scroll under his arm
- Expressions: proud grin
- On-screen text: Pochettino appointed
- Beats inside the shot at frames: 1, 12, 24, 35 (land a pose, a hit or a prop move on these)
- A `applause` sound plays about 0.35 s into this shot: show the matching action then.

### s3k3: 55 frames -> `v9/art/061/s3k3/f0001.png ... f0055.png`
- Framing: over-shoulder; camera: rack focus from sketch to Hurzeler; in shot: hurzeler, dot
- Action: START At the Brighton press room table, reporters' microphones wait while Dot straightens a chair -> MIDDLE Hurzeler walks to the table and nods to the room -> END Hurzeler sits and pulls the microphone towards him
- Expressions: Pemberton curious, Hurzeler unbothered
- On-screen text: (none)
- Beats inside the shot at frames: 1, 12, 23, 34, 45 (land a pose, a hit or a prop move on these)

## Scene 4 (build) 18.00-23.54 s, location `press_room`
Voice-over: "He called the outside interest speculation, and said he is fully committed to Brighton. Fairly clear." (voice starts 18.11 s)
Link from previous scene: Same press room: Hurzeler has just pulled the microphone closer.
What happens: Hurzeler answers plainly while Dot and Pemberton react.

### s4k1: 44 frames -> `v9/art/061/s4k1/f0001.png ... f0044.png`
- Framing: medium; camera: locked front view; in shot: hurzeler
- Action: START Hurzeler sits with hands apart on the table -> MIDDLE He makes a small brushing-away gesture and a paper gossip bubble floats off -> END The bubble pops above the empty front row
- Expressions: relaxed, dry half smile
- On-screen text: speculation
- Beats inside the shot at frames: 1, 12, 23, 34 (land a pose, a hit or a prop move on these)

### s4k2: 45 frames -> `v9/art/061/s4k2/f0001.png ... f0045.png`
- Framing: close-up; camera: slow push-in; in shot: hurzeler
- Action: START He leans towards the microphones -> MIDDLE He lays his palm flat on the table -> END He holds a steady look into the lens
- Expressions: sincere and certain
- On-screen text: Fully committed
- Beats inside the shot at frames: 1, 12, 24, 35 (land a pose, a hit or a prop move on these)

### s4k3: 44 frames -> `v9/art/061/s4k3/f0001.png ... f0044.png`
- Framing: wide; camera: slow pan from Dot to Pemberton; in shot: hurzeler, dot, recruiter
- Action: START Dot stands by the door hugging her bibs; Pemberton sits at the back -> MIDDLE Dot drops a blue bib over Hurzeler's shoulders like a medal -> END Pemberton lets the scroll sag to his knees
- Expressions: Dot delighted, Pemberton deflating
- On-screen text: (none)
- Beats inside the shot at frames: 1, 12, 23, 34 (land a pose, a hit or a prop move on these)

## Scene 5 (turn) 23.54-29.08 s, location `tunnel_pitch`
Voice-over: "Look at the club he is staying with. On the twentieth of November, Brighton sat second in the Premier League." (voice starts 23.78 s)
Link from previous scene: Hurzeler stands up, bib still on his shoulder, and walks out of the press room into the tunnel.
What happens: The reveal: Dot chalks a giant numeral two on the grass to show where Brighton sat on 20 November: second.

### s5k1: 44 frames -> `v9/art/061/s5k1/f0001.png ... f0044.png`
- Framing: medium; camera: follow from behind; in shot: hurzeler, dot
- Action: START Hurzeler walks down the dim tunnel with Dot behind him -> MIDDLE Daylight grows and he pulls the bib off his shoulder -> END He steps into the bright opening and stops
- Expressions: quiet satisfaction
- On-screen text: (none)
- Beats inside the shot at frames: 1, 12, 23, 34 (land a pose, a hit or a prop move on these)
- A `boot_steps_tunnel` sound plays about 0.35 s into this shot: show the matching action then.

### s5k2: 45 frames -> `v9/art/061/s5k2/f0001.png ... f0045.png`
- Framing: wide; camera: crane straight up to reveal the numeral; in shot: dot
- Action: START Dot grabs the chalk line-marker at the edge of the sunlit pitch -> MIDDLE She races it across the grass in one huge curving line, wobbling -> END She steps back from a giant white numeral two, seen from above
- Expressions: tongue out in concentration, then triumph
- On-screen text: Second on 20 November
- Beats inside the shot at frames: 1, 12, 23, 35 (land a pose, a hit or a prop move on these)
- A `crowd_roar` sound plays about 0.35 s into this shot: show the matching action then.

### s5k3: 44 frames -> `v9/art/061/s5k3/f0001.png ... f0044.png`
- Framing: over-shoulder; camera: rise over his shoulder; in shot: recruiter, hurzeler
- Action: START Pemberton trails out of the tunnel reading his scroll -> MIDDLE He looks up, sees the giant two on the grass and his glasses slide down -> END He measures the chalk numeral against the little sketch
- Expressions: startled
- On-screen text: (none)
- Beats inside the shot at frames: 1, 12, 23, 34 (land a pose, a hit or a prop move on these)

## Scene 6 (consequence) 29.08-33.24 s, location `pitchside`
Voice-over: "Chairman Tony Bloom, for his part, says he will fight very hard to keep him." (voice starts 29.38 s)
Link from previous scene: Beside the chalked two, the chairman arrives at pitchside.
What happens: Chairman Bloom stands by his coach, politely and stubbornly, scarf stretched like a barrier.

### s6k1: 33 frames -> `v9/art/061/s6k1/f0001.png ... f0033.png`
- Framing: wide; camera: side-on lateral track; in shot: bloom, hurzeler
- Action: START Hurzeler coaches on the touchline -> MIDDLE Bloom strides in from the side and plants himself beside his coach -> END Bloom unwinds his scarf and stretches it in front of them both like a barrier rope
- Expressions: Bloom determined, Pemberton caught
- On-screen text: (none)
- Beats inside the shot at frames: 1, 12, 23 (land a pose, a hit or a prop move on these)
- A `crowd_chant` sound plays about 0.35 s into this shot: show the matching action then.

### s6k2: 33 frames -> `v9/art/061/s6k2/f0001.png ... f0033.png`
- Framing: close-up; camera: quick push-in; in shot: bloom
- Action: START Bloom grips both ends of the scarf -> MIDDLE He snaps it taut -> END He gives one firm shake of the head
- Expressions: polite iron will
- On-screen text: fight very hard
- Beats inside the shot at frames: 1, 12, 23 (land a pose, a hit or a prop move on these)

### s6k3: 34 frames -> `v9/art/061/s6k3/f0001.png ... f0034.png`
- Framing: medium; camera: handheld sway following the leans; in shot: bloom, dot, hurzeler
- Action: START Bloom looks left and right with the scarf held out -> MIDDLE Dot joins him, holding up a bib as a second barrier -> END Hurzeler calmly clicks his stopwatch between them
- Expressions: comic stalemate
- On-screen text: (none)
- Beats inside the shot at frames: 1, 13, 24 (land a pose, a hit or a prop move on these)

## Scene 7 (payoff) 33.24-40.16 s, location `pitchside`
Voice-over: "United reportedly considered him, then hired another man. Brighton kept theirs. Somebody's shortlist just got shorter." (voice starts 33.58 s)
Link from previous scene: Back in United's office, the list keeper looks down at the scroll.
What happens: Callback: Pemberton strikes the sketch off while Brighton carry on training.

### s7k1: 55 frames -> `v9/art/061/s7k1/f0001.png ... f0055.png`
- Framing: insert; camera: tight overhead; in shot: recruiter
- Action: START The red scroll hangs open showing two sketches: Pochettino on top, Hurzeler beneath -> MIDDLE A red pen draws a line through the Hurzeler sketch -> END The lower half of the scroll tears away, leaving a visibly shorter list
- Expressions: only hands visible
- On-screen text: SHORTLIST
- Beats inside the shot at frames: 1, 12, 23, 34, 45 (land a pose, a hit or a prop move on these)

### s7k2: 55 frames -> `v9/art/061/s7k2/f0001.png ... f0055.png`
- Framing: medium; camera: pan with the strip; in shot: recruiter
- Action: START In the United office Pemberton holds the torn strip -> MIDDLE he drops it into a plain wire tray and looks at what is left -> END he stares at his half-length scroll
- Expressions: Dot smug, Pemberton forlorn
- On-screen text: (none)
- Beats inside the shot at frames: 1, 12, 23, 34, 45 (land a pose, a hit or a prop move on these)

### s7k3: 56 frames -> `v9/art/061/s7k3/f0001.png ... f0056.png`
- Framing: wide; camera: slow pull back to the whole ground; in shot: hurzeler, bloom, dot
- Action: START At Brighton, Hurzeler stands by the dugout, Bloom beside him -> MIDDLE a ball rolls to him; he traps it and blows a whistle -> END he passes it back into play while Bloom drapes the scarf round his own neck again and Dot gathers her bibs
- Expressions: Hurzeler content
- On-screen text: Brighton kept theirs
- Beats inside the shot at frames: 1, 13, 24, 35, 46 (land a pose, a hit or a prop move on these)
- A `whistle_short` sound plays about 0.35 s into this shot: show the matching action then.
- A `applause` sound plays about 0.35 s into this shot: show the matching action then.

# 067: ESPN says Yamal is best. Kane is fifth.

**Logline:** The Ballon d'Or winner climbs ESPN's ranking stairs expecting the top chair and ends up fifth, borrowing the number one's notebook.
**Recurring prop:** a small blue notebook waiting on the number one chair
**Music:** 128.0 BPM; one beat = 11.3 frames. Cuts below already sit on beats.
**Frames to deliver:** 968 (40.3 s) in 22 shots, plus cover.png and _sheet.png

## Cast (draw these exact people in _sheet.png first)
- **Harry Kane** (`kane`, real person: kind caricature): reigning Ballon d'Or winner. Look: yellow-sitcom skin with soft ochre shading; short light-brown hair with a neat side parting; long face, strong jaw; light stubble; tall broad build Outfit: plain white shirt with red trim, white shorts, no crest Signature prop: golden ball trophy on a small stand
- **Lamine Yamal** (`yamal`, real person: kind caricature): ESPN's number one. Look: yellow-sitcom skin with warm brown shading; short dark curly hair, fuller on top; narrow face; slim wiry build; clearly an adult man with adult proportions Outfit: plain blue-and-garnet striped shirt, dark shorts, no crest Signature prop: small blue notebook with an elastic band
- **Raphinha** (`raphinha`, real person: kind caricature): fourth despite his goals. Look: yellow-sitcom skin with tan shading; short dark hair; angular face; light facial hair; lean build Outfit: plain blue-and-garnet striped shirt, dark shorts, no crest Signature prop: net bag stuffed with footballs
- **Michael Olise** (`olise`, real person: kind caricature): climber from fifth to third. Look: yellow-sitcom skin with deep brown shading; short dark hair; calm oval face, relaxed heavy eyelids; light facial hair; slim build Outfit: plain red shirt, red shorts, no crest Signature prop: a single ball tucked under the arm
- **Mrs Quill** (`steward`, original character): original character: keeper of the ranking stairs. Look: tiny, sharp chin, tall silver beehive, huge half-moon glasses Outfit: bottle-green usher's jacket with brass buttons, no logo Signature prop: velvet rope and a stack of numbered plaques

## Locations
- `foyer`: grand evening foyer with marble floor, camera flashes and the foot of a wide red staircase
- `lower_steps`: lower flight of the staircase, each landing holding a numbered chair with a name plate, ten down to six
- `middle_landing`: wide landing with chairs numbered five and four and a tall mirror
- `upper_steps`: upper flight with chairs three and two under hanging lamps
- `summit`: top platform with one spotlit chair numbered one in front of a night-blue curtain

## Allowed on-screen words
Only the text given in a shot, the card lines (Not the winner | 73 goals | Pedri 9th, Mbappe 6th | Kane is 5th | Raphinha is fourth | Olise third, Bellingham second | Yamal is number one), words and numbers of the narration, and the name label of a real person.

## cover.png (first frame and thumbnail)
One comic panel that tells the story at a glance: the main character large, the recurring prop, one reaction face. Headline: **Not the winner** (2 to 5 words, huge). Safe area y 300..1400.

## Scene 1 (hook) 0.00-4.69 s, location `foyer`
Voice-over: "ESPN picked the best player in the world, and it is not the Ballon d'Or winner." (voice starts 0.10 s)
Link from previous scene: Opening image: the golden ball arrives at the foot of the stairs.
What happens: Kane strides in sure of the top chair; the steward stops him with a rope.

### s1k1: 34 frames -> `v9/art/067/s1k1/f0001.png ... f0034.png`
- Framing: low-angle; camera: tilt from trophy to face; in shot: kane
- Action: START The golden ball trophy glints in Kane's arms -> MIDDLE He marches across the marble as flashes pop -> END He stops at the first stair and looks up to a spotlit chair far above
- Expressions: proud and expectant
- On-screen text: (none)
- Beats inside the shot at frames: 1, 12, 24 (land a pose, a hit or a prop move on these)
- A `applause` sound plays about 0.35 s into this shot: show the matching action then.

### s1k2: 45 frames -> `v9/art/067/s1k2/f0001.png ... f0045.png`
- Framing: medium; camera: quick push-in; in shot: kane, steward
- Action: START Kane lifts one foot to climb -> MIDDLE Mrs Quill snaps a velvet rope across his shins -> END His foot hangs in mid-air and the trophy wobbles
- Expressions: Kane puzzled, Quill unmoved
- On-screen text: Not the winner
- Beats inside the shot at frames: 1, 12, 23, 35 (land a pose, a hit or a prop move on these)

### s1k3: 34 frames -> `v9/art/067/s1k3/f0001.png ... f0034.png`
- Framing: insert; camera: long zoom up the staircase; in shot: steward
- Action: START The distant top chair under its spotlight -> MIDDLE A small blue notebook lies on the seat and its elastic band flicks -> END The spotlight narrows onto the notebook
- Expressions: no face
- On-screen text: (none)
- Beats inside the shot at frames: 1, 12, 23 (land a pose, a hit or a prop move on these)

## Scene 2 (context) 4.69-11.25 s, location `foyer`
Voice-over: "Harry Kane won that trophy less than a month earlier, after seventy-three goals last season for club and country." (voice starts 4.61 s)
Link from previous scene: Behind the rope, Kane holds up the trophy to argue his case.
What happens: Kane presents his evidence: the trophy and a mountain of goals.

### s2k1: 56 frames -> `v9/art/067/s2k1/f0001.png ... f0056.png`
- Framing: medium; camera: over a slow arc; in shot: kane, steward
- Action: START Kane taps the golden ball -> MIDDLE He holds it under Quill's glasses and polishes it with his shirt hem -> END She peers, unimpressed, and licks her thumb to leaf through plaques
- Expressions: earnest versus bored
- On-screen text: (none)
- Beats inside the shot at frames: 1, 12, 23, 34, 46 (land a pose, a hit or a prop move on these)

### s2k2: 45 frames -> `v9/art/067/s2k2/f0001.png ... f0045.png`
- Framing: wide; camera: pull back as balls pile up; in shot: kane
- Action: START A small rolling goal net sits beside him -> MIDDLE Balls pour into it in a long stream -> END The net bulges and a counter above spins to 73
- Expressions: satisfied nod
- On-screen text: 73 goals
- Beats inside the shot at frames: 1, 12, 23, 35 (land a pose, a hit or a prop move on these)
- A `net_swish` sound plays about 0.35 s into this shot: show the matching action then.

### s2k3: 56 frames -> `v9/art/067/s2k3/f0001.png ... f0056.png`
- Framing: close-up; camera: slow push-in; in shot: kane
- Action: START He hugs the trophy -> MIDDLE He raises his eyebrows towards the top chair -> END His smile holds, waiting
- Expressions: hopeful
- On-screen text: (none)
- Beats inside the shot at frames: 1, 12, 23, 35, 46 (land a pose, a hit or a prop move on these)

## Scene 3 (build) 11.25-16.88 s, location `lower_steps`
Voice-over: "In ESPN's November top ten, he does rank above Pedri, ninth, and Kylian Mbappe, sixth." (voice starts 11.18 s)
Link from previous scene: Quill unhooks the rope and leads Kane up the lower flight past the numbered chairs.
What happens: Walking up, Kane passes chair nine and chair six, each with a name plate.

### s3k1: 45 frames -> `v9/art/067/s3k1/f0001.png ... f0045.png`
- Framing: wide; camera: side tracking up the steps; in shot: steward, kane
- Action: START Quill and Kane start up the red stairs -> MIDDLE They climb past chair ten, its plate turned away -> END Kane quickens, trophy bouncing
- Expressions: Kane eager
- On-screen text: top ten
- Beats inside the shot at frames: 1, 12, 24, 35 (land a pose, a hit or a prop move on these)

### s3k2: 45 frames -> `v9/art/067/s3k2/f0001.png ... f0045.png`
- Framing: insert; camera: snap zoom; in shot: steward
- Action: START Chair nine has a blank brass plate -> MIDDLE Quill slots in a plaque and thumps it -> END The plate reads Pedri 9
- Expressions: only her gloved hand
- On-screen text: Pedri 9th
- Beats inside the shot at frames: 1, 12, 24, 35 (land a pose, a hit or a prop move on these)

### s3k3: 45 frames -> `v9/art/067/s3k3/f0001.png ... f0045.png`
- Framing: medium; camera: orbit round the chair; in shot: kane, steward
- Action: START They reach chair six -> MIDDLE Quill slides in the next plaque as Kane cranes to read it -> END The plate reads Mbappe 6 and Kane grins, still climbing
- Expressions: relief
- On-screen text: Mbappe 6th
- Beats inside the shot at frames: 1, 12, 24, 35 (land a pose, a hit or a prop move on these)

## Scene 4 (build) 16.88-22.03 s, location `middle_landing`
Voice-over: "But he stops at fifth. He has slipped from fourth, with ESPN noting a finishing slump." (voice starts 17.07 s)
Link from previous scene: Right after chair six, the next landing is where Quill stops him.
What happens: Kane tries for chair four, is moved down to five and misses an easy tap-in.

### s4k1: 45 frames -> `v9/art/067/s4k1/f0001.png ... f0045.png`
- Framing: medium; camera: follow the side step; in shot: kane, steward
- Action: START Kane lowers himself towards chair four -> MIDDLE Mrs Quill raises her plaque marked five like a stop sign and steers him one chair along with a pointed finger -> END He drops onto chair five, trophy in lap
- Expressions: surprised
- On-screen text: Kane is 5th
- Beats inside the shot at frames: 1, 12, 24, 35 (land a pose, a hit or a prop move on these)

### s4k2: 34 frames -> `v9/art/067/s4k2/f0001.png ... f0034.png`
- Framing: wide; camera: low side view; in shot: kane
- Action: START A ball sits one step from the open rolling net -> MIDDLE He rises and side-foots it -> END The ball clips the post and bounces back to his feet
- Expressions: hopeful then flat
- On-screen text: finishing slump
- Beats inside the shot at frames: 1, 12, 24 (land a pose, a hit or a prop move on these)
- A `ball_kick` sound plays about 0.35 s into this shot: show the matching action then.
- A `post_hit` sound plays about 0.35 s into this shot: show the matching action then.

### s4k3: 45 frames -> `v9/art/067/s4k3/f0001.png ... f0045.png`
- Framing: close-up; camera: static hold; in shot: kane
- Action: START He looks at the ball -> MIDDLE He looks at the trophy -> END He slowly sits back down on chair five
- Expressions: glum, dry
- On-screen text: (none)
- Beats inside the shot at frames: 1, 12, 23, 35 (land a pose, a hit or a prop move on these)

## Scene 5 (turn) 22.03-28.60 s, location `middle_landing`
Voice-over: "Just above sits Raphinha, scoring heavily up front, yet below Yamal partly because other contributions dipped." (voice starts 22.05 s)
Link from previous scene: Raphinha arrives on the same landing and takes the chair Kane wanted next door.
What happens: Raphinha dumps a bag of goals on the steward and still gets chair four.

### s5k1: 56 frames -> `v9/art/067/s5k1/f0001.png ... f0056.png`
- Framing: medium; camera: handheld follow; in shot: raphinha, kane
- Action: START Raphinha bounds up with a bulging net bag of balls -> MIDDLE He swings it down beside Kane's chair -> END Balls spill round Kane's boots
- Expressions: confident; Kane envious
- On-screen text: (none)
- Beats inside the shot at frames: 1, 12, 23, 35, 46 (land a pose, a hit or a prop move on these)

### s5k2: 45 frames -> `v9/art/067/s5k2/f0001.png ... f0045.png`
- Framing: low-angle; camera: tilt with the scale; in shot: raphinha, steward
- Action: START He points at the higher chairs -> MIDDLE Quill holds a small balance scale: a heap of balls on one pan, only a few loose boot laces on the other -> END The pans tilt unevenly and she points down to chair four
- Expressions: Raphinha arguing, Quill firm
- On-screen text: (none)
- Beats inside the shot at frames: 1, 12, 24, 35 (land a pose, a hit or a prop move on these)

### s5k3: 56 frames -> `v9/art/067/s5k3/f0001.png ... f0056.png`
- Framing: close-up; camera: two-shot slow push; in shot: raphinha, kane
- Action: START He drops onto chair four, bag on knees -> MIDDLE Kane leans across and offers a sympathetic shrug -> END Raphinha folds his arms
- Expressions: two matching pouts
- On-screen text: Raphinha is fourth
- Beats inside the shot at frames: 1, 12, 24, 35, 46 (land a pose, a hit or a prop move on these)

## Scene 6 (consequence) 28.60-33.76 s, location `upper_steps`
Voice-over: "Higher still, Michael Olise has climbed from fifth to third, and Jude Bellingham sits second." (voice starts 28.82 s)
Link from previous scene: Olise skips past the two seated men and heads up the upper flight.
What happens: Olise climbs to chair three, Bellingham's plate takes chair two, and only the summit is left.

### s6k1: 34 frames -> `v9/art/067/s6k1/f0001.png ... f0034.png`
- Framing: wide; camera: rising crane; in shot: olise, kane, raphinha
- Action: START Olise appears below with a ball under his arm -> MIDDLE He steps over Raphinha's spilled balls and springs up two stairs -> END Kane and Raphinha swivel their heads to watch him pass
- Expressions: Olise cool
- On-screen text: 5th to 3rd
- Beats inside the shot at frames: 1, 13, 24 (land a pose, a hit or a prop move on these)

### s6k2: 23 frames -> `v9/art/067/s6k2/f0001.png ... f0023.png`
- Framing: medium; camera: half orbit; in shot: olise, steward
- Action: START He reaches chair three -> MIDDLE Quill slides in his plaque -> END He sits and spins the ball on one finger
- Expressions: quiet satisfaction
- On-screen text: (none)
- Beats inside the shot at frames: 1, 12 (land a pose, a hit or a prop move on these)

### s6k3: 33 frames -> `v9/art/067/s6k3/f0001.png ... f0033.png`
- Framing: insert; camera: macro slide; in shot: steward
- Action: START Chair two is empty beside him -> MIDDLE Quill screws in a plate and breathes on it -> END It shines: Bellingham 2
- Expressions: only hands
- On-screen text: Bellingham 2nd
- Beats inside the shot at frames: 1, 12, 23 (land a pose, a hit or a prop move on these)
- A `applause` sound plays about 0.35 s into this shot: show the matching action then.

### s6k4: 34 frames -> `v9/art/067/s6k4/f0001.png ... f0034.png`
- Framing: low-angle; camera: slow tilt to the summit; in shot: olise, steward
- Action: START Quill turns and looks up -> MIDDLE The remaining spotlight above grows brighter -> END Quill, Olise and the others below all tip their heads towards chair one
- Expressions: anticipation
- On-screen text: (none)
- Beats inside the shot at frames: 1, 13, 24 (land a pose, a hit or a prop move on these)

## Scene 7 (payoff) 33.76-40.32 s, location `summit`
Voice-over: "The top spot goes to Lamine Yamal, whose shot quality ESPN says improved. Kane could borrow his notebook." (voice starts 34.05 s)
Link from previous scene: From chair two's gleam the camera rises to the notebook seen in the first scene.
What happens: Yamal collects his notebook, takes chair one and lends it down to Kane.

### s7k1: 56 frames -> `v9/art/067/s7k1/f0001.png ... f0056.png`
- Framing: medium; camera: descending push-in; in shot: yamal
- Action: START The blue notebook waits on chair one -> MIDDLE Yamal strolls into the spotlight, picks it up and flips to a drawn diagram of a shot -> END He sits and closes it with a snap
- Expressions: easy grin
- On-screen text: Yamal number one
- Beats inside the shot at frames: 1, 12, 24, 35, 46 (land a pose, a hit or a prop move on these)

### s7k2: 45 frames -> `v9/art/067/s7k2/f0001.png ... f0045.png`
- Framing: wide; camera: behind the ball; in shot: yamal
- Action: START A ball rests on the platform before a small goal -> MIDDLE He glances at the notebook and curls the ball -> END It rolls cleanly into the top corner and the net ripples
- Expressions: relaxed focus
- On-screen text: shot quality
- Beats inside the shot at frames: 1, 13, 24, 35 (land a pose, a hit or a prop move on these)
- A `net_swish` sound plays about 0.35 s into this shot: show the matching action then.
- A `crowd_roar` sound plays about 0.35 s into this shot: show the matching action then.

### s7k3: 57 frames -> `v9/art/067/s7k3/f0001.png ... f0057.png`
- Framing: over-shoulder; camera: follow the notebook down the stairs; in shot: yamal, kane, steward
- Action: START Kane peers up from chair five with the golden ball -> MIDDLE Yamal lowers the notebook on Quill's velvet rope -> END Kane sets the trophy aside, opens the notebook and studies it hard
- Expressions: Kane sheepish, Yamal amused
- On-screen text: (none)
- Beats inside the shot at frames: 1, 13, 24, 35, 46 (land a pose, a hit or a prop move on these)

# 069: Arteta bans self-picks in Fantasy Premier League

**Logline:** Tzolis captains himself in fantasy football, the clue leaks team news, and Arteta locks the armband away.
**Recurring prop:** a yellow captain armband with a big letter C
**Music:** 120.0 BPM; one beat = 12.0 frames. Cuts below already sit on beats.
**Frames to deliver:** 948 (39.5 s) in 22 shots, plus cover.png and _sheet.png

## Cast (draw these exact people in _sheet.png first)
- **Christos Tzolis** (`tzolis`, real person: kind caricature): Arsenal player who picked himself. Look: yellow-sitcom skin with light olive shading; short dark hair, longer on top; slim face with pointed chin; light stubble; lean build Outfit: plain red training shirt with white sleeves, white shorts, no crest Signature prop: yellow captain armband with a big letter C
- **Mikel Arteta** (`arteta`, real person: kind caricature): Arsenal manager. Look: yellow-sitcom skin; very neat dark brown hair swept to the side; angular face; thick dark brows; clean shaven or faint stubble; slim upright build Outfit: black knit jumper, black trousers Signature prop: a small padlock tin
- **Priya** (`priya`, original character): original character: obsessive fantasy football player. Look: yellow skin with warm brown shading; small slight adult woman, round face, high black ponytail, enormous round glasses Outfit: mustard hoodie, headphones round neck Signature prop: phone with a plain generic fantasy team screen
- **Reg** (`kitman`, original character): original character: Arsenal kit man, loves gossip, fears the manager. Look: yellow skin; broad solid build, square head, bald crown with two white tufts, bushy white moustache, thick forearms Outfit: dark red polo, tape measure round neck Signature prop: laundry basket

## Locations
- `dressing_room`: red-and-white dressing room with wooden benches, pegs and a noticeboard
- `bus_stop`: rainy British bus stop with a shelter, a blank poster frame and a red-brick street
- `training_ground`: grey-sky training ground with goals, cones and a clubhouse door
- `manager_office`: tidy manager's office with a glass desk, tactics board with plain magnets and a blind
- `blue_corridor`: a different club's blue corridor with a staff noticeboard and swing doors

## Allowed on-screen words
Only the text given in a shot, the card lines (Picked himself | Team news: secret | Captain hint | Three transfers out | Self-picks banned | Chelsea reminded staff too | Not the mirror), words and numbers of the narration, and the name label of a real person.

## cover.png (first frame and thumbnail)
One comic panel that tells the story at a glance: the main character large, the recurring prop, one reaction face. Headline: **Picked himself** (2 to 5 words, huge). Safe area y 300..1400.

## Scene 1 (hook) 0.00-5.50 s, location `dressing_room`
Voice-over: "Arsenal's Christos Tzolis picked himself in fantasy football. Then he made himself captain." (voice starts 0.10 s)
Link from previous scene: Opening image: a thumb hovers over a player tile bearing Tzolis's face.
What happens: Tzolis adds himself, then crowns himself with the armband.

### s1k1: 48 frames -> `v9/art/069/s1k1/f0001.png ... f0048.png`
- Framing: insert; camera: tight overhead; in shot: tzolis
- Action: START A phone shows an empty team slot -> MIDDLE His thumb drags a tile with his own face into it -> END The tile lands with a little bounce
- Expressions: only thumb visible
- On-screen text: Picked himself
- Beats inside the shot at frames: 1, 13, 25, 37 (land a pose, a hit or a prop move on these)

### s1k2: 36 frames -> `v9/art/069/s1k2/f0001.png ... f0036.png`
- Framing: medium; camera: slow push-in; in shot: tzolis
- Action: START He sits on the bench holding a yellow armband marked C -> MIDDLE He considers it, glances left and right -> END He slides it up his own arm and flexes
- Expressions: very pleased with himself
- On-screen text: (none)
- Beats inside the shot at frames: 1, 13, 25 (land a pose, a hit or a prop move on these)

### s1k3: 48 frames -> `v9/art/069/s1k3/f0001.png ... f0048.png`
- Framing: close-up; camera: rack focus to Reg; in shot: tzolis, kitman
- Action: START Tzolis taps the screen and a C badge appears on his tile -> MIDDLE Reg's moustache rises slowly into frame behind his shoulder -> END Reg's eyes go wide
- Expressions: Tzolis smug, Reg scandalised
- On-screen text: (none)
- Beats inside the shot at frames: 1, 13, 25, 37 (land a pose, a hit or a prop move on these)

## Scene 2 (context) 5.50-11.50 s, location `bus_stop`
Voice-over: "That is Fantasy Premier League, played by millions, while real managers hide team news until late." (voice starts 5.83 s)
Link from previous scene: The phone screen with Tzolis's tile now appears on a stranger's phone across town.
What happens: Priya and many others wait for team news that the manager keeps locked away.

### s2k1: 48 frames -> `v9/art/069/s2k1/f0001.png ... f0048.png`
- Framing: close-up; camera: jittery handheld; in shot: priya
- Action: START Priya squints at her fantasy screen in the rain -> MIDDLE She swaps one player in and out, in and out -> END She bites her headphone cable
- Expressions: agonised
- On-screen text: millions
- Beats inside the shot at frames: 1, 13, 25, 37 (land a pose, a hit or a prop move on these)

### s2k2: 48 frames -> `v9/art/069/s2k2/f0001.png ... f0048.png`
- Framing: wide; camera: crane up and back; in shot: priya
- Action: START She stands at the front of a queue -> MIDDLE The camera reveals the whole pavement full of people staring at phones -> END All thumbs hover at once
- Expressions: collective worry
- On-screen text: (none)
- Beats inside the shot at frames: 1, 13, 25, 37 (land a pose, a hit or a prop move on these)

### s2k3: 48 frames -> `v9/art/069/s2k3/f0001.png ... f0048.png`
- Framing: insert; camera: match cut then push-in; in shot: arteta
- Action: START A team sheet lies on a glass desk -> MIDDLE Arteta's hands drop it into a tin and snap a padlock shut -> END He pats the tin
- Expressions: only hands visible
- On-screen text: Team news
- Beats inside the shot at frames: 1, 13, 25, 37 (land a pose, a hit or a prop move on these)

## Scene 3 (build) 11.50-16.50 s, location `bus_stop`
Voice-over: "And before the Liverpool game, that captaincy dropped a hint: Tzolis would be starting." (voice starts 11.59 s)
Link from previous scene: Priya's thumb finds a new notification: Tzolis has captained himself.
What happens: Priya reads the armband as a clue and copies it.

### s3k1: 36 frames -> `v9/art/069/s3k1/f0001.png ... f0036.png`
- Framing: medium; camera: push into glasses; in shot: priya
- Action: START Her phone buzzes and shows Tzolis's team with the C on his own face -> MIDDLE She lowers her glasses, then looks at the locked-secret poster frame -> END A light of understanding spreads across her face
- Expressions: detective delight
- On-screen text: Captain hint
- Beats inside the shot at frames: 1, 13, 25 (land a pose, a hit or a prop move on these)

### s3k2: 48 frames -> `v9/art/069/s3k2/f0001.png ... f0048.png`
- Framing: insert; camera: animated top-down; in shot: priya
- Action: START The armband icon glows on the screen -> MIDDLE A dotted line draws itself from the C to a blank line-up of eleven circles -> END One circle fills with Tzolis's face
- Expressions: no face
- On-screen text: starting
- Beats inside the shot at frames: 1, 13, 25, 37 (land a pose, a hit or a prop move on these)

### s3k3: 36 frames -> `v9/art/069/s3k3/f0001.png ... f0036.png`
- Framing: wide; camera: push up into the thought bubble; in shot: priya, tzolis
- Action: START Priya drags him into her own team and punches the air -> MIDDLE A thought bubble rises above her, showing her imagined picture of Tzolis jogging out to start -> END She cheers at the daydream until the bubble pops, leaving only her phone
- Expressions: Priya triumphant
- On-screen text: before Liverpool
- Beats inside the shot at frames: 1, 13, 25 (land a pose, a hit or a prop move on these)
- A `crowd_roar` sound plays about 0.35 s into this shot: show the matching action then.

## Scene 4 (build) 16.50-21.50 s, location `training_ground`
Voice-over: "A week later he took himself, Ezri Konsa and Riccardo Calafiori out of his team." (voice starts 16.51 s)
Link from previous scene: A week on: Tzolis is on the training ground with the same phone and armband.
What happens: Tzolis removes three tiles, himself first; Priya's alarm travels to Reg.

### s4k1: 36 frames -> `v9/art/069/s4k1/f0001.png ... f0036.png`
- Framing: medium; camera: pan following the armband; in shot: tzolis
- Action: START He sits on a stack of cones, armband on -> MIDDLE He flicks his own tile off the screen and peels off the armband -> END He drops the armband into Reg's passing laundry basket
- Expressions: casual
- On-screen text: (none)
- Beats inside the shot at frames: 1, 13, 25 (land a pose, a hit or a prop move on these)

### s4k2: 24 frames -> `v9/art/069/s4k2/f0001.png ... f0024.png`
- Framing: insert; camera: tight screen shot; in shot: tzolis
- Action: START Two plain name tiles remain highlighted: Konsa and Calafiori, no faces -> MIDDLE His thumb flicks each away in turn -> END Three empty slots blink
- Expressions: only thumb
- On-screen text: Three out
- Beats inside the shot at frames: 1, 13 (land a pose, a hit or a prop move on these)

### s4k3: 36 frames -> `v9/art/069/s4k3/f0001.png ... f0036.png`
- Framing: close-up; camera: dutch tilt; in shot: priya
- Action: START On her own bus seat, Priya sees three transfers -> MIDDLE Her glasses fog -> END She frantically starts removing tiles too
- Expressions: panic
- On-screen text: (none)
- Beats inside the shot at frames: 1, 13, 25 (land a pose, a hit or a prop move on these)

### s4k4: 24 frames -> `v9/art/069/s4k4/f0001.png ... f0024.png`
- Framing: medium; camera: slow push-in; in shot: kitman
- Action: START Reg stares into his basket -> MIDDLE He lifts out the armband with two fingers -> END He turns towards the manager's window
- Expressions: dread
- On-screen text: (none)
- Beats inside the shot at frames: 1, 13 (land a pose, a hit or a prop move on these)

## Scene 5 (turn) 21.50-28.50 s, location `manager_office`
Voice-over: "But Arsenal manager Mikel Arteta says leaks must stop, because confidentiality builds trust. Self-picks are banned." (voice starts 21.62 s)
Link from previous scene: Reg carries the armband in through the manager's door.
What happens: Arteta locks the armband in the same tin and issues the rule.

### s5k1: 60 frames -> `v9/art/069/s5k1/f0001.png ... f0060.png`
- Framing: medium; camera: low push-in; in shot: kitman, arteta
- Action: START Reg places the armband on the glass desk -> MIDDLE Arteta looks from the armband to the phone Reg shows him -> END He rises slowly from his chair
- Expressions: Reg nervous, Arteta stern
- On-screen text: (none)
- Beats inside the shot at frames: 1, 13, 25, 37, 49 (land a pose, a hit or a prop move on these)

### s5k2: 48 frames -> `v9/art/069/s5k2/f0001.png ... f0048.png`
- Framing: close-up; camera: steady hold; in shot: arteta
- Action: START He holds up one finger -> MIDDLE He taps the padlock tin -> END He folds his hands
- Expressions: grave and calm
- On-screen text: trust
- Beats inside the shot at frames: 1, 13, 25, 37 (land a pose, a hit or a prop move on these)

### s5k3: 60 frames -> `v9/art/069/s5k3/f0001.png ... f0060.png`
- Framing: insert; camera: top-down then tilt to card; in shot: arteta
- Action: START The tin stands open -> MIDDLE He drops the armband inside and clicks the padlock -> END He pins a card showing a hand mirror struck through on the noticeboard
- Expressions: only hands
- On-screen text: Self-picks banned
- Beats inside the shot at frames: 1, 13, 25, 37, 49 (land a pose, a hit or a prop move on these)
- A `whistle_short` sound plays about 0.35 s into this shot: show the matching action then.

## Scene 6 (consequence) 28.50-34.99 s, location `blue_corridor`
Voice-over: "Chelsea also reminded staff, after people linked to the club moved Joao Pedro out of fantasy teams." (voice starts 28.65 s)
Link from previous scene: Priya's phone buzzes with the same kind of problem at another club.
What happens: The same problem appears at Chelsea: a tile leaves fantasy teams and staff get a reminder.

### s6k1: 48 frames -> `v9/art/069/s6k1/f0001.png ... f0048.png`
- Framing: insert; camera: grid pull-back; in shot: priya
- Action: START On her phone a blank tile labelled Joao Pedro sits in a team -> MIDDLE It slides out, then copies of it slide out of many tiny screens -> END The slots stand empty
- Expressions: no face
- On-screen text: Joao Pedro
- Beats inside the shot at frames: 1, 13, 25, 37 (land a pose, a hit or a prop move on these)

### s6k2: 60 frames -> `v9/art/069/s6k2/f0001.png ... f0060.png`
- Framing: wide; camera: slow track forward; in shot: no characters
- Action: START Swing doors open onto a blue corridor with a blank noticeboard -> MIDDLE An unseen hand pins a reminder card to the board -> END Staff silhouettes read it and pocket their phones
- Expressions: silhouettes only
- On-screen text: Chelsea reminded staff too
- Beats inside the shot at frames: 1, 13, 25, 37, 49 (land a pose, a hit or a prop move on these)

### s6k3: 48 frames -> `v9/art/069/s6k3/f0001.png ... f0048.png`
- Framing: medium; camera: whip pan; in shot: priya
- Action: START Priya looks from one blank slot on her phone to another -> MIDDLE She leans in as if spotting a new clue -> END A padlock icon snaps shut over her screen and she slumps
- Expressions: detective hopes dashed
- On-screen text: (none)
- Beats inside the shot at frames: 1, 13, 25, 37 (land a pose, a hit or a prop move on these)

## Scene 7 (payoff) 34.99-39.49 s, location `dressing_room`
Voice-over: "Which leaves Arsenal players one simple rule: never pick the man in the mirror." (voice starts 34.99 s)
Link from previous scene: Back in the Arsenal dressing room, where Tzolis sits on the same bench as the opening.
What happens: Callback: Tzolis reaches for himself again and the armband goes to someone else.

### s7k1: 36 frames -> `v9/art/069/s7k1/f0001.png ... f0036.png`
- Framing: medium; camera: two-shot push-in; in shot: tzolis, arteta
- Action: START Tzolis hovers his thumb over his own face tile, glancing in a small mirror -> MIDDLE Arteta's finger taps his shoulder -> END Tzolis slowly moves his thumb away
- Expressions: guilty grin
- On-screen text: (none)
- Beats inside the shot at frames: 1, 13, 25 (land a pose, a hit or a prop move on these)

### s7k2: 36 frames -> `v9/art/069/s7k2/f0001.png ... f0036.png`
- Framing: wide; camera: locked wide; in shot: tzolis, arteta, kitman
- Action: START Arteta unlocks the tin and offers the armband -> MIDDLE Tzolis looks at the mirror, then at Reg -> END He slips the armband onto Reg's arm over the polo sleeve
- Expressions: Reg overwhelmed with pride
- On-screen text: (none)
- Beats inside the shot at frames: 1, 13, 25 (land a pose, a hit or a prop move on these)
- A `applause` sound plays about 0.35 s into this shot: show the matching action then.

### s7k3: 36 frames -> `v9/art/069/s7k3/f0001.png ... f0036.png`
- Framing: close-up; camera: slow pull back; in shot: priya
- Action: START Cutaway to the rainy bus stop: Priya's phone shows Tzolis's new team with the C on a blank faceless tile -> MIDDLE She stares, then checks the screen again -> END She throws up her hands and laughs
- Expressions: baffled
- On-screen text: Not the mirror
- Beats inside the shot at frames: 1, 13, 25 (land a pose, a hit or a prop move on these)
- A `whistle_full_time` sound plays about 0.35 s into this shot: show the matching action then.

# 070: Muller says no relegation makes MLS careless

**Logline:** Muller explains why a league with no relegation alarm defends carelessly, praises its attacking, and stays anyway.
**Recurring prop:** a red wind-up twin-bell alarm clock standing for relegation pressure
**Music:** 145.0 BPM; one beat = 9.9 frames. Cuts below already sit on beats.
**Frames to deliver:** 953 (39.7 s) in 22 shots, plus cover.png and _sheet.png

## Cast (draw these exact people in _sheet.png first)
- **Thomas Muller** (`muller`, real person: kind caricature): Vancouver Whitecaps forward giving his verdict. Look: yellow-sitcom skin with soft ochre shading; short brown hair, slightly tousled; long narrow face, wide grin; clean shaven; tall lean build Outfit: plain white shirt with navy trim, white shorts, no crest Signature prop: red wind-up twin-bell alarm clock
- **Jo** (`reporter`, original character): original character: Canadian reporter. Look: yellow skin; adult woman, heart-shaped face, freckles, auburn chin-length bob, bright green eyes, small slim build Outfit: teal raincoat, no station logo Signature prop: furry microphone
- **Chip** (`defender`, original character): original character: easily distracted MLS defender. Look: yellow skin; enormous shoulders and chest, tiny round head, blond flat-top, no neck, heavy brow Outfit: plain white shirt with navy trim, headband Signature prop: paper cup of orange slices
- **Alf** (`fan`, original character): original character: fan of a bottom club in Europe. Look: yellow skin with ruddy cheeks; stocky older man, weathered round face, grey sideburns, red nose from the cold Outfit: brown flat cap, claret bobble scarf, no crest Signature prop: a thermos he never opens

## Locations
- `whitecaps_pitch`: bright MLS-style stadium with mountains and water behind the stands
- `interview_spot`: touchline interview corner with a bench and a plain backdrop beside the same pitch
- `europe_ground`: cold, muddy European ground under floodlights, packed old terrace, a wall of dark water-stained brick
- `office_corner`: small club office by the tunnel with a table, a contract and a window onto the pitch

## Allowed on-screen words
Only the text given in a shot, the card lines (Careless defending | Joined August 2025 | No relegation | Fight to survive | Praise for attack | Less consistent | Honest and staying), words and numbers of the narration, and the name label of a real person.

## cover.png (first frame and thumbnail)
One comic panel that tells the story at a glance: the main character large, the recurring prop, one reaction face. Headline: **Careless defending** (2 to 5 words, huge). Safe area y 300..1400.

## Scene 1 (hook) 0.00-4.55 s, location `whitecaps_pitch`
Voice-over: "Thomas Muller says MLS can be careless at the back. And he still plays there." (voice starts 0.10 s)
Link from previous scene: Opening image: a ball rolls past a defender who is not looking.
What happens: Muller watches his own side's defender ignore the ball, then points.

### s1k1: 40 frames -> `v9/art/070/s1k1/f0001.png ... f0040.png`
- Framing: wide; camera: low tracking with the ball; in shot: defender, muller
- Action: START Chip stands at the back admiring the mountains, eating an orange slice -> MIDDLE A ball rolls between his boots -> END It trickles on while he keeps chewing
- Expressions: blissful ignorance
- On-screen text: careless
- Beats inside the shot at frames: 1, 11, 21, 31 (land a pose, a hit or a prop move on these)
- A `ball_kick` sound plays about 0.35 s into this shot: show the matching action then.

### s1k2: 30 frames -> `v9/art/070/s1k2/f0001.png ... f0030.png`
- Framing: medium; camera: whip pan to him; in shot: muller
- Action: START Muller stands with hands on hips -> MIDDLE He watches the ball pass and raises one finger -> END He turns to the camera and points at the turf under his own boots
- Expressions: wry, 'yes, here'
- On-screen text: (none)
- Beats inside the shot at frames: 1, 11, 21 (land a pose, a hit or a prop move on these)

### s1k3: 39 frames -> `v9/art/070/s1k3/f0001.png ... f0039.png`
- Framing: close-up; camera: rack focus; in shot: muller, defender
- Action: START Muller's grin fills half the frame -> MIDDLE Chip finally notices the ball behind Muller -> END Chip waves at it politely
- Expressions: dry grin, vacant wave
- On-screen text: (none)
- Beats inside the shot at frames: 1, 10, 20, 30 (land a pose, a hit or a prop move on these)

## Scene 2 (context) 4.55-11.17 s, location `interview_spot`
Voice-over: "A World Cup and Champions League winner, he joined MLS side Vancouver Whitecaps in August twenty twenty-five." (voice starts 4.67 s)
Link from previous scene: Muller walks from the pitch to his bench, where his things are.
What happens: His credentials: two trophies, a Vancouver arrival and a red alarm clock in his bag.

### s2k1: 50 frames -> `v9/art/070/s2k1/f0001.png ... f0050.png`
- Framing: medium; camera: slow slide along the bench; in shot: muller, defender
- Action: START Muller opens a kit bag on the bench -> MIDDLE He lifts out two plain golden trophy shapes and sets them down -> END Chip peers at them with his orange cup
- Expressions: Muller matter-of-fact, Chip awed
- On-screen text: World Cup, Champions League
- Beats inside the shot at frames: 1, 11, 21, 31, 41 (land a pose, a hit or a prop move on these)

### s2k2: 59 frames -> `v9/art/070/s2k2/f0001.png ... f0059.png`
- Framing: wide; camera: tracking side view; in shot: muller
- Action: START A calendar board by the bench shows August -> MIDDLE He walks in a white shirt with the bag on his shoulder past a backdrop of mountains -> END He drops the bag and the year 2025 flips into place
- Expressions: cheerful arrival
- On-screen text: August 2025
- Beats inside the shot at frames: 1, 11, 21, 31, 41, 51 (land a pose, a hit or a prop move on these)

### s2k3: 50 frames -> `v9/art/070/s2k3/f0001.png ... f0050.png`
- Framing: insert; camera: push-in on the clock; in shot: muller
- Action: START His hand reaches deep into the bag -> MIDDLE He pulls out a red twin-bell alarm clock -> END He sets it between the trophies and winds the key
- Expressions: only hands
- On-screen text: (none)
- Beats inside the shot at frames: 1, 11, 21, 31, 41 (land a pose, a hit or a prop move on these)

## Scene 3 (build) 11.17-18.21 s, location `interview_spot`
Voice-over: "He told Global News: with no promotion or relegation, players feel less pressure, and ninety-minute focus suffers." (voice starts 11.27 s)
Link from previous scene: Jo's microphone arrives just as the clock is set on the bench.
What happens: Muller explains with the clock: pull out the pressure and the ringing stops.

### s3k1: 60 frames -> `v9/art/070/s3k1/f0001.png ... f0060.png`
- Framing: medium; camera: two-shot push-in; in shot: reporter, muller
- Action: START Jo pops up with a furry microphone -> MIDDLE Muller holds the clock up beside it -> END He lifts the little hammer off the bells and pockets it
- Expressions: Jo curious, Muller explaining
- On-screen text: (none)
- Beats inside the shot at frames: 1, 11, 21, 31, 41, 51 (land a pose, a hit or a prop move on these)

### s3k2: 49 frames -> `v9/art/070/s3k2/f0001.png ... f0049.png`
- Framing: insert; camera: macro hold; in shot: muller
- Action: START The clock has no hammer -> MIDDLE Its hands race round but the bells stay still -> END A league table board behind shows its bottom row with no red drop zone painted under it
- Expressions: no face
- On-screen text: No relegation
- Beats inside the shot at frames: 1, 11, 21, 31, 40 (land a pose, a hit or a prop move on these)

### s3k3: 60 frames -> `v9/art/070/s3k3/f0001.png ... f0060.png`
- Framing: wide; camera: slow pull back; in shot: defender, muller, reporter
- Action: START Chip starts a drill upright and alert -> MIDDLE His shoulders sink and his eyes drift to a passing balloon -> END He sits down on a ball
- Expressions: slow fade of attention
- On-screen text: focus suffers
- Beats inside the shot at frames: 1, 11, 21, 31, 41, 51 (land a pose, a hit or a prop move on these)

## Scene 4 (build) 18.21-24.83 s, location `europe_ground`
Voice-over: "Muller contrasts that with Europe, where bottom clubs fight to survive as relegation threatens budgets, staff and fans." (voice starts 18.12 s)
Link from previous scene: Muller turns the clock face; its glass reflects a cold European floodlight.
What happens: Contrast: the same clock rings wildly while a bottom club defends for its life.

### s4k1: 40 frames -> `v9/art/070/s4k1/f0001.png ... f0040.png`
- Framing: insert; camera: snap zoom out of the reflection; in shot: fan
- Action: START The red clock sits on a muddy touchline, hammer fitted -> MIDDLE The hammer batters the bells and mud jumps -> END Alf's boots stamp beside it
- Expressions: only boots
- On-screen text: (none)
- Beats inside the shot at frames: 1, 11, 21, 31 (land a pose, a hit or a prop move on these)

### s4k2: 39 frames -> `v9/art/070/s4k2/f0001.png ... f0039.png`
- Framing: wide; camera: handheld shake; in shot: fan
- Action: START Mud-caked defenders in claret, backs turned, stand in a line -> MIDDLE A shot flies in and one throws himself to block it -> END The ball cannons away and the terrace surges
- Expressions: desperate effort
- On-screen text: Fight to survive
- Beats inside the shot at frames: 1, 11, 21, 30 (land a pose, a hit or a prop move on these)
- A `crowd_roar` sound plays about 0.35 s into this shot: show the matching action then.

### s4k3: 40 frames -> `v9/art/070/s4k3/f0001.png ... f0040.png`
- Framing: close-up; camera: slow push-in; in shot: fan
- Action: START Alf grips his thermos with white knuckles -> MIDDLE He holds his breath through the block -> END He roars and squeezes his cap
- Expressions: terror to relief
- On-screen text: (none)
- Beats inside the shot at frames: 1, 11, 21, 31 (land a pose, a hit or a prop move on these)

### s4k4: 40 frames -> `v9/art/070/s4k4/f0001.png ... f0040.png`
- Framing: medium; camera: pan across the three; in shot: fan
- Action: START A kit worker and a steward stand behind Alf by a cash tin -> MIDDLE The clock rings again and all three look at the pitch together -> END They link arms
- Expressions: shared worry
- On-screen text: budgets, staff, fans
- Beats inside the shot at frames: 1, 11, 21, 31 (land a pose, a hit or a prop move on these)

## Scene 5 (turn) 24.83-30.62 s, location `whitecaps_pitch`
Voice-over: "But this is no demolition job: he praises the attacking football and its individual moments." (voice starts 25.09 s)
Link from previous scene: The ringing cuts as Muller lowers the silent clock back in Vancouver.
What happens: Muller applauds MLS attacking play: open space, flicks and a fine finish.

### s5k1: 50 frames -> `v9/art/070/s5k1/f0001.png ... f0050.png`
- Framing: medium; camera: pan from clock to pitch; in shot: muller, reporter
- Action: START Muller sets the clock down and waves Jo towards the pitch -> MIDDLE He claps as a move starts behind them -> END Jo swings her microphone to follow
- Expressions: genuine enthusiasm
- On-screen text: (none)
- Beats inside the shot at frames: 1, 11, 21, 31, 41 (land a pose, a hit or a prop move on these)

### s5k2: 39 frames -> `v9/art/070/s5k2/f0001.png ... f0039.png`
- Framing: wide; camera: fast lateral tracking; in shot: defender, muller
- Action: START Space opens everywhere across the pitch -> MIDDLE Muller flicks the ball over an anonymous opponent in a plain green shirt and runs round him -> END The opponent spins like a top and sits while Chip applauds from deep
- Expressions: joy
- On-screen text: attacking football
- Beats inside the shot at frames: 1, 10, 20, 30 (land a pose, a hit or a prop move on these)

### s5k3: 50 frames -> `v9/art/070/s5k3/f0001.png ... f0050.png`
- Framing: low-angle; camera: behind-goal low angle; in shot: muller
- Action: START The ball drops to his boot -> MIDDLE He volleys it -> END The net billows and he raises both arms
- Expressions: delight
- On-screen text: individual moments
- Beats inside the shot at frames: 1, 11, 21, 31, 41 (land a pose, a hit or a prop move on these)
- A `net_swish` sound plays about 0.35 s into this shot: show the matching action then.
- A `crowd_roar` sound plays about 0.35 s into this shot: show the matching action then.

## Scene 6 (consequence) 30.62-34.34 s, location `whitecaps_pitch`
Voice-over: "The catch, he says, is that the quality is simply less consistent." (voice starts 30.79 s)
Link from previous scene: Muller jogs back from the goal and finds his own defence at the other end.
What happens: The same match flips: right after brilliance, Chip wanders off and lets a goal in.

### s6k1: 30 frames -> `v9/art/070/s6k1/f0001.png ... f0030.png`
- Framing: wide; camera: single continuous side track; in shot: muller, defender
- Action: START Muller jogs back, still smiling -> MIDDLE Chip strolls away from his post to collect his orange cup -> END A ball rolls through the gap he left
- Expressions: smile freezes
- On-screen text: (none)
- Beats inside the shot at frames: 1, 11, 21 (land a pose, a hit or a prop move on these)

### s6k2: 29 frames -> `v9/art/070/s6k2/f0001.png ... f0029.png`
- Framing: medium; camera: static, action behind; in shot: defender
- Action: START Chip offers an orange slice to nobody -> MIDDLE The net behind him ripples -> END He turns round, slice still raised
- Expressions: slow realisation
- On-screen text: (none)
- Beats inside the shot at frames: 1, 11, 21 (land a pose, a hit or a prop move on these)
- A `net_swish` sound plays about 0.35 s into this shot: show the matching action then.
- A `crowd_groan` sound plays about 0.35 s into this shot: show the matching action then.

### s6k3: 30 frames -> `v9/art/070/s6k3/f0001.png ... f0030.png`
- Framing: close-up; camera: push-in on hand then face; in shot: muller
- Action: START He tilts a hand flat, level -> MIDDLE The hand rocks up and down -> END He sighs and looks at the silent clock
- Expressions: honest, fond exasperation
- On-screen text: Less consistent
- Beats inside the shot at frames: 1, 11, 21 (land a pose, a hit or a prop move on these)

## Scene 7 (payoff) 34.34-39.72 s, location `office_corner`
Voice-over: "Still, Muller has renewed his contract. The man calling MLS careless is staying for more." (voice starts 34.62 s)
Link from previous scene: Muller picks up the clock from the touchline and carries it into the club office.
What happens: Payoff: he signs again, refits the hammer and gives Chip a wake-up call.

### s7k1: 40 frames -> `v9/art/070/s7k1/f0001.png ... f0040.png`
- Framing: medium; camera: overhead to two-shot; in shot: muller, reporter
- Action: START A contract and pen wait on the table beside the clock -> MIDDLE Muller signs with a flourish -> END Jo's microphone droops in surprise
- Expressions: Muller content, Jo surprised
- On-screen text: renewed his contract
- Beats inside the shot at frames: 1, 11, 21, 31 (land a pose, a hit or a prop move on these)

### s7k2: 50 frames -> `v9/art/070/s7k2/f0001.png ... f0050.png`
- Framing: insert; camera: macro push-in; in shot: muller
- Action: START He takes the little hammer from his pocket -> MIDDLE He screws it back between the bells -> END He winds the key hard
- Expressions: only hands
- On-screen text: (none)
- Beats inside the shot at frames: 1, 11, 21, 31, 41 (land a pose, a hit or a prop move on these)

### s7k3: 39 frames -> `v9/art/070/s7k3/f0001.png ... f0039.png`
- Framing: wide; camera: slow pull back; in shot: muller, defender, reporter
- Action: START He creeps up to Chip dozing on a ball by the pitch -> MIDDLE The clock rings beside Chip's ear and Chip leaps up -> END Chip sprints back to defend while Muller stands in his Vancouver shirt, hands on hips, staying put
- Expressions: Chip alarmed, Muller grinning
- On-screen text: still plays there
- Beats inside the shot at frames: 1, 11, 21, 30 (land a pose, a hit or a prop move on these)
- A `whistle_short` sound plays about 0.35 s into this shot: show the matching action then.
- A `applause` sound plays about 0.35 s into this shot: show the matching action then.

# 072: Billy Sharp's three-week retirement

**Logline:** Billy Sharp hangs up his boots after a farewell hat-trick, takes them off the peg about three weeks later to cover for a suspended player, and plays in the FA Cup tie, which Rushden lose four-nil, leaving him one goal short of three hundred, and hangs them up again.
**Recurring prop:** a brass boot peg and the boots with orange laces that will not stay on it
**Music:** 140.0 BPM; one beat = 10.3 frames. Cuts below already sit on beats.
**Frames to deliver:** 946 (39.4 s) in 21 shots, plus cover.png and _sheet.png

## Cast (draw these exact people in _sheet.png first)
- **Billy Sharp** (`sharp`, real person: kind caricature): the striker who retires and returns. Look: short dark brown hair cropped close at the sides, squarish face, heavy brow, short dark stubble, compact sturdy build, warm yellow skin with a slightly deeper ochre shadow Outfit: Scenes 1, 2, 4, 5 and the hallway shot of scene 3: navy hoodie and grey joggers (in scene 5 the white Rushden shirt goes on over the hoodie). Inside the photo frame in scene 3: plain red-and-white hooped shirt, black shorts. Scenes 6 and 7: plain white shirt, blue shorts, no number. Signature prop: pair of black boots with bright orange laces
- **Chris Wilder** (`wilder`, real person: kind caricature): former Sheffield United manager who vouches for his fitness (seen only on a kit-room TV). Look: very closely cropped greying fair hair, broad face, light stubble, solid build, warm yellow skin Outfit: dark zip-up training coat, no badge Signature prop: steaming paper cup of tea
- **Bev the kit woman** (`bev`, original character): Rushden kit woman who has a space to fill. Look: short curly ginger hair, round glasses, small and brisk, yellow skin Outfit: royal blue tracksuit top, tape measure round the neck Signature prop: laundry basket and an empty coat hanger
- **Norm the neighbour fan** (`norm`, original character): supporter who thinks it is all over, then is not so sure. Look: tall and thin, flat cap, big grey moustache, yellow skin Outfit: bottle-green cardigan and a plain red-and-white scarf Signature prop: folding farewell banner made of a bedsheet

## Locations
- `hallway`: Sharp's hallway: striped wallpaper, a single brass peg by the front door, framed unbranded photos of his goal celebrations, a paper wall calendar
- `front_step`: Front step and short garden path just outside that door, low hedge, neighbour's fence
- `flashback`: Inside a big photo frame on the hallway wall that opens into a bright stadium goalmouth against Peterborough
- `kit_room`: Small non-league kit room: wooden pegs, washing machine, shirts on hangers, a small portable TV on a shelf, a window onto the pitch
- `tunnel`: Short brick players' tunnel from the kit room to the pitch, daylight at the far end
- `pitch`: Tidy small-ground pitch edge: dugout, rail, floodlights, big blue sky

## Allowed on-screen words
Only the text given in a shot, the card lines (Back already | 299 career goals | Hat-trick, goodbye | Cover for Clifton | Sharp signs | Rushden lost four-nil | Still on 299), words and numbers of the narration, and the name label of a real person.

## cover.png (first frame and thumbnail)
One comic panel that tells the story at a glance: the main character large, the recurring prop, one reaction face. Headline: **Back already** (2 to 5 words, huge). Safe area y 300..1400.

## Scene 1 (hook) 0.00-4.71 s, location `hallway`
Voice-over: "Billy Sharp hung up his boots in October. By November, he was lacing them again." (voice starts 0.10 s)
Link from previous scene: opening image
What happens: Sharp hangs the boots on the peg; the calendar flips; he takes them straight back.

### s1k1: 41 frames -> `v9/art/072/s1k1/f0001.png ... f0041.png`
- Framing: low-angle; camera: fast tilt following the boots to the peg; in shot: sharp
- Action: START Sharp swings the orange-laced boots high over his head toward the brass peg -> MIDDLE He slams them onto the peg with a flourish and dusts his palms -> END The boots swing twice and settle in front of his relieved face
- Expressions: done, finished, big relieved grin
- On-screen text: October
- Beats inside the shot at frames: 1, 11, 22, 32 (land a pose, a hit or a prop move on these)

### s1k2: 31 frames -> `v9/art/072/s1k2/f0001.png ... f0031.png`
- Framing: medium; camera: slow push in; in shot: sharp
- Action: START Sharp stands back, dusting his palms -> MIDDLE a calendar page marked October tears off and flutters past his face -> END the November page shows; his eyes slide sideways to the boots
- Expressions: contented, then itchy and tempted
- On-screen text: November
- Beats inside the shot at frames: 1, 11, 22 (land a pose, a hit or a prop move on these)

### s1k3: 41 frames -> `v9/art/072/s1k3/f0001.png ... f0041.png`
- Framing: close-up; camera: whip pan from peg to his face; in shot: sharp
- Action: START The boots hang still -> MIDDLE his fingers creep into frame and hook one orange lace -> END he yanks them off the peg, leaving it rocking
- Expressions: guilty grin
- On-screen text: (none)
- Beats inside the shot at frames: 1, 11, 22, 32 (land a pose, a hit or a prop move on these)

## Scene 2 (who/context) 4.71-10.29 s, location `hallway`
Voice-over: "A Sheffield United legend, now forty, he had scored two hundred and ninety-nine career goals." (voice starts 4.70 s)
Link from previous scene: Holding the boots from the peg, he looks at the memorabilia on the same wall.
What happens: The wall shows who he is: a goal counter stuck one short of a round number.

### s2k1: 41 frames -> `v9/art/072/s2k1/f0001.png ... f0041.png`
- Framing: wide; camera: lateral track along the wall; in shot: sharp
- Action: START Sharp, boots tucked under his arm, faces a wall of framed pictures of goal celebrations -> MIDDLE the camera reveals frame after frame of him celebrating -> END a wooden tally counter at the end rolls up and clunks on 299
- Expressions: proud, chin up
- On-screen text: Sheffield United
- Beats inside the shot at frames: 1, 11, 22, 32 (land a pose, a hit or a prop move on these)

### s2k2: 52 frames -> `v9/art/072/s2k2/f0001.png ... f0052.png`
- Framing: insert; camera: push in; in shot: no characters
- Action: START The tally wheels spin -> MIDDLE they slow on two, nine, nine -> END the last wheel twitches toward the next number and stops short
- Expressions: none
- On-screen text: 299
- Beats inside the shot at frames: 1, 12, 22, 32, 42 (land a pose, a hit or a prop move on these)

### s2k3: 41 frames -> `v9/art/072/s2k3/f0001.png ... f0041.png`
- Framing: close-up; camera: rack focus counter to face; in shot: sharp
- Action: START He polishes the glass over the counter with his sleeve -> MIDDLE he notices the number and pauses -> END he looks from 299 down to the boots
- Expressions: thoughtful, one eyebrow raised
- On-screen text: (none)
- Beats inside the shot at frames: 1, 11, 21, 32 (land a pose, a hit or a prop move on these)

## Scene 3 (build) 10.29-15.00 s, location `flashback`
Voice-over: "And what a goodbye: a hat-trick against Peterborough in his last game. Curtain down, surely." (voice starts 10.38 s)
Link from previous scene: He stares into the last frame on that wall and the picture comes alive.
What happens: Memory of the farewell hat-trick, ending with Norm dropping a curtain-like banner over it.

### s3k1: 41 frames -> `v9/art/072/s3k1/f0001.png ... f0041.png`
- Framing: wide; camera: push through the frame into the goalmouth; in shot: sharp
- Action: START Inside the frame, Sharp in his farewell kit strikes a ball with the orange-laced boot -> MIDDLE a second and third ball follow in quick succession into the same net -> END three balls nestle in the net and he wheels away, arm up
- Expressions: pure joy
- On-screen text: Peterborough
- Beats inside the shot at frames: 1, 11, 21, 32 (land a pose, a hit or a prop move on these)
- A `net_swish` sound plays about 0.35 s into this shot: show the matching action then.

### s3k2: 31 frames -> `v9/art/072/s3k2/f0001.png ... f0031.png`
- Framing: low-angle; camera: low tilt up; in shot: sharp
- Action: START He jogs toward the stand holding the match ball -> MIDDLE he raises three fingers -> END he gives a long farewell wave
- Expressions: emotional smile
- On-screen text: Hat-trick
- Beats inside the shot at frames: 1, 11, 22 (land a pose, a hit or a prop move on these)
- A `applause` sound plays about 0.35 s into this shot: show the matching action then.

### s3k3: 41 frames -> `v9/art/072/s3k3/f0001.png ... f0041.png`
- Framing: medium; camera: static; in shot: norm, sharp
- Action: START Back in the hallway doorway, Norm hoists his bedsheet farewell banner -> MIDDLE he lets it drop like a theatre curtain across the photo frame -> END Sharp peeks round the sheet, still clutching the boots
- Expressions: Norm tearful; Sharp sheepish
- On-screen text: Goodbye
- Beats inside the shot at frames: 1, 11, 21, 32 (land a pose, a hit or a prop move on these)

## Scene 4 (build) 15.00-20.57 s, location `front_step`
Voice-over: "But James Clifton was suspended, and AFC Rushden and Diamonds needed someone to cover." (voice starts 15.33 s)
Link from previous scene: The banner is still falling when a phone buzzes in his hoodie and he steps out of the front door.
What happens: The call for cover arrives: Bev appears with an empty hanger.

### s4k1: 41 frames -> `v9/art/072/s4k1/f0001.png ... f0041.png`
- Framing: over-shoulder; camera: handheld follow to the door; in shot: sharp
- Action: START Over Sharp's shoulder, the phone buzzes on top of the boots -> MIDDLE he opens the front door -> END Bev stands on the step holding up an empty coat hanger
- Expressions: surprised
- On-screen text: Cover
- Beats inside the shot at frames: 1, 11, 22, 32 (land a pose, a hit or a prop move on these)

### s4k2: 52 frames -> `v9/art/072/s4k2/f0001.png ... f0052.png`
- Framing: medium; camera: two-shot, slow push; in shot: bev, sharp
- Action: START Bev taps the empty hanger -> MIDDLE she shows a small card reading Clifton, suspended, clipped to it -> END she points at Sharp, then at the hanger
- Expressions: Bev urgent; Sharp interested
- On-screen text: Clifton suspended
- Beats inside the shot at frames: 1, 12, 22, 32, 42 (land a pose, a hit or a prop move on these)

### s4k3: 41 frames -> `v9/art/072/s4k3/f0001.png ... f0041.png`
- Framing: wide; camera: pull back; in shot: bev, sharp, norm
- Action: START Sharp looks back at the peg indoors -> MIDDLE he slings the boots over his shoulder and strides down the path after Bev -> END Norm, half rolling up his banner, freezes at the fence
- Expressions: Sharp eager; Norm baffled
- On-screen text: (none)
- Beats inside the shot at frames: 1, 11, 21, 32 (land a pose, a hit or a prop move on these)

## Scene 5 (turn) 20.57-28.29 s, location `kit_room`
Voice-over: "So Sharp signed, about three weeks after retiring. Former Sheffield United manager Chris Wilder said he's still very fit." (voice starts 20.89 s)
Link from previous scene: The path leads straight to the Rushden kit room, with Bev carrying the hanger.
What happens: Sharp signs and puts on the shirt while a TV clip of Wilder vouches for him.

### s5k1: 62 frames -> `v9/art/072/s5k1/f0001.png ... f0062.png`
- Framing: close-up; camera: top-down, then tilt to face; in shot: sharp
- Action: START A pen hovers over a blank form on the washing machine lid -> MIDDLE he signs with one flourish -> END he caps the pen and grins
- Expressions: decided
- On-screen text: Signed
- Beats inside the shot at frames: 1, 11, 21, 32, 42, 52 (land a pose, a hit or a prop move on these)

### s5k2: 61 frames -> `v9/art/072/s5k2/f0001.png ... f0061.png`
- Framing: medium; camera: static; in shot: bev, sharp
- Action: START Bev holds the empty hanger, now with a plain white shirt -> MIDDLE Sharp pulls the shirt over his hoodie head-first -> END the shirt settles and the hanger swings bare
- Expressions: Bev satisfied; Sharp beaming
- On-screen text: Three weeks
- Beats inside the shot at frames: 1, 11, 21, 31, 42, 52 (land a pose, a hit or a prop move on these)

### s5k3: 62 frames -> `v9/art/072/s5k3/f0001.png ... f0062.png`
- Framing: medium; camera: slow zoom on the TV; in shot: wilder, sharp
- Action: START Wilder appears on the small kit-room TV with his tea -> MIDDLE below the screen Sharp does brisk high-knee sprints on the spot -> END on screen Wilder nods and raises the cup while Sharp has not even puffed
- Expressions: Wilder knowing; Sharp breezy
- On-screen text: Very fit
- Beats inside the shot at frames: 1, 12, 22, 32, 42, 53 (land a pose, a hit or a prop move on these)

## Scene 6 (consequence) 28.29-35.15 s, location `tunnel`
Voice-over: "The tie: Burton Albion, in Rushden's first ever FA Cup first round. Sharp played, but Rushden lost four-nil." (voice starts 28.23 s)
Link from previous scene: Still doing high knees, he runs out of the kit room into the tunnel.
What happens: Boots laced, Sharp goes out, plays the tie and walks back to a four-nil scoreboard, beaten but still smiling.

### s6k1: 51 frames -> `v9/art/072/s6k1/f0001.png ... f0051.png`
- Framing: insert; camera: macro static, then follow the boots; in shot: sharp
- Action: START On the tunnel bench the orange laces lie loose -> MIDDLE his hands pull them tight into a double knot -> END the laced boots stride off the bench toward the daylight
- Expressions: hands and feet only
- On-screen text: Burton Albion
- Beats inside the shot at frames: 1, 11, 22, 32, 42 (land a pose, a hit or a prop move on these)
- A `boot_steps_tunnel` sound plays about 0.35 s into this shot: show the matching action then.

### s6k2: 62 frames -> `v9/art/072/s6k2/f0001.png ... f0062.png`
- Framing: wide; camera: static wide, clock in foreground; in shot: sharp, bev
- Action: START Sharp runs on the pitch in the white shirt while Bev watches from the rail beside a large plain clock -> MIDDLE the clock hand sweeps all the way round as he keeps running past again and again -> END the hand stops and he slows to a halt, hands on hips, puffing his cheeks
- Expressions: Sharp determined; Bev impressed
- On-screen text: First round
- Beats inside the shot at frames: 1, 12, 22, 32, 43, 53 (land a pose, a hit or a prop move on these)

### s6k3: 52 frames -> `v9/art/072/s6k3/f0001.png ... f0052.png`
- Framing: wide; camera: crane down from scoreboard to the three of them; in shot: sharp, norm, bev
- Action: START A plain wooden scoreboard flips its last number to show four and nil -> MIDDLE Norm slowly raises the same bedsheet with its painted word Goodbye, then peeps over it at the board -> END Sharp gives a what-can-you-do shrug and applauds the stand; Bev pats the empty hanger and smiles
- Expressions: rueful, good-humoured grins all round
- On-screen text: 4-0
- Beats inside the shot at frames: 1, 11, 22, 32, 42 (land a pose, a hit or a prop move on these)
- A `whistle_full_time` sound plays about 0.35 s into this shot: show the matching action then.

## Scene 7 (payoff) 35.15-39.44 s, location `pitch`
Voice-over: "So that one-off ends one goal short of three hundred. Back to the peg, boots." (voice starts 35.08 s)
Link from previous scene: After the final whistle Norm meets him at the touchline holding the brass peg from the hallway.
What happens: After the defeat Sharp hangs the boots back on the peg; the counter stays on 299.

### s7k1: 30 frames -> `v9/art/072/s7k1/f0001.png ... f0030.png`
- Framing: medium; camera: two-shot static; in shot: norm, sharp
- Action: START Sharp sits on the dugout bench and unties the orange laces as Norm holds up the empty brass peg on its little board -> MIDDLE Sharp lifts the boots and looks from them to the peg -> END he holds the boots up towards the peg and gives Norm a contented nod
- Expressions: Norm curious; Sharp tired but cheerful
- On-screen text: Back they go
- Beats inside the shot at frames: 1, 11, 21 (land a pose, a hit or a prop move on these)

### s7k2: 42 frames -> `v9/art/072/s7k2/f0001.png ... f0042.png`
- Framing: insert; camera: slow push in; in shot: bev
- Action: START Bev holds up the wooden tally counter reading 299 -> MIDDLE her thumb nudges the last wheel -> END the wheel wobbles and stays on nine
- Expressions: hands only
- On-screen text: 299
- Beats inside the shot at frames: 1, 12, 22, 32 (land a pose, a hit or a prop move on these)

### s7k3: 30 frames -> `v9/art/072/s7k3/f0001.png ... f0030.png`
- Framing: wide; camera: slow pull back under a big sky; in shot: sharp, norm, bev
- Action: START Sharp stands up at the touchline holding the boots while Norm offers the empty brass peg -> MIDDLE he hangs the boots on the peg by their orange laces and pats them -> END this time the boots stay put; Sharp, Norm and Bev look at them and share a laugh
- Expressions: Sharp content; Norm and Bev fond
- On-screen text: One goal short
- Beats inside the shot at frames: 1, 11, 21 (land a pose, a hit or a prop move on these)
- A `applause` sound plays about 0.35 s into this shot: show the matching action then.

# 074: Parker's first game: 3-3 at Cardiff

**Logline:** In Scott Parker's first game as boss, West Ham go from three goals down at half-time to a draw.
**Recurring prop:** the hand-turned scoreboard and its number cards (paired with Parker's tactics board and claret magnet)
**Music:** 125.0 BPM; one beat = 11.5 frames. Cuts below already sit on beats.
**Frames to deliver:** 933 (38.9 s) in 21 shots, plus cover.png and _sheet.png

## Cast (draw these exact people in _sheet.png first)
- **Scott Parker** (`parker`, real person: kind caricature): West Ham boss in his first game. Look: neat light brown hair swept to one side, long narrow face, light stubble, slim upright build, yellow skin with soft ochre cheek shading Outfit: smart grey knitted cardigan over a white shirt and dark tie, no badge Signature prop: brand new white tactics board with magnets
- **Jack Moylan** (`moylan`, real person: kind caricature): Cardiff forward with the hat-trick. Look: yellow skin; short brown hair pushed forward, narrow face, pointed chin, clean-shaven, lean athletic build Outfit: plain royal blue shirt, white shorts, no number Signature prop: match ball he keeps tucking under his arm
- **Max Kilman** (`kilman`, real person: kind caricature): defender who heads the equaliser. Look: very tall and broad, short dark hair, short dark beard, long jaw, yellow skin Outfit: plain claret shirt with sky blue sleeves, white shorts, no number Signature prop: towering header leap
- **Jarrod Bowen** (`bowen`, real person: kind caricature): supplier of the final cross. Look: yellow skin; short mid-brown hair, oval face, trimmed beard, compact athletic build, shorter than Kilman Outfit: plain claret shirt with sky blue sleeves, white shorts, no number Signature prop: whipping right-to-left crossing pose at the corner of the box
- **Gwil the scoreboard man** (`gwil`, original character): original character working the hand-turned scoreboard. Look: small round man, bushy white eyebrows, woolly bobble hat, yellow skin Outfit: mustard anorak and fingerless gloves Signature prop: stack of big flip number cards

## Locations
- `scoreboard`: Old-style hand-turned scoreboard on a gantry at the corner of a floodlit Cardiff ground, with two number slots and a ladder
- `touchline`: Away technical area directly below that scoreboard: dugout, rail, kit bags
- `pitch_cardiff`: Pitch and penalty area in front of the Cardiff goal end, scoreboard visible behind
- `dressing_room`: Away dressing room off the tunnel beside the dugout: benches, claret shirts on pegs, wall clock

## Allowed on-screen words
Only the text given in a shot, the card lines (3-0 to 3-3 | First game | Moylan hat-trick | Parker's changes | Engels: first goal | Kilman equaliser | Unbeaten. One game.), words and numbers of the narration, and the name label of a real person.

## cover.png (first frame and thumbnail)
One comic panel that tells the story at a glance: the main character large, the recurring prop, one reaction face. Headline: **3-0 to 3-3** (2 to 5 words, huge). Safe area y 300..1400.

## Scene 1 (hook) 0.00-5.28 s, location `scoreboard`
Voice-over: "Three-nil down at half-time. Three-all at full time. Welcome to the job, Scott Parker." (voice starts 0.10 s)
Link from previous scene: opening image
What happens: A flash-forward on the scoreboard: three-nil flips into three-all above a stunned Parker.

### s1k1: 46 frames -> `v9/art/074/s1k1/f0001.png ... f0046.png`
- Framing: insert; camera: static on the number slots; in shot: gwil
- Action: START Gwil's gloved hands set a 3 beside a 0 -> MIDDLE he whips the 0 card away -> END he slams a second 3 into the slot
- Expressions: hands only
- On-screen text: 3-0
- Beats inside the shot at frames: 1, 13, 24, 36 (land a pose, a hit or a prop move on these)

### s1k2: 35 frames -> `v9/art/074/s1k2/f0001.png ... f0035.png`
- Framing: medium; camera: push in; in shot: gwil
- Action: START Gwil leans out past the 3 and 3 -> MIDDLE he double-checks the card in his other hand -> END he shrugs and polishes the new 3
- Expressions: utter disbelief
- On-screen text: 3-3
- Beats inside the shot at frames: 1, 13, 24 (land a pose, a hit or a prop move on these)
- A `crowd_roar` sound plays about 0.35 s into this shot: show the matching action then.

### s1k3: 46 frames -> `v9/art/074/s1k3/f0001.png ... f0046.png`
- Framing: low-angle; camera: tilt from scoreboard down to Parker; in shot: parker
- Action: START Parker stands below holding his unmarked new tactics board -> MIDDLE magnets slide off it as he looks up -> END he catches one without taking his eyes off the score
- Expressions: wide-eyed, then blinking
- On-screen text: Welcome
- Beats inside the shot at frames: 1, 12, 24, 35 (land a pose, a hit or a prop move on these)

## Scene 2 (who/context) 5.28-11.04 s, location `touchline`
Voice-over: "This was Scott Parker's first game as boss. Relegated West Ham were expected to go straight back up." (voice starts 5.21 s)
Link from previous scene: Rewind: Gwil turns both slots back to zero and Parker walks into the technical area below.
What happens: Parker arrives on his first day with a promotion plan on a spotless board.

### s2k1: 46 frames -> `v9/art/074/s2k1/f0001.png ... f0046.png`
- Framing: insert; camera: speed-ramp rewind; in shot: gwil
- Action: START The 3 and 3 are still hanging -> MIDDLE Gwil flips them both backwards in a blur -> END two zeros clack into place
- Expressions: hands only
- On-screen text: (none)
- Beats inside the shot at frames: 1, 12, 24, 35 (land a pose, a hit or a prop move on these)

### s2k2: 46 frames -> `v9/art/074/s2k2/f0001.png ... f0046.png`
- Framing: medium; camera: track alongside; in shot: parker
- Action: START Parker walks into the dugout area peeling plastic film off the tactics board -> MIDDLE a paper day-calendar on the dugout shows a single unmarked page with one tally stroke -> END he squares the board under his arm and straightens his tie
- Expressions: fresh, keen
- On-screen text: First game
- Beats inside the shot at frames: 1, 12, 24, 35 (land a pose, a hit or a prop move on these)

### s2k3: 46 frames -> `v9/art/074/s2k3/f0001.png ... f0046.png`
- Framing: close-up; camera: over the board, push in; in shot: parker
- Action: START His finger places a claret magnet at the bottom of a drawn arrow -> MIDDLE he slides it steadily upward -> END he taps the top of the arrow twice
- Expressions: confident smile
- On-screen text: Straight back up
- Beats inside the shot at frames: 1, 12, 24, 35 (land a pose, a hit or a prop move on these)
- A `whistle_short` sound plays about 0.35 s into this shot: show the matching action then.

## Scene 3 (build) 11.04-16.80 s, location `pitch_cardiff`
Voice-over: "Then Cardiff's Jack Moylan scored. And scored. A hat-trick, complete before the thirty-ninth minute." (voice starts 11.05 s)
Link from previous scene: The whistle has gone; Parker looks up from the arrow as a blue shirt breaks through.
What happens: Three goals in quick visual succession while Gwil climbs and flips.

### s3k1: 46 frames -> `v9/art/074/s3k1/f0001.png ... f0046.png`
- Framing: wide; camera: side-on follow of the ball; in shot: moylan
- Action: START Moylan receives the ball at the edge of the box -> MIDDLE he strikes it low -> END the net bulges and a 1 flips up on the board behind
- Expressions: sharp, delighted
- On-screen text: Moylan
- Beats inside the shot at frames: 1, 12, 24, 35 (land a pose, a hit or a prop move on these)
- A `net_swish` sound plays about 0.35 s into this shot: show the matching action then.

### s3k2: 46 frames -> `v9/art/074/s3k2/f0001.png ... f0046.png`
- Framing: medium; camera: quick pan from striker to board; in shot: moylan, gwil
- Action: START Moylan finishes again, closer in -> MIDDLE Gwil scrambles up his ladder with the next card -> END the 2 drops in as Moylan slides on his knees
- Expressions: Moylan roaring; Gwil puffing
- On-screen text: (none)
- Beats inside the shot at frames: 1, 13, 24, 36 (land a pose, a hit or a prop move on these)

### s3k3: 46 frames -> `v9/art/074/s3k3/f0001.png ... f0046.png`
- Framing: low-angle; camera: low angle, then rack to Parker; in shot: moylan, parker
- Action: START Moylan taps in a third and scoops the ball out of the net -> MIDDLE he tucks it under his arm in front of the away dugout -> END behind him Parker's claret magnet slides down to the bottom of the board
- Expressions: Moylan beaming; Parker frozen
- On-screen text: Hat-trick
- Beats inside the shot at frames: 1, 13, 24, 36 (land a pose, a hit or a prop move on these)
- A `crowd_roar` sound plays about 0.35 s into this shot: show the matching action then.

## Scene 4 (build) 16.80-22.08 s, location `dressing_room`
Voice-over: "Half-time arrived at three-nil. So Parker made changes, and Divine Mukasa pulled one back." (voice starts 16.89 s)
Link from previous scene: The board shows three-nil as Parker carries it through the door beside the dugout.
What happens: Parker reshuffles magnets; after the break one goal comes back.

### s4k1: 46 frames -> `v9/art/074/s4k1/f0001.png ... f0046.png`
- Framing: wide; camera: slow arc round him; in shot: parker
- Action: START Parker sets the board on a bench under the clock showing the interval -> MIDDLE he stands before a row of claret shirts and sweeps the magnets to one side -> END he deals fresh magnets into a new shape
- Expressions: calm, jaw set
- On-screen text: Half-time
- Beats inside the shot at frames: 1, 13, 24, 36 (land a pose, a hit or a prop move on these)

### s4k2: 35 frames -> `v9/art/074/s4k2/f0001.png ... f0035.png`
- Framing: close-up; camera: macro push; in shot: parker
- Action: START His hand hovers over one claret magnet -> MIDDLE he swaps it with another -> END he presses it firmly up the pitch
- Expressions: intent
- On-screen text: Changes
- Beats inside the shot at frames: 1, 13, 24 (land a pose, a hit or a prop move on these)

### s4k3: 46 frames -> `v9/art/074/s4k3/f0001.png ... f0046.png`
- Framing: wide; camera: push through the doorway, follow the ball, then tilt up to the board; in shot: gwil
- Action: START Seen through the open dressing-room door onto the pitch, a claret-shirted player, back to camera and named by caption, runs onto a pass in the box -> MIDDLE he drives it into the net -> END on the scoreboard beyond, Gwil flips the claret slot from 0 to 1
- Expressions: Gwil raises one eyebrow
- On-screen text: Mukasa
- Beats inside the shot at frames: 1, 12, 24, 35 (land a pose, a hit or a prop move on these)
- A `net_swish` sound plays about 0.35 s into this shot: show the matching action then.

## Scene 5 (turn) 22.08-27.36 s, location `pitch_cardiff`
Voice-over: "But suddenly it was a contest. Arne Engels scored his first West Ham goal: three-two." (voice starts 22.23 s)
Link from previous scene: The ball from the first goal is carried back to halfway and play restarts at the same end.
What happens: The second goal flips the mood: Moylan's ball arm droops, Parker's magnet climbs.

### s5k1: 46 frames -> `v9/art/074/s5k1/f0001.png ... f0046.png`
- Framing: medium; camera: static, runner crosses frame; in shot: moylan
- Action: START Moylan stands near halfway still imagining the match ball under his arm -> MIDDLE a claret shirt dashes past him -> END his smile fades as he turns to watch
- Expressions: pleased, then uneasy
- On-screen text: (none)
- Beats inside the shot at frames: 1, 12, 24, 35 (land a pose, a hit or a prop move on these)

### s5k2: 34 frames -> `v9/art/074/s5k2/f0001.png ... f0034.png`
- Framing: over-shoulder; camera: over-shoulder, low slide forward; in shot: no characters
- Action: START From behind a claret-shirted player named by caption, the ball runs across an open goalmouth -> MIDDLE he slides in and steers it home -> END the net ripples
- Expressions: back view only
- On-screen text: Engels
- Beats inside the shot at frames: 1, 12, 24 (land a pose, a hit or a prop move on these)

### s5k3: 47 frames -> `v9/art/074/s5k3/f0001.png ... f0047.png`
- Framing: medium; camera: tilt from board to dugout; in shot: gwil, parker
- Action: START Gwil swaps the 1 for a 2 -> MIDDLE Parker below nudges the magnet halfway up the arrow -> END both look at each other, then at the clock
- Expressions: Gwil nervous; Parker daring to hope
- On-screen text: 3-2
- Beats inside the shot at frames: 1, 13, 25, 36 (land a pose, a hit or a prop move on these)
- A `crowd_chant` sound plays about 0.35 s into this shot: show the matching action then.

## Scene 6 (consequence) 27.36-32.16 s, location `pitch_cardiff`
Voice-over: "Then Jarrod Bowen crossed, Max Kilman headed it in, and three-nil had become three-all." (voice starts 27.43 s)
Link from previous scene: From the restart the ball is worked wide to Bowen below the scoreboard.
What happens: Cross, leap, header, and Gwil places the final 3.

### s6k1: 34 frames -> `v9/art/074/s6k1/f0001.png ... f0034.png`
- Framing: wide; camera: crane following the ball; in shot: bowen
- Action: START Bowen shapes up wide of the box -> MIDDLE he whips the cross over the defenders -> END the ball arcs toward the back post as he follows through
- Expressions: concentration
- On-screen text: Bowen
- Beats inside the shot at frames: 1, 12, 24 (land a pose, a hit or a prop move on these)

### s6k2: 46 frames -> `v9/art/074/s6k2/f0001.png ... f0046.png`
- Framing: low-angle; camera: low slow-motion; in shot: kilman
- Action: START Kilman gathers himself at the back post -> MIDDLE he rises above everyone -> END he heads it into the net
- Expressions: fierce, then roaring
- On-screen text: Kilman
- Beats inside the shot at frames: 1, 13, 24, 36 (land a pose, a hit or a prop move on these)
- A `net_swish` sound plays about 0.35 s into this shot: show the matching action then.

### s6k3: 35 frames -> `v9/art/074/s6k3/f0001.png ... f0035.png`
- Framing: medium; camera: pull back to match the opening framing; in shot: gwil, kilman
- Action: START Gwil fumbles for a 3 card -> MIDDLE he drops it into the claret slot -> END Kilman wheels away beneath a board reading three-three, exactly as in scene 1
- Expressions: Gwil astonished; Kilman euphoric
- On-screen text: 3-3
- Beats inside the shot at frames: 1, 13, 24 (land a pose, a hit or a prop move on these)
- A `crowd_roar` sound plays about 0.35 s into this shot: show the matching action then.

## Scene 7 (payoff) 32.16-38.88 s, location `touchline`
Voice-over: "That night, the draw left West Ham eighth, the last play-off place. Parker was unbeaten. Sample size: one game." (voice starts 32.49 s)
Link from previous scene: Under the three-all board, Gwil climbs down carrying his cards to Parker's dugout.
What happens: Parker moves his magnet to eighth and gets his record on one card.

### s7k1: 57 frames -> `v9/art/074/s7k1/f0001.png ... f0057.png`
- Framing: close-up; camera: top-down push in; in shot: parker
- Action: START Parker looks at a hand-drawn ladder of places on the back of the tactics board -> MIDDLE he pushes the claret magnet up to the eighth line -> END it sits just inside a dotted play-off line
- Expressions: relieved
- On-screen text: Eighth
- Beats inside the shot at frames: 1, 12, 24, 35, 47 (land a pose, a hit or a prop move on these)
- A `whistle_full_time` sound plays about 0.35 s into this shot: show the matching action then.

### s7k2: 46 frames -> `v9/art/074/s7k2/f0001.png ... f0046.png`
- Framing: medium; camera: static two-shot; in shot: gwil, parker
- Action: START Gwil holds up a card reading Unbeaten -> MIDDLE Parker stands tall and adjusts his tie -> END Gwil slides a second card beside it showing a single 1 game
- Expressions: Parker proud, then deflated; Gwil deadpan
- On-screen text: Unbeaten: one game
- Beats inside the shot at frames: 1, 13, 24, 36 (land a pose, a hit or a prop move on these)

### s7k3: 58 frames -> `v9/art/074/s7k3/f0001.png ... f0058.png`
- Framing: wide; camera: slow crane up to the score; in shot: parker, gwil
- Action: START Parker tucks the board under his arm as in scene 2 -> MIDDLE he glances up at the 3-3 and blows out his cheeks -> END he walks off under the scoreboard as Gwil takes the cards down
- Expressions: rueful smile
- On-screen text: Welcome
- Beats inside the shot at frames: 1, 13, 24, 36, 48 (land a pose, a hit or a prop move on these)
- A `applause` sound plays about 0.35 s into this shot: show the matching action then.
