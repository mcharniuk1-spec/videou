# v15 · PALMIER PRESETS — full inventory and how to drive it via MCP

Date: 2026-12-11. Lane B (Palmier analysis). App: Palmier Pro **1.0.1** (`/Applications/PalmierPro.app`), MCP `http://127.0.0.1:19789/mcp`, 58 tools.
Account state: **signed out** (`get_account` → `status:"signedOut"`, `canGenerate:false`). Consequences are marked 🔒 below.
Evidence: `v15/palmier_test/` (project `v15-palmier-test`, id `2E51DD75`, timeline `26637508`), every call logged in `palmier_test/mcp_log.jsonl`, export `palmier_test/v15_palmier_test.mp4`, frames `palmier_test/contact_sheet.png` and `palmier_test/fr/`.
Builds on `v13/PALMIER_RECIPE.md` (assembly, export, ducking, SAR, beat grid). That file stays valid; this file adds the effect, transition and text layer.

Legend for "Reach": **MCP ✅ tested** = applied on our footage in the test export and checked on frames · **MCP** = in the tool schema, not rendered in v15 test · **GUI** = only in the app UI · 🔒 = needs sign-in and/or paid plan/credits.

## 0. Verdict (read this first)

| Question | Answer |
|---|---|
| Does Palmier have one-click transition presets for agents? | **No.** The MCP has no transition tool. The GUI has *Flash In*, *Flash Out*, opacity/volume fade handles and 🔒 *AI Transition* (generative, credits). Every intense transition we need is **built from keyframes + effects** and works through MCP (section 3). |
| Remix examples | 🔒 GUI-only, paid, AI pipeline (30–60 min per remix). The example gallery is loaded from Palmier's servers after sign-in; it is not in the app bundle and not in the docs. The one example shipped inside the app (Remix guide reel, Man Utd streetwear edit) was analysed frame by frame (section 6). |
| Palmier published templates ("skills") | 🔒 `get_skills` returns only the 13 local skills with the warning *"Palmier skills need the user to sign in"*. Local skills inventoried in section 5. |
| What works through MCP on our footage (tested, frames checked) | Grade, grain, vignette, clarity, **zoom punch**, **blur-to-text**, **background blur/dim under type**, **whip pan with motion blur**, **speed ramp**, **footage-stencil hero number**, **neon text (ember shadow glow)**, **red-dot full stop**, text animation presets (`blurIn`, `lineRise`, `popIn`, `punchIn`, `wordPop`), **3D tilt keyframes on text** (only with `animation:"off"`), text blur/opacity exits, music `volumeDb` automation and fades, SFX placement. Every technique attempted rendered; one needed a fix (tilt, gotcha 11). |
| Weak spots | Slow-mo = frame repetition (no interpolation via MCP; *Smooth Slow-Mo* exists only in the GUI). Motion blur is static per clip (not keyframable): split the clip to animate it. Text `fontSize` is **not** canvas px (≈2.1× larger, section 4.3). Export H.264 is fixed ~10.5 Mbps: use the ProRes → ffmpeg master route from v13. No loudnorm. |

## 1. Access (tested)

```bash
open -a PalmierPro          # MCP answers only while the app runs (else ECONNREFUSED)
claude mcp list             # registered as palmier-pro (http)
```
From scripts: `v15/palmier_test/mcp_client.py` (copy of `research/video_build/mcp.py`) + `pm.py` (logs every call to `mcp_log.jsonl`):
```python
import pm; r = pm.call('get_timeline', {'projectId': P, 'timelineId': T})
```
Read-only start (done): `tools/list` (58 tools), `manage_project {action:"list"}` (v13 pilots + F100 projects present; names are not unique, always carry `projectId`), `get_account`, `get_skills`.

## 2. Inventory

### 2.1 Transitions

