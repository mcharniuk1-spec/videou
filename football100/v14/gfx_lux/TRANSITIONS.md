# DOT transitions (lane B3): `src/dot/transitions/**`

Binding companions: `DOT_STYLE.md` section 4, `gfx_dot/PROPS_DOT.md` section 3.1 (contract). This file documents what the five kinds really do, every prop and default, and the places where the implementation deliberately differs from, or refines, PROPS_DOT.

Item: `{type:"transition", t, len, props:{kind, anchor?, anchor_out?, theme?, mode?, hold?, seed?, label?, grid?, covers_cut?, stay?, fill?, end?}}`. All motion is a pure function of the frame number (no `Math.random`, no `Date`; per-particle randomness = `rnd(seed,i,salt)` in `tcommon.ts`). Colours: dot `#FF5620`, ink `#070707`, paper `#EDEDED`. No glow, no gradients except the streak tails (1.5 px rules), no CSS blur.

## 1. The cover contract (all cover kinds)
* The builder cuts at `cutTimeOf(item) = t + len/2`. The overlay is **alpha 255 on every pixel** for the frames `coverFrames(item)` (`timing.ts`, default 3 frames `cutF-1 .. cutF+1`, from `hold` 0.067-0.2 s). In those frames every component draws one full-frame `<rect>` in the theme colour, regardless of the animation state, so the guarantee does not depend on easing or rounding.
* Choose `t,len` so `(t+len/2)*30` is an integer.
* Animation phases are measured in frames: **A** = item start .. `coverFrom`, **B** = cover frames, **C** = `coverTo` .. last mounted frame. Every kind reaches its end state in the last mounted frame (`endF-1`).
* `theme`: `ink` (default) or `paper`. Paper is a light cover: it is a lit 3-frame block on dark footage. Use it only for the light interludes of DOT_STYLE.
* Anchors: `{x,y}` px, or `{track:"id"}` = **head point of the smoothed subject track** (same formula as `ball_marker`: `(cx*1080, (cy-h/2)*1920-36)`, sigma 0.16 s, clamped to the frame), evaluated every frame at global time. Missing track = frame centre.

## 2. Kinds

### `dot_wipe` (default len 0.7, recommended 0.7-0.9)
* A: a 26 px dot pops at `anchor` (3 frames, expo-out), then grows with ease-in-expo (exponent 9, normalised so the first frame is exactly the dot) into a circle. **`fill:"dot"` (default): the whole disc and the covered frame are solid dot colour `#FF5620`** (verified: alpha 255 and 100 % (255,86,32) on the contract frames). `fill:"theme"` restores the old look (dot-colour ring 26 px thick, theme fill inside; ink or paper by `theme`). At `coverFrom` the radius is >= the farthest-corner distance + 2 px, so the next frame is total cover.
* C: the disc is re-centred on `anchor_out` (default `anchor`; the switch happens inside total cover) and shrinks (power 2.4, the edge stays visible for about 4 frames) to the 26 px dot; the dot then **stays** for `stay` seconds (default 0.3, capped to 45 % of the second half so a 0.7 s item holds it about 4 frames; use len >= 1.0 for the full 0.3 s). The dot at the last frame is at `anchor_out`: put the `ball_marker` there.
* Props: `anchor`, `anchor_out`, `fill`, `theme` (only with `fill:"theme"`), `hold`, `stay`.

