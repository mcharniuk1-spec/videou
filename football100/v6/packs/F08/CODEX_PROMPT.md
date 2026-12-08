# CODEX PROMPT: About Football F08 (Haaland, 'Denmark led 2-0. Haaland still won.')

> **OVERRIDE (v6 final): draw NO lettering in any image.** Ignore every 'art_text' / 'Art text' / lettering instruction below: headlines, stats, quotes and subtitles are typeset later by the editor in one fixed type system. Only exception: a small name label on a character (e.g. YAMAL). Speech bubbles and signs stay blank. Keep the middle band y=300..1000 uncluttered for sliding banners. Slot S01a is the textless poster art.


Generate every image below. Output path for each: `codex/v6/F08/<slot>.png` (1080x1920 opaque PNG, no transparency). Also save the poster (slot S01a) a second time as `codex/v6/F08/poster.png`.

## Global style block (apply to every image)
- Original 'sitcom-yellow' cartoon caricatures: round eyes, yellow skin, overbite, flat colours, 3px dark outline. Not any existing cartoon franchise character.
- 1080x1920, opaque PNG, full-bleed: the art fills the whole screen, no frame, no border, no empty bands.
- Safe zones: top 12% (y 0-230) and bottom 20% (y 1536-1920) contain background art only, no lettering and no key action (subtitles live there). All lettering inside x=60..900.
- No real crests, logos, sponsors or flags. No existing cartoon characters. No photographs or real footage.
- NO lettering anywhere in the art: headline, stat, quote and subtitle text are added by the editor in a fixed type system. The only allowed text is a small name label on a character (e.g. KANE). Speech bubbles stay EMPTY. Leave the middle band y=300..1000 reasonably uncluttered because banners slide in there.

## Cast sheet
- **Haaland caricature**: blond hair tied in a bun, strong jaw, red Norway-style shirt number 9, navy shorts, name label HAALAND. Signature prop: a football under his arm. Expressions: calm half-smile (default), raised eyebrow with grin, broad smile with arms wide, proud flex.
- **Hero fan** (original): round face, red beanie, red scarf. Expressions: amazed, jaw dropped, cheering.
- **Reporter** (original): round face, glasses, grey blazer, plain black microphone. Expressions: eager, shocked.
- **Referee** (original): round face, black kit, notebook and pencil. Expression: deadpan.
- **Odegaard caricature**: neat short hair, red shirt, name label ODEGAARD.
- **Danish players**: generic faces, white kit with red trim. Norway players: red shirts, navy shorts.
- Keep the stadium (night, floodlights, red and white crowd) and these looks the same in every image.

## How the editor uses slot b
Slot b (and c) is the SAME composition as slot a: same camera, same characters, same positions. Only the expression, pose or colour grade changes slightly. The editor animates by cross-dissolving a to b, pushing in and colour-morphing, so the match between a and b must be tight. Generate b by editing a, not from scratch.

## Slots

### S01a (scene S01 POSTER, medium, 1.2 s)
- Role: start keyframe (also the poster)
- Output: `codex/v6/F08/S01a.png`
- Lettering: none in the art (see OVERRIDE).
- Prompt: Full-bleed 1080x1920 comic poster, sitcom-yellow caricature, yellow skin, round eyes, overbite, flat colours, 3px dark outline, full-bleed 1080x1920, no frame. Centre: the Haaland caricature (blond hair in a bun, red Norway shirt number 9, name label HAALAND), calm half-smile, holding a football under one arm. Behind him a huge stadium scoreboard reads DEN 2  NOR 0 and is cracking apart in layered panels; the prop that carries the claim is that scoreboard. Left foreground: hero fan (round yellow face, red beanie) with jaw dropped. Speed lines radiate from Haaland, depth from three layered panels (scoreboard far, Haaland mid, fan near), no frame, no generic burst or arrow clipart, no real crests or logos. Headline lettering '2-0 DOWN. HAALAND WON.' in SLAM style (yellow face, orange extrude, dark outline) in the upper third below the top 12% margin, inside x=60..900. Small badge 'NORWAY 3-2' near the lower-left above the bottom 20% margin. Keep top 12% and bottom 20% free of lettering and key action.

### S02a (scene S02 HOOK, extreme-close, 1.2 s)
- Role: start keyframe
- Output: `codex/v6/F08/S02a.png`
- Lettering: none in the art (see OVERRIDE).
- Prompt: Extreme close-up of a stadium scoreboard: big white digits DEN 2 and NOR 0, the zero glowing, a few yellow-skinned Danish fans in white kit with red scarves cheering at the edges, flat colours. Style: sitcom-yellow caricature, yellow skin, round eyes, overbite, flat colours, 3px dark outline, full-bleed 1080x1920, no frame. Keep the top 12% and bottom 20% free of lettering and key action.

