# CODEX PROMPT: F09 Rodri (v6)

> **OVERRIDE (v6 final): draw NO lettering in any image.** Ignore every 'art_text' / 'Art text' / lettering instruction below: headlines, stats, quotes and subtitles are typeset later by the editor in one fixed type system. Only exception: a small name label on a character (e.g. YAMAL). Speech bubbles and signs stay blank. Keep the middle band y=300..1000 uncluttered for sliding banners. Slot S01a is the textless poster art.


Generate every image below as an opaque 1080x1920 PNG. Save to `codex/v6/F09/<slot>.png`.

## Global style block
Sitcom-yellow caricature style: round eyes, yellow skin, overbite, flat colours, 3px dark outline. 1080x1920, opaque PNG (no transparency), full-bleed art, no frame or border. No real crests, logos or sponsors; no existing cartoon franchise characters; no real photographs. Keep the top 12% (y 0-230) and the bottom 20% (y 1536-1920) free of lettering and key action: subtitles live there. Any lettering must sit inside x=60..900. Characters and places stay identical across all slots.

## Slot a and slot b
Slot b is the SAME composition as slot a, with a different expression, pose or colour grade. The editor animates by cross-dissolving a to b, pushing in and colour-morphing, so framing, characters, props and background must match exactly between a and b (and c where present).

## Cast sheet
- RODRI: caricature midfielder; short dark hair; calm half-closed eyes; Spain red shirt, navy shorts; name label RODRI; prop: gold ball-on-a-stand (the Golden Ball); expressions: calm, smug-calm, shrug, polite clap, eyebrows raised.
- RODRI (ceremony): same face and hair, black suit and bow tie, name label RODRI.
- KANE: short light-brown hair, dark suit, name label KANE.
- MBAPPE: short black hair, dark suit, name label MBAPPE.
- YAMAL: dark curly hair, dark suit, name label YAMAL.
- FAN: round-eyed caricature fan, plain red-and-yellow scarf, no text.
- KEEPER: Spain red shirt, tall gloves, no number needed.
- Opponents: light-blue-and-white striped shirts, no crest.

## Image slots

### POSTER
Path: `codex/v6/F09/poster.png`
Headline: GOLDEN BALL. ZERO GOALS. Badge: BALLON D'OR: 4TH
Prompt: sitcom-yellow caricature style, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 vertical, full-bleed, no frame, no logos, no crests, no sponsors, top 12% and bottom 20% empty of lettering and key action. Full-bleed comic poster: caricature RODRI (short dark hair, Spain red shirt, name label RODRI) in the centre holding a huge gold ball-on-a-stand as the one prop that carries the claim; a giant scoreboard behind him in layered panels shows only a big 0; a caricature fan in the foreground left reacts with wide eyes and hands on cheeks; speed lines and layered panels for depth; headline lettering GOLDEN BALL. ZERO GOALS. between y=260 and y=420, small badge BALLON D'OR: 4TH at lower-left above y=1500; all lettering inside x=60..900; no generic burst or arrow clipart.

### S01a (S01 POSTER, medium)
Do not generate. The editor copies poster.png.

### S02a (S02 HOOK, close, hook frame)
Path: `codex/v6/F09/S02a.png`
Lettering in art: GOLDEN BALL
Prompt: sitcom-yellow caricature style, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 vertical, full-bleed, no frame, no logos, no crests, no sponsors, top 12% and bottom 20% empty of lettering and key action. RODRI: caricature midfielder, short dark hair, calm half-closed eyes, Spain red shirt with navy shorts, name label RODRI, carries a gold ball-on-a-stand prop (the Golden Ball), extreme smug calm face, gold ball held under chin, red-and-gold speed lines behind. 

### S03a (S03 GAG, insert, one-second visual pun: the gold ball sits inside the hole of a giant scoreboard zero)
Path: `codex/v6/F09/S03a.png`
Lettering in art: 0
Prompt: sitcom-yellow caricature style, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 vertical, full-bleed, no frame, no logos, no crests, no sponsors, top 12% and bottom 20% empty of lettering and key action. A giant scoreboard digit 0 in a cartoon stadium; the gold ball-on-a-stand sits exactly in the hole of the zero like a perfect fit; a tiny caricature Rodri (name label RODRI) leans on the scoreboard with a shrug.

### S04a (S04 BACKGROUND, wide, start: chaos around calm)
Path: `codex/v6/F09/S04a.png`
Lettering in art: none
Prompt: sitcom-yellow caricature style, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 vertical, full-bleed, no frame, no logos, no crests, no sponsors, top 12% and bottom 20% empty of lettering and key action. RODRI: caricature midfielder, short dark hair, calm half-closed eyes, Spain red shirt with navy shorts, name label RODRI, carries a gold ball-on-a-stand prop (the Golden Ball) standing still in the centre of a roaring blurred stadium crowd, fans waving red and yellow scarves, confetti, speed lines; he is the only calm figure.