### `hourglass` (reference B_04s0, A_01s5)
Geometry (important, differs from the wording in PROPS_DOT 3.1): the **window is hourglass-shaped and shows the footage; the ink is the two side wedges** (a bow-tie closing from left and right at the neck, with the ceiling and floor closing in from top and bottom at the end). This is what B_04s0 shows. Window polygon: neck half-width 6 px at (540,960), half-width `Wt` at `y = 960 +- D`.
* `mode:"cover"` (default; default len 1.0): A: wedges close to the hourglass (about 42 % of A, cubic-out), dwell about 30 % with the red stream falling, then the window **pinches to nothing** (cubic-in) = total cover; C mirrors it (expand, dwell, open onto the new shot). Cover state `D=1000, Wt=375` (edge to edge like the reference). Stream: 44 seeded dashes (4-6 px wide, length 10+0.009 v, speed 1500-2700 px/s, wrapping), spread widening away from the neck, plus a 9 px red dot at the neck. Particles are drawn above the ink (visible on the wedges too).
* `mode:"window"` (quiz think-time, **no cut**; **len = `think_s + 0.25`** with the default `end:"cover"`): close 0.5 s (cubic in-out), stays closed, then (`end:"cover"`, default) **pinches shut to total ink, frame-exact against the reveal cut** (fix round G1): with `trF = round(revT*30)` where `revT` is the quiz `t_reveal` injected by `DotOverlay` as `props.__reveal` (fallback `t + len - 0.25`), the pinch runs 8 frames (`REVEAL_PINCH_F`, cubic-in) ending at `trF-3`; total ink on `trF-3..trF` (4 frames, <= 0.2 s), 50 % on `trF+1`, nothing from `trF+2`. The quiz veil + answer is legible from `trF+2` (<= t_reveal + 0.1 s). `end:"open"` keeps the old behaviour (reopens for 0.5 s; len = `think_s + 0.6`). Window state `D=630, Wt=420`: **ceiling y=330, floor y=1590, neck (540,960), bulb 840 px wide**. Footage dim: `SAND_DIM` 0.78, i.e. the footage shows at 22 % inside the window; ink outside. For the whole hold: a concave red sand funnel in the upper bulb draining (200 px -> 6 px) and a **rounded bell-profile red mound** growing in the lower bulb (max 165 px, base 120 + 2.6 h half-width, never above y=1425). **The red thread through the neck is gone** (the pendulum string of `QuizTop` is the only line there); dashes remain only in the cover mode. Alpha is below 255 until the pinch. `hold` is ignored. The quiz option plates (y 1395, drawn by `QuizTop` above this layer) sit on the mound by design.
* Props: `mode`, `theme`, `seed` (stream), `hold` (cover), `end` (window: `"cover"` default or `"open"`).

### `halftone` (default len 0.8; references B_24s0, A_25s5)
36 px grid (`grid`, min 12). Pure theme-colour dots, radius 0 -> `0.75*grid` (27 px > 25.5 px half-diagonal, so neighbouring dots overlap: no gaps when solid). Radial sweep from `anchor` (normalised distance, soft front band 0.5, time curve power **`HT_POW = 1.6`**, was 1.25) in A; in C the dots **recede from `anchor_out`** (default `anchor`) outwards. The footage is visible through the dots for about 5 frames each side. Archive / backstory meaning. A luminance-tinted halftone is impossible in an overlay (documented in DOT_STYLE). Props: `anchor`, `anchor_out`, `grid`, `theme`, `hold`.

### `streak` (default len 0.6; references B_09s0, B_27s0)
* **Total cover by default: `covers_cut` defaults to `true`.** Round 2: the slabs are gone. **10 full-width soft-edged ink bands** (`N_BANDS = 10`, edge gradient `BAND_EDGE = 420` px, no tiles, no hard rectangles) sweep in from alternating sides with staggered starts and leave the same way with a soft trailing edge. Total cover (alpha 255) on the contract frames (verified: frames 617-619 for a cut at 618). **Recommended len 0.9 s** (`len < 0.8` warns). Measured on the demo (t 20.15, len 0.9): about 7 closing frames, peak change of the mean overlay alpha about 16 % per frame (19 % by the 50 %-coverage metric), 7 frames at ~100 %. Cyan fringe only with `fringe:true`. Slabs and the cover fill are **always ink** (the `theme` prop only affects the label and rule colours; the validator warns on `theme:"paper"` because a light block on dark footage is a flash). The label keeps drawing on top of the slabs and rules on the contract frames, so it never vanishes for 3 frames.
* `covers_cut:false` (opt-in): the old partial mode: nothing opaque, rules + label + a soft dim (up to 45 % alpha); no cut is hidden and the builder must cut on the beat under the label (alpha about 0.46 at the cut).
* Rules: 10 seeded rules (y 300-1300, 70 % left-to-right), each a 1.5 px stretched gradient tail (520-1040 px) with a sharp head, `ink`-contrast colour at 60 % (was 40 %); rule 0 is the **red rule** (2 px, dot colour, 95 %).
* Label (`props.label`, Poppins ExtraBold, fit to 900 px, max 230 px, y~880): slides in from the left with a sideways smear (scaleX up to 3.2 plus 6 offset copies) and an **RGB split** (copies in dot colour, cyan `#2BD4FF`, label colour at 75/60/100 %, offset 3-23 px) that decays over 7 frames (the cyan copy is drawn only for the first 3 frames of the in-smear); holds about 4 frames; smears out to the right over 7 frames. A 3 px red rule under the label draws left to right and erases. The cyan fringe is a glitch artefact on the label only (not a palette colour).
* Label colour: ivory on the ink cover (default); ink only on a paper theme.
* Props: `label`, `seed`, `theme`, `covers_cut` (default true), `hold`.

