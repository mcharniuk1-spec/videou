# CODEX PROMPT: F02 Lamine Yamal (X_yamal), image set

> **OVERRIDE (v6 final): draw NO lettering in any image.** Ignore every 'art_text' / 'Art text' / lettering instruction below: headlines, stats, quotes and subtitles are typeset later by the editor in one fixed type system. Only exception: a small name label on a character (e.g. YAMAL). Speech bubbles and signs stay blank. Keep the middle band y=300..1000 uncluttered for sliding banners. Slot S01a is the textless poster art.


You are the image generator for one Short of the channel About Football. Draw every slot below as an original cartoon re-enactment. Write each file to the path given. 24 images in total.

## 1. Global style block (applies to every image)

- Original sitcom-yellow cartoon caricature style: round white eyes with small pupils, yellow skin, overbite, flat colours with simple cel shading, clean 3px dark outline.
- Opaque PNG, exactly 1080x1920 (9:16), FULL-BLEED: the art fills the whole canvas, no frame, no border, no empty bands, no transparency.
- Every character is a recognisable caricature (hair, kit colour, number, signature prop, name label).
- No real crests, logos, sponsors or brand marks; no existing cartoon franchise characters.
- No gore, no violence.
- Keep the top 12 percent and the bottom 20 percent of the frame free of lettering and of key action (art still fills them).
- Lettering: none in the art (see OVERRIDE).

- Format: opaque PNG, 1080x1920, full-bleed. Safe zones: top 12% (y 0..230) and bottom 20% (y 1536..1920) contain art but no letters and no key action. Key text lives inside x=60..900.
- Lettering: none in the art (see OVERRIDE).
- Quote scenes (S09, S10): draw the speech bubble EMPTY. The editor writes the quote with its own font so the words stay exact.
- No third-party footage or photo likeness: all faces are cartoon caricatures built from hair, kit colour, number, prop and name label.

## 2. Slot a / slot b rule

Slot b is the SAME composition as slot a (same camera, same layout, same background and characters) with a different expression, pose or colour grade. The editor animates by cross-dissolving a to b, pushing in, and colour-morphing, so a and b must register almost pixel-for-pixel. Do not move the camera from a to b. Scenes S01, S08, S11 and S13 have a single slot.

## 3. Cast sheet

| Name | Look | Kit and number | Prop | Label |
|---|---|---|---|---|
| Lamine Yamal | very short black hair, sharp fade, thin sideburn lines, round eyes, overbite | blue-and-garnet vertical stripes, no badge, number 10 | scroll list with glowing '1'; bronze medal with '3' | YAMAL |
| Harry Kane | short light-brown swept hair, square jaw | red and white, number 9 | golden football trophy | KANE |
| Kylian Mbappe | short black hair, wide smile | plain white, number 10 | silver trophy | MBAPPE |
| Pau Cubarsi | tall, short dark hair, calm | blue-and-garnet stripes, number 5 | none | CUBARSI |
| Hero fan (original) | messy brown quiff, big round glasses, round belly | none, yellow-and-black striped scarf | popcorn or printed page | none |
| Reporter (original) | grey blazer, neat side parting | none | plain black microphone, no logo | none |

Expressions to keep consistent: Yamal = smug (raised eyebrow), shocked (wide eyes), deadpan (half-closed), confident (raised chin), celebrating (arms wide). Fan = confused, shocked, hmm. Mbappe and Kane are friendly, never mocked beyond a gentle shrug.

## 4. Image slots

### S01 POSTER (distance medium, 1.2 s, lines [1])

**S01a** (poster (first frame, also the thumbnail))  
Output path: `codex/v6/F02/S01a.png`  
Art text: none (typeset later)
Prompt: Full-bleed 1080x1920 comic poster. Centre: LAMINE YAMAL caricature: very short black hair with a sharp fade, long thin sideburn lines, yellow skin, round eyes, overbite, slim build, blue-and-garnet vertical-striped kit with the number 10 on the chest and the name label YAMAL placed on the back or on a floating name tag where nothing covers it; plain badge-free chest, huge head, smug half-smile with raised eyebrow, holding the glowing scroll list with a giant '1' in one hand while a big bronze medal with a giant '3' hangs on a ribbon around his neck (the one prop carrying the claim: first on the list, third on the podium). Left-bottom: the HERO FAN (original): round-bellied fan with a messy brown quiff, a yellow-and-black striped scarf, big round glasses, no club colours, jaw dropped, popcorn flying. Depth from layered panels: a left panel of a bright list board, a right panel of a three-step podium with tiny Kane and Mbappe caricatures, dynamic speed lines radiating from Yamal. No frame, no generic burst or arrow clipart. Headline lettering 'RANKED 1ST. VOTED 3RD.' in huge outlined SLAM style (yellow face, orange extrude) across two lines, inside x=60..900, located in the middle band (y=300..1450), never covering the YAMAL name label. Small badge 'THE YAMAL GAP' as torn cream paper tag. Keep the top 12 percent and the bottom 20 percent of the frame free of lettering and of key action (art still fills them). Any lettering stays inside x=60..900.

