# v15 · MOTION SPEC — techniques, packs, timing, sound

Date: 2026-12-11. Lane B. Inputs: `v15/PALMIER_PRESETS.md` (what Palmier can do, tested calls), `v14/design_system/DESIGN_SYSTEM.md` (tokens, type scale, neon rules), `v13/DOT_STYLE.md` (cover-the-cut, one transition per beat), `v14/design_system/SFX_LIBRARY.md` (SFX types and levels), `v14/gfx_lux/src/dot/` (Remotion components as of 2026-12-11).
Brief from the owner: grandiose, between HyperX, Nike and Beats ads; big type, background blur, transition **into** text, pathos, clear footage.
All frames are at 30 fps. "Palmier" = MCP recipe (exact calls in `PALMIER_PRESETS.md §3`). "Remotion" = `v14/gfx_lux` item `{type, t, len, props}` in `gfx.json`. SFX levels are dB relative to the VO stem (SFX_LIBRARY §1 rule 8).

## 0. Decisions and conflicts to resolve

1. **Split of responsibilities.** Palmier moves the **footage** (cuts, ramps, punch, blur, whip, grade, music automation). Remotion draws all **branded graphics** (type in design-system px, dot, quiz, subtitles, wipes). Palmier text is the fallback when Remotion is down. Reason: Palmier `fontSize` is not px (≈ px ÷ 2.1) and its text box wraps at the canvas width.
2. **White flash conflict (owner decision).** `DESIGN_SYSTEM.md §6` and `DOT_STYLE.md §4` ban white flashes. Line C's new `word_slam` (`flash: 0.35`) and `zoom_punch` (`color: 'white'`, `flash: 0.6`) default to white flashes. Recommendation: use `zoom_punch {color:'dot', flash:0.35}` and `word_slam {flash:0}` (or ≤ 0.2) by default. Allow a white flash only in pack P2, at most once per video, if the owner approves. GUI *Flash In/Out* follows the same rule.
3. **One transition per beat boundary** (DOT_STYLE §4) still holds. Inside a beat, use hard cuts on the beat grid. Zoom punches are accents, not transitions: ≤ 1 per 3 s.
4. **Neon glow on one element per frame** (DESIGN_SYSTEM §6). In Palmier the glow is the text shadow (`#FF5620`, opacity 0.55, blur 22, offset 0). It is invisible on busy crowd footage, so use it only over a blurred or dimmed plate (T1/T2).

## 1. Technique catalogue

Each row: what it does → Palmier → Remotion fallback → timing → sound.

### T1 · BLUR-TO-TEXT (signature transition "into text")
- **Look:** the shot zooms slightly and dissolves into a soft, dark blur; the big Anton word resolves out of the blur; the word blurs away and the next shot sharpens.
- **Palmier (✅ tested):** on the outgoing clip, `blur` keyframes 0 → 40 over the last 12–14 f plus `scale` 1.10 → 1.24 (position = (1−s)/2). Title text `animation:"blurIn"`. Exit: title `blur` 0 → 30 and `opacity` 1 → 0 over 9–13 f. Incoming clip: `blur` 40 → 0 and `opacity` 0.45 → 1 over 12 f, starting when the title leaves.
- **Remotion:** `blur_type {text, kicker?, sub?, accent?, in_s:0.35, out_s:0.3, dim:0.5, blur:26, y:760, max_size:250}`. The footage blur comes from `build15.py` (gblur) or from Palmier (preferred: same timeline).
- **Timing:** blur-out 12 f · title in 10 f (overlaps the last 10 f of blur-out) · **hold ≥ 60 f** (owner rule: fact ≥ 2 s) · title out 10 f · unblur 12 f. Total ≈ 90–100 f. Max 2 per video.
- **Sound:** `reverse_cymbal` −24 dB ending on the title frame **or** `sub_drop` −18 dB on the title frame (not both). Music dips −6 dB under the hold (volumeDb keyframes) and returns on the unblur.