### S03a (scene S03 HOOK, wide, 1.23 s)
- Role: start keyframe
- Output: `codex/v6/F08/S03a.png`
- Lettering: none in the art (see OVERRIDE).
- Prompt: Wide shot of a night stadium pitch: tiny cartoon Danish players in white kit celebrating in a huddle at one side; in the centre circle the Haaland caricature (blond hair in a bun, red Norway shirt number 9, navy shorts) stands alone, arms folded, calm half-smile. Style: sitcom-yellow caricature, yellow skin, round eyes, overbite, flat colours, 3px dark outline, full-bleed 1080x1920, no frame. Keep the top 12% and bottom 20% free of lettering and key action.

### S04a (scene S04 PRESENT, close, 2.86 s)
- Role: start keyframe
- Output: `codex/v6/F08/S04a.png`
- Lettering: none in the art (see OVERRIDE).
- Prompt: Close-up of the Haaland caricature looking straight into camera, one finger raised as if making a point, eyebrows level, red Norway shirt number 9, plain bright yellow-to-orange backdrop with soft speed lines. Style: sitcom-yellow caricature, yellow skin, round eyes, overbite, flat colours, 3px dark outline, full-bleed 1080x1920, no frame. Keep the top 12% and bottom 20% free of lettering and key action.

### S04b (scene S04 PRESENT, close, 2.86 s)
- Role: end keyframe: same shot, eyebrow up, grin, backdrop shifted warmer orange
- Output: `codex/v6/F08/S04b.png`
- Lettering: none in the art (see OVERRIDE).
- Prompt: Same composition as S04a: Haaland caricature, finger raised, now one eyebrow raised with a confident grin, backdrop colour graded warmer red-orange. Style: sitcom-yellow caricature, yellow skin, round eyes, overbite, flat colours, 3px dark outline, full-bleed 1080x1920, no frame. Keep the top 12% and bottom 20% free of lettering and key action.

### S05a (scene S05 BACKGROUND, medium, 4.4 s)
- Role: start keyframe
- Output: `codex/v6/F08/S05a.png`
- Lettering: none in the art (see OVERRIDE).
- Prompt: Medium shot: Haaland caricature standing beside a huge stadium record board topped with a pile of sixty-eight footballs; board heading reads NORWAY'S TOP SCORER; hero fan (original character: round yellow face, red beanie, red scarf) looks up amazed. Style: sitcom-yellow caricature, yellow skin, round eyes, overbite, flat colours, 3px dark outline, full-bleed 1080x1920, no frame. Keep the top 12% and bottom 20% free of lettering and key action.

### S05b (scene S05 BACKGROUND, medium, 4.4 s)
- Role: end keyframe: same shot, board lit gold, Haaland flexing, fan's mouth wide open
- Output: `codex/v6/F08/S05b.png`
- Lettering: none in the art (see OVERRIDE).
- Prompt: Same composition as S05a, but the record board is now lit up gold, Haaland shows a proud flex, the fan's mouth is wide open; colour grade warmer gold. Style: sitcom-yellow caricature, yellow skin, round eyes, overbite, flat colours, 3px dark outline, full-bleed 1080x1920, no frame. Keep the top 12% and bottom 20% free of lettering and key action.

### S06a (scene S06 QUOTE_SCENE, close, 3.63 s)
- Role: start keyframe
- Output: `codex/v6/F08/S06a.png`
- Lettering: none in the art (see OVERRIDE).
- Prompt: Close shot: reporter (original character: round yellow face, glasses, grey blazer) holding a plain black microphone toward the Haaland caricature, who smiles broadly in his red number 9 shirt. A white comic speech bubble above Haaland contains exactly: It's great to be Norwegian! Style: sitcom-yellow caricature, yellow skin, round eyes, overbite, flat colours, 3px dark outline, full-bleed 1080x1920, no frame. Keep the top 12% and bottom 20% free of lettering and key action.