### S02 HOOK (distance close, 1.8 s, lines [1])

**S02a** (start keyframe)  
Output path: `codex/v6/F02/S02a.png`  
Art text: none (typeset later)
Prompt: Tight close-up of LAMINE YAMAL caricature: very short black hair with a sharp fade, long thin sideburn lines, yellow skin, round eyes, overbite, slim build, blue-and-garnet vertical-striped kit with the number 10 on the chest and the name label YAMAL placed on the back or on a floating name tag where nothing covers it; plain badge-free chest, one eyebrow raised, smug small smile. In the foreground his hand holds the scroll list with a glowing '1'. Background: electric blue radial speed lines. Big outlined lettering 'ESPN: NO. 1' placed in the middle band. Keep the top 12 percent and the bottom 20 percent of the frame free of lettering and of key action (art still fills them). Any lettering stays inside x=60..900.

**S02b** (end keyframe: same shot, expression flips to wide-eyed shock, the scroll is replaced by the bronze medal with '3', background colour shifts to warm orange)  
Output path: `codex/v6/F02/S02b.png`  
Art text: none (typeset later)
Prompt: Same composition as S02a. LAMINE YAMAL caricature: very short black hair with a sharp fade, long thin sideburn lines, yellow skin, round eyes, overbite, slim build, blue-and-garnet vertical-striped kit with the number 10 on the chest and the name label YAMAL placed on the back or on a floating name tag where nothing covers it; plain badge-free chest, now wide-eyed and open-mouthed, the bronze medal with a big '3' hangs in the foreground instead of the scroll. Background shifts to hot orange speed lines. Big outlined lettering 'BALLON D'OR: NO. 3' in the middle band. Keep the top 12 percent and the bottom 20 percent of the frame free of lettering and of key action (art still fills them). Any lettering stays inside x=60..900.

### S03 PRESENT (distance wide, 4.25 s, lines [1, 2])

**S03a** (start keyframe)  
Output path: `codex/v6/F02/S03a.png`  
Art text: none (typeset later)
Prompt: Wide shot of an empty gala stage with a dark-blue curtain and a single spotlight. In the middle stands LAMINE YAMAL caricature: very short black hair with a sharp fade, long thin sideburn lines, yellow skin, round eyes, overbite, slim build, blue-and-garnet vertical-striped kit with the number 10 on the chest and the name label YAMAL placed on the back or on a floating name tag where nothing covers it; plain badge-free chest, hands on hips, chest out, scroll list with glowing '1' in his right hand. Small podium with three steps stands at the far right, half in shadow. Props: a scroll-shaped list with a big glowing '1' (stands for the ranking list), and a bronze medal with a big '3' (stands for third place). Keep the top 12 percent and the bottom 20 percent of the frame free of lettering and of key action (art still fills them). Any lettering stays inside x=60..900.

**S03b** (end keyframe: same shot, he glances down at the bronze medal in his other hand, mixed expression)  
Output path: `codex/v6/F02/S03b.png`  
Art text: none (typeset later)
Prompt: Same composition as S03a. LAMINE YAMAL caricature: very short black hair with a sharp fade, long thin sideburn lines, yellow skin, round eyes, overbite, slim build, blue-and-garnet vertical-striped kit with the number 10 on the chest and the name label YAMAL placed on the back or on a floating name tag where nothing covers it; plain badge-free chest, head tilted, one eyebrow up, glancing at a bronze medal with '3' now in his left hand, the scroll with '1' still in the right. Spotlight slightly cooler blue. Keep the top 12 percent and the bottom 20 percent of the frame free of lettering and of key action (art still fills them). Any lettering stays inside x=60..900.

