# CODEX_PROMPT: F05 Nico Paz (images for About Football Short)

> **OVERRIDE (v6 final): draw NO lettering in any image.** Ignore every 'art_text' / 'Art text' / lettering instruction below: headlines, stats, quotes and subtitles are typeset later by the editor in one fixed type system. Only exception: a small name label on a character (e.g. YAMAL). Speech bubbles and signs stay blank. Keep the middle band y=300..1000 uncluttered for sliding banners. Slot S01a is the textless poster art.


You draw 24 images for one Short. Follow every rule. Output: opaque PNG, 1080x1920, to `codex/v6/F05/<slot>.png`.

## Global style block (applies to every image)
- Original sitcom-yellow caricatures: round eyes, yellow skin, overbite, flat colours, 3px dark outline. Not any existing cartoon franchise or character.
- 1080x1920 opaque PNG, FULL-BLEED: art fills the whole screen. No frame, no border, no empty bands.
- Safe zones: keep the top 12% and bottom 20% free of lettering and key action (subtitles go there). Any lettering you draw stays inside x=60..900.
- No real crests, logos, sponsors or brand marks. Plain kits only.
- Draw only the lettering listed as `art_text`. The editor adds banners, quote cards and subtitles later. Where a prompt says leave an empty area, leave it empty.
- Characters and places stay the same across scenes.
- Slot b (and c) is the SAME composition as slot a with a different expression, pose or colour grade. The editor animates by cross-dissolving a to b (to c), pushing in and colour-morphing, so do not move the camera or the layout across the slots of one scene.

## Cast sheet
- NICO PAZ (name label PAZ): 22, dark brown tousled wavy hair swept to one side, light stubble, plain royal-blue football kit with no badge, no sponsor, no number; oversized cardboard price tag on a string round his wrist
- FABREGAS (name label FABREGAS): Como coach, short dark hair, five-o'clock stubble, plain navy zip tracksuit top, big laugh, clipboard under arm
- MOURINHO (name label MOURINHO): Madrid coach, short silver-white hair, grey stubble, dark navy overcoat, white shirt, slim dark tie, one eyebrow raised
- MADRID SHOPKEEPER (original character): round glasses, tidy moustache, plain white apron, no crest
- COMO SHOPKEEPER (original character): bald, bushy eyebrows, plain blue apron, no crest
- HERO FAN (original character): blue beanie, long blue-and-white scarf, round glasses, huge eyes
- REPORTER (original character): beige trench coat, plain grey microphone, notepad
- BELLINGHAM (name label BELLINGHAM): short dark hair, plain white football kit, no crest, no sponsor, arms folded, confident smirk
- Expressions to use: neutral, smug, wide-eyed, sheepish, laughing, sweating, gasping.
- Kit colours: Como side royal blue; Madrid side plain white; Paz has no number on screen.

## Poster (first frame)
Slot S01a is the poster. Headline text "€80M TO GET HIM BACK" and badge "BUY-BACK OPTION" are added by the editor; draw only the €80M on the price tag.

## Image slots

### Scene S01 (POSTER, close, 1.2 s, motion push-in)
- **S01a** (start keyframe: the poster (first frame, same as poster.scene_prompt)) -> `codex/v6/F05/S01a.png`
  - Prompt: Sitcom-yellow caricature art, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 full-bleed, no frame, no logos. Comic poster. Centre: giant caricature of Nico Paz (dark brown tousled wavy hair swept to one side, light stubble, plain royal-blue kit, name label PAZ) smirking sideways, head and shoulders filling the middle. One prop carries the claim: an oversized cardboard price tag on a string round his wrist reading €80M in thick marker. Layered panels for depth: behind-left the white-apron Madrid shopkeeper pulling on a rope tied to the tag, behind-right the blue-beanie hero fan clutching Paz's arm in alarm. Sitcom-yellow field, halftone shadows, radial speed lines from the tag. No frame, no generic burst, no arrow clipart, no logos.
  - Lettering to draw: €80M

### Scene S02 (HOOK, wide, 3.58 s, motion whip)
- **S02a** (start keyframe) -> `codex/v6/F05/S02a.png`
  - Prompt: Sitcom-yellow caricature art, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 full-bleed, no frame, no logos. Wide shot of a small shop front with a white awning. Nico Paz walks out of the door pulling a small suitcase, smiling; the white-apron Madrid shopkeeper waves a hankie from the doorway. Price tag on Paz's wrist is turned away. Cast: NICO PAZ (name label PAZ): 22, dark brown tousled wavy hair swept to one side, light stubble, plain royal-blue football kit with no badge, no sponsor, no number; oversized cardboard price tag on a string round his wrist; MADRID SHOPKEEPER (original character): round glasses, tidy moustache, plain white apron, no crest. Keep top 12% and bottom 20% free of lettering and key action; any text only inside x=60..900.
  - Lettering to draw: none