### T2 · BLUR VEIL (background blur under a hero, no transition)
- **Look:** the footage stays but goes soft and 40–55 % darker behind a hero number, quote or quiz card. It reads as an expensive "frosted" stage.
- **Palmier (✅):** `blur` 0 → 28–40 in 8 f, `opacity` 1 → 0.45–0.55 in 8 f (canvas is black below); reverse at the end. Alternatively `apply_effect blur.gaussian` on a split segment.
- **Remotion:** `blur_type` with `dim` only (the text is drawn by `hero_word`/`interlude`/`quiz_card`).
- **Timing:** in 8 f · hold = hero hold · out 8 f.
- **Sound:** none of its own (the hero carries the sound).

### T3 · ZOOM PUNCH (beat accent)
- **Look:** a sharp 1.0 → 1.18 punch in 3 f on a music hit, then it settles to 1.10 over ~20 f.
- **Palmier (✅):** `scale` `[[h-1,1,1],[h+2,1.18,1.18],[h+21,1.1,1.1]]` + matching `position` `[(1−s)/2]` (clip-relative frames, `h` = hit frame). Optional `blur` 0 → 6 → 0 over the punch for impact smear.
- **Remotion:** `zoom_punch {strength:0.08–0.18, decay_s:0.28, color:'dot', flash:0.35, ring:true, x, y}`, len 0.3–0.5 s, t = hit.
- **Timing:** 3 f attack, 18–20 f decay, snapped to a beat-grid downbeat (`beat_grid.py`, every=4). ≤ 1 per 3 s, ≤ 4 per video.
- **Sound:** `impact_hit` −18 dB on the twist punch only (1 per video); otherwise the music hit itself, no SFX.

### T4 · WHIP PAN (beat-boundary transition)
- **Look:** the picture smears sideways at speed across the cut; the next shot arrives from the same direction and settles.
- **Palmier (✅):** split 4 f before and 4 f after the cut; on both segments `scale 1.3`, `position` x sweep (outgoing −0.15 → 0, incoming −0.30 → −0.15, y −0.15), `blur.motion {radius:90, angle:0}`; on the incoming main clip `scale 1.15 → 1.0` over 8 f.
- **Remotion:** `transition {kind:'whip', dir:'left'|'right', seed}`, len 0.5 s (16 f); the footage blur comes from `build15.py`.
- **Timing:** 4 + 4 f smear, 8 f settle. 1 per beat boundary, max 3 per video.
- **Sound:** `whoosh_soft` −22 dB; place it so its peak sits on the cut (stadium-whoosh peak = 0.515 s → start 15 f before the cut).

### T5 · SPEED RAMP (pathos moment)
- **Look:** real time → slow (0.4×) on the decisive touch or strike → back to real time slightly faster (1.2×).
- **Palmier (✅, frame-repeat quality):** `edit_speed curve` `[0:1.3] [0.3:1.3 smooth] [0.42:0.4 smooth] [0.62:0.4 smooth] [0.75:1.2] [1:1.2]`. Do it before placing audio and overlays. For a smooth slow section, pre-interpolate in the prep lane (`ffmpeg minterpolate=fps=60:mi_mode=mci` or RIFE) and place the result as a plain clip. Palmier's *Smooth Slow-Mo* is GUI-only.
- **Remotion:** none (footage operation). Prep lane: `v13/tools/prep_clip.py` slow-mo.
- **Timing:** slow section 12–20 output frames (≤ 0.6 s at 0.4×), once per video, on the climax.
- **Sound:** music dips −8 dB for the slow section (or cut to 0.3 s of silence before it); `ball_kick` −14 dB only if the strike is in frame and the clip's own sound is off; `crowd_swell` −22 dB starting 0.4 s before the goal frame.

### T6 · FOOTAGE STENCIL (text as a window)
- **Look:** a black frame with one giant number or word; the footage plays only inside the letters (Nike/Beats print look).
- **Palmier (✅):** `add_texts {fillMode:"footage", style:{fontName:"Anton", fontSize:300, color:"#050608", widthScale:2.5–3, heightScale:2.5–3}, animation:"punchIn"}` over a **different** clip than the one below (else it is invisible).
- **Remotion:** no item yet (GAP). Proposed for line C: `hero_word {stencil:true}` drawing the matte with a glyph-shaped hole.
- **Timing:** 30–45 f, then cut or blur out. Once per video, for the key number (≤ 3 glyphs).
- **Sound:** `sub_drop` −18 dB on the first frame (bass-hit peak 0.047 s → start 1 f early). Music −9 dB for 10 f, then back.