### S04 BACKGROUND (distance medium, 3.63 s, lines [3])

**S04a** (start keyframe (flashback look, warm sepia-yellow tint))  
Output path: `codex/v6/F02/S04a.png`  
Art text: none (typeset later)
Prompt: Flashback look, warm sepia-yellow tint. A small cartoon BOY (a young caricature of Lamine Yamal: short black hair, round eyes, overbite, plain yellow T-shirt) kicks a battered football on a narrow street of low apartment blocks with washing lines, a corner shop, and a tiny goal chalked on a wall. Lettering 'ROCAFONDA, MATARÓ' on a street sign in the middle band. Keep the top 12 percent and the bottom 20 percent of the frame free of lettering and of key action (art still fills them). Any lettering stays inside x=60..900.

**S04b** (end keyframe: same street and framing, colour morphs from sepia to full colour, the boy is now the grown caricature in the number 10 kit)  
Output path: `codex/v6/F02/S04b.png`  
Art text: none (typeset later)
Prompt: Same composition and street as S04a, the tint morphs to full bright colour. The boy is replaced by LAMINE YAMAL caricature: very short black hair with a sharp fade, long thin sideburn lines, yellow skin, round eyes, overbite, slim build, blue-and-garnet vertical-striped kit with the number 10 on the chest and the name label YAMAL placed on the back or on a floating name tag where nothing covers it; plain badge-free chest, same pose kicking the ball, a faint boy-shaped shadow on the wall behind him. Keep the top 12 percent and the bottom 20 percent of the frame free of lettering and of key action (art still fills them). Any lettering stays inside x=60..900.

### S05 REACTION (distance close, 4.01 s, lines [4])

**S05a** (start keyframe)  
Output path: `codex/v6/F02/S05a.png`  
Art text: none (typeset later)
Prompt: Close shot of the HERO FAN (original): round-bellied fan with a messy brown quiff, a yellow-and-black striped scarf, big round glasses, no club colours, scratching his head and squinting at a printed analysis page that he holds up; the page shows a blurry portrait and the single word 'PODIUM-WORTHY?' in the middle band. A thought bubble over his head holds a plain gold cup with an empty gap where a star would be. Purple living-room wall behind. Keep the top 12 percent and the bottom 20 percent of the frame free of lettering and of key action (art still fills them). Any lettering stays inside x=60..900.

**S05b** (end keyframe: same shot, eyebrows up, one thumb half raised, thought bubble cup now shows a small question mark)  
Output path: `codex/v6/F02/S05b.png`  
Art text: none (typeset later)
Prompt: Same composition as S05a. The HERO FAN (original): round-bellied fan with a messy brown quiff, a yellow-and-black striped scarf, big round glasses, no club colours now has raised eyebrows and a half-thumbs-up, mouth in a slanted 'hmm' shape. The page now reads 'BUT...'. The thought-bubble cup shows a small question mark. Keep the top 12 percent and the bottom 20 percent of the frame free of lettering and of key action (art still fills them). Any lettering stays inside x=60..900.

### S06 STAT_SCENE (distance wide, 7.25 s, lines [5, 6])

**S06a** (start keyframe (goals and assists))  
Output path: `codex/v6/F02/S06a.png`  
Art text: none (typeset later)
Prompt: Wide football pitch by day with a giant blank glowing scoreboard behind the goal (screens glow but show NO numbers, the editor adds banners). LAMINE YAMAL caricature: very short black hair with a sharp fade, long thin sideburn lines, yellow skin, round eyes, overbite, slim build, blue-and-garnet vertical-striped kit with the number 10 on the chest and the name label YAMAL placed on the back or on a floating name tag where nothing covers it; plain badge-free chest dribbles a ball at the centre, two small footballs and two small boots floating around him as goal and assist symbols. Keep the top 12 percent and the bottom 20 percent of the frame free of lettering and of key action (art still fills them). Any lettering stays inside x=60..900.

**S06b** (end keyframe: same shot, he celebrates with arms wide, scoreboard lights flash gold)  
Output path: `codex/v6/F02/S06b.png`  
Art text: none (typeset later)
Prompt: Same composition as S06a. LAMINE YAMAL caricature: very short black hair with a sharp fade, long thin sideburn lines, yellow skin, round eyes, overbite, slim build, blue-and-garnet vertical-striped kit with the number 10 on the chest and the name label YAMAL placed on the back or on a floating name tag where nothing covers it; plain badge-free chest celebrates with arms wide and a huge grin, scoreboard glow now gold, confetti pieces in the air. Keep the top 12 percent and the bottom 20 percent of the frame free of lettering and of key action (art still fills them). Any lettering stays inside x=60..900.