| Name | What it does visually | Params | Duration | Reach |
|---|---|---|---|---|
| Flash In / Flash Out | Flash into / out of a clip (strings in the app's UI). Exact look not verified: computer-use access to the window was not granted in this run. | not exposed | unknown | GUI only (not in MCP schema) |
| AI Transition | Leave a gap between two clips, right-click → *AI Transition*; Palmier generates bridging footage from the surrounding frames (docs: palmier.io/docs/generative-ai). | gap length | = gap | GUI 🔒 credits |
| Fade in/out (opacity for video/text, gain for audio) | Dip to black when the canvas below is empty; crossfade only if clips overlap on two tracks. | `fadeInFrames`, `fadeOutFrames`, `fadeIn/OutInterpolation: linear\|smooth` | any | **MCP** `set_clip_properties` (✅ on music) |
| Built transitions (section 3): blur-dissolve-into-text, whip pan, zoom punch, dip-to-ink, tilt reveal | Composed from keyframes + effects | see `MOTION_SPEC.md` | 4–24 f | **MCP ✅** |

### 2.2 Effects — `apply_effect` (merges by type; `remove:[type]` deletes; returns the stack)

| Type | Look | Params (range, default) | Reach | Use for v15 |
|---|---|---|---|---|
| `blur.gaussian` | soft blur | radius 0–100 px (8). **Keyframable via `set_keyframes property:"blur"`** | MCP ✅ | blur-to-text, background blur under type |
| `blur.motion` | directional smear | radius 0–100, angle −180…180 (static only) | MCP ✅ (radius 90, angle 0) | whip pan (on 4-frame split segments) |
| `blur.sharpen` | sharpen | amount 0–2 (0.4) | MCP | "clear footage": 0.3–0.5 on soft broadcast clips |
| `blur.noiseReduction` | denoise | amount 0–1 | MCP | compressed YouTube sources |
| `detail.clarity` | local contrast / haze | clarity −1…1, dehaze −1…1 | MCP ✅ (0.15) | crisper players and grass |
| `stylize.grain` | film grain | amount 0–1, size 0.5–4 | MCP ✅ (0.10, 1.3) | lux texture |
| `stylize.vignette` | edge darkening | amount −1…1 (**negative darkens**), midpoint, roundness, feather | MCP ✅ (−0.4, 0.45, 0, 0.7) | Nike black frame |
| `stylize.glow` | bloom | intensity, radius, threshold, warmth | MCP | **not on footage** (design rule: glow only on one graphic element) |
| `stylize.pixelate` | mosaic | size 1–200 | MCP | not used |
| `stylize.invert` | negative | — | MCP | not used (reads as glitch, off-brand) |
| `key.chroma` | chroma key | keyHue, tolerance, softness, spill | MCP | not needed |

### 2.3 Colour — `apply_color` (merges; `reset:true` starts neutral; `color` object copies a grade)
Primary: exposure, contrast, temperature, tint, saturation, shadows, highlights, whites, blacks. Wheels: `shadowsHue/Amount`, `midsHue/Amount`, `highsHue/Amount`. Curves: master + R/G/B. Hue curves (qualified hue/sat/lum shift). **LUT**: `lut:{path:"/abs/file.cube", strength:0–1}` (copied into the project). No LUT pack ships with the app (bundle has `LUTTetra.metallib` only): bring our own `.cube`. `inspect_color` gives scopes for matching.
Tested football-lux grade (MCP ✅): `contrast 1.12, saturation 1.08, temperature 100, shadowsHue 215 / 0.10, highsHue 30 / 0.06, masterCurve [[0,0],[0.25,0.2],[0.75,0.8],[1,1]]`.

### 2.4 Keyframes — `set_keyframes` (clip-relative frames; row `[frame, ...values, interp?]`, interp `linear|hold|smooth`, default smooth)

| Property | Values | Tested |
|---|---|---|
| `scale` | `[f, w, h]` (1 = canvas axis) | ✅ zoom punch, whip oversize, settle |
| `position` | `[f, topLeftX, topLeftY]` (top-left, not centre; centred = `(1−s)/2`) | ✅ |
| `blur` | `[f, radius 0–100]` (video **and text**) | ✅ footage and text |
| `opacity` | `[f, 0–1]` | ✅ dim under type, text exits |
| `tilt` | `[f, rotationX, rotationY]` (−89…89) | ✅ text tilt-in (60° → 0 in 12 f), **only with the text's `animation:"off"`** (a preset overrides tilt) |
| `rotation` | `[f, deg]` | — |
| `crop` | `[f, top, right, bottom, left]` | — (candidate for strip/slat wipes) |
| `volumeDb` | `[f, dB −60…+15]` | ✅ music swell/dip |

### 2.5 Clip properties — `set_clip_properties`
`blendMode` (16: normal, darken, multiply, colorBurn, lighten, screen, colorDodge, overlay, softLight, hardLight, difference, exclusion, hue, saturation, color, luminosity), `opacity`, `fadeIn/OutFrames`, `edgeRounding`, `edgeSoftness`, static `transform` (incl. `rotationX/Y` tilt, flips), `crop`, `volumeDb`, trims. Layouts (split/PiP/grid) only via `apply_layout`.

### 2.6 Text — `add_texts` / `update_text` / `add_captions`

Animation presets (17, `animation`): `off, fadeIn, popIn, slideUp, punchIn, blurIn, slideIn, typewriter, lineFade, lineRise, lineBlur, wordReveal, wordSlide, wordPop, highlightPop, highlightBlock, karaoke`.
They expand into three controls you can also set directly with `update_text`: **effect** `default|none|fade|rise|pop|punchIn|blurIn|fromLeft|fromRight|typewriter` × **delivery** `clip|line|word` × **highlight** `none|color|block|karaoke` (+ `highlightColor`). Word-level overrides: pass `words` to `update_text` so keywords land differently from connector words.
Tested ✅: `blurIn` (clip), `lineRise` (line), `popIn` (clip), `punchIn` (clip), `wordPop` (word).

Fill modes: `color` (default) · **`footage`** = letters become windows onto the layers below over a matte of `style.color` (✅ "7" over the celebration clip; needs a different layer below, else invisible) · `inverted` = white glyphs with Difference blending.
Style knobs: fontName, fontSize 12–300, bold, italic, fontCase, color, tracking −20…100, lineSpacing, widthScale/heightScale 0.1–10, arc ±360, outline {color,width ≤40}, shadow {color,opacity,blur ≤100,offset} (**= our neon glow**), background {color,opacity,cornerRadius,padding,outline} (pills, lower-thirds), whole-layer blur 0–100, underline/overline/strikethrough.
Fonts bundled in the app (`Resources/Fonts`): **Anton**, BasementGrotesque, BebasNeue, Caveat, DMSans, Geist, GeistMono, Inter, PermanentMarker, PlayfairDisplay, **Poppins**, Shrikhand, SpaceGrotesk. System fonts also resolve (Impact ✅). Barlow Condensed is not bundled: install it system-wide or use Bebas Neue / Anton for name plates.

### 2.7 Speed — `edit_speed`
`uniform {rate}`, `curve {points:[{position 0–1 of source, rate 0.1–10 | rateBefore/rateAfter, curveAfter}]}`, `reset`. Ripples followers on the same track only. ✅ tested 1.3 → 0.4 → 1.2: clip 90 → 119 frames. **Slow part repeats frames** (frame-diff pattern 0/13/0/17…), visibly steppy. *Smooth Slow-Mo* (ML interpolation, Fast/Quality) is in the GUI speed inspector only. MCP route: interpolate in ffmpeg (`minterpolate`) or RIFE in the prep lane, then place as a normal clip.

### 2.8 Audio
`volumeDb` keyframes (✅), clip fades (✅), `detect_beats` (irregular hints; use `v13/tools/palmier_notes/beat_grid.py`), `denoise_audio` (DeepFilterNet3, on-device), `remove_silence`, `remove_words`, `get_transcript`, `add_captions` (local ASR). **No sidechain, no loudnorm, no EQ**: duck by keyframes (`duck_keyframes.py`), master in ffmpeg. 🔒 `generate_audio` (music/SFX/voice generation, credits).

### 2.9 Masks — `manage_masks`
Ellipse, rectangle, linear: free, immediate (spotlight vignette on a player, split reveals). 🔒 Magic Mask (SAM 3.1 tracking, credits): the only Palmier path to the remix-style **player cut-out** (section 6). Mask effects via `apply_effect`/`apply_color` with `maskTargets`.

### 2.10 Generative (all 🔒, signed out: `canGenerate:false`)
`generate_video`, `generate_image`, `generate_audio`, `upscale_media`, Magic Mask, AI Transition. Dry runs are free but need the session. Not used in v15 (fal/other lanes decide paid generation).

## 3. Built transitions: tested call recipes (exact, from `mcp_log.jsonl`)

Frame numbers are the test timeline (30 fps). Clip ids: C1 `028FB912` (07.mp4, 0–75), C2 `10DF1ACE` (10.mp4, 75–161), C2-tail `77CF7E6E` (161–165), C3-head `BB76DEAC` (165–169), C3 `BCF8C25F` (09.mp4, 169–284).

**3.1 Zoom punch + blur-out into text (C1)**
```json
set_keyframes {clipId:C1, property:"scale",    keyframes:[[0,1,1,"linear"],[28,1,1],[31,1.18,1.18],[50,1.1,1.1],[62,1.1,1.1],[74,1.24,1.24]]}
set_keyframes {clipId:C1, property:"position", keyframes:[[0,0,0,"linear"],[28,0,0],[31,-0.09,-0.09],[50,-0.05,-0.05],[62,-0.05,-0.05],[74,-0.12,-0.12]]}
set_keyframes {clipId:C1, property:"blur",     keyframes:[[0,0],[60,0],[74,40]]}
```
Frames 29 → 31: punch visible; frame 66–72: footage dissolved into blur while the title resolves (sheet row 1).

**3.2 Background blur + dim under the type (C2), then it clears**
```json
set_keyframes {clipId:C2, property:"blur",    keyframes:[[0,40],[33,40],[45,0]]}
set_keyframes {clipId:C2, property:"opacity", keyframes:[[0,0.45],[33,0.45],[45,1]]}
```
Opacity over an empty canvas = darkening to black (cheaper than a matte layer). Frame 95: name readable on a soft, dark field (`fr/full_095.png`).

**3.3 Hero title with neon glow + red dot full stop + sub**
```json
add_texts {entries:[
 {startFrame:64,endFrame:118,content:"VINÍCIUS",animation:"blurIn",transform:{x:0.5,y:0.40},
  style:{fontName:"Anton",fontCase:"uppercase",alignment:"center",fontSize:150,color:"#F4F1EA",
         shadow:{enabled:true,color:"#FF5620",opacity:0.55,blur:22,offset:{x:0,y:0}}}},
 {startFrame:70,endFrame:118,content:"The dribble that broke the press",animation:"lineRise",transform:{x:0.5,y:0.505},
  style:{fontName:"Poppins",fontSize:17,color:"#8E8E8E",alignment:"center",bold:false}},
 {startFrame:76,endFrame:118,content:"●",animation:"popIn",transform:{x:0.905,y:0.447},style:{fontName:"Inter",fontSize:44,color:"#FF5620"}}]}
set_keyframes {clipId:TITLE, property:"blur",    keyframes:[[0,0],[40,0],[53,30]]}
set_keyframes {clipId:TITLE, property:"opacity", keyframes:[[0,1],[44,1],[53,0]]}
```
The red dot is a separate text layer placed by hand at the baseline right of the word. Measure the word's width on a rendered frame first (see 4.3).

**3.4 Whip pan (split 4 + 4 frames, oversize so no black edges)**
```json
split_clips {splits:[{clipId:C2,atFrame:161},{clipId:C3,atFrame:169}]}
set_keyframes {clipId:TAIL, property:"scale",    keyframes:[[0,1.3,1.3,"linear"],[3,1.3,1.3]]}
set_keyframes {clipId:TAIL, property:"position", keyframes:[[0,-0.15,-0.15,"linear"],[3,0,-0.15]]}
set_keyframes {clipId:HEAD, property:"scale",    keyframes:[[0,1.3,1.3,"linear"],[3,1.3,1.3]]}
set_keyframes {clipId:HEAD, property:"position", keyframes:[[0,-0.3,-0.15,"linear"],[3,-0.15,-0.15]]}
apply_effect  {clipIds:[TAIL,HEAD], effects:[{type:"blur.motion",params:{radius:90,angle:0}}]}
set_keyframes {clipId:C3, property:"scale",    keyframes:[[0,1.15,1.15],[8,1,1]]}      // settle after the whip
set_keyframes {clipId:C3, property:"position", keyframes:[[0,-0.075,-0.075],[8,0,0]]}
```
Frames 162–168: full horizontal smear across the cut, no black edges (sheet row 2, right half).

**3.5 Speed ramp** `edit_speed {clipId:C3, action:"curve", points:[{position:0,rate:1.3},{position:0.3,rate:1.3,curveAfter:"smooth"},{position:0.42,rate:0.4,curveAfter:"smooth"},{position:0.62,rate:0.4,curveAfter:"smooth"},{position:0.75,rate:1.2},{position:1,rate:1.2}]}` → 90 → 119 frames. Do speed **before** placing audio and overlays.

**3.6 Footage-stencil number ("text as a window")**
`add_texts {startFrame:205,endFrame:240,content:"7",fillMode:"footage",animation:"punchIn",style:{fontName:"Anton",fontSize:300,color:"#050608",widthScale:1.6,heightScale:1.6},transform:{x:0.5,y:0.45}}` → frames 208–228: black frame, the celebration visible only inside the glyph. Single glyphs need widthScale/heightScale ≥ 2.5 for full impact (300 is the size cap).

**3.7 Kinetic caption** `{content:"WHAT A RUN", animation:"wordPop", style:{fontName:"Impact",fontSize:96,color:"#FFFFFF",outline:{enabled:true,color:"#000000",width:8}}, transform:{x:0.5,y:0.69}}`. Words pop one by one. The line is laid out centred for the full text, so early words sit left of centre while the rest is hidden.

**3.8 Tilt-in title** `update_text {clipIds:["NO. 7"], animation:"off"}` then `set_keyframes {clipId:"NO. 7", property:"tilt", keyframes:[[0,60,0],[12,0,0]]}`. First try with `animation:"punchIn"` showed no tilt (the preset wins); with the preset off, frames 241/245/252 show the type swinging up from a 60° lay-back (`palmier_test/fr/tilt_241_245_252.png`).

**3.9 Music automation + SFX**
```json
add_clips {entries:[{mediaRef:MUSIC,startFrame:0,endFrame:284}]}
set_keyframes {clipId:MUSIC, property:"volumeDb", keyframes:[[0,-12],[60,-12],[75,-6],[150,-6],[165,-3],[200,-3],[205,-9],[215,-3],[284,-3]]}
set_clip_properties {clipIds:[MUSIC], fadeOutFrames:12}
add_clips {entries:[{mediaRef:WHOOSH,startFrame:150},{mediaRef:SUBDROP,startFrame:204}]}   // whoosh peak 0.515 s → start = cut − 15 f; bass-hit peak 0.047 s → start = hit − 1 f
```
Measured on the export: whoosh window −13…−10 dBFS around the cut, sub-drop −7 dBFS at 6.8 s, integrated −16.4 LUFS (no VO in the test; master to −14 in ffmpeg).

**3.10 Grade + texture on all V1 clips**: see 2.3 plus `apply_effect [grain 0.10/1.3, vignette −0.4/0.45/0/0.7, clarity 0.15]`.

## 4. Gotchas found in v15 (add to the v13 list)

1. **Signed out → no Palmier templates, no Remix, no generation.** Everything in this file except 🔒 rows works signed out.
2. **No MCP transition primitive.** Build transitions from keyframes; GUI *Flash In/Out* cannot be scripted.
3. **`fontSize` ≠ canvas px.** Measured: Anton `fontSize:170` → cap height 262 px on 1080×1920 (≈2.1× a CSS px size). Conversion for our design system (`DESIGN_SYSTEM.md §4`, px): **Palmier fontSize ≈ px ÷ 2.1** → hook 168 px ≈ 80, hero L 200 px ≈ 95, hero XL 300 px ≈ 143, kicker 38 px ≈ 18, sub 30 px ≈ 14. (v13's Impact 84–96 was larger than intended for the same reason.)
4. **Text boxes wrap at the canvas width.** `VINÍCIUS` at 230 wrapped to `VINÍCI / US` and collided with the sub (first export, fixed). Check every hero on a rendered frame; keep ≤ 9 Anton glyphs at fontSize ≤ 150.
5. **`blur.motion` cannot be keyframed** → split 3–5 frame segments around the cut and put the motion blur only on them (3.4).
6. **Footage stencil needs a different layer below** (and `get_timeline` does not report `fillMode`).
7. **Slow-mo is frame repetition** (2.7). Use ≤ 0.6 s at 0.4–0.5×, or pre-interpolate.
8. Text animations (`blurIn` etc.) and `blur`/`opacity` keyframes on the same text clip **combine** (entry by preset, exit by keyframes), as in 3.3.
9. Export H.264 ~10.5 Mbps fixed; master = ProRes → ffmpeg CRF 14 + loudnorm (v13 §5).
10. White flashes are banned by `DESIGN_SYSTEM.md §6`. Do not use GUI *Flash In/Out* or a white `ZoomPunch` without the owner's OK (see `MOTION_SPEC.md §0`).
11. **Text animation presets override `tilt` keyframes** (and the ember shadow glow is invisible over busy crowd footage: neon needs a dark or blurred plate).

## 5. Local templates ("skills", `~/.palmier/skills`, readable via `get_skills {id}`)

| Skill | What it is | v15 use |
|---|---|---|
| `caption-templates` | 28 verified caption presets (vertical: Clean Creator, Keyword Yellow, Karaoke Fill, Phrase Pop, Minimal Podcast, Modern Podcast, Bounce, **Punch Zoom** (Anton CAPS centre, 2 words), **Meme Classic** (Impact + 9 px outline), One Word, …; horizontal: Podcast Clean, Documentary, Number Callout, Marker Highlight, Floating Pill, **Shake Emphasis** (Anton CAPS, red `#FF2A2A` wordPop), Editorial Serif, **Cinematic Title**, Bilingual Stack, **Footage Stencil Bold**, Typewriter Terminal, Comic Book POW, Minimalist Whisper, Retro VHS, Elegant Wedding Serif, Kids Cartoon, Instagram Reel Bold Yellow, TikTok Meme Bottom Bar) | Our subtitles stay Impact (owner rule): Meme Classic ≈ ours. Shake Emphasis recoloured `#FF5620` = word-slam caption. Footage Stencil Bold = hero stencil. |
| `motion-graphics` | 🔒 AI kinetic type via `hailuo-03-max`: stings S01 Swiss grid, **S02 Strobe** (word per hard cut + flash), S03 Liquid morph, S04 Data HUD, **S05 Letterpress**, **S06 Z-tunnel**, **S07 Luxury ribbon**, S08 Comic, S09 Split duel, S10 Orbit, S11 Stickers, S12 Typewriter | Reference vocabulary only (paid, generated type is not frame-deterministic). We render the same grammars in Remotion. |
| `color-grading` | colorist workflow: normalise → balance → match → look with `inspect_color` | follow it for the per-video grade |
| `cinematic-motion`, `video-prompting`, `character-pipeline`, `ugc-*`, `podcast-ad`, `timeless-love-story` | 🔒 generative prompting recipes | not used |
| `multi-cam-editing`, `ugc-editing` | editing workflows | not relevant |
| `create-skill-from-timeline` | turn a finished timeline into a template | use **once a v15 pack is approved**: `save_skill` the pack so other agents reuse it (needs the owner's confirmation of name and title first) |

## 6. Remix: what it is and what the example shows

- Remix (docs `palmier.io/docs/remix-and-templates`): Home → *Remix* → reference (YouTube/Instagram/TikTok link, a file, or "pick an example") + prompt → Palmier rebuilds pacing, motion and style with your clips and/or AI shots → editable timeline. 🔒 paid plan, 30–60 min, credits. No MCP tool. The example list is not documented and only shows after sign-in.
- Third-party remix example videos were **not** downloaded. Analysed instead: the reel bundled in the app (`Resources/Videos/RemixGuide/step2-original.mp4`, 12.3 s; `step2-real.mp4` and `step2-ai.mp4` are the same reel rebuilt with real and AI shots; `step3-editable-timeline.mp4` shows the resulting timeline with ~20 clips + text tracks). Shot changes at 0.17, 1.0, 2.73–3.4 (four 0.3 s cuts), 4.6, 5.87, 6.87, 8.37–9.07 (four 0.3 s cuts) s.

Frame-level techniques in that reel (→ our name in `MOTION_SPEC.md`):
| t (s) | Technique | v15 mapping |
|---|---|---|
| 0–1.0 | Subject **cut-out silhouette** on a red colour block over a column of repeated multilingual words, the person fills in | T13 cut-out reveal (GAP: needs matte; 🔒 Magic Mask or a pre-keyed PNG) |
| 1.0–2.7 | **Big display title** (CJK glyphs) in red with thin red rules over the subject, subject in front of a large poster | T1/T7 hero over blurred/dimmed plate |
| 2.73–3.4 | **Staccato detail cuts** every 0.3 s: crest macro, bag macro, arms-crossed crest (crash-zoom feel) | T3 zoom punch + beat cuts (P2/P4) |
| 4.6 | **Whip pan** with heavy motion blur into the next shot | T4 whip |
| 5.0–6.8 | Low-angle walking, rack of beats on downbeats, ramp into the step | T5 speed ramp + T14 beat sync |
| 8.37–9.07 | **Strip/slat wipe**: the frame splits into vertical panels that slide to reveal the duo shot | T12 strip wipe (Remotion, new) |

## 7. Recommended v15 split of work

Palmier timeline (MCP): cuts on the beat grid, speed ramps, zoom punch, blur-to-text footage blur, background blur/dim, whip pan, grade/texture, music automation, SFX placement, simple hero text if Remotion is down.
Remotion overlay (`v14/gfx_lux`): all branded type (exact px, the dot, quiz, subtitles, odometer/spotlight), strip wipe, iris, word slam, neon ignite/sweep. Reason: deterministic layout, design-system px, and the owner-approved Impact subtitles.
ffmpeg: interpolated slow-mo in prep, master encode + loudnorm, QC.