### T7 · NEON HERO + DOT FULL STOP
- **Look:** an ivory Anton word with an ember neon halo and the red dot `#FF5620` as the full stop; a Poppins sub in `mute` under a 110×4 rule.
- **Palmier (✅ fallback):** title `fontSize ≈ px ÷ 2.1` (hero L 200 px → 95; tested 150 for an 8-letter name) with shadow `#FF5620 / 0.55 / 22 / 0,0`. The dot is a separate `●` text (Inter 44, `#FF5620`) at the baseline right of the word (measure on a rendered frame). Sub: Poppins 17 (≈ 36 px), `#8E8E8E`, `lineRise`.
- **Remotion (default):** `hero_word {text, size, neon:{color:'#FF5620', flicker_s:0.45}, sweep?:{delay_s:0.6, dur_s:0.55}}`, `hook_title`.
- **Timing:** in 0.45 s (14 f, letters rise 24 px, 45 ms stagger, the dot lands last) · hold ≥ 60 f · out 6 f (DESIGN_SYSTEM §7).
- **Sound:** none, or `sub_drop` −18 dB if it is the hook (frame 0).

### T8 · KINETIC WORD SLAM
- **Look:** the 2–4 stressed words hit one by one (scale 2.4 → 1 in 5 f), the stack jolts on each impact, the last word is in the dot colour.
- **Palmier (✅ partial):** `animation:"wordPop"` with `highlightColor:"#FF5620"` (≈ caption template *Shake Emphasis* recoloured) on a text clip whose word timings come from the VO (via `add_captions` from our SRT). No shake.
- **Remotion (default):** `word_slam {words:[…], at:[word times], step_s:0.22, y:820, max_size:230, accent:-1, shake:true, flash:0, veil:0.35}`.
- **Timing:** synced to word timestamps; whole slam ≤ 1.2 s; max 2 per video.
- **Sound:** no SFX on words (SFX_LIBRARY rule "not on the voice"); the music hit lands on the last word.

### T9 · 3D TILT TITLE ENTRANCE
- **Look:** the title swings up from lying back (60°) to flat in 12 f, like a stadium board.
- **Palmier (✅ with `animation:"off"`):** `set_keyframes tilt [[0,60,0],[12,0,0]]`. Text animation presets override tilt, so set the preset off and fade with `opacity` keyframes if needed.
- **Remotion:** none yet; can be added to `hook_title` as `tilt_in:true` (CSS `rotateX`).
- **Timing:** 12 f in, hold ≥ 60 f.
- **Sound:** `whoosh_soft` −24 dB (very low) or none.

### T10 · DIP TO INK / IRIS CLOSE (chapter or ending)
- **Look:** the picture closes to black around the subject (iris with an ember rim and a 26 px dot left in the centre), or a plain 6 f dip.
- **Palmier (✅ dip):** `set_clip_properties fadeOutFrames:6` on the outgoing and `fadeInFrames:6` on the incoming clip. Iris: an ellipse mask with keyframes is not available (masks are static in MCP) → Remotion.
- **Remotion:** `transition {kind:'iris', anchor:{track}|{x,y}, anchor_out, stay?:true, rim:true}` (24 f), or `kind:'dot_wipe'` (DOT signature).
- **Timing:** dip 6 + 6 f; iris 24 f with total cover at the cut; `stay:true` before the end card.
- **Sound:** silence 0.3 s, then `sub_drop` −18 dB on the reveal (counts toward the sub_drop limit of 2).

### T11 · EMBER FLASH (replacement for white flash)
- **Look:** a 2–3 f bloom of the dot colour at 35 % at the punch frame.
- **Palmier:** no solid-colour generator via MCP; the GUI *Flash In/Out* is white and unscriptable → Remotion.
- **Remotion:** `zoom_punch {color:'dot', flash:0.35, ring:false}` len 0.3 s.
- **Timing:** 2–3 f peak; only together with T3; max 2 per video.
- **Sound:** the music hit.