### S06b (scene S06 QUOTE_SCENE, close, 3.63 s)
- Role: end keyframe: same shot, arms wide, bigger smile, colour shift
- Output: `codex/v6/F08/S06b.png`
- Lettering: none in the art (see OVERRIDE).
- Prompt: Same composition as S06a, Haaland now with arms spread wide and a bigger smile, same speech bubble with exactly: It's great to be Norwegian! Backdrop colour graded warmer. Style: sitcom-yellow caricature, yellow skin, round eyes, overbite, flat colours, 3px dark outline, full-bleed 1080x1920, no frame. Keep the top 12% and bottom 20% free of lettering and key action.

### S07a (scene S07 STAT_SCENE, wide, 7.25 s)
- Role: start keyframe
- Output: `codex/v6/F08/S07a.png`
- Lettering: none in the art (see OVERRIDE).
- Prompt: Wide stadium shot: scoreboard reads DEN 2 NOR 0 with match clock 14; Danish players in white kit with red trim celebrating; Norway players in red shirts with hands on hips, looking down. Style: sitcom-yellow caricature, yellow skin, round eyes, overbite, flat colours, 3px dark outline, full-bleed 1080x1920, no frame. Keep the top 12% and bottom 20% free of lettering and key action.

### S07b (scene S07 STAT_SCENE, wide, 7.25 s)
- Role: middle keyframe: Haaland pulls one back, scoreboard 2-1
- Output: `codex/v6/F08/S07b.png`
- Lettering: none in the art (see OVERRIDE).
- Prompt: Wide shot of the same stadium: scoreboard now DEN 2 NOR 1; Haaland caricature (red shirt number 9) walking out of the goal net carrying the ball under his arm with a calm smirk; goalkeeper in white kit sitting in the net looking stunned. Style: sitcom-yellow caricature, yellow skin, round eyes, overbite, flat colours, 3px dark outline, full-bleed 1080x1920, no frame. Keep the top 12% and bottom 20% free of lettering and key action.

### S07c (scene S07 STAT_SCENE, wide, 7.25 s)
- Role: end keyframe: the equaliser, scoreboard 2-2
- Output: `codex/v6/F08/S07c.png`
- Lettering: none in the art (see OVERRIDE).
- Prompt: Wide shot of the same stadium: scoreboard now DEN 2 NOR 2 with clock 87; a neat-haired Norway midfielder in red with name label ODEGAARD doing a fist pump; Haaland caricature smiling behind him. Style: sitcom-yellow caricature, yellow skin, round eyes, overbite, flat colours, 3px dark outline, full-bleed 1080x1920, no frame. Keep the top 12% and bottom 20% free of lettering and key action.

### S08a (scene S08 REVEAL, extreme-close, 4.4 s)
- Role: start keyframe
- Output: `codex/v6/F08/S08a.png`
- Lettering: none in the art (see OVERRIDE).
- Prompt: Extreme close-up of a VAR monitor: a magnifying glass over a cartoon arm and hand in a white sleeve touching a ball; the referee's round yellow eyes reflected in the screen. Style: sitcom-yellow caricature, yellow skin, round eyes, overbite, flat colours, 3px dark outline, full-bleed 1080x1920, no frame. Keep the top 12% and bottom 20% free of lettering and key action.

### S08b (scene S08 REVEAL, extreme-close, 4.4 s)
- Role: end keyframe: same monitor, spot glowing, colour morph to green
- Output: `codex/v6/F08/S08b.png`
- Lettering: none in the art (see OVERRIDE).
- Prompt: Same composition as S08a, but the screen now shows a glowing white penalty spot with the ball on it, the referee's reflected eyes pointing down; colour graded green. Style: sitcom-yellow caricature, yellow skin, round eyes, overbite, flat colours, 3px dark outline, full-bleed 1080x1920, no frame. Keep the top 12% and bottom 20% free of lettering and key action.

### S09a (scene S09 REACTION, medium, 4.4 s)
- Role: start keyframe
- Output: `codex/v6/F08/S09a.png`
- Lettering: none in the art (see OVERRIDE).
- Prompt: Medium shot of a red-clad crowd: hero fan (red beanie, scarf) jumping with arms up, the reporter next to him with mouth open and microphone dropped, Haaland caricature blurred in the background. Style: sitcom-yellow caricature, yellow skin, round eyes, overbite, flat colours, 3px dark outline, full-bleed 1080x1920, no frame. Keep the top 12% and bottom 20% free of lettering and key action.

### S09b (scene S09 REACTION, medium, 4.4 s)
- Role: end keyframe: fan holds a foam finger with 25, colour shift
- Output: `codex/v6/F08/S09b.png`
- Lettering: none in the art (see OVERRIDE).
- Prompt: Same composition as S09a, hero fan now holding a big foam hand with the number 25 on it, reporter fainting backwards comically, colour graded warmer. Style: sitcom-yellow caricature, yellow skin, round eyes, overbite, flat colours, 3px dark outline, full-bleed 1080x1920, no frame. Keep the top 12% and bottom 20% free of lettering and key action.