### `card` (default len 0.5-0.7; len-agnostic)
Round 2: the opening panel has a **feathered edge** (`FEATHER = 150` px gradient on the top and bottom edge while it opens), the rule draws in 2-2.5 frames, and the panel then opens over the REMAINING frames (>= 5 at len 0.6). Measured on the demo (paper card, t 14.3, len 0.6): overlay mean alpha 0.18, 0.25, 0.66, 0.91, 0.95, 1.0 on frames 431-436 (ramp over 5 frames, largest step 41 % of the frame); before it was a 3 % -> 57 % -> 98 % white pop in 2 frames. A paper card still needs a bright shot before it (builder rule).
A 2 px dot-colour rule draws across the frame (at `anchor.y`, default 960) over 58 % of the time before `coverStart`, the full-bleed theme panel opens from the rule (vertical, cubic in-out) and is **opaque from `coverStart = t + min(0.25, len/2 - hold/2)` to `coverEnd = t + max(len - 0.25, len/2 + hold/2)`**; after that the panel collapses back onto the rule and the rule erases (so it never pops). With the PROPS_DOT default len 0.5 the rule gets about 0.12 s; len 0.7 gives it about 0.18 s. **Text is not drawn here** (Interlude lane). The transition layer is on top of the interlude layer, so: for the handover pattern (len 0.5-0.7) put an `interlude {enter:"cut"}` with `t = cut time` under it (same theme; the collapse then reveals the interlude panel, seamless); a long `len` makes an empty card for the hold. Props: `theme`, `anchor` (only y used), `hold`.

## 3. Compatibility and differences vs PROPS_DOT (for the architect)
1. Hourglass window orientation (wedges = ink, window = hourglass) follows B_04s0 and the lane brief; PROPS_DOT 3.1 / 3.6 describe the opposite (ink silhouette, transparent side triangles). Quiz lane: use the window geometry above.
2. `streak` is now a total cover by default, as PROPS_DOT says (the partial mode is `covers_cut:false`). `cuts.mjs` and the validator treat it as a cover (spacing rules below apply).
3. Extra props `fill`, `stay`, `covers_cut`, `end` are in `types.ts` and in the validator's tolerant-key list (`fill` must be `dot|theme`, `end` must be `open|cover`). Write them in `props`.
4. `card` item len is free (see above); the validator's `card`/interlude pairing warning is the only check.
5. **Cover spacing:** two covers closer than **4.0 s** are a validator error; closer than **6.0 s** a warning (builder rule: about one cover per 6 s). Every cover also needs the 3 contract frames of total alpha.

## 4. Tools
* `gfx_dot/tools/composite_transition.sh <kind> [--no-render]`, kinds `dot_wipe hourglass hourglass_window halftone streak streak_total card`. Writes `work/_dot_test/trans_<kind>.json`, renders with `render.sh` (ProRes 4444 + alpha), builds `trans_<kind>_base.mp4` from `clip1.mp4` and `clip2.mp4` cut exactly at the half-way frame (cut frame cross-checked against `cuts.mjs`), composites `trans_<kind>_comp.mp4`, extracts `trans_<kind>_p0|25|50|75|100.png`, a contact sheet `trans_<kind>_strip.png` (every 2nd frame) and prints the overlay alpha (YMIN/YAVG of `alphaextract`) for cut-2 .. cut+2.
* `examples/transitions.gfx.json`: 30 s, 7 transitions (all kinds, a tracked `dot_wipe`, both hourglass modes); validates with 0 errors and 4 spacing warnings (cuts 4 s apart; a stress fixture on purpose).
* `work/_dot_test/trans_determinism.sh` re-renders and compares per-frame pixel md5.