### T12 · STRIP / SLAT WIPE (from the Palmier Remix reel)
- **Look:** the frame splits into 5–7 vertical panels that slide off in a stagger, revealing the next shot.
- **Palmier:** possible but heavy: duplicate the outgoing clip into N tracks, `crop` each to a strip and animate `position` with a staggered delay. Not tested; not recommended.
- **Remotion:** GAP. Proposed new `transition {kind:'slats', n:6, dir:'up', stagger_f:2}` (ink slats with ember hairlines, cover-the-cut).
- **Timing:** 14–18 f, stagger 2 f.
- **Sound:** `whoosh_soft` −22 dB.

### T13 · CUT-OUT REVEAL (from the Remix reel)
- **Look:** the player cut out of the frame on a colour block, with type behind them, then the full shot comes back.
- **Palmier:** 🔒 Magic Mask (credits, not authorised). **Not in v15** unless the owner approves paid masks. Alternative: a pre-keyed still from fal/rembg in the prep lane (separate approval).
- **Timing / sound:** n/a for v15.

### T14 · BEAT-SYNCED CUTS (all packs)
- **Palmier:** `beat_grid.py <music> --out grid.json`; `snap_frame(t, grid, every=1|4)`; place clips with `endFrame`; use `detect_beats` only as hints (v13 §4.7).
- **Rule:** cut times come from the story (VO), then snap to the nearest beat (±3 f); chapter changes snap to downbeats.

### T15 · LUX GRADE + TEXTURE (all packs)
- **Palmier (✅):** `apply_color {contrast:1.12, saturation:1.08, temperature:100, shadowsHue:215, shadowsAmount:0.10, highsHue:30, highsAmount:0.06, masterCurve:[[0,0],[0.25,0.2],[0.75,0.8],[1,1]]}` + `apply_effect [grain 0.10/1.3, vignette −0.4/0.45/0/0.7, clarity 0.15]`; add `blur.sharpen 0.3` for soft broadcast clips ("clear footage"). Check with `inspect_color`.

### T16 · MUSIC ARC (all packs)
- **Palmier (✅):** music bed −12 dB intro → −6 dB into the first reveal → −3 dB in the climax, dip −9 dB for 10 f on the sub_drop, 12 f fade-out; plus speech ducking from `duck_keyframes.py` (music ≈ 20 % of the voice, owner rule). Master −14 LUFS in ffmpeg.

## 2. Signature packs (each video uses one pack; the pack defines its intensity)

| Pack | Mood / reference | Variant accent (DESIGN_SYSTEM §2) | Techniques (in order of use) | Limits per video | SFX set |
|---|---|---|---|---|---|
| **P1 · BLACKOUT** (Nike) | pathos, biography, comeback, record | champagne `#E8C77A` + ember dot | T15 → T7 hook → T1 blur-to-text ×2 → T5 slow climax → T6 stencil number → T10 iris end | T1 ≤ 2, T6 1, T3 ≤ 2 | `sub_drop` ×2 (−18), `reverse_cymbal` ×1 (−24), `crowd_swell` ×1 (−22), 0.6 s silence before the key word |
| **P2 · HYPER** (HyperX) | intensity: goals, speed, stats, derby | volt `#D4FF3A` or ice `#5CE1FF` | T15 → T8 word-slam hook → T3 punches on downbeats → T4 whips at beat boundaries → T5 ramp on the goal → T11 ember flash with T3 | T3 ≤ 4, T4 ≤ 3, T11 ≤ 2 | `whoosh_soft` ≤ 3 (−22), `impact_hit` ×1 (−18), `sub_drop` ×1, `ball_kick`/`net_swish` only on real frames |
| **P3 · STUDIO** (Beats) | clean colour blocks, quiz, explainers, numbers | magenta `#FF3EA5` or chrome `#D9DEE5` | T15 → T9 tilt title → T2 blur veil under quiz card/odometer → hard cuts on the grid (T14) → T10 dip between chapters | T2 ≤ 3, T9 ≤ 2 | `ui_tick` ≤ 3 (−28), `card_ding` ×1 (−16, quiz reveal only), `mech_roll`/`split_flap` with S3/S4 items, think pause = silence |
| **P4 · REMIX STREET** (Palmier Remix reel) | off-pitch: transfers, fashion, fans, city | amber `#FFAA1E` | T15 → T7 big title over a dimmed plate (T2) with ember rules → staccato 0.3 s detail cuts with T3 → T4 whip → T12 slat wipe ending | T3 ≤ 3, T12 1 | `camera_shutter` ≤ 2 (−22), `whoosh_soft` ≤ 2 (−22), `sub_drop` ×1 |

