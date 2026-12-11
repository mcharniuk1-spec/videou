# PROPS_LUX — v15 items and transitions in `v14/gfx_lux`

Date: 2026-12-11. Adds to `PROPS_DOT.md` (all DOT items still work). Validator: `node validate.mjs <gfx.json>`. Builder: `v15/build15.py` (passes story items through to `gfx.json`).

Some effects have two halves. The **overlay** half (this Remotion project, alpha ProRes) draws type, veils, flashes and streaks. The **footage** half is applied by `build15.py` with ffmpeg on the base picture, from the same `gfx.json` item. An alpha overlay cannot blur or scale what is under it, so the footage half must be done there.

| Effect (owner wording) | `gfx.json` | Overlay half | Footage half (build15) |
|---|---|---|---|
| Background blur + transition into big text | item `blur_type` | dim veil, type resolves out of blur | `gblur sigma=blur`, same in/out ramps |
| Kinetic word slam | item `word_slam` | words slam in, shake, flash | — |
| Light sweep / neon ignite on the hero | `hero_word` props `sweep`, `neon` | band over glyphs, neon flicker + glow | — |
| Zoom-punch flash on music hits | item `zoom_punch` | flash, shock ring, edge pulse | zoom `1+strength`, exp. decay |
| Whip / streak with motion blur | transition `kind:"whip"` | speed streaks + ink smear slab (cover) | directional `avgblur` around the cut |
| Iris / spotlight close | transition `kind:"iris"`; item `spotlight` (`close:true`) | aperture closes/opens with a dot rim | — |
| Odometer roll | item `odometer` | chrome digit drums + progress rail | — |

Captions: `build15` adds every `blur_type` and `word_slam` window to `hide_subtitle_ranges`, because the big type is the caption there.

## Story syntax (v15 stories)

Items go in `lines[].items` with `at_word` or `t_offset`, as in v13. Hero and transition options go in the v13 sugar keys:

```json
"hero": {"word": "22", "trigger_word": "twenty-two", "kicker": "Last season", "sub": "...", "sweep": true, "neon": true},
"transition_in": {"kind": "whip", "dir": "left", "frames": 16},
"items": [{"type": "blur_type", "at_word": "eighty-seven", "t_offset": -0.1, "len": 2.3, "props": {"text": "MINUTE 87", "accent": "87"}}]
```

## Items

### `blur_type` — blur-to-type card (layer `interlude`)

| prop | type | default | meaning |
|---|---|---|---|
| `text` | string, **required** | — | 1–4 words (validator warns above 6). Upper-cased, Anton, auto-fit up to 3 balanced lines. |
| `kicker` | string | — | small dot-colour line above the type |
| `sub` | string | — | source/date line below the type |
| `accent` | string | — | the word drawn in the dot colour |
| `in_s` / `out_s` | s | 0.35 / 0.3 | veil + footage-blur ramps; type starts at 60 % of `in_s`, words 0.06 s apart |
| `dim` | 0..0.85 | 0.5 | veil opacity |
| `blur` | 0..60 | 26 | footage gblur sigma (build15) |
| `y` | px | 760 | block centre |
| `max_size` | px | 250 | largest type size |
| `align` | `center`\|`left` | center | |

`len` ≥ 1.0 s (typical 2.0–2.6). Use one per video, on the line that names the key number or claim.

### `word_slam` — kinetic word slam (layer `interlude`)

| prop | type | default | meaning |
|---|---|---|---|
| `words` | string[1..4], **required** | — | one row per entry; a row may be 2 words ("NINETY DAYS") |
| `at` | number[] | `i*step_s` | hit times (s from item `t`), one per word; sync to the voice word times |
| `step_s` | s | 0.22 | spacing when `at` is absent |
| `y` | px | 820 | stack centre |
| `max_size` | px | 230 | |
| `accent` | index | last | row drawn in the dot colour |
| `shake` | bool | true | decaying jitter on each hit |
| `flash` | 0..1 | 0.35 | white flash peak per hit (0 = off) |
| `veil` | 0..1 | 0.35 | dark radial veil behind the stack |

Each word: scale 2.4 → 1.0 in 5 frames with motion blur. Exit 0.22 s.

### `zoom_punch` — zoom-punch flash on a music hit (layer `transition`)

