# TYPE lane: typography and frame furniture (gfx_dot/src/dot/type)

Components for the DOT overlay: `hero_word`, `interlude`, `frame_furniture`, `hook_title`, `end_card`, `lower_third`, `source_card`, and the refined `Subtitles`.
They follow `DOT_STYLE.md` section 5 (three-rank type system) and the contract in `PROPS_DOT.md`. All geometry is px of the 1080x1920 frame.
Test example: `examples/type.gfx.json` (47 s, validator 0 errors / 0 warnings). Test artefacts: `work/_dot_test/type_*`.

## 1. Look and motion (shared by all hero-style items)

| Rank | Font | Size | Colour |
|---|---|---|---|
| kicker | Poppins Medium 500 | 30 px | mute (dark: #8E8E8E, paper: #6B6B6B, over footage a lighter ivory + soft shadow) |
| HERO | Poppins ExtraBold 800, letter spacing -0.02 em | 150..220 px one line, else 120 px two lines | ivory #F4F1EA on dark/footage, ink #070707 on paper |
| sub | Poppins Medium 500 | 30 px | mute |
| rule | 2 px x 90 px | | dot #FF5620 (between hero and sub) |

- Hero layout (`layout.ts` `layoutHero`): ONE line at the largest size 150..220 that fits x 72..1008 **including the full-stop slot**. If that would be < 150 px and the hero has a space, two balanced lines at 120 px (shrunk only if still too wide). A single long word shrinks to fit, floor 56 px (the validator rejects heroes that cannot fit at 120 px).
- Width comes from canvas `measureText` of the loaded face with per-glyph prefix widths (kerning kept). Fonts must be loaded before render: DotOverlay holds the render until `document.fonts` is ready.
- Entrance (<= 0.45 s): glyphs rise 24 px (0.22 s, expo-out) with 45 ms stagger + opacity. The stagger is compressed for long words so the last glyph lands by 0.45 s. The **dot** drops last in `DROP_S` = 0.22 s (one settle, no overshoot jitter): for word heroes it starts at `max(0.12, lettersEnd - DROP_S + 0.02)` so it is in place by about `t + 0.45` (was about 0.9 s late); for count-up heroes it lands 0.15 s before the count ends. The **ghost echoes** (outlined copies, stroke 3 px, alpha 0.85 then 0.4) now **emerge below the sub block** (first echo top = block bottom + 40 px, drifting up 34 px over 0.4 s, expo-out), so they never pass through the sub line any more. Exit 0.2 s. Count-up `COUNT_S` = 0.75 s (was 1.1 s). A hero is held at least **2.4 s** (`MIN_HERO_LEN_S`, validator error below).
- No glow, no gold, no flash, no shake. Everything is a pure function of `frame` (determinism measured, see section 7).
- Dot-as-glyph (`dot`): `period` (red full stop after the last glyph), `ampersand` (the `&` is red), `letter:<i>` (character index in the stripped hero: `o/O/0` becomes the ball, `i/j` gets a red dot via the dotless glyph, any other letter turns red), `none`.
- `accent_word`: that word (case-insensitive) is drawn in the dot colour. If it is not part of `hero`, it is **appended** to the hero string.
- Hero cards over footage sit in the upper third (`ZONES.heroUpper`, left x = 72) on a 0..45 % ink scrim; `pos: "center"` centres the block at y = 720.

## 2. Items

### hero_word (over footage)
Props: `kicker`, `hero`, `sub`, `dot`, `pos` (`upper|center`), `theme` (`ink|paper`), `accent_word`, plus `count` (`true` = count the first number in `hero` up from 0, or a start value) and `echoes` (0..2, default 2). `rule` is drawn whenever `sub` is present.
Default `len` 2.6 s (hold >= 2.4 s, validator error below). Starts at the spoken word; never before.

### interlude (opaque full-bleed card)
Props: `theme` (`ink|paper`), `kicker`, `hero`, `sub`, `dot`, `accent_word`, `rule`, `enter` (`wipe` default, `cut`), `count`, `echoes`. Alternate ink and paper interludes; the first frame after a `card` handover is opaque in the same theme.
- `wipe`: a 2 px dot rule draws across (0.2 s), the panel opens from it; **opaque from t + 0.45** until `t + len - 0.3`, then reverse wipe 0.3 s.
- `cut`: opaque from the first frame (use after a `card` transition).
- **Paper theme (fix round G5):** no wipe; a 26 px dot pops at (540, 960) and grows into a full-frame circle (area smoothstep over 0.41 s from t + 0.04, >= 8 frames, 5 px dot-colour ring on the edge), shrinking back over `PAPER_EXIT_S` = 0.45 s. Measured on t06 BRACE (t 32.155): overlay mean alpha 0.22 / 0.48 / 0.78 / 0.92 / 0.99 on frames 967 / 969 / 971 / 973 / 975, exit 0.95 / 0.67 / 0.19 on 1034 / 1038 / 1042: no white flash. Ink keeps the wipe.
- Ink backdrop: faint dot grid + 2.5 % grain. Paper backdrop: #EDEDED centre to #D9D9D8 edges + 4 % grain. `Backdrop` is exported for reuse (EndCard uses it).
- Builder rule: put the real cut inside the opaque span; subtitles must be listed in `hide_subtitle_ranges` for `[t, t+len]` (validator checks captions that fall inside).
- Verified: alpha minimum over the opaque span = 255 (4 of 4 interludes, 5 sample times each).

### frame_furniture (header + chapter counter, one item over the whole video)
Props: `header_left` (default `ABOUT FOOTBALL`), `header_right`, `beats` (default 8), `chapter_names` (optional, one name per beat), `scrim` (default true); `beat_times` and `header` come from the top level of the gfx json.
- **Chapter label:** when `chapter_names` is given, `chapter_names[idx-1]` is drawn right-aligned (x 1008) at the counter y, same micro style, with a fade on each beat start. It is hidden with the rest of the furniture.
- Header at y = `ZONES.headerY`, counter `NN / 08 •` at y = `ZONES.footerY`, Poppins Medium 22 px, tracked caps 0.18 em, ivory at 80 % + dark text shadow. The counter number rolls (0.2 s cubic) on each beat boundary and the dot ticks right with the same ease.
- Deviation from DOT_STYLE section 3 (mute at 70 %): measured on bright footage the grey was unreadable (1.0:1 worst case), so the label is ivory 80 % + a soft dark scrim (top 0..330, bottom 1340..1920, top scrim 50 % ink (was 42 %), bottom 42 %, fully faded at the inner edge). `scrim:false` removes it.
- A furniture item with `t < 0.05` is fully visible at frame 0 (frame 1 is the Shorts thumbnail / loop frame); it fades out over 0.4 s at the end.
- Hidden ranges (quiz ask, think + reveal, end card, window hourglass) are applied by DotOverlay through its fader, not by this component. **Interludes are no longer hidden ranges** (round 2): the component is split into a `scrim` part (bottom layer, skipped on interludes) and a `text` part drawn above the interlude layer. Header, counter and chapter label take their colour from `ctx.mix` (footage ivory 80 % + shadow, ink interlude #8E8E8E, paper interlude #6B6B6B, cross-faded by the interlude opacity); the header dims while a hero/hook is up (`ctx.heroDim`).
- **Chapter label location (round 2):** on the counter line, right after the counter (`03 / 08 • PLAYER`, x from 72), not right-aligned at x 1008, so the bottom-right corner stays free for the platform buttons.

### hook_title (frame-1 claim)
Props: `lines` or `text`, `status` (CONFIRMED/OFFICIAL green, REPORTED amber, RUMOUR/MARKET red outline), `sub`, `source`, `date`, `hi`. The claim ends with the red full stop.
**Rank mode (preferred, `props.hero` set):** the three-rank block of the hero cards: `kicker` + HERO (`layoutHero(hero, {maxSize:220, floor:120})`, so a number like `75 %` is huge) + `sub` with the 90 px rule, plus the status pill row. The older `lines` mode stays for compatibility. Demo frame 1: kicker "The odds were", HERO "75 %", sub "to win the league", pill MARKET.
A hook with `t < 0.05` has a **1.2 s pre-roll**: it is fully composed at frame 0 (the thumbnail frame), the entrance already played. Default `len` 1.4 s. Pill exports: `Pill`, `pillWidth`.

### end_card
Props: `title` (default `ABOUT FOOTBALL`, split into two lines at the first space), `sub` (tagline), `sub2` (second tagline, bold 52 px with its own red full stop, an ivory 40 % hairline above it; the url moves down: `urlGap` 190 when `sub2` is present), `url` (default `aboutfootball.uk`), `echo` (default true). A faint corner halftone (radial dots with a mask) fills the empty lower half. <= 1.2 s (in 0.25 / hold / out `fade_out_s`, default 0.45, fix round G10; validator error outside 0.1-1.0).
The out is the **first-frame echo**: the panel dissolves to the footage underneath; the builder must put the frame-1 crop (hook shot) under it so the Short loops. `echo:false` disables. The card reaches **alpha 0 on its last frame** (`lastF = min(durationInFrames-1, ceil((t+len)*30)-1)`), and DotOverlay returns nothing on the final video frame while an echo end card is up (fixround: alpha 255 on frame 857 down to 0 on frame 869).

### lower_third (archive tag)
Props: `name` `"2019 · Ajax"` is split into a BIG year and a grey project line; or give `year` + `project`. Any other `name` is the big line and `role` the grey line. Drawn in with a thin rule. Default `len` 2.6 s.

### source_card
Props: `author`, `text` (quote, wrapped to <= 4 lines at 36 px, ellipsis if longer), `handle`, `date`, `label` (default `SOURCE`), `y`. Ink 86 %, radius 24, initials avatar (no logos), a 2 px dot rule drawn down the left edge. **x 72..948 (width 876, was 936)** so the right edge stays left of 960, default top y = 330, bottom kept above y 1140. Min hold 3.0 s (validator error).

### Subtitles (refined)
Impact, white, black outline 6..8 px **outside** the glyph (stroke `2 * min(8, max(6, round(size * 0.07)))`, painted under the fill), shadow `0 6px 12px rgba(0,0,0,0.45)`, `hi` words in #FFE14D. **Highlight decision (round 2):** the yellow stays, it is the single documented exception to the palette (BRIEF.md line 6 and PLAYBOOK.md bind it for the builders). Top-level `subtitle_hi:"white"` turns it off (the highlighted word is then plain white). DOT_STYLE section 2 still says plain white; amending that file is outside this lane. **Max line width `SUB_MAX_W` = 840 px (was 940)**, so the right edge stays <= 960 (right free zone). The DOT style does not replace the subtitles (owner rule v13 #1).

## 3. Props now declared
`types.ts` declares `count`, `echoes` (hero_word, interlude), `hero`, `sub`, `status`, `source`, `date`, `hi` (hook_title), `sub2`, `url`, `echo` (end_card), `chapter_names`, `scrim` (frame_furniture); the validator accepts them (tolerant-key list). `year`, `project` (lower_third) are still read through an `Extra` cast. The end card is opaque and shows no subtitles of its own.

## 4. Builder notes
- Exactly one hero per 2.5 s (error); a fact card (`prob_bars`, `source_card`) holds >= 3.0 s alone on screen; one accent per card (the dot, an accent word, or an ampersand). Kicker <= 3 words, sub from facts (source, date), never invented.
- Hero text <= about 9 characters at full size. A longer hero is fine (two lines at 120 px) but a single word longer than about 9 characters shrinks below 150 px.
- Keep interludes <= 2 s; the hero_word that follows must not repeat the same word in the subtitle at the same time.
- Subtitle band y 1160..1420 stays free: hero cards end above y 1140.

## 5. Safe zones used
x 48..1032, y 140..1500; hero x 72..1008; subtitle band y 1160..1420; right side x > 960, y > 1000 empty.

## 6. Files
`src/dot/type/`: `layout.ts` (measure + hero layout), `HeroBlock.tsx` (shared SVG renderer, `Scrim`), `HeroWord.tsx`, `Interlude.tsx`, `FrameFurniture.tsx`, `HookTitle.tsx`, `EndCard.tsx`, `LowerThird.tsx`, `SourceCard.tsx`, `Subtitles.tsx`, `index.tsx` (re-exports).

## 7. Verification record (2026-12-06, test overlay over a real clip from `work/_palmier_test`)
- `tsc --noEmit` clean; `validate.mjs examples/type.gfx.json` 0 errors, 0 warnings.
- Frames composited over footage and inspected by eye: hook, hero (ink/paper/centre, count-up, ampersand, ball/i-dot), interludes, lower thirds, source card, end card, furniture, subtitles with `hi`.
- Safe zone: bounding boxes of all hero/hook/interlude/end-card text inside x 72..1008, y < 1500; hero/cards clear of the subtitle band.
- Colour: dot pixels exactly (255, 86, 32) at alpha 255 in all 16 sampled hero/hook/interlude/end-card holds.
- Determinism: the same frame ranges rendered twice give identical per-frame md5 (frames 84-110 and 510-540).
- Fonts: the rendered "LIVERPOOL" hero matches Poppins ExtraBold (width within 0.3 %, height within 1.6 % of PIL at the layout size; Regular differs by 8 %); subtitle lines match the Impact shapes in the frames.
- Subtitle outline measured 7..8 px (p98 of the black ring distance), white and #FFE14D present.
- Contrast (composite vs. background): hero/hook text >= 9:1 typical; furniture counter 7..10:1; furniture header 3.2..5.7:1 median (22 px tracked micro label, by design subtle; worst 5 % bright pixels 1.5..2.5:1).

## 8. Verification record, round 1 fixes (2026-12-06, 36.2 s demo + `type.gfx.json`)
- `tsc --noEmit` clean; `type.gfx.json` 0 errors / 0 warnings.
- Demo frames viewed: hook three-rank frame 1; REPORTED (echoes below the sub, full stop in place by +0.5 s); SON (ball as the O, dot in place by +0.57 s) and UP & DOWN (ampersand dot); "4 draws" count; chapter labels; end card with sub2, hairline and halftone.
- `type.gfx.json` frames 380, 450, 870 composited over a flat background: subtitle lines wrap inside x 72..960 at width 840; the source card spans x 72..948.
- Determinism: two renders of the 1086-frame demo overlay identical per frame.
- Not re-run: contrast and colour pixel statistics from section 7 (not repeated after the changes); the lower_third and the paper hero were not re-viewed in this round.

## 9. Round 2 changes (2026-12-06)
- **HeroBlock echoes and sub.** The ghost echoes now sit under the hero (`echoTop0 = lastBase + 0.2 * size`); while they are up the rule and sub use the low position (`ruleYLow`, `subBaseLow`), so the sub never sits between the word and its echoes. After the echoes fade (`tSlide`) the rule + sub slide up under the hero over `SLIDE_S` with a cubic in-out (`slide`). The kicker may start `lead` seconds before the hero (fills dead air without showing the hero early; quiz ask uses `lead: 0.2`).
- **Scrim.** `SCRIM_INK = 0.62` (was 0.42 in DOT_STYLE, 0.58 after the first REPORTED measurement), stronger text shadow, the on-footage mute colour is now full ivory (was 0.92). Measured on the demo REPORTED sub (frame 380, WCAG ratio of the text against the composite background around it): median 11.2:1, p90 5.8:1, p99 5.4:1, worst 5.1:1 (was 4.46 p90 / 3.98 worst).
- **Face avoidance.** `hook_title` and `hero_word` take `avoid:{x,y,w,h}` (a face or subject box in frame pixels). `avoidFace(top, height, left, width, avoid, margin = 40, minTop = 190, maxBottom = 1140)` in `layout.ts` shifts the block above or below the box (the demo hook uses `{x:290,y:260,w:300,h:330}`).
- **Status colours.** `STATUS_COLOR.MARKET = C.dot` (one shared map; the hook pill and the HUD pill read the same one, `PILL_COLOR = STATUS_COLOR`).
- **End card** dissolves so that its last frame equals the footage underneath (loop).
- **Right-hand zone.** Verified by `tools/zone_check.py`: no alpha > 170 at x > 960, y > 1000 outside interludes, covers, quiz think..end and the end card (demo: OK).
- Interlude ball crossing the kicker: the ball dropping into the O of SON (about 0.2 s) still crosses the kicker "Man to watch" on the demo (seen again in frame 445). Use `dot:"period"` or place the kicker elsewhere; not changed.
