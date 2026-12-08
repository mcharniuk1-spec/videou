# TRACKER – subject-tracked 9:16 crops with blurred surroundings

Tools (all in `v13/tools/`): `peek.py` (see the frame, pick the player), `prep_clip.py` (track + crop + blur + slow-mo + grade + encode), `sheet.py` (contact sheet for QC), `vtrack.swift` (Apple Vision/CoreImage/VideoToolbox helper, compiled on first use to `bin/vtrack`, rebuilt automatically when the source is newer), `vt.py` (build helper).

Rights: all source footage used in tests is "uncleared – third-party broadcast footage; needs clearance or counsel decision". The sidecar carries the `src_url` you pass; nothing here clears rights.

## 1. Workflow

```bash
ROOT="<VIDEO_OPS>/research/football100"; cd "$ROOT"

# 1) look at the frame; pick the player id; copy "subject_box"
python3 v13/tools/peek.py --src SRC.mp4 --t 52.75 --out /tmp/p.png            # add --tiles 3 for small players in wide shots, --pose for body-pose boxes
#    -> read the PNG (grid 0-1, numbered boxes), JSON on stdout has boxes[].subject_box = "x,y,w,h" (normalized, top-left origin, SOURCE frame)

# 2) render (automatically waits on slot.sh heavy 3; --no-slot to skip)
python3 v13/tools/prep_clip.py --src SRC.mp4 --in 50.0 --out 54.0 \
  --subject-t 50.2 --subject-box 0.3469,0.3083,0.1346,0.6282 \
  --event-t 52.75 --zoom-punch 1.4 --slowmo 52.0:53.4:0.5 --blur 1.0 --grade subtle \
  --out-file v13/work/x/clip.mp4 --src-url https://... --keep

# 3) QC: contact sheet every 0.25 s with the tracked box drawn, then LOOK at it
python3 v13/tools/sheet.py v13/work/x/clip.mp4 --step 0.25 --cols 11 --boxes --width 200
```

Outputs: `clip.mp4` (1080x1920, 30 fps, H.264 high, yuv420p, bt709 tagged, CRF 13 by default, faststart, no audio) and `clip.json` (BRIEF contract keys `src_url, src_file, src_in, src_out, src_fps, src_res, speed_map, subject_track, events, notes` plus `prep{}`: upscale min/mean/max, tracker stats, timings, sec_per_out_sec). `subject_track` has one entry per OUTPUT frame (box in output coordinates). `--keep` keeps `_work_<name>/` (track.json, plan.json, per-segment tracks).

### Main flags

| flag | meaning |
|---|---|
| `--subject-t / --subject-box` | seed: source time and normalized box of the player (from peek) |
| `--waypoints "t:x,y,w,h;t:x,y,w,h"` | extra manual anchors (source s). The track runs from each anchor and is stitched at the midpoints. Use when the player is occluded or the tracker jumped to someone else. Peek at the problem time, copy the right box. |
| `--event-t`, `--event-kind` | key action time (strike, goal...). Drives the punch-in and the sidecar `events` |
| `--zoom-base` (1.0 = full source height) / `--zoom-punch` | eased log-domain zoom to the event: `--punch-lead 1.0` ramp-in, `--punch-hold 0.5`, `--punch-release 1.0` (0 = stay in) |
| `--slowmo "ta:tb:rate"` | speed ramp (0.14 s eased edges). `--slowmo-method auto|real|blend|interp|vt|nearest`: auto = VideoToolbox ML frame interpolation (`vt`) when the source is under 49 fps, `real` (plain frames) for 50/60 fps sources |
| `--fps-conv nearest|vt` | 24/25 -> 30 fps outside slow-mo. `nearest` is the default (cleanest); `vt` smooths pans but can ghost |
| `--blur 0..n`, `--blur-mode auto|mask|ellipse` | background blur strength; auto = person-instance mask that fades to an elliptical fallback for small subjects |
| `--grade subtle|none`, `--vignette`, `--grain` | S-curve with warm highlights / cool shadows, vignette 0.22, grain 0.018 (none = no grade, vignette or grain) |
| `--smooth 0.32` | camera path smoothing sigma (s); higher = lazier camera |
| `--anchor-y 0.40` | where the upper body sits in a close-up crop |
| `--track-width 1920` | decode width used for tracking; use the full source width for tiny players |
| `--track-json` | reuse a track.json |

Single resample: the crop is cut with a sub-pixel Lanczos scale straight to 1080x1920 (no intermediate scale). `prep.upscale_*` in the sidecar is the factor (below 1 means downscaled from a 4K source; above about 1.3 is visibly soft).

## 2. How it works (short)

1. Vision `VNTrackObjectRequest` forward and backward from the seed; the human detector re-seeds every 0.25 s; a torso colour histogram (Bhattacharyya) rejects detections of occluders; a ROI detector with a widening window re-finds small subjects; hold with decaying velocity when nothing fits.
2. Hampel outlier filter, then zero-phase Gaussian smoothing of the camera path; eased zoom; crop clamped to the frame.
3. Matte: `VNGeneratePersonInstanceMaskRequest`, instance picked by overlap with the tracked box, dilated, feathered and temporally smoothed (EMA); the blurred layer is built with normalized convolution so the subject's colour does not bleed into the background. Below roughly 10-19% of output height the mask fades to an elliptical matte.
4. Raw BGRA frames from Swift are piped into ffmpeg x264.