- **S02b** (end keyframe: same shot, tag flipped to show the price, shopkeeper's jaw dropped, suitcase tilted) -> `codex/v6/F05/S02b.png`
  - Prompt: Sitcom-yellow caricature art, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 full-bleed, no frame, no logos. Same wide shop-front composition as S02a. The price tag on Paz's wrist now faces the camera reading €80M; the shopkeeper's eyes pop and jaw drops; Paz glances back smugly. Cast: NICO PAZ (name label PAZ): 22, dark brown tousled wavy hair swept to one side, light stubble, plain royal-blue football kit with no badge, no sponsor, no number; oversized cardboard price tag on a string round his wrist; MADRID SHOPKEEPER (original character): round glasses, tidy moustache, plain white apron, no crest. Keep top 12% and bottom 20% free of lettering and key action; any text only inside x=60..900.
  - Lettering to draw: €80M

### Scene S03 (BACKGROUND, medium, 5.72 s, motion colour-morph)
- **S03a** (start keyframe (present, full colour)) -> `codex/v6/F05/S03a.png`
  - Prompt: Sitcom-yellow caricature art, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 full-bleed, no frame, no logos. Medium shot at an old academy gate. Adult Paz in royal blue holds a suitcase with a sticker FOR NOW; Fabregas stands at right with a firm hand on Paz's shoulder, grinning. Cast: NICO PAZ (name label PAZ): 22, dark brown tousled wavy hair swept to one side, light stubble, plain royal-blue football kit with no badge, no sponsor, no number; oversized cardboard price tag on a string round his wrist; FABREGAS (name label FABREGAS): Como coach, short dark hair, five-o'clock stubble, plain navy zip tracksuit top, big laugh, clipboard under arm. Keep top 12% and bottom 20% free of lettering and key action; any text only inside x=60..900.
  - Lettering to draw: FOR NOW
- **S03b** (mid keyframe: same gate, colour-morph to sepia flashback) -> `codex/v6/F05/S03b.png`
  - Prompt: Sitcom-yellow caricature art, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 full-bleed, no frame, no logos. Same gate, same medium framing as S03a, sepia flashback tone. Young Paz in a plain white academy kit holds a football, grinning; small caption EARLIER at top of the gate sign area. Fabregas is absent. Cast: NICO PAZ (name label PAZ): 22, dark brown tousled wavy hair swept to one side, light stubble, plain royal-blue football kit with no badge, no sponsor, no number; oversized cardboard price tag on a string round his wrist. Keep top 12% and bottom 20% free of lettering and key action; any text only inside x=60..900.
  - Lettering to draw: EARLIER
- **S03c** (end keyframe: same gate, sepia fading back to yellow) -> `codex/v6/F05/S03c.png`
  - Prompt: Sitcom-yellow caricature art, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 full-bleed, no frame, no logos. Same gate, same medium framing. Young-adult Paz waves goodbye with his suitcase, the gate sign now reads 2024; colours returning from sepia to sitcom yellow. Cast: NICO PAZ (name label PAZ): 22, dark brown tousled wavy hair swept to one side, light stubble, plain royal-blue football kit with no badge, no sponsor, no number; oversized cardboard price tag on a string round his wrist. Keep top 12% and bottom 20% free of lettering and key action; any text only inside x=60..900.
  - Lettering to draw: 2024

### Scene S04 (STAT_SCENE, close, 3.24 s, motion parallax)
- **S04a** (start keyframe) -> `codex/v6/F05/S04a.png`
  - Prompt: Sitcom-yellow caricature art, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 full-bleed, no frame, no logos. Close two-shot in the foreground: the reporter points a plain microphone while the hero fan holds a newspaper showing a plain royal-blue shirt on a hanger; both gasp. A pitch with a tiny Paz in blue is blurred behind them. Cast: REPORTER (original character): beige trench coat, plain grey microphone, notepad; HERO FAN (original character): blue beanie, long blue-and-white scarf, round glasses, huge eyes. Keep top 12% and bottom 20% free of lettering and key action; any text only inside x=60..900.
  - Lettering to draw: none
- **S04b** (mid keyframe: same two-shot, behind them Paz scores) -> `codex/v6/F05/S04b.png`
  - Prompt: Sitcom-yellow caricature art, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 full-bleed, no frame, no logos. Same close two-shot. The fan now cheers; behind them on the pitch Paz in royal blue has just scored, six balls piled in the net; a small scoreboard shows 6. Cast: REPORTER (original character): beige trench coat, plain grey microphone, notepad; HERO FAN (original character): blue beanie, long blue-and-white scarf, round glasses, huge eyes; NICO PAZ (name label PAZ): 22, dark brown tousled wavy hair swept to one side, light stubble, plain royal-blue football kit with no badge, no sponsor, no number; oversized cardboard price tag on a string round his wrist. Keep top 12% and bottom 20% free of lettering and key action; any text only inside x=60..900.
  - Lettering to draw: 6
- **S04c** (end keyframe: same two-shot, assists) -> `codex/v6/F05/S04c.png`
  - Prompt: Sitcom-yellow caricature art, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 full-bleed, no frame, no logos. Same close two-shot. The reporter scribbles; behind them Paz passes, with eight small balls flying in a neat line towards a team-mate; the scoreboard now shows 8. Cast: REPORTER (original character): beige trench coat, plain grey microphone, notepad; HERO FAN (original character): blue beanie, long blue-and-white scarf, round glasses, huge eyes; NICO PAZ (name label PAZ): 22, dark brown tousled wavy hair swept to one side, light stubble, plain royal-blue football kit with no badge, no sponsor, no number; oversized cardboard price tag on a string round his wrist. Keep top 12% and bottom 20% free of lettering and key action; any text only inside x=60..900.
  - Lettering to draw: 8

### Scene S05 (REVEAL, insert, 4.78 s, motion push-in)
- **S05a** (start keyframe) -> `codex/v6/F05/S05a.png`
  - Prompt: Sitcom-yellow caricature art, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 full-bleed, no frame, no logos. Insert shot across a shop counter. The blue-apron Como shopkeeper slides a heavy sack marked €60M across the counter; Paz sits on the counter swinging his legs; the white-apron Madrid shopkeeper grumbles at the right edge. Cast: NICO PAZ (name label PAZ): 22, dark brown tousled wavy hair swept to one side, light stubble, plain royal-blue football kit with no badge, no sponsor, no number; oversized cardboard price tag on a string round his wrist; COMO SHOPKEEPER (original character): bald, bushy eyebrows, plain blue apron, no crest; MADRID SHOPKEEPER (original character): round glasses, tidy moustache, plain white apron, no crest. Keep top 12% and bottom 20% free of lettering and key action; any text only inside x=60..900.
  - Lettering to draw: €60M
- **S05b** (end keyframe: same counter, Madrid shopkeeper tucks the ticket) -> `codex/v6/F05/S05b.png`
  - Prompt: Sitcom-yellow caricature art, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 full-bleed, no frame, no logos. Same counter composition. The Como shopkeeper hugs Paz possessively; the Madrid shopkeeper smirks and tucks a glowing ticket reading €80M behind his ear. Cast: NICO PAZ (name label PAZ): 22, dark brown tousled wavy hair swept to one side, light stubble, plain royal-blue football kit with no badge, no sponsor, no number; oversized cardboard price tag on a string round his wrist; COMO SHOPKEEPER (original character): bald, bushy eyebrows, plain blue apron, no crest; MADRID SHOPKEEPER (original character): round glasses, tidy moustache, plain white apron, no crest. Keep top 12% and bottom 20% free of lettering and key action; any text only inside x=60..900.
  - Lettering to draw: €80M

### Scene S06 (GAG, extreme-close, 2.86 s, motion shake)
- **S06a** (start keyframe) -> `codex/v6/F05/S06a.png`
  - Prompt: Sitcom-yellow caricature art, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 full-bleed, no frame, no logos. Extreme close-up of the white-apron Madrid shopkeeper's face and hands plucking petals from a daisy; a tiny price tag €80M is tied to the stem; hopeful look. Visual pun for being undecided. Cast: MADRID SHOPKEEPER (original character): round glasses, tidy moustache, plain white apron, no crest. Keep top 12% and bottom 20% free of lettering and key action; any text only inside x=60..900.
  - Lettering to draw: YES... NO...
- **S06b** (end keyframe: one petal left, sweating) -> `codex/v6/F05/S06b.png`
  - Prompt: Sitcom-yellow caricature art, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 full-bleed, no frame, no logos. Same extreme close-up. Only one petal is left, eyes huge, a sweat drop on the forehead, the stem tag still €80M. Cast: MADRID SHOPKEEPER (original character): round glasses, tidy moustache, plain white apron, no crest. Keep top 12% and bottom 20% free of lettering and key action; any text only inside x=60..900.
  - Lettering to draw: ?

### Scene S07 (QUESTION, insert, 6.08 s, motion push-in)
- **S07a** (single full-screen question card) -> `codex/v6/F05/S07a.png`
  - Prompt: Sitcom-yellow caricature art, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 full-bleed, no frame, no logos. Full-screen flat bold blue card with a torn yellow paper strip behind giant block lettering reading WHOSE PLAYER IS HE? in cream with a thick black outline and an offset shadow. Nothing else. Lettering inside x=60..900 and from 12% to 80% of the height.
  - Lettering to draw: WHOSE PLAYER IS HE?

### Scene S08 (BLACK_BEAT, extreme-close, 0.4 s, motion shake)
- **S08a** (single black beat (held 0.4 s)) -> `codex/v6/F05/S08a.png`
  - Prompt: Pure black 1080x1920 screen with one word, SOON?, in white heavy block lettering centred, thick outline. Nothing else.
  - Lettering to draw: SOON?

### Scene S09 (QUOTE_SCENE, medium, 3.24 s, motion push-in)
- **S09a** (start keyframe) -> `codex/v6/F05/S09a.png`
  - Prompt: Sitcom-yellow caricature art, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 full-bleed, no frame, no logos. Medium shot at a press-conference table with plain microphones and a plain dark backdrop. Mourinho leans back, lips pressed, one eyebrow raised. Leave an empty clear area at the lower middle for the quote card that the editor adds. No lettering in the art. Cast: MOURINHO (name label MOURINHO): Madrid coach, short silver-white hair, grey stubble, dark navy overcoat, white shirt, slim dark tie, one eyebrow raised. Keep top 12% and bottom 20% free of lettering and key action; any text only inside x=60..900.
  - Lettering to draw: none
- **S09b** (end keyframe: same shot, arms crossed, tiny smirk) -> `codex/v6/F05/S09b.png`
  - Prompt: Sitcom-yellow caricature art, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 full-bleed, no frame, no logos. Same press-conference composition. Mourinho now has his arms crossed with a tiny smirk. Same empty area for the quote card. No lettering. Cast: MOURINHO (name label MOURINHO): Madrid coach, short silver-white hair, grey stubble, dark navy overcoat, white shirt, slim dark tie, one eyebrow raised. Keep top 12% and bottom 20% free of lettering and key action; any text only inside x=60..900.
  - Lettering to draw: none

### Scene S10 (QUOTE_SCENE, close, 3.24 s, motion pull-out)
- **S10a** (start keyframe) -> `codex/v6/F05/S10a.png`
  - Prompt: Sitcom-yellow caricature art, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 full-bleed, no frame, no logos. Close shot of Fabregas laughing, one palm raised in a calm 'relax' gesture, plain blue club wall behind him. Leave an empty clear area at the lower middle for the quote card that the editor adds. No lettering. Cast: FABREGAS (name label FABREGAS): Como coach, short dark hair, five-o'clock stubble, plain navy zip tracksuit top, big laugh, clipboard under arm. Keep top 12% and bottom 20% free of lettering and key action; any text only inside x=60..900.
  - Lettering to draw: none
- **S10b** (end keyframe: same shot, big grin, thumb over shoulder) -> `codex/v6/F05/S10b.png`
  - Prompt: Sitcom-yellow caricature art, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 full-bleed, no frame, no logos. Same close composition. Fabregas grins widely and points a thumb over his shoulder. Same empty area for the quote card. No lettering. Cast: FABREGAS (name label FABREGAS): Como coach, short dark hair, five-o'clock stubble, plain navy zip tracksuit top, big laugh, clipboard under arm. Keep top 12% and bottom 20% free of lettering and key action; any text only inside x=60..900.
  - Lettering to draw: none

### Scene S11 (REACTION, wide, 6.48 s, motion pan)
- **S11a** (start keyframe) -> `codex/v6/F05/S11a.png`
  - Prompt: Sitcom-yellow caricature art, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 full-bleed, no frame, no logos. Wide shot at a stadium tunnel mouth. Paz stands in the middle looking sheepish with a FOR NOW sticker on his shirt; Fabregas tugs his left sleeve, Bellingham stands at the right with folded arms. Cast: NICO PAZ (name label PAZ): 22, dark brown tousled wavy hair swept to one side, light stubble, plain royal-blue football kit with no badge, no sponsor, no number; oversized cardboard price tag on a string round his wrist; FABREGAS (name label FABREGAS): Como coach, short dark hair, five-o'clock stubble, plain navy zip tracksuit top, big laugh, clipboard under arm; BELLINGHAM (name label BELLINGHAM): short dark hair, plain white football kit, no crest, no sponsor, arms folded, confident smirk. Keep top 12% and bottom 20% free of lettering and key action; any text only inside x=60..900.
  - Lettering to draw: FOR NOW
- **S11b** (mid keyframe: same tunnel, both stare) -> `codex/v6/F05/S11b.png`
  - Prompt: Sitcom-yellow caricature art, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 full-bleed, no frame, no logos. Same wide tunnel composition. Fabregas and Bellingham both stare at Paz; Paz sweats and looks from one to the other. Cast: NICO PAZ (name label PAZ): 22, dark brown tousled wavy hair swept to one side, light stubble, plain royal-blue football kit with no badge, no sponsor, no number; oversized cardboard price tag on a string round his wrist; FABREGAS (name label FABREGAS): Como coach, short dark hair, five-o'clock stubble, plain navy zip tracksuit top, big laugh, clipboard under arm; BELLINGHAM (name label BELLINGHAM): short dark hair, plain white football kit, no crest, no sponsor, arms folded, confident smirk. Keep top 12% and bottom 20% free of lettering and key action; any text only inside x=60..900.
  - Lettering to draw: none
- **S11c** (end keyframe: same tunnel, fan and reporter react) -> `codex/v6/F05/S11c.png`
  - Prompt: Sitcom-yellow caricature art, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 full-bleed, no frame, no logos. Same wide tunnel composition. Paz shrugs with open palms; in the foreground corner the hero fan gasps and the reporter scribbles furiously. Cast: NICO PAZ (name label PAZ): 22, dark brown tousled wavy hair swept to one side, light stubble, plain royal-blue football kit with no badge, no sponsor, no number; oversized cardboard price tag on a string round his wrist; FABREGAS (name label FABREGAS): Como coach, short dark hair, five-o'clock stubble, plain navy zip tracksuit top, big laugh, clipboard under arm; BELLINGHAM (name label BELLINGHAM): short dark hair, plain white football kit, no crest, no sponsor, arms folded, confident smirk; HERO FAN (original character): blue beanie, long blue-and-white scarf, round glasses, huge eyes; REPORTER (original character): beige trench coat, plain grey microphone, notepad. Keep top 12% and bottom 20% free of lettering and key action; any text only inside x=60..900.
  - Lettering to draw: none

### Scene S12 (CTA, medium, 3.24 s, motion push-in)
- **S12a** (start keyframe) -> `codex/v6/F05/S12a.png`
  - Prompt: Sitcom-yellow caricature art, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 full-bleed, no frame, no logos. Medium shot. The hero fan and the reporter wave at the camera in front of a plain yellow wall, holding up a big blank cardboard sign. Cast: HERO FAN (original character): blue beanie, long blue-and-white scarf, round glasses, huge eyes; REPORTER (original character): beige trench coat, plain grey microphone, notepad. Keep top 12% and bottom 20% free of lettering and key action; any text only inside x=60..900.
  - Lettering to draw: none
- **S12b** (end keyframe: same shot, sign flipped to show the site) -> `codex/v6/F05/S12b.png`
  - Prompt: Sitcom-yellow caricature art, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 full-bleed, no frame, no logos. Same composition. The sign now reads ABOUTFOOTBALL.UK in thick marker, both of them grinning and pointing at it. Cast: HERO FAN (original character): blue beanie, long blue-and-white scarf, round glasses, huge eyes; REPORTER (original character): beige trench coat, plain grey microphone, notepad. Keep top 12% and bottom 20% free of lettering and key action; any text only inside x=60..900.
  - Lettering to draw: ABOUTFOOTBALL.UK

## Final checklist
- [ ] 24 PNGs, names S01a, S02a-b, S03a-c, S04a-c, S05a-b, S06a-b, S07a, S08a, S09a-b, S10a-b, S11a-c, S12a-b
- [ ] 1080x1920, opaque, full-bleed, no frame
- [ ] Top 12% and bottom 20% have no lettering or key action; lettering inside x=60..900
- [ ] Same characters, kit colours and props in every scene; name labels not covered
- [ ] Slots b/c match slot a's composition
- [ ] No real crests, logos, sponsors or franchise characters
- [ ] Only the listed art_text is drawn, spelled exactly
- [ ] Quote scenes (S09, S10) have an empty lower-middle area and no lettering
- [ ] Nothing sensitive: no health, family, politics, religion, crime or violence imagery
