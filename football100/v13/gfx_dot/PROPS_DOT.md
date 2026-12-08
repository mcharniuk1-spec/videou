# v13 DOT overlay: props contract (`gfx_dot`, composition `DotOverlay`)

Binding companions: `v13/DOT_STYLE.md` (look), `v13/QUIZ_HOOK.md` (quiz), `v13/gfx/PROPS.md` (legacy item props, still valid; re-skinned). This file is the **machine contract** between the builder (`build13.py`), the overlay and the three component lanes.

```
v13/gfx_dot/render.sh <id> [name]      # v13/work/<id>/<name>.json -> <name>.mov (ProRes 4444 + alpha), validates first
v13/gfx_dot/preview.sh <overlay.mov> <bg.mp4> <outdir> [step=0.4]
node v13/gfx_dot/validate.mjs <gfx.json>   # contract check (render.sh runs it; exit 1 on errors)
node v13/gfx_dot/cuts.mjs <gfx.json>       # JSON: cut times of all cover transitions + window holds + interlude opaque spans
```
Composition `DotOverlay`: 1080x1920, 30 fps, transparent, length `round(duration*30)`. Render = `remotion render src/index.ts DotOverlay` with `--codec=prores --prores-profile=4444 --pixel-format=yuva444p10le` through `tools/slot.sh heavy 3` (ffprobe reports `yuva444p12le`; alpha is real 0..255). Composite: `[bg][ov]overlay=format=auto:shortest=1`. Chrome headless shell comes from `~/.cache/v13-remotion` (setup.sh). All motion is a pure function of the frame number (no `Math.random`, no `Date`); randomness = `mulberry32(seed)` in `src/dot/anim.ts`.

All times are **seconds on the final video timeline**, unless a field says "after item.t".

## 1. Top level (`gfx.json`)

```json
{"fps":30, "duration":56, "style":"dot",
 "header":{"left":"ABOUT FOOTBALL","right":"6 DEC 2026 · TITLE RACE"},
 "beat_times":[0,7.5,13.2,18.0,23.7,30.3,38.0,46.9],
 "hide_subtitle_ranges":[[t0,t1],...],
 "captions":[{t0,t1,text,hi?}], "items":[...], "subject_tracks":[{id,t0,t1,track:[{t,cx,cy,w,h}]}]}
```
| key | meaning |
|---|---|
| `fps` | 30 (validator error otherwise) |
| `duration` | video length, s |
| `style` | `"dot"` (warn if missing) |
| `header.left/right` | defaults for the `frame_furniture` item (item props win). Not drawn without a `frame_furniture` item |
| `beat_times` | 8 ascending start times of the 8 story beats; default for `frame_furniture.beat_times` |
| `subtitle_hi` | `"yellow"` (default) or `"white"`. The Impact subtitle `hi` words use #FFE14D (owner rule v13 #1, BRIEF/PLAYBOOK); `"white"` switches the highlight off. The yellow is the ONE documented non-palette colour; DOT_STYLE section 2 still says "plain white" and needs a separate amendment (not in this lane) |
| `hide_subtitle_ranges` | builder-computed ranges where subtitles are hidden. The overlay **also derives** hidden ranges itself (section 4) and unions both |
| `captions[]`, `subject_tracks[]` | exactly as in `gfx/PROPS.md` (Impact subtitles; tracks smoothed by the overlay, sigma 0.16 s) |
| `items[]` | `{type, t, len, props}`; visible for `t <= time < t+len` (components get the GLOBAL frame; local time is `frame/fps - t`) |

Item order in the array does not matter. Unknown `type` = validator error (the overlay ignores it).
**Tolerant reader:** transition fields (`kind, anchor, anchor_out, theme, mode, hold, seed, label, grid`) written at item top level are merged into `props` (validator warns). Canonical location is `props`.

## 2. Z-order (bottom to top) and tokens