### S04b (S04 BACKGROUND, wide, end: same shot, crowd frozen, cooler grade)
Path: `codex/v6/F09/S04b.png`
Lettering in art: none
Prompt: sitcom-yellow caricature style, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 vertical, full-bleed, no frame, no logos, no crests, no sponsors, top 12% and bottom 20% empty of lettering and key action. RODRI: caricature midfielder, short dark hair, calm half-closed eyes, Spain red shirt with navy shorts, name label RODRI, carries a gold ball-on-a-stand prop (the Golden Ball) same composition, crowd now still and muted blue-grey, his eyes closed with a small smile, a calm halo of pale light.

### S05a (S05 QUOTE_SCENE, close, start: quote portrait)
Path: `codex/v6/F09/S05a.png`
Lettering in art: none
Prompt: sitcom-yellow caricature style, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 vertical, full-bleed, no frame, no logos, no crests, no sponsors, top 12% and bottom 20% empty of lettering and key action. RODRI: caricature midfielder, short dark hair, calm half-closed eyes, Spain red shirt with navy shorts, name label RODRI, carries a gold ball-on-a-stand prop (the Golden Ball) close portrait, one open palm raised in a soothing gesture, soft teal background, empty clear space at mid-height for a speech bubble (editor adds the bubble text).

### S05b (S05 QUOTE_SCENE, close, end: palm lowered, eyes half closed)
Path: `codex/v6/F09/S05b.png`
Lettering in art: none
Prompt: sitcom-yellow caricature style, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 vertical, full-bleed, no frame, no logos, no crests, no sponsors, top 12% and bottom 20% empty of lettering and key action. RODRI: caricature midfielder, short dark hair, calm half-closed eyes, Spain red shirt with navy shorts, name label RODRI, carries a gold ball-on-a-stand prop (the Golden Ball) same composition, hand lowered, eyes half closed, warmer teal-to-orange colour grade.

### S06a (S06 STAT_SCENE, medium, start)
Path: `codex/v6/F09/S06a.png`
Lettering in art: 0 GOALS
Prompt: sitcom-yellow caricature style, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 vertical, full-bleed, no frame, no logos, no crests, no sponsors, top 12% and bottom 20% empty of lettering and key action. RODRI: caricature midfielder, short dark hair, calm half-closed eyes, Spain red shirt with navy shorts, name label RODRI, carries a gold ball-on-a-stand prop (the Golden Ball) jogging past a giant empty goal; a tumbleweed rolls across the penalty area; the net has a cobweb. Gold ball under his arm.

### S06b (S06 STAT_SCENE, medium, end)
Path: `codex/v6/F09/S06b.png`
Lettering in art: none
Prompt: sitcom-yellow caricature style, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 vertical, full-bleed, no frame, no logos, no crests, no sponsors, top 12% and bottom 20% empty of lettering and key action. RODRI: caricature midfielder, short dark hair, calm half-closed eyes, Spain red shirt with navy shorts, name label RODRI, carries a gold ball-on-a-stand prop (the Golden Ball) same composition, gold ball now in the other arm, a pigeon sits in the net looking at the camera, colour grade warmer.

### S07a (S07 REACTION, extreme-close, start: fan reacts)
Path: `codex/v6/F09/S07a.png`
Lettering in art: none
Prompt: sitcom-yellow caricature style, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 vertical, full-bleed, no frame, no logos, no crests, no sponsors, top 12% and bottom 20% empty of lettering and key action. Extreme close-up of a caricature fan with huge round eyes, mouth wide open, both hands on his cheeks, wearing a plain red-and-yellow scarf, no text, no logos.

### S07b (S07 REACTION, extreme-close, end: same fan, doubting)
Path: `codex/v6/F09/S07b.png`
Lettering in art: none
Prompt: sitcom-yellow caricature style, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 vertical, full-bleed, no frame, no logos, no crests, no sponsors, top 12% and bottom 20% empty of lettering and key action. Same fan, same framing, now one eyebrow raised, scratching his head, scarf slipping, colour grade shifted from red to yellow.

### S08a (S08 PRESENT, wide, start: bored defence)
Path: `codex/v6/F09/S08a.png`
Lettering in art: 1 GOAL CONCEDED
Prompt: sitcom-yellow caricature style, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 vertical, full-bleed, no frame, no logos, no crests, no sponsors, top 12% and bottom 20% empty of lettering and key action. Spain caricature goalkeeper (red shirt, tall gloves) asleep in a deckchair inside an empty penalty area, a single cobweb on the post; RODRI: caricature midfielder, short dark hair, calm half-closed eyes, Spain red shirt with navy shorts, name label RODRI, carries a gold ball-on-a-stand prop (the Golden Ball) tiny in the background centre circle.

### S08b (S08 PRESENT, wide, end: same pitch, after the final)
Path: `codex/v6/F09/S08b.png`
Lettering in art: none
Prompt: sitcom-yellow caricature style, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 vertical, full-bleed, no frame, no logos, no crests, no sponsors, top 12% and bottom 20% empty of lettering and key action. Same composition, now light-blue and white striped caricature players sulk on the grass while red-shirted players cheer in the distance; Rodri raises the gold ball.