Suggested allocation for the 10 v15 stories (lane A/E decides per story): quiz stories (~5) → P3 (2–3) and P2 (2); biography/pathos → P1 (2–3); off-pitch/transfer → P4 (1–2). This gives the owner's "several videos with the most popular intense references" (P2 and P4) while the DOT brand stays constant.

## 3. Timing cheat-sheet (frames @ 30 fps)

| Element | In | Hold | Out | Notes |
|---|---|---|---|---|
| T1 blur-to-text | 12 (blur) + 10 (type) | ≥ 60 | 10 + 12 | max 2 |
| T2 blur veil | 8 | hero | 8 | — |
| T3 zoom punch | 3 | — | 18–20 | ≤ 1 / 3 s |
| T4 whip | 4 | — | 4 + 8 settle | beat boundary |
| T5 ramp slow part | — | 12–20 | — | once |
| T6 stencil | punchIn ~6 | 30–45 | cut | once |
| T7 hero | 14 | ≥ 60 | 6 | ≤ 1 hero / 2.5 s |
| T8 word slam | 5 / word | — | 6 | ≤ 36 total |
| T9 tilt | 12 | ≥ 60 | 6 | — |
| T10 dip / iris | 6 / 12 | — | 6 / 12 | — |
| T11 ember flash | 1 | 1 | 1–2 | with T3 only |
| T12 slats | 14–18 | — | — | 1 |

## 4. Sound pairing summary (SFX_LIBRARY types and levels)

| Technique | SFX | Level | Placement |
|---|---|---|---|
| T1 | `reverse_cymbal` or `sub_drop` | −24 / −18 | swell ends on the title frame / hit on the title frame |
| T3 (twist) | `impact_hit` | −18 | on the punch frame, once |
| T4, T12 | `whoosh_soft` | −22 | peak on the cut (start = cut − 15 f for stadium-whoosh.wav) |
| T5 | `crowd_swell` / `ball_kick` | −22 / −14 | −0.4 s before the goal / on the strike frame (clip sound off) |
| T6, T10 reveal | `sub_drop` | −18 | start 1 f before (bass-hit-deep peak 47 ms) |
| T9 | `whoosh_soft` (optional) | −24 | on the swing |
| P3 quiz | `ui_tick` / `card_ding` | −28 / −16 | option rows / correct reveal only |
| P4 | `camera_shutter` | −22 | press/photo card |
Global: ≤ 7 SFX per video (line C raises the v13 limit from 2), SFX peak ≤ VO peak −6 dB, no SFX on a hero word of the VO, music pulled 2 dB under each SFX hit.

## 5. Proof

`v15/palmier_test/v15_palmier_test.mp4` (9.47 s, 1080×1920, 284 f): T15 → T3 (f 28–31) → T1 (f 60–118, "VINÍCIUS" + dot + sub) → T2 (f 75–120) → T4 (f 161–169) → T5 (clip 165–284) → T8-style caption (f 172–200) → T6 stencil "7" (f 205–240) → T9 tilt "NO. 7" (f 240–252) → T16 music arc + whoosh + sub_drop. Contact sheet: `palmier_test/contact_sheet.png` (frames 0, 29, 31, 40, 66, 72, 80, 95 / 112, 125, 140, 158, 162, 164, 166, 168 / 175, 185, 208, 215, 228, 241, 246, 270).