| prop | type | default | meaning |
|---|---|---|---|
| `strength` | 0..0.25 | 0.08 | footage zoom amount (build15: `zoompan`, exp. decay) |
| `decay_s` | s | 0.28 | zoom decay time constant; footage window = `min(1.2, 4*decay_s)` |
| `flash` | 0..1 | 0.6 | white (or dot) flash peak, decays in ~0.15 s |
| `color` | `white`\|`dot` | white | |
| `ring` | bool | true | dot-colour shock ring |
| `x`, `y` | px | 540, 900 | ring centre |

`t` = the hit (snap to a beat / the stressed word); `len` 0.3–0.5 s. Music rises +3 dB into it (build15).

### `odometer` — mechanical counter roll (layer `hero`; existed in v14, now validated)

`from`, `to` (**required** numbers), `min_digits` (default 2; v15: no forced 3rd leading-zero drum), `back` (snap back to this value after the roll: "denied"), `target` (rail end, default 1000), `rail_from` (rail start value; default shows the last 10 %), `kicker`, `sub`, `y` (default 380), `roll_s` (default 1.1). Pair with SFX `mech_roll`.

### `spotlight` — mono spotlight ring (layer `hud`; existed in v14, now validated)

`x`, `y` (normalized 0..1; default 0.5, 0.42), `r` (px, 230), `label`, `close` (ring tightens over the item = spotlight close), `pulse`. Use with `style.grade: "mono"` for spotlight stories.

### `hero_word` additions

| prop | type | default | meaning |
|---|---|---|---|
| `sweep` | `true` \| `{delay_s, dur_s, width}` | 0.6, 0.55, 0.22 | one bright diagonal band crosses the glyphs (clipped to them) |
| `neon` | `true` \| `{color, flicker_s}` | dot colour, 0.45 | neon-tube ignite: 3 flicker pulses, then a steady glow on the glyph outlines |

v15 layout fix: with the Anton XL hero (300 px), echoes and then size are reduced until the block ends above the subtitle band (y < 1124).

## Transitions (`type:"transition"`)

Cover contract as in `TRANSITIONS.md`: TOTAL cover for `timing.coverFrames` around the cut `t + len/2`.

### `kind:"whip"`
`dir` (`left` default \| `right`), `seed`. Typical 16 frames (`TKIND_FRAMES.whip = 16`). Streaks accelerate, an ink smear slab covers the cut, streaks leave. build15 adds a directional blur (`avgblur sizeX 70 + 40, sizeY 1`) over cut ±0.3 s with alpha ramps. Pair with `whoosh_soft` (peak on the cut).

### `kind:"iris"`
`anchor`, `anchor_out` (`{x,y}` or `{track}`), `stay` (keep closed after the cut: iris-out ending), `rim` (dot-colour rim, default true). Typical 24 frames. A 26 px dot remains at the centre when the aperture is small.

## Timing summary

| kind / item | typical len | builder frames |
|---|---|---|
| whip | 0.53 s | 16 |
| iris | 0.8 s | 24 |
| blur_type | 2.0–2.6 s | — |
| word_slam | 1.6–2.2 s | — |
| zoom_punch | 0.3–0.5 s | — |
| odometer | 2.4–3.0 s | — |

## Alignment with `v15/MOTION_SPEC.md`

`MOTION_SPEC.md` (Palmier lane) did not exist when this engine was built (checked 2026-12-11 ~19:00). `PALMIER_PRESETS.md` §2–3 did, and its built transitions map as follows:

| PALMIER_PRESETS name (§3) | Palmier recipe timing | gfx_lux equivalent |
|---|---|---|
| Zoom punch + blur-out into text (3.1) | scale punch, blur 0→40 over 14 f | `zoom_punch` + `blur_type` |
| Background blur + dim under the type (3.2) | blur 40 held, clears over 12 f | `blur_type` (`blur` 26, `out_s` 0.3) |
| Hero title neon glow + red dot (3.3) | ember shadow `#FF5620` blur 22, `blurIn` | `hero_word` `neon` (+ `dot:"period"`) |
| Whip pan with motion blur (3.4) | motion blur r90 on 3–5 f segments, settle scale 1.15→1 over 8 f | transition `whip` (directional blur cut ±0.3 s) |
| Shake Emphasis caption (§5) | Anton caps, `wordPop` | `word_slam` |
| Footage stencil hero (3.6), tilt-in title (3.8), speed ramp | — | not built here (Palmier-only) |

When `MOTION_SPEC.md` appears, map its effect names to the table at the top of this file; do not rename these props without updating `build15.py` (`fx_windows`, `TKIND_FRAMES`, `HERO_EXTRA`, `TRANS_EXTRA`).