### S10a (S10 REVEAL, wide, start: podium)
Path: `codex/v6/F09/S10a.png`
Lettering in art: 4TH
Prompt: sitcom-yellow caricature style, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 vertical, full-bleed, no frame, no logos, no crests, no sponsors, top 12% and bottom 20% empty of lettering and key action. Cartoon awards stage with a tall three-step podium: KANE (short light-brown hair, dark suit) on top, MBAPPE (short black hair, dark suit) second, YAMAL (dark curly hair, dark suit) third, name labels on each; RODRI in a black suit and bow tie (name label RODRI) stands alone on a tiny wooden stool at the far right, fourth. Gold curtains, spotlights.

### S10b (S10 REVEAL, wide, end: spotlight moves)
Path: `codex/v6/F09/S10b.png`
Lettering in art: none
Prompt: sitcom-yellow caricature style, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 vertical, full-bleed, no frame, no logos, no crests, no sponsors, top 12% and bottom 20% empty of lettering and key action. Same stage, spotlights now swing to Rodri, his eyebrows raised, a small grey cloud above his head; others look down at him.

### S11a (S11 PRESENT, medium, start)
Path: `codex/v6/F09/S11a.png`
Lettering in art: none
Prompt: sitcom-yellow caricature style, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 vertical, full-bleed, no frame, no logos, no crests, no sponsors, top 12% and bottom 20% empty of lettering and key action. RODRI in a black suit and bow tie (name label RODRI) medium shot on the fourth stool, clapping politely, a smile that is slightly stiff.

### S11b (S11 PRESENT, medium, middle)
Path: `codex/v6/F09/S11b.png`
Lettering in art: none
Prompt: sitcom-yellow caricature style, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 vertical, full-bleed, no frame, no logos, no crests, no sponsors, top 12% and bottom 20% empty of lettering and key action. RODRI in a black suit and bow tie (name label RODRI) same composition, holding a small gold ball-on-a-stand and glancing at it proudly.

### S11c (S11 PRESENT, medium, end)
Path: `codex/v6/F09/S11c.png`
Lettering in art: none
Prompt: sitcom-yellow caricature style, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 vertical, full-bleed, no frame, no logos, no crests, no sponsors, top 12% and bottom 20% empty of lettering and key action. RODRI in a black suit and bow tie (name label RODRI) same composition, both palms up in a calm shrug, colour grade cooler.

### S12a (S12 QUESTION, close, start: full-screen question card)
Path: `codex/v6/F09/S12a.png`
Lettering in art: FAIR OR ROBBED?
Prompt: sitcom-yellow caricature style, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 vertical, full-bleed, no frame, no logos, no crests, no sponsors, top 12% and bottom 20% empty of lettering and key action. Full-screen flat yellow (#FFD90F) card with one bold hand-drawn black outline question, centre, inside x=60..900 and y=300..1400, a small caricature Rodri head peeks from the lower corner.

### S12b (S12 QUESTION, close, end: same card, colour change)
Path: `codex/v6/F09/S12b.png`
Lettering in art: FAIR OR ROBBED?
Prompt: sitcom-yellow caricature style, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 vertical, full-bleed, no frame, no logos, no crests, no sponsors, top 12% and bottom 20% empty of lettering and key action. Same composition, background now bold red (#E02430), text same.

### S13a (S13 CTA, medium, start)
Path: `codex/v6/F09/S13a.png`
Lettering in art: aboutfootball.uk
Prompt: sitcom-yellow caricature style, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 vertical, full-bleed, no frame, no logos, no crests, no sponsors, top 12% and bottom 20% empty of lettering and key action. RODRI: caricature midfielder, short dark hair, calm half-closed eyes, Spain red shirt with navy shorts, name label RODRI, carries a gold ball-on-a-stand prop (the Golden Ball) waving at a giant laptop screen that shows a plain generic website page with the words aboutfootball.uk; green-and-yellow flat colours.

### S13b (S13 CTA, medium, end)
Path: `codex/v6/F09/S13b.png`
Lettering in art: aboutfootball.uk
Prompt: sitcom-yellow caricature style, flat colours, 3px dark outline, round eyes, yellow skin, overbite, 1080x1920 vertical, full-bleed, no frame, no logos, no crests, no sponsors, top 12% and bottom 20% empty of lettering and key action. Same composition, Rodri now thumbs-up, the laptop screen glows brighter, colour grade warmer.

Note: S09 BLACK_BEAT (word BUT, 0.4 s) and the S05 speech bubble are drawn by the editor; no image needed.

## Final checklist
- [ ] Every PNG is exactly 1080x1920 and opaque.
- [ ] No frame, no logos, crests, sponsors or real photos.
- [ ] Top 12% and bottom 20% free of lettering and key action.
- [ ] All lettering inside x=60..900 and spelled exactly as listed.
- [ ] Rodri has the same hair, face and name label in every slot.
- [ ] Slot b matches slot a composition; only expression, pose or colour grade differ.
- [ ] Output saved at the exact path shown.