### S10a (scene S10 GAG, insert, 3.46 s)
- Role: start keyframe
- Output: `codex/v6/F08/S10a.png`
- Lettering: none in the art (see OVERRIDE).
- Prompt: Insert gag: Haaland caricature in a plain undershirt pulling his red number 9 shirt over his head in celebration; in the foreground the referee (original, round yellow face, black kit) holds a small notebook with the word BOOK on the cover and a pencil. Style: sitcom-yellow caricature, yellow skin, round eyes, overbite, flat colours, 3px dark outline, full-bleed 1080x1920, no frame. Keep the top 12% and bottom 20% free of lettering and key action.

### S10b (scene S10 GAG, insert, 3.46 s)
- Role: end keyframe: shirt landed on the referee's head, he is still writing
- Output: `codex/v6/F08/S10b.png`
- Lettering: none in the art (see OVERRIDE).
- Prompt: Same composition as S10a, but the red shirt has landed on the referee's head, deadpan face, pencil writing in the notebook, Haaland still grinning with arms up. Style: sitcom-yellow caricature, yellow skin, round eyes, overbite, flat colours, 3px dark outline, full-bleed 1080x1920, no frame. Keep the top 12% and bottom 20% free of lettering and key action.

### S11a (scene S11 BLACK_BEAT, close, 0.55 s)
- Role: start keyframe
- Output: `codex/v6/F08/S11a.png`
- Lettering: none in the art (see OVERRIDE).
- Prompt: Pure black 1080x1920 background, one word centred in large white outlined letters, nothing else. Style: sitcom-yellow caricature, yellow skin, round eyes, overbite, flat colours, 3px dark outline, full-bleed 1080x1920, no frame. Keep the top 12% and bottom 20% free of lettering and key action.

### S12a (scene S12 QUESTION, insert, 3.24 s)
- Role: start keyframe
- Output: `codex/v6/F08/S12a.png`
- Lettering: none in the art (see OVERRIDE).
- Prompt: Full-screen flat bold hot-pink card with a thick dark outline border-free design, one big question in the centre in huge white letters with a dark outline and a yellow offset shadow; no characters. Style: sitcom-yellow caricature, yellow skin, round eyes, overbite, flat colours, 3px dark outline, full-bleed 1080x1920, no frame. Keep the top 12% and bottom 20% free of lettering and key action.

### S13a (scene S13 CTA, wide, 5.38 s)
- Role: start keyframe
- Output: `codex/v6/F08/S13a.png`
- Lettering: none in the art (see OVERRIDE).
- Prompt: Wide shot: Haaland caricature, hero fan and reporter in a red stadium stand pointing at a big plain laptop whose screen shows the text aboutfootball.uk; all three smiling at camera. Style: sitcom-yellow caricature, yellow skin, round eyes, overbite, flat colours, 3px dark outline, full-bleed 1080x1920, no frame. Keep the top 12% and bottom 20% free of lettering and key action.

### S13b (scene S13 CTA, wide, 5.38 s)
- Role: end keyframe: thumbs up, colour shift
- Output: `codex/v6/F08/S13b.png`
- Lettering: none in the art (see OVERRIDE).
- Prompt: Same composition as S13a, all three now giving thumbs up, laptop screen still shows aboutfootball.uk, colour graded warmer gold. Style: sitcom-yellow caricature, yellow skin, round eyes, overbite, flat colours, 3px dark outline, full-bleed 1080x1920, no frame. Keep the top 12% and bottom 20% free of lettering and key action.

## Final checklist
- [ ] 22 PNGs (S01a, S02a, S03a, S04a-b, S05a-b, S06a-b, S07a-c, S08a-b, S09a-b, S10a-b, S11a, S12a, S13a-b) plus poster.png
- [ ] Each is 1080x1920, opaque, full-bleed, no frame
- [ ] Top 12% and bottom 20% free of lettering and key action
- [ ] All lettering inside x=60..900 and spelled exactly as given
- [ ] Speech bubble in S06a and S06b reads exactly: It's great to be Norwegian!
- [ ] b/c slots match slot a composition
- [ ] Haaland, fan, reporter, referee look the same in every image
- [ ] No real crests, logos, sponsors, flags or franchise characters