**S06c** (start keyframe (Champions League night))  
Output path: `codex/v6/F02/S06c.png`  
Art text: none (typeset later)
Prompt: Wide shot of a stadium at night under bright floodlights. LAMINE YAMAL caricature: very short black hair with a sharp fade, long thin sideburn lines, yellow skin, round eyes, overbite, slim build, blue-and-garnet vertical-striped kit with the number 10 on the chest and the name label YAMAL placed on the back or on a floating name tag where nothing covers it; plain badge-free chest in the foreground holding a ball under his arm, smug. Behind him, a small KYLIAN MBAPPE caricature: short black hair, bright wide smile, yellow skin, plain white kit with number 10 and name label MBAPPE, holding a silver trophy holds a long wooden ruler against a wall chart with blank bars, looking puzzled. No numbers, no logos. Keep the top 12 percent and the bottom 20 percent of the frame free of lettering and of key action (art still fills them). Any lettering stays inside x=60..900.

**S06d** (end keyframe: same shot, Yamal flexes, Mbappe shrugs with a good-natured grin)  
Output path: `codex/v6/F02/S06d.png`  
Art text: none (typeset later)
Prompt: Same composition as S06c. LAMINE YAMAL caricature: very short black hair with a sharp fade, long thin sideburn lines, yellow skin, round eyes, overbite, slim build, blue-and-garnet vertical-striped kit with the number 10 on the chest and the name label YAMAL placed on the back or on a floating name tag where nothing covers it; plain badge-free chest flexes one arm proudly; the small Mbappe caricature shrugs with a good-natured grin and drops the ruler. Floodlight colour shifts to warmer yellow. Keep the top 12 percent and the bottom 20 percent of the frame free of lettering and of key action (art still fills them). Any lettering stays inside x=60..900.

### S07 REVEAL (distance medium, 4.0 s, lines [7])

**S07a** (start keyframe)  
Output path: `codex/v6/F02/S07a.png`  
Art text: none (typeset later)
Prompt: Medium shot of a gala podium with three steps under red spotlights and a dark curtain. Step 1 (centre, highest): HARRY KANE caricature: short light-brown swept hair, strong square jaw, yellow skin, red-and-white kit with number 9 and name label KANE, holding a golden football trophy, proud, trophy raised. Step 2 (left): KYLIAN MBAPPE caricature: short black hair, bright wide smile, yellow skin, plain white kit with number 10 and name label MBAPPE, holding a silver trophy. Step 3 (right, lowest): LAMINE YAMAL caricature: very short black hair with a sharp fade, long thin sideburn lines, yellow skin, round eyes, overbite, slim build, blue-and-garnet vertical-striped kit with the number 10 on the chest and the name label YAMAL placed on the back or on a floating name tag where nothing covers it; plain badge-free chest, holding a bronze medal with '3' and with the scroll list '1' tucked under his arm, a polite fixed smile. Layered curtain panels give depth. Keep the top 12 percent and the bottom 20 percent of the frame free of lettering and of key action (art still fills them). Any lettering stays inside x=60..900.

**S07b** (end keyframe: same shot, Yamal deadpan, the scroll slips from his arm, spotlight turns gold)  
Output path: `codex/v6/F02/S07b.png`  
Art text: none (typeset later)
Prompt: Same composition as S07a. LAMINE YAMAL caricature: very short black hair with a sharp fade, long thin sideburn lines, yellow skin, round eyes, overbite, slim build, blue-and-garnet vertical-striped kit with the number 10 on the chest and the name label YAMAL placed on the back or on a floating name tag where nothing covers it; plain badge-free chest on step 3 now deadpan with half-closed eyes, the scroll with '1' slipping out from under his arm. Spotlights turn gold. A small sign on the podium front reads 'RANKED 1ST. VOTED 3RD.' Keep the top 12 percent and the bottom 20 percent of the frame free of lettering and of key action (art still fills them). Any lettering stays inside x=60..900.

### S08 BLACK_BEAT (distance insert, 0.4 s, lines [7])