## 3. Speed (processing seconds per output second)

Measured on this Mac while other lanes kept the load average near 300, so treat as upper-ish bounds:

| clip | source | out length | sec per out-sec |
|---|---|---|---|
| t1 close-up, no slow-mo | 4K 24 fps | 2.6 s | 2.3 |
| t2 medium + punch | 4K | 3.4 s | 6.3 |
| t3 strike, VT slow-mo, 4 waypoints | 4K | 5.3 s | 4.0 |
| t4 wide goal, VT slow-mo | 1080p | 2.9 s | 2.9 |

Earlier, with the heaviest load, the same jobs ran at 8-12 s/out-s. `--slowmo-method interp` (ffmpeg minterpolate on a crop window) is much slower and artefact-prone; do not use it. Tracking is typically 3-6 s per clip.

## 4. Recommended settings per shot type

| shot | settings | notes |
|---|---|---|
| Close-up reaction (face and torso fill the frame) | `--zoom-base 1.0 --blur 1.0 --blur-mode auto --smooth 0.32`, no slow-mo needed | Best-looking case: clean mask edges. Keep the clip to the moment before anyone walks in front. |
| Medium tracking (player running or kicking, 4K or high-res) | `--zoom-punch 1.25..1.4 --event-t <strike>`, optional `--slowmo ta:tb:0.5` around the strike | Add `--waypoints` at the strike and at the end if teammates cross in front. |
| Wide goal (player below about 10% of frame height) | `--track-width` = full source width, `--zoom-punch <= 1.5`, `--blur 0.6..1.0` (ellipse fallback is automatic), end the clip 0.3-0.8 s after the strike | The upscale is about 2.1-2.7x: expect softness, use sparingly (one wide moment per video). Use `peek.py --tiles 3` to seed the box. |

Slow-mo: use 0.5 for 0.8-1.4 s centred on the strike. Real 50/60 fps sources (`real`) look best; 24/25 fps sources use `vt` and can show light ghosting on fast limbs.

## 5. Test results (real footage; all files in `v13/work/_tracker_test/`)

Source A: Son training clip (`v10/production/118/mls-guaranteed-pay/media/mls-son-training.mp4`, 4K 24 fps). Source B: FIFA final broadcast clip (`dl/fifa_mbappe_final_brace.mp4`, 1080p). Contact sheets were inspected by eye.

| test | what | result |
|---|---|---|
| `t1_closeup.mp4` | close-up walk, blur 1.0, 2.6 s | tracked the whole clip; matte edges clean; camera smooth. A coach crossing in front at source 23.4+ breaks it (full occlusion), so the clip stops at 23.2. |
| `t2_medium.mp4` | medium shot, punch 1.25 at 28.0, 3.4 s | tracked, smooth pan and punch, checked full-res frames |
| `t3_strike_slowmo.mp4` | strike with 0.5x VT slow-mo, punch 1.4, 5.3 s | with the single seed the tracker slid onto a grey-bib teammate walking past after about 51.3 s; with `--waypoints` at 51.6, 52.75 and 53.8 the player is held for all 5.3 s and the punch-in lands on the strike |
| `t4_goal_wide.mp4` | tiny striker in a wide broadcast shot, VT slow-mo 6.3-7.3, punch 1.5, 2.9 s | tracked through the strike; ellipse blur; upscale mean 2.27x (soft). Beyond about 7.6 s (camera pan and a tiny target) the single-seed track is lost, so the clip ends there. |

Verified: 1080x1920, 30 fps, yuv420p, bt709 for t1-t4; sidecar JSON has all contract keys and one `subject_track` entry per output frame.

## 6. Known limits (honest)

- Tiny players in wide shots: about 2.3x upscale, so the picture is soft; the person mask fails below roughly 10% of frame height and the ellipse blur is used, which can clip limbs or leave a halo.
- Full occlusion by a large foreground person (coach or teammate passing close to the camera): the tracker holds or jumps to the occluder. Mitigation: `--waypoints` from `peek.py` at the occlusion exit, or cut before it. Not automatic.
- Identity swaps between teammates in the same kit are possible (t3 before waypoints). The torso histogram helps against occluders with different colours, not same-kit players.
- Camera pan plus a tiny target (t4 after the strike) loses the track; a single seed is not enough for long wide clips.
- Motion blur on fast limbs makes the mask edges wobble; VT frame interpolation can leave light ghost trails on fast limbs. Plain `real` slow-mo needs a 50/60 fps source.
- Waypoint stitching is a hard switch at the midpoint; a wrong waypoint box produces a visible jump (t4 test with a waypoint on the wrong runner showed this). Always check the sheet.
- Tests used one training clip and one broadcast clip; no wide 4K, night, or rain footage was tried.
- Audio is not handled here (video only); heavy jobs go through `slot.sh heavy 3`, so under load they wait.
