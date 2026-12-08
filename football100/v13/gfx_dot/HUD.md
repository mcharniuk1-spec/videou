# HUD (DOT re-skin) — props, quiz contract, rules for the builder

Source: `src/dot/hud/`. Example: `examples/hud.gfx.json` (40 s, 14 items, validates 0 errors / 0 warnings).
Look: ink panels (86 % opacity, radius 24), thin ivory rules, the red dot (#FF5620) as protagonist and full stop,
Poppins ExtraBold hero text, tracked micro-caps. No neon, no glow, no gold. Props are identical to the legacy contract
(`gfx/PROPS.md`, `PROPS_DOT.md`). All motion is a deterministic, eased function of the frame number.

## Items

| Item | Props (unchanged) | Notes |
| --- | --- | --- |
| `scorebug` | home, away (code, color), score, scoreFrom?, clock?, clockFrom?, comp?, y? | Default y = 206. Club colour is one 30x4 px rule under the code. Red dot next to the clock. Score and minute count up. Slide-in 90 px. While the quiz pill is up the builder must set `y >= 290`. |
| `goal_banner` | scorer, minute?, assist?, score?, home?, away?, label?, y? | Clip-path wipe in and out. Red full stop after the scorer. Name auto-fits (`fitHero`). |
| `stat_row` | label, value, prefix?, suffix?, ... | **Fix round (G6): no count-up**; each cell slides/fades in at its final value (0.1 s stagger). Prefix and suffix are dot-coloured. |
| `prob_bars` | rows with value (also `"75 %"` with a space) | Leader bar = dot colour. Others = ivory at 30 %. The bars wipe in; the **numbers no longer count up** (the final `display` or `"{value} %"` cross-fades in, so a bar can never pass through a quiz option value). Min hold 3.0 s (validator error), and it must be alone on screen (no `source_card`, no caption). **Fix round (G7):** rows in the given order, `rows[0]` = hero, `row.sub` under each percentage (hero sub for rows[0]), ink panel x 48..956. |
| `rumour_card` / `transfer_card` | headline, status, source, date, ... | Shared layout (`TransferLike`). Status pill top left. Source line printed. |
| `rating_badge` | value, source | Returns nothing without a `source` (no unsourced ratings). |
| `status_pill` (component) | status | CONFIRMED / OFFICIAL green. REPORTED amber. RUMOUR / MARKET = dot-red outline. |
| `ball_marker` | track, label, sublabel?, status?, min_y? | See "BallMarker" below. |
| `player_tag` (legacy) | track, name, pos, number, rating?, lift? | Same look as the marker. Chip only when `rating.source` exists. |
| `quiz_card` | see below | One moving panel. |

## BallMarker

* Ring (44 px) + red dot at the head of the tracked subject. The path is the smoothed track (gaussian, sigma 0.16 s).
  Dot and ring are clamped inside SAFE (x 48..1032, y 140..1500).
* Enter: dot pops to 1.86x (26 px) in 0.1 s, ring expands, 2 px rule draws, nameplate fades in. Exit 0.25 s.
* Nameplate hangs on a rule (56 px) above the head ("above mode"). Above mode keeps x <= 960 when y > 1000.
* **Y rule vs the quiz pill:** the pill occupies x 72..720, y 206..270. A plate is never above
  `MARKER_MIN_Y = 296` (pill bottom + 26). Override with `props.min_y`. **The ring and dot are clamped too:** while a quiz
  pill is up (`[t_pill, t_think)`, injected by `DotOverlay` as `props.__pill`) the head point is held at
  `y >= PILL_CLEAR_Y = 330`, blended in and out over 0.2 s, so a close-up head never sits on the pill.
* **Side-mode blend:** when the plate would cross `MARKER_MIN_Y`, it blends smoothly (smoothstep over 60 px)
  to the side of the ring (right, or left when the right side leaves the safe zone). No jump.

## QuizCard

Times t_opt[3], t_pill, t_think, t_reveal are seconds AFTER `item.t`.

| Phase | Window | What shows |
| --- | --- | --- |
| ASK | [0, t_pill) | **Round 2: no panel.** 62 % ink gradient scrim, kicker (y 330), the question as a hero-style block (x 72, top 392, Poppins ExtraBold 100-124 px, <= 2 lines, red `?`), three rows (circle + letter + value + hairline, x 72..952, step 120 px) that appear at t_opt[k]. |
| PILL | [t_pill, t_think) | Panel morphs (0.55 s) to the pill at x 72, y 206..270 (70 % opacity): "Q . short . A B C". |
| THINK | [t_think, t_reveal) | `QuizTop` (above the transition layer, so it stays bright): option plates 236 x 124 at y 1395 (x 262 / 540 / 818, letter chip + value), ivory numerals 3-2-1 at 270 px (centre 540, 575; one per `think/3` = 0.83 s from `t_think`), a sand **mound** grows on the floor, pendulum dot from the neck (540, 960): rope 330, swing 54 degrees, decaying with an envelope floor of 0.35 (it never stops dead); in the last 0.5 s the rope retracts and the dot climbs into the neck. No thread, no countdown ring. |
| REVEAL | [t_reveal, t_reveal + reveal_large_s) | The window pinches to total ink. `QuizCard` shows a full-bleed ink card (kicker "The answer", HERO = `answer_text`, red full stop, sub = `answer_source`, rule), centred at y 690, opaque from `t_reveal - 0.05`, readable about 0.3 s after `t_reveal`; no count-up. Meanwhile the ball flies from the neck to the correct plate (from `t_reveal + 0.3`, 0.6 s); the plate fills dot colour with a check at `t_reveal + 0.85`; the other plates dim to 35 %. |
| CLOSER | [t_reveal + reveal_large_s, len) | The card wipes out (0.3 s), then a compact dot-filled chip "B . 61 %." sits at the pill position. |

`qtimes(item, frame, fps)` in `Quiz.tsx` is the one shared timeline helper. `reveal_large_s` default 2.0, minimum 1.5 (fix round).

**Correct-letter guard.** The correct letter is read only when `t >= t_reveal`. Before that nothing depends on it:
no highlight, no data attribute, no pixel. `data-quiz-correct` exists only after reveal. If `correct` is not A, B or C
the card logs one warning and disables the reveal highlight (`data-quiz-guard="bad-correct"`).

**Hourglass-window contract.** The builder adds a `transition` (hourglass window) at `t_think` of length
`think_s + 0.25` with the default `end:"cover"` (validator: it must start at `t_think` and end at `t_reveal + 0.25`, +-0.12;
with `end:"open"`: `think_s + 0.6`). The window is drawn ABOVE `QuizCard` but BELOW `QuizTop`: neck (540, 960), ceiling 330,
floor 1590, `D = 630`, top width 420 (see TRANSITIONS.md). The pendulum, numerals and plates are drawn by `QuizTop` on top
of the window, so the dim layer (footage at 22 %) never greys them.

## Rules for the builder / architect

1. Never schedule a `ball_marker` or `player_tag` during the quiz ASK, THINK or REVEAL windows (or set `min_y` explicitly). During the PILL phase the marker is clamped by `PILL_CLEAR_Y` (see BallMarker).
2. Move `scorebug` to `y >= 290` while the pill is up.
3. Reconcile MARKET colour: shared `tokens.ts` / `PROPS_DOT.md` list MARKET as amber. This lane follows the lane brief and
   `DOT_STYLE.md` (red outline). Local override is `PILL_COLOR` in `StatusPill.tsx`.
4. The pill geometry follows `PROPS_DOT.md` (y 206..270), not the task text (y 170..240).
5. The old problem (the transition layer dimming the chips and a red thread crossing chip B) is solved: the thread is gone and
   `QuizTop` is drawn above the transition layer. The plates sit on the sand mound on purpose (ink plate, ivory text).
6. The base video must not cut between `t_think` and `t_reveal + 0.25` (the window shows the footage at 22 %). The demo holds a frozen frame.

## Verification (2026-12-06, first pass; the quiz was reworked afterwards, see the next section)

* `tsc` clean. `validate.mjs` on `hud.gfx.json`: 0 errors, 0 warnings.
* Rendered over a real clip with two real subject tracks; frames viewed at every phase boundary.
* Pixel check: no dot-colour pixels in the option rows before reveal (116 frames, t 21.0..32.5, 10 fps, 3-2-1 ring excluded).
  After reveal only row B fills (about 93 %). Rows A and C stay at 0.
* Bounds scan (no furniture): extent x 16..1031, y 189..1335. Only the scorebug slide transients touch x < 48.
  No right-free-zone violation.
* Determinism: two back-to-back renders of HUD + quiz (no furniture) gave identical shasums and 1200 identical framemd5 lines.
  A full composition hash could not be held while another lane edited `FrameFurniture.tsx` mid-render.
* Not tested: audio, subtitles.

## Verification, round 1 fixes (2026-12-06, 36.2 s demo)

* `tsc` clean; `hud.gfx.json` validates 0 errors / 0 warnings (window len 2.85 after the contract change); `bad.gfx.json` 15 errors / 7 warnings.
* Frames viewed (demo frames 825, 855, 870, 885, 893, 900, 912, 925, 990-1056): window geometry, ivory numerals, plates with values on the mound, pendulum retracting into the neck, total ink from frame 888 (alpha 255 on all pixels), reveal card with the red full stop at about t_reveal + 0.3, ball flight to plate B, plate fill with the check, chip after the card.
* Determinism: two renders of the whole demo overlay (1086 frames), identical per-frame md5.
* Not re-run: the old pixel scan for dot-colour pixels in the option rows before the reveal (the sand mound is dot colour and sits behind the plates, so that scan would need a plate-interior mask); the correct-letter guard was not changed but not re-tested against the new plates; the `end:"open"` window with the new `QuizTop` timing was only validated, not rendered; `scorebug` y rule not re-checked.

## Round 2 changes (2026-12-06)
- **MARKET colour (defect 3).** The MARKET status was drawn in a second, different red in the HUD pill. One map now: `STATUS_COLOR.MARKET = C.dot`, `PILL_COLOR = STATUS_COLOR`. Verified: the hook pill outline and the ball_marker status read #FF5620.
- **Quiz ask** is a hero-style block without a panel (see the phase table). The pill (after `t_pill`) is a solid ink pill, also on paper scenes.
- **Think numerals** change every `think_s/3` from `t_think` (0.83 s at 2.5 s). The earlier start at `t_think + 0.45` is gone, so each numeral holds a full third.
- **Reveal** (frames 893-925 of the demo): the card starts at `t_reveal` (not before: the answer must not appear earlier); kicker "Title odds now?" (the question), hero "B . 61 %." with the red full stop falling in as the last glyph (the dot arrives from above right), lead, then the source line; the ball flies to the correct plate (0.3 s later), plate B fills #FF5620 with a check, A and C dim to 35 %. The answer is readable about 0.3 s after `t_reveal`. The reveal card layer opens at `tr - 0.2` so the window pinch and the card overlap without a gap.
- **prob_bars** default variant `hero`: the leading number is the hero (with the red full stop), one thin bar per row (leader in `dot`), no card; `variant:"card"` keeps the feathered ink card (`ProbCard`). A fact card owns the frame: do not combine it with `source_card` or a caption.
- **Right-hand zone:** the ask rows end at x 952, so no hairline enters the zone x > 960, y > 1000 (found by `tools/zone_check.py` on the first run of this round: 96 frames, fixed).
- Verification: demo frames 15, 60, 75, 100, 160 (ask, pill), 835, 860, 880, 890 (think), 893, 900, 910, 925, 960 (reveal) viewed after the render; zone check OK; two renders identical.

## Fix round (2026-12-07): what changed in the quiz and marker
Authoritative contract: PROPS_DOT.md section 3.6 and 6c. Short form:
- Text is verbatim (no `toUpperCase`/lower-casing of question, `question_short`, options, answers).
- Ask rows and plates use ONE uniform text size (`uniformFit`, `plateLayout`): plates in row mode (270 x 124, y 1395, x 120..958) or stack mode (760 x 76, x 160, y 1262/1350/1438) when a long option would not fit; highlighted plate = dot fill with ink text.
- Pendulum rests as a 5 px grain at the neck centre (540, 960) for the last frames before `t_reveal`; it never hangs over an option.
- Reveal: frame-exact pinch (`trF-3..trF` total ink, `trF+1` 50 %, `trF+2` clear), then a 65 % ink veil (not opaque) with the settled `{letter} · {answer_text}.` hero, optional `answer_sub`; after `reveal_large_s` (default 2.0) the veil, hero and plates leave together over 0.4 s.
- The phase table above (THINK/REVEAL/CLOSER rows) describes round 2; where it differs, this section and PROPS_DOT.md win.
- ball_marker: clamped below the pill for `quizPillRanges` (pill and answer chip), fades out when the head is > 120 px above the clamp.
- Verified on `examples/fixround.gfx.json` and story renders p03/t06 (scratch composites): 4 total-ink frames, legible answer at trF+2, uniform plates, marker plate below y 296.