**S08a** (black beat)  
Output path: `codex/v6/F02/S08a.png`  
Art text: none (typeset later)
Prompt: Pure black full-frame background. One huge white outlined word 'SERIOUSLY?' centred horizontally and vertically within x=60..900, impact-style lettering with a slight tilt. Nothing else. Keep the top 12 percent and the bottom 20 percent of the frame free of lettering and of key action (art still fills them). Any lettering stays inside x=60..900.

### S09 QUOTE_SCENE (distance close, 4.01 s, lines [8])

**S09a** (start keyframe (first half of the quote appears in the bubble))  
Output path: `codex/v6/F02/S09a.png`  
Art text: none (typeset later)
Prompt: Close shot of a TV interview set with a blue backdrop. LAMINE YAMAL caricature: very short black hair with a sharp fade, long thin sideburn lines, yellow skin, round eyes, overbite, slim build, blue-and-garnet vertical-striped kit with the number 10 on the chest and the name label YAMAL placed on the back or on a floating name tag where nothing covers it; plain badge-free chest sits relaxed, leaning forward, talking. The REPORTER (original): grey blazer, neat side parting, holds a plain black microphone with no logo holds the plain microphone in from the right edge. Draw an EMPTY cream speech bubble (rounded, thin outline, tail pointing at Yamal's mouth) in the upper middle of the frame, x=100..880, y=300..760, with NO text inside; the editor adds the words. Small lettering 'SEPTEMBER' on a corner sticker. Keep the top 12 percent and the bottom 20 percent of the frame free of lettering and of key action (art still fills them). Any lettering stays inside x=60..900.

**S09b** (end keyframe: same shot, he leans back, confident smile, bubble still empty)  
Output path: `codex/v6/F02/S09b.png`  
Art text: none (typeset later)
Prompt: Same composition as S09a. LAMINE YAMAL caricature: very short black hair with a sharp fade, long thin sideburn lines, yellow skin, round eyes, overbite, slim build, blue-and-garnet vertical-striped kit with the number 10 on the chest and the name label YAMAL placed on the back or on a floating name tag where nothing covers it; plain badge-free chest leans back with a confident smile and a raised chin. Draw an EMPTY cream speech bubble (rounded, thin outline, tail pointing at Yamal's mouth) in the upper middle of the frame, x=100..880, y=300..760, with NO text inside; the editor adds the words. Keep the top 12 percent and the bottom 20 percent of the frame free of lettering and of key action (art still fills them). Any lettering stays inside x=60..900.

### S10 QUOTE_SCENE (distance medium, 4.4 s, lines [9])

**S10a** (start keyframe (first half of the quote appears in the bubble))  
Output path: `codex/v6/F02/S10a.png`  
Art text: none (typeset later)
Prompt: Medium shot of a gala stage with red curtain. LAMINE YAMAL caricature: very short black hair with a sharp fade, long thin sideburn lines, yellow skin, round eyes, overbite, slim build, blue-and-garnet vertical-striped kit with the number 10 on the chest and the name label YAMAL placed on the back or on a floating name tag where nothing covers it; plain badge-free chest at a plain lectern holds a small gold trophy with wings (generic, no logo). In the front row, PAU CUBARSI caricature: tall, short dark hair, calm face, blue-and-garnet striped kit number 5, name label CUBARSI sits smiling. Draw an EMPTY cream speech bubble (rounded, thin outline, tail pointing at Yamal's mouth) in the upper middle of the frame, x=100..880, y=300..760, with NO text inside; the editor adds the words. Lettering 'LONDON, 26 OCTOBER' on a stage banner in the middle band. Keep the top 12 percent and the bottom 20 percent of the frame free of lettering and of key action (art still fills them). Any lettering stays inside x=60..900.

**S10b** (end keyframe: same shot, Yamal gestures with an open hand toward the front row, Cubarsi looks surprised and pleased)  
Output path: `codex/v6/F02/S10b.png`  
Art text: none (typeset later)
Prompt: Same composition as S10a. LAMINE YAMAL caricature: very short black hair with a sharp fade, long thin sideburn lines, yellow skin, round eyes, overbite, slim build, blue-and-garnet vertical-striped kit with the number 10 on the chest and the name label YAMAL placed on the back or on a floating name tag where nothing covers it; plain badge-free chest gestures with an open hand toward the front row; PAU CUBARSI caricature: tall, short dark hair, calm face, blue-and-garnet striped kit number 5, name label CUBARSI looks surprised and pleased, a hand on his chest. Draw an EMPTY cream speech bubble (rounded, thin outline, tail pointing at Yamal's mouth) in the upper middle of the frame, x=100..880, y=300..760, with NO text inside; the editor adds the words. Keep the top 12 percent and the bottom 20 percent of the frame free of lettering and of key action (art still fills them). Any lettering stays inside x=60..900.

### S11 GAG (distance extreme-close, 1.0 s, lines [10])

**S11a** (one-second visual pun)  
Output path: `codex/v6/F02/S11a.png`  
Art text: none (typeset later)
Prompt: Extreme close-up gag: the bronze third-step of a podium with a huge cartoon foam finger sticker reading '1' slapped on it, a bronze medal '3' dangling beside it, and the hand of LAMINE YAMAL caricature: very short black hair with a sharp fade, long thin sideburn lines, yellow skin, round eyes, overbite, slim build, blue-and-garnet vertical-striped kit with the number 10 on the chest and the name label YAMAL placed on the back or on a floating name tag where nothing covers it; plain badge-free chest (yellow, five fingers, blue-and-garnet cuff) peeling a corner of the sticker. Lettering 'NO. 1 ON A LIST' on a tag in the middle band. Keep the top 12 percent and the bottom 20 percent of the frame free of lettering and of key action (art still fills them). Any lettering stays inside x=60..900.

### S12 QUESTION (distance insert, 3.78 s, lines [10])

**S12a** (start keyframe)  
Output path: `codex/v6/F02/S12a.png`  
Art text: none (typeset later)
Prompt: Full-screen flat bold RED card (#D6461C) with subtle halftone dots. Huge white outlined impact lettering 'ESPN OR THE VOTERS?' stacked on three lines, centred inside x=60..900. Nothing else. Keep the top 12 percent and the bottom 20 percent of the frame free of lettering and of key action (art still fills them). Any lettering stays inside x=60..900.

**S12b** (end keyframe: same layout, colour morphs to electric blue, new question)  
Output path: `codex/v6/F02/S12b.png`  
Art text: none (typeset later)
Prompt: Same layout as S12a on a full-screen flat bold BLUE card (#227AD6) with halftone dots. Huge white outlined lettering 'WHO GOT YAMAL RIGHT?' stacked on three lines, centred inside x=60..900. Nothing else. Keep the top 12 percent and the bottom 20 percent of the frame free of lettering and of key action (art still fills them). Any lettering stays inside x=60..900.

### S13 CTA (distance wide, 3.08 s, lines [11])

**S13a** (end card)  
Output path: `codex/v6/F02/S13a.png`  
Art text: none (typeset later)
Prompt: Wide living-room shot. The HERO FAN (original): round-bellied fan with a messy brown quiff, a yellow-and-black striped scarf, big round glasses, no club colours sits on a sofa holding up a phone that shows a plain website page with a header, the REPORTER (original): grey blazer, neat side parting, holds a plain black microphone with no logo leans over his shoulder pointing at the screen, both grinning. A plain scarf and a ball on the floor. Lettering 'ABOUTFOOTBALL.UK' on the phone screen in the middle band. Keep the top 12 percent and the bottom 20 percent of the frame free of lettering and of key action (art still fills them). Any lettering stays inside x=60..900.

## 5. Final checklist

- [ ] 24 files named exactly S01a, S02a, S02b, S03a, S03b, S04a, S04b, S05a, S05b, S06a, S06b, S06c, S06d, S07a, S07b, S08a, S09a, S09b, S10a, S10b, S11a, S12a, S12b, S13a (.png) in codex/v6/F02/
- [ ] Each file is opaque PNG, exactly 1080x1920, full-bleed, no frame, no empty bands
- [ ] No lettering and no key action in the top 12% or bottom 20%; all lettering inside x=60..900
- [ ] Every art_text spelled exactly as listed; no other text anywhere
- [ ] Slot b registers with slot a (same camera and layout)
- [ ] Speech bubbles in S09 and S10 are empty
- [ ] Same characters, kit colours and numbers in every image; name labels not covered
- [ ] No real crests, logos, sponsors, brand marks or franchise characters
- [ ] Poster S01a: caricature in the centre, scroll '1' plus bronze medal '3' as the claim, fan reacting, layered panels, speed lines, headline readable in one second