1. `frame_furniture`, **scrim part** (the soft ink veils at the top and bottom; hidden during quiz ask / think+reveal / end_card / window-hourglass, NOT on interludes)
2. HUD items: scorebug, goal_banner, player_tag, ball_marker, stat_row, prob_bars, rumour_card, transfer_card, rating_badge, lower_third, hook_title, source_card, end_card
3. `hero_word`
4. **Subtitles** (Impact, plain; hidden per section 4)
5. `interlude`
5b. `frame_furniture`, **text part** (header, counter, chapter label) drawn ABOVE the interludes so they stay visible on ink and paper scenes; its colours follow the interlude theme (`ctx.mix`: ivory 80 % on footage, mute #8E8E8E on ink, mute #6B6B6B on paper)
6. `quiz_card`
7. `transition` (always on top)

The overlay injects a `FrameCtx` (`{mix:{ink,paper}, heroDim, part}`) and `__paper` ranges into the items; builders never write them.

Tokens (`src/dot/tokens.ts`): `dot #FF5620`, `ink #070707`, `paper #EDEDED` (edge `#D9D9D8`), `ivory #F4F1EA`, mute `#8E8E8E` (dark) / `#6B6B6B` (light); status green `#2ECC71`, amber `#FFAA1E`, RUMOUR = dot. Fonts: **Poppins** 400/500/600/700/800 (`public/fonts`), **Impact** only for subtitles. No neon, glow, gold. Zones: safe x 48-1032, y 140-1500, right edge x>960 empty when y>1000; subtitle band y 1160-1420; hero upper block y 300-700, left x=72; header y~160, counter y~1460; cards must end above y 1140.
Shared code for lanes: `Dot` (`src/dot/Dot.tsx`), `useItemTime(item)` / `itemTime()` (`useItemTime.ts`, `timing.ts`), easings (`anim.ts`: `expoOut cubicOut cubicInOut expoIn expoInOut springNoOvershoot dropBounce stagger progress countUp mulberry32 hashSeed`), `microStyle`/`DebugStub` (`common.tsx`), `StatusPill`.

Every component receives `{item, frame, fps, tracks}` (`frame` global). `useItemTime(item, enterSec=0.45, exitSec=0.25)` returns `{t (local s), f, lenS, p (0..1), enter (expo-out), exit (cubic-in, 0 while holding), a = enter*(1-exit)}`.
Stubs (`transitions/`, `type/`, `hud/` `index.tsx`) render **null** unless `props.__debug` is truthy.

## 3. New items

### 3.1 `transition`
`{type:"transition", t, len, props:{kind, anchor?, anchor_out?, theme?, mode?, hold?, seed?, label?, grid?, fill?, stay?, covers_cut?, end?}}`

| prop | values / default | notes |
|---|---|---|
| `kind` | `dot_wipe` `hourglass` `halftone` `streak` `card` (required) | |
| `anchor` | `{x,y}` px or `{track:id}`; default frame centre `{540,960}` | origin of dot_wipe / halftone; `{track}` follows the smoothed subject track |
| `anchor_out` | same; default = `anchor` | dot_wipe: where the dot shrinks to in the NEW shot (the dot then becomes the marker) |
| `theme` | `ink` (default) / `paper` | colour of the cover |
| `mode` | `cover` (default) / `window` | `window` only for `hourglass`: think-time hold WITHOUT a cut |
| `end` | window only: `cover` (default) / `open` | `cover`: the window pinches to total ink 0.75-0.35 s before the last frame and fades out in the last 0.15 s (len = `think_s + 0.25`); `open`: reopens over 0.5 s (len = `think_s + 0.6`) |
| `fill` | `dot_wipe` only: `dot` (default) / `theme` | `dot`: the whole disc and the covered frame are solid `#FF5620`; `theme`: ink or paper disc with a dot-colour ring |
| `stay` | `dot_wipe`, s, default 0.3 | how long the shrunken dot stays (capped to 45 % of the second half) |
| `covers_cut` | `streak` only, default **true** | true: 10 soft full-width ink bands make a total cover on the contract frames, label stays on top; false: old partial mode (no hidden cut) |
| `hold` | cover only; s of TOTAL cover centred on the cut; default **0.1**, allowed 0.067-0.2 | validator error outside the range |
| `seed` | number, default 1 | particles / streak positions |
| `label` | streak only | text smeared across (RGB-split on the label only) |
| `grid` | halftone px, default 36 | |

**CUT RULE (binding).** The builder places the shot cut at `cutTimeOf(item) = t + len*0.5` (`timing.ts`; `cuts.mjs` prints them). The overlay is **totally opaque (alpha 255 on every pixel)** for the frames `coverFrames(item)` = `[cutF - floor(n/2), +n)` with `cutF = round(cutTime*30)` and `n = round(hold*30)` (default 3 frames: `cutF-1, cutF, cutF+1`). So the old shot ends and the new shot starts inside total cover whatever the sub-frame rounding. Choose `t,len` so `(t + len/2) * 30` is an integer (validator warns). Covered window <= 0.2 s (error if `hold` > 0.2). Between two cover cuts >= **4.0 s** (error) and **6.0 s** recommended (warn below; about one cover per 6 s). Warn if a cut is within 0.5 s of video start/end. Local progress `useItemTime(item).p === 0.5` is the cut instant for the component.

Default lengths and motion (all eased expo/cubic, deterministic, no flash/shake):
| kind | `len` | motion (p = local progress) |
|---|---|---|
| `dot_wipe` | 0.6-0.8 | 26 px `dot` pops at `anchor` (p 0 to 0.08) then grows with expo-in to a circle covering the frame by p=0.5-hold/2 (0.30 s); hold; shrinks from `anchor_out` back to a 26 px dot by p=1 (0.30 s). Dot stays on as the player marker |
| `hourglass` (cover) | 1.0 | two `ink` wedges (hourglass silhouette, apex at the neck) close from top/bottom (0.4 s) with a stream of `dot` particles falling through the neck, widen to total cover for the hold, open (0.4 s) onto the new shot |
| `hourglass` (window) | `think_s + 0.25` (`end:"cover"`) | 0.5 s close, hold, then a pinch to total ink ending at `t_reveal` (+0.1) and a 0.15 s fade-out. **No cut.** The window (y 330-1590, footage at 22 %) shows footage; the ink wedges stay outside; sand mound grows, funnel drains; no thread |
| `halftone` | 0.8 | 36 px dot grid grows radially from `anchor`, dots swell until they merge into `theme` colour at the cut (total cover), then shrink away in the new shot; footage is visible through the dots at p~0.3 |
| `streak` | 0.6 | thin horizontal rules slide across with motion blur, `label` smears sideways (RGB-split on the label only, cyan for the first 3 frames of the in-smear), ink slabs close to total cover at the cut (default) and slide out; the label stays readable on top of the slabs |
| `card` | 0.5 | a 2 px `dot` rule draws across (0.2 s) then the panel closes over the frame in `theme` colour; hands over to an `interlude` with `enter:"cut"` whose `t` equals the card's cut time (+-2 frames) |

`mode:"window"` quiz rule: for a quiz the **builder adds** `{type:"transition", t: quiz.t + t_think, len: think_s + 0.25, props:{kind:"hourglass", mode:"window"}}` (default `end:"cover"`; with `end:"open"` use `len: think_s + 0.6`). Validator error if a quiz has none starting within +-0.12 s of `t_think`, or if the end is not `t_reveal + 0.25 +-0.12` (`cover`) / `t_think + think_s + 0.6 +-0.12` (`open`). Window transitions are not cuts and are excluded from the 3.5 s spacing rule (warn if they overlap a cover).

### 3.2 `hero_word`
`{type:"hero_word", t, len, props:{kicker?, hero, sub?, dot?, pos?, accent_word?, theme?, trigger_word?, count?, echoes?}}`
| prop | default | notes |
|---|---|---|
| `hero` | required | ONE word or number (`75 %`, `GOAL`, `4 draws` ok). Poppins ExtraBold, **fit size 150-220 px** on one line in x 72..1008; if it cannot fit at 150 px and has a space, two lines at 120 px; longest word must fit at 120 px (validator error) |
| `kicker` | none | <= 3 words, Poppins Medium, mute, sentence case, above the hero |
| `sub` | none | Poppins Medium 30 px mute (source/date/unit) below the hero, preceded by a 90 px x 2 px `dot` rule |
| `dot` | `period` | which glyph is the dot: `period` (full stop after the hero), `ampersand` (the `&` in `hero` or `accent_word`), `letter:<i>` (glyph i of hero, e.g. `o`/`0`/`i` becomes the dot), `none` |
| `pos` | `upper` | `upper`: left aligned x=72, top y=300 (block y 300-700) on a 0-45 % `ink` scrim; `center`: block centred on x=540, middle y=720 |
| `theme` | `ink` | `ink` = ivory text on dark scrim; `paper` = ink text |
| `trigger_word` | none | informational: the spoken word this hero is tied to (builder resolves it into `t`) |
Timing: letters rise 24 px with 45 ms stagger + opacity (<= 0.45 s); the dot drops last in 0.22 s (`DROP_S`, one settle, no overshoot) and is in place by about `t + 0.45` for word heroes; 2 outlined ghost-echo copies **emerge below the sub block** (not through it: they start at the block bottom + 40 px and drift up 34 px over 0.4 s, alpha 0.85 then 0.4); numeric heroes with `count:true` count up 0.75 s (`COUNT_S`), the dot lands at count end - 0.15 s; exit 0.2 s. Three type ranks: kicker, HERO, sub. Hold >= 1.5 s (warn below; facts >= 2 s) and **>= 2.4 s (validator error)** for `hero_word`. **At most one hero_word per 2.5 s (start to start; validator error).** A count-up hero (or interlude) must not pass through a number equal to a quiz option or answer before the reveal (validator error). Never overlapping an interlude; the subtitle for the hero's word is suppressed or shown after the hero leaves (validator warns on a caption repeating the hero while on screen). Do not start/hold a hero across a cover cut (warn).

### 3.3 `interlude`
`{type:"interlude", t, len, props:{theme?, kicker?, hero, sub?, dot?, rule?, accent_word?, enter?, trigger_word?}}`
Full-bleed opaque card (`ink` solid, or `paper` with the soft vertical vignette `#EDEDED` centre to `#D9D9D8` edges) replacing the picture for 1.2-2.0 s (warn outside 1.2-2.2). Same type system as hero_word, centred (`pos:center` geometry), `rule:true` draws the 90 px `dot` rule. `enter:"wipe"` (default): rule draws 0.2 s + panel wipes in 0.25 s (opaque from t+0.45); `enter:"cut"`: opaque from the first frame, use right after a `card` transition whose cut equals `t`. Exit: reverse wipe 0.3 s (opaque until t+len-0.3). **`theme:"paper"` (fix round, G5) never wipes:** it grows from a 26 px dot at (540, 960) into a full-frame circle (`clipPath circle(R*sqrt(e))`, e = smoothstep over 0.41 s from t+0.04, i.e. >= 8 frames of growth, with a 5 px `dot` ring on the edge) and shrinks back the same way over `PAPER_EXIT_S` = 0.45 s, so paper is opaque from about t+0.45 until t+len-0.45 and there is no one-frame white flash. `ink` keeps the wipe. A shot cut may sit anywhere in the opaque span (`interludeOpaque()`). Subtitles hidden for the whole item; frame furniture fades. Interludes must not overlap each other (error). Only for: quiz question, key number, think-time, end card (DOT_STYLE section 5).

### 3.4 `frame_furniture`
`{type:"frame_furniture", t:0, len:duration, props:{header_left?, header_right?, beats?:8, beat_times?:[...8]}}` exactly one per video.
Header at y~160: left (default `ABOUT FOOTBALL`) at x=72, right `{DD MMM YYYY} · {TOPIC}` right-aligned to x=1008, Poppins Medium 22 px, tracked 0.18 em caps, mute at 70 %. Counter at y~1460, x=72: `03 / 08 •`, dot in `dot` colour; index = number of `beat_times` already reached (clamped 1..beats); the dot ticks right with a 0.2 s ease at each beat start. Optional `chapter_names` (one per beat) draws a right-aligned micro label at the counter y (same style, fade on beat start). The top scrim is 50 %. Fades out (0.2 s) during quiz ask, quiz think+reveal, end_card and the window hourglass (`furnitureHiddenRanges`). **It stays on interludes** (round 2; reference B keeps header and counter on light and dark scenes): the text part is drawn above the interlude layer in mute-on-ink / mute-on-paper colours, the scrim part is skipped there. The header dims while a `hero_word`/`hook_title` is up (`heroDim`). The chapter label sits on the counter line (`03 / 08 • PLAYER`, x from 72); the bottom-right corner stays empty. `beat_times` must have `beats` entries (error otherwise).

### 3.5 `ball_marker`
`{type:"ball_marker", t, len, props:{track, label, sublabel?, status?}}` replaces the gold player tag. Ring (44 px) + 14 px `dot` at the head of the tracked player: `(cx*1080, (cy - h/2)*1920 - 36)` on the smoothed track; the nameplate hangs from it on a 2 px rule (56 px): `label` Poppins SemiBold 34 px, `sublabel` Medium 22 px mute, optional `status` pill (`StatusPill`). Plate clamped to x 48-1032 (x <= 960 when its bottom is below y 1000), y >= 140. **While a quiz pill or the answer chip is up the ring/dot is clamped to y >= 330** (`PILL_CLEAR_Y`, ramped in/out over 0.2 s; fix round G8): the ranges come from `quizPillRanges(items)` = `[t+t_pill, t+t_think+0.2)` and `[t+t_reveal+reveal_large_s+0.2, t+len)`, injected by `DotOverlay` as `__pill`. When the real head is more than 120 px above the clamped dot the marker fades out (60 px ramp) instead of pointing at nothing, so the plate never sits under y 296 while a pill is visible. The validator warns when the head y is below 300 inside those ranges. Enter 0.35 s (dot pops, ring expands, rule draws, plate fades), exit 0.25 s. `track` must exist (error); item must lie inside the track range (warn). Legacy `player_tag` stays supported for compatibility (re-skinned to the same look, no gold).

### 3.6 `quiz_card`
`{type:"quiz_card", t, len, props:{question, question_short, options:[{key:"A",text},{key:"B",text},{key:"C",text}], correct:"A|B|C", answer_text, answer_source, t_opt:[tA,tB,tC], t_pill, t_think, t_reveal, think_s?:2.5, reveal_large_s?:2.0, answer_sub?}}`
`t` = card enter (first option/question word). **All of `t_opt, t_pill, t_think, t_reveal` are seconds AFTER `item.t`** (builder resolves trigger words to whisper times and subtracts `t`), strictly ordered `0 < t_opt[0] < t_opt[1] < t_opt[2] < t_pill < t_think < t_reveal < len` and `t_reveal - t_think >= think_s` (errors). `len` = through the end of the reveal (about `t_reveal + 3.3`); `reveal_large_s` default **2.0** (fix round G9), **minimum 1.5 (error)**, warn above 3.0; `t_reveal + reveal_large_s <= len` (error). Exactly 3 options with keys A,B,C, <= 18 chars/4 words; question <= 6 words; `question_short` <= 22 chars; `answer_source` dated (warn). `answer_sub` (optional, non-empty string, warn > 28 chars): short line under the reveal hero (e.g. `58.8 %`); when given, `answer_source` moves to a micro line below it. **All supplied text is rendered verbatim (G3):** the question, `question_short`, options and answers are never lower-cased or re-cased (the validator warns when a question is all lower case).

Phases (DOT look: Poppins ExtraBold question; rows with hollow circles + `dot` accents):
1. **ask** `[0, t_pill)`: **no panel any more** (round 2): a 62 % ink gradient scrim, a kicker, the question as a hero-style block (Poppins ExtraBold, <= 2 lines, red `?`) and three rows A/B/C (hollow circle + letter + value, hairline), rows x 72..952 (the hairlines end left of the right-hand zone), rows appear at `t_opt[k]`, held >= 2 s. **One uniform option size (G2):** `uniformFit` picks the largest size <= 60 px at which all three option texts fit 760 px, used for every row. Subtitles hidden, header/counter hidden. The pill morph is a solid ink pill (also on paper).
2. **pill** `[t_pill, t_think)`: shrinks to `Q · {question_short} · A B C` at **x 72, y 206-270** (below the header), 70 % opacity. Anything else wanting y 206-290 (scorebug default y=206) must move: validator warns.
3. **think** `[t_think, t_reveal)`: the builder's `hourglass`/`window` transition (from `t_think`, `len = think_s + 0.25`) draws the window (y 330-1590, footage at 22 %). The quiz is drawn in two layers: `QuizCard` (under the transitions: scrim, ask panel, pill, reveal card, chip) and **`QuizTop` (above the transitions, so the plates and numerals stay bright)**: three **option plates** with one uniform text size (G2, `plateLayout`): **row mode** 270 x 124 at y 1395 (x 120..958, centres 285 apart, text <= 48 px, min 34 px) when all three fit, otherwise **stack mode** 760 x 76 plates at x 160, y 1262 / 1350 / 1438 (text <= 46 px); a letter chip plus the option value, chip text fitted <= 28 px; the highlighted plate is filled `dot` (fill radius `hypot(w,h)+20`) with ink text so it stays readable; `data-plate-mode` / `data-plate-size` attributes on the layer, ivory numerals **3 - 2 - 1 at 270 px** (centre 540, 575; one numeral per `think_s/3` from `t_think`, i.e. 0.83 s at 2.5 s, no early start), and a red `dot` **pendulum** from the neck (rope 330 px in row mode, 236 px in stack mode, swing decaying to 40 %, phase anchored so it starts at an extreme; G4: the rope retracts over 0.5 s ending at `t_reveal - 3/30` and the dot shrinks from 15 px to a 5 px grain resting at the **neutral neck centre (540, 960)**, never above an option). There is no countdown ring and no thread. Subtitles hidden, no SFX.
4. **reveal** `[t_reveal, t_reveal+reveal_large_s)` (fix round G1/G9, frame-exact): with `trF = round(t_reveal*30)` (the builder's reveal cut), the window pinches over 8 frames to total ink on frames `trF-3 .. trF` (4 frames = 0.13 s <= 0.2 s), ink is 50 % on `trF+1` and gone on `trF+2`. The overlay injects the quiz's absolute `t_reveal` as `__reveal` into the matching window transition. From `t_reveal` a **dimmed veil** (65 % ink full-frame plus a feathered 45 % band behind the text, footage stays visible) carries the settled HERO `{correct} · {answer_text}` with a red full stop (one line when it fits >= 64 px), sub = `answer_sub` or `answer_source`; the letter and answer are legible by `trF+2` (<= t_reveal + 0.1 s). No count-up. The ball (regrown to 15 px) flies from the neck to the correct plate (flight starts `t_reveal + 0.3`, 0.6 s); the plate fills `dot` with a check at `t_reveal + 0.85`, the others dim to 35 %. Subtitles hidden for `[t_reveal, t_reveal+reveal_large_s+0.4)`. At `t_reveal + reveal_large_s` the veil, hero **and the plates** leave together over `REVEAL_EXIT_S` = 0.4 s (>= 0.3 s, 14 px lift); then the compact dot-filled chip `B · 61 %.` sits at the pill position and subtitles return for the closer line.
The answer must not appear before `t_reveal`; correct letter in JSON = highlighted row = spoken letter.

## 4. Derived visibility rules (`timing.ts`, shared by overlay, validator, builder)
- **Subtitles hidden** (hard hide, no fade): `hide_subtitle_ranges` + every `interlude` span + quiz ask `[t, t+t_pill)` + think `[t+t_think, t+t_reveal)` + reveal-large `[t+t_reveal, t+t_reveal+reveal_large_s+REVEAL_EXIT_S)`. Use `subtitleHiddenRanges(items, extra)`. A caption fully inside is simply not drawn (validator reports how many).
- **Furniture hidden** (0.2 s fade): quiz ask, quiz think..end, end_card, window-hourglass (`furnitureHiddenRanges`). Interludes no longer hide it (round 2). Also exported: `interludeMix`, `paperRanges`, `heroRanges`.
- **Opaque spans the builder may cut inside**: cover transitions (`coverFrames`), interludes (`interludeOpaque`, theme-aware: paper exits over 0.45 s).
- **Quiz pill ranges** (`quizPillRanges`): pill `[t+t_pill, t+t_think+0.2)` and chip `[t+t_reveal+reveal_large_s+0.2, t+len)`; used by the marker clamp and its validator warning. The end_card furniture-hidden range runs 1 s past the end so the header never fades back on the last frame.
- Constants (`timing.ts`): `REVEAL_LARGE_DEFAULT_S` 2.0, `REVEAL_LARGE_MIN_S` 1.5, `REVEAL_EXIT_S` 0.4, `REVEAL_PINCH_F` 8, `REVEAL_INK_PRE_F` 3, `REVEAL_INK_FADE_F` 2, `END_FADE_DEFAULT_S` 0.45, `PAPER_EXIT_S` 0.45.

## 5. Legacy items (re-skinned in DOT tokens)
`scorebug goal_banner player_tag stat_row prob_bars rumour_card transfer_card rating_badge lower_third hook_title source_card end_card`: props exactly as `gfx/PROPS.md` (types in `src/dot/types.ts`), ink panels 86 % over footage, Poppins, `dot` accents, **no gold**, status pills per tokens, validators unchanged (sources required, prob_bars needs source+date, ratings need source, card bottoms <= 1140). `hook_title` and `end_card` use Poppins ExtraBold in DOT (Impact stays subtitles-only). `end_card` last 1.2 s, final frame echoes frame 1.

Fix-round changes to legacy items:
- `stat_row` (G6): multi-cell cards **never count up**; every cell appears at its final value (slide + fade, 0.1 s stagger). Count-ups remain only for single hero numbers (`hero_word count:true`, `rating_badge`).
- `prob_bars` (G7, variant `hero`): rows are drawn **in the given order** (never sorted); `rows[0]` is the hero number; `rows[0].sub` (e.g. `1/3`) is the hero sub, otherwise `source · date`; every other row shows its percentage with its `sub` (26 px, ivory 70 %) right-aligned underneath; the whole card sits on an ink panel x 48..956 (right edge left of the Shorts button zone). Row props: `{label (required), value (number, required), display?, sub? (string, warn > 12 chars)}`; `variant` must be `hero` or `card`.
- `end_card` (G10): `fade_out_s?` (default 0.45, error outside 0.1-1.0, warn above 60 % of `len`); the card fades to **alpha 0 on the last frame** of the item (and the whole overlay returns nothing on the final video frame while an echo end card is up), so the loop frame is pure footage. Warn when the end card does not end at the duration.

## 6. Validator (`validate.mjs`) summary
Errors: fps != 30; `fill` not `dot|theme`, `end` not `open|cover`; bad duration; unknown type; missing required props; caption `t1<=t0` / bad `hi`; unknown track refs; transition `kind/mode/theme/anchor` invalid, `hold` outside 0.067-0.2, window mode on non-hourglass or `len < 1.2`; cover cuts < 4.0 s apart; `hero_word` shorter than 2.4 s; `prob_bars` / `source_card` shorter than 3.0 s; `reveal_large_s` < 1.5 or not numeric; `answer_sub` empty / not a string; `end_card.fade_out_s` outside 0.1-1.0; `prob_bars` row without label / non-numeric value, bad `variant`; counted-up hero or interlude passing through a quiz option/answer value before the reveal; hero_word dot index/ampersand invalid, hero cannot fit, two hero_words < 2.5 s apart; interludes overlapping; quiz: not exactly 3 options with keys A,B,C, bad `correct`, missing answer fields, `t_opt/t_pill/t_think/t_reveal` not ordered / `t_reveal >= len` / think gap < think_s, no matching hourglass window transition (start `t_think` +-0.12; end `t_reveal + 0.25` +-0.12 for `end:"cover"`, `t_think + think_s + 0.6` +-0.12 for `end:"open"`); > 1 quiz or furniture; `beat_times` count != `beats`.
Warnings: cover cuts < 6.0 s apart; streak with `theme:"paper"`; ball_marker head y < 300 inside the pill window; caption > 6 words / 34 chars; transition cut off the frame grid or within 0.5 s of start/end; cover `len` outside 0.4-1.6; hero > 9 chars, > 3 words, kicker > 3 words, hold < 1.5 s, estimated bottom > 1140; hero spanning a cut, overlapping an interlude, or repeated by a caption; interlude `enter:"cut"` without a card transition (or the reverse); scorebug in the quiz pill zone; option/question length; undated `answer_source`; items outside [0,duration] or outside safe zone; legacy card bottoms > 1140.
`cuts.mjs` output: `{fps, cut_times:[...], cuts:[{item_t,len,kind,cut,cut_frame,covered:[a,b],covered_frames:[f0,f1)}], window_holds, interlude_opaque_spans}`.

### 6b. Rules added in round 2
Errors: any two transitions (covers AND the think window) closer than **3.5 s** (`MIN_ANY_TRANSITION_GAP_S`: a quiz tail needs live footage before the hourglass); a **paper** interlude / paper card ending less than **3.0 s** before the think window (`PAPER_THINK_GUARD_S`: white to black in 0.2 s). Warnings: more than one paper interlude per video; an interlude or hero `sub` visible for less than 2.0 s (`len - 0.6`; use len >= 2.6); streak cover `len` < 0.8 s. New optional props (types in `types.ts`, accepted by the validator): `avoid:{x,y,w,h}` on `hook_title`/`hero_word` (the block moves out of a face box, clamped to y 190..1140; the demo hook uses it), `scrim` (0..1 ink veil strength under hero text, default 0.62 on footage), `prob_bars.variant` (`"hero"` default: leading number as the hero + one thin bar per row, no card; `"card"`: the old feathered ink card), `streak.fringe` (opt-in cyan RGB fringe), top-level `subtitle_hi`.

### 6c. Rules added in the fix round
Warnings: `reveal_large_s` > 3.0; `answer_sub` > 28 chars; question all lower case; `prob_bars` row `sub` > 12 chars; `end_card.fade_out_s` > 60 % of len or end card not ending at the duration; ball_marker head y < 300 inside `quizPillRanges`; **G11:** a `hero_word`/`hook_title` overlapping in time with any `stat_row`, `prob_bars`, `rumour_card`, `transfer_card`, `source_card`, `goal_banner`, `rating_badge` or `lower_third` (one text card at a time); a `lower_third` overlapping the quiz rows region (y ~656-1008) during the ask `[t, t+t_pill+0.35)` (move it after the pill or set `props.y >= 1038`).

Builder rules (not machine-checked): a freeze-frame base must be picked with < 1 % pixels within 25 degrees of the dot hue (saturation > 0.45, value > 0.35) so the ball does not vanish into the picture; a push-in on a freeze must be sub-pixel (PIL, see `demo_s7.py`), not an integer `zoompan`; the loop frame (last video frame = first frame of the hook shot) is built by holding frame 0 under the end card; tag every ffmpeg output `bt709 / tv` (`setparams`).

## 7. Examples
- `tools/zone_check.py <overlay.mov> <gfx.json>`: reads the RGBA of the right-hand zone (x > 960, y > 1000) and fails on any alpha > 170 outside interludes, covers, the quiz think..end and the end card (threshold 170 because the 62 % ask scrim is a full-width veil of alpha 158 by design; `--thr 150` also lists it).
- `tools/stills.sh <gfx.json> <frames> <outdir> [base.mp4]`: render only a frame range (heavy slot) and composite it over the base for a quick LOOK.
- `examples/smoke.gfx.json`: 3 s (frame_furniture + 2 Impact captions + one debug stub). Rendered to `v13/work/_dot_test/smoke.mov`.
- `examples/demo_dot.gfx.json`: the 36.2 s demo (see DEMO.md), regenerated by `work/_dot_test/demo_make_gfx.py`; 0 errors, 3 warnings (incl. its `reveal_large_s` 3.2 > 3.0).
- `examples/bad.gfx.json`: deliberately broken (15 errors, 8 warnings expected; exit 1): validator negative fixture.
- `examples/fixround.gfx.json`: 29 s fix-round fixture (stack-mode quiz with `answer_sub`, `reveal_large_s` 2.0, window at 21.0 len 2.75, lower_third in the ask, ball_marker with a high head, prob_bars with row subs in given order, stat_row + overlapping hero_word, paper interlude, end_card `fade_out_s` 0.45). 0 errors and exactly 3 intended warnings (marker head, G11 hero/stat_row, G11 lower_third/rows).
- `tools/render_any.sh <gfx.json> <out.mov> [frames]`: validate + render any input to any path (ProRes 4444 alpha, heavy slot), for QA renders outside `work/`.
- `examples/contract.gfx.json`: 56 s, 7 transitions (all five kinds + window hourglass), 3 hero_words, interlude (`enter:"cut"` after a `card` transition), ball_marker, stat_row, quiz_card with all times, end_card. Validates with 0 errors and 8 warnings (spacing + fix-round G11/marker); `cuts.mjs` gives 6 cuts (7.5, 13.2, 18.0, 23.7, 30.3, 38.0 s).

## 8. Lane ownership (after the architect phase)
`src/dot/transitions/**` (B3), `src/dot/type/**` incl. `Subtitles.tsx` (B2), `src/dot/hud/**` (B1). Shared files (`tokens.ts`, `anim.ts`, `timing.ts`, `types.ts`, `registry.ts`, `DotOverlay.tsx`, `validate.mjs`, this file) belong to the architect: request changes instead of editing in parallel.