## 5. Verification record (2026-12-06, this machine, load average 70-260 from parallel lanes)
* Frames at 0/25/50/75/100 % of the item and contact sheets looked at for every kind (dot_wipe, hourglass cover, hourglass window, halftone, streak, streak_total, card, tracked dot_wipe, long card).
* Alpha at the contract frames 59,60,61 (cut 60): **YMIN = 255 and YAVG = 255 (mean alpha 1.000) for dot_wipe, hourglass, halftone, card, streak_total**; 58 and 62 differ by design (dot_wipe 58: 0.375 mean, hourglass 58: 0.80, halftone 58: 0.999, card 58/62: 1.0, streak_total 58: 0.986, 62: 0.968). Long card (len 1.8, t 1.1): opaque for frames 41..79 (= t+0.25 .. t+len-0.25), frames 40 and 80 not. Streak (partial, old default, now `covers_cut:false`): alpha 0.45-0.46 everywhere at the cut, as designed.
* Determinism: every kind rendered twice, `framemd5` of all 120 frames (yuva444p10le, alpha included) **identical** for all 7 kinds (an earlier streak_total mismatch was a stale first render made before a code edit; two fresh renders are identical).
* Speed (Remotion, concurrency 4, through `slot.sh heavy 3`, machine loaded): 30 s example 15 s = **0.5 s per output second**; 4 s tests 3-5 s = 0.75-1.25 s per output second (startup overhead dominates; halftone is the heaviest per frame at about 1650 circles).
* `tsc --noEmit` clean, `validate.mjs` 0 errors/0 warnings on all test json.

## 6. Not verified / limits
* Not composited into a full video with the other lanes (interlude, quiz, hero_word, subtitles): only the transition layer was tested on two clips.
* The `card` + interlude handover and the quiz chip/pile overlap in window mode were not tested with the real quiz/interlude components (not available to me).
* clip1.mp4 contains its own scene change near frame 51, visible in the strips (not caused by the transition).
* Sand on busy red footage (e.g. the red jersey) is hard to see; the thread and dashes are visible on dark/neutral footage.
* The RGB-split cyan and the 3-frame paper block are the only non-token colours/near-flash elements; both opt-in or label-only.

## 7. Verification record, round 1 fixes (2026-12-06, 36.2 s demo)
* Alpha read from `demo_gfx.mov`: dot_wipe 191-194 alpha 255, 100 % (255,86,32); halftone 314-317 alpha 255 (>= 99.9 % coverage on 313-318, so 6 frames of dwell); card ink 437-440 and paper 755-758 alpha 255; streak 617-619 alpha 255; window end-cover alpha 255 from frame 888 on.
* Frames viewed: the dot_wipe at start, half, near-full and tail (solid disc, no ring, player track hand-off); the streak slab cover with the label readable through the cover; the window (ceiling y 330, floor y 1590, bell mound, no thread, footage dim 22 %); window pinch and reveal handover.
* Determinism: two renders of the whole demo overlay, identical `framemd5` for all 1086 frames. `tsc --noEmit` clean.
* Not verified: the `fill:"theme"` ring look and the `end:"open"` window were not re-rendered after the changes (code paths only type-checked and validated).

## 8. Verification record, round 2 (2026-12-06, 36.2 s demo, `demo_gfx.mov`)
- Halftone (t 10.1, len 0.8): share of pixels with alpha >= 0.9 is 0.876 / 0.997 / 1.0 ... 0.993 / 0.859 on frames 312 / 313 ... 318 / 319, so the picture is >= 90 % dark for **6 frames** (313-318, 0.2 s). The older mean-alpha measure counts 7 (312 = 0.94). The exponent 1.6 was tuned by a simulation of the dark share against the exponent (scratchpad `ht.mjs`, not shipped).
- Streak (t 20.15, len 0.9): see the streak section; alpha 255 on frames 617-619; the label stays readable on top.
- dot_wipe frames 191-194: decoded colour of the H.264 composite (limited range to full range, bt709) median (252, 84, 28), 100 % of the sampled pixels within +-4 of (255, 86, 32).
- Determinism: two full renders of the 1086-frame overlay give identical per-frame `framemd5` on all 1086 frames (RGBA).
- Examples: `transitions.gfx.json` was moved (window 24.0 instead of 23.2, the last dot_wipe removed) so it passes the new 3.5 s transition-gap rule: 0 errors / 4 warnings.
