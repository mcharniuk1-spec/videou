# PALMIER_RECIPE — assemble and export a v13 Short in Palmier Pro

Status: every step below was executed on 2026-12-05 against the running app (`/Applications/PalmierPro.app`, MCP `mcp__palmier-pro__*`) in project `v13-pilot` and checked on exported frames/audio. Evidence: `v13/work/_palmier_test/` (exports, `fr/` frames, `fr/sheet_master.png`). Helpers: `v13/tools/palmier_notes/` (`beat_grid.py`, `duck_keyframes.py`, `make_test_inputs.py`, `pilot_ids.json`).
No paid tool was used (no generate_*, upscale, magic mask).

## 0. Verdict (read this first)

| Area | Verdict |
|---|---|
| Timeline assembly (add_clips on V1/V2/A1/A2, move/trim/split, frame-exact cuts) | ROBUST. Cuts verified frame-exact in the export (cut at 113 and 242 land on the exact frame). |
| ProRes 4444 alpha overlay on V2 (HUD + Impact subtitles) | ROBUST. Alpha edges, 2 px hairline, soft shadow, 82% panels all composite cleanly at 1080x1920. |
| Colour (`apply_color`) and `grain`/`vignette` effects | ROBUST. Numeric knobs behave as documented. Vignette sign is a trap (section 6). |
| Ducking with `volumeDb` keyframes | ROBUST. Measured: music is exactly -10.1 dB in speech windows and -4.0 dB in gaps. |
| Scale/position keyframes (punch-in, slow pan) | ROBUST. Smooth, no black edges when the top-left stays within the bounds (section 4.6). |
| Export H.264 / H.265 / ProRes | ROBUST and fast (3 s for 11.5 s H.264; ~10 s ProRes) but **bitrate is fixed and low** (H.264 ~10.5 Mbps). Use the ProRes route for the master (section 5). |
| Beat detection (`detect_beats`) | PARTIAL. Irregular candidates, not a grid. Snap to a regular grid from `beat_grid.py` instead; use Palmier beats only as hints. |
| Speed ramp (`edit_speed`) | WORKS but slow-motion is frame repetition (no optical flow, no blending). Judders. Interpolate slow-mo in ffmpeg during clip prep, or accept it for short beats. |
| Palmier captions (`add_captions`/`add_texts`) | Can do plain Impact, but wrap into 2 lines and use local ASR. Keep Remotion subtitles in the overlay (reasons in section 7). |
| Loudness | NOT available (no loudnorm). Do -14 LUFS with ffmpeg after export. |
| Concurrency | Edits on different projects are independent. Exports are serialised machine-wide (one render at a time). Section 8. |

Fall back to ffmpeg (`v13/build13.py`) when: (a) the app is not running or MCP is unreachable, (b) a clip has SAR != 1 and cannot be re-prepped, (c) the story needs smooth optical-flow slow-motion or tracked blur/zoom paths per frame (those belong to the prep lane, not the timeline), (d) 10 stories must be exported in parallel faster than the single global export queue allows (a Short exports in 3-10 s, so this rarely matters), (e) you need a CRF/bitrate-controlled master directly (use ProRes then ffmpeg, so this is still Palmier-compatible).

## 1. Pre-flight (once per session)

1. `manage_project action=list`. Names are NOT unique (history has duplicates). Always carry `projectId`.
2. Create one project per video: `manage_project {action:"create", name:"v13-<id>", aspectRatio:"9:16", quality:"1080p", fps:30}` -> returns `id` (projectId) and `timelines[0].timelineId`. Result was `resolution:"1080x1920"`, fps 30.
3. Never reuse a timelineId or clipId across projects. A foreign id returns `Clip not found` (safe, no cross-edit).

## 2. Prepare inputs (ffmpeg, before Palmier)

Rules found the hard way:

- **Every clip must have SAR 1:1.** `scale=-2:1920,crop=1080:1920` gave SAR 5120:5121. Palmier read 1079x1920, **silently re-sized the whole timeline to 1079x1920** ("Matched timeline resolution to clip") and the clip got slightly stretched. Use:
  `-vf "scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1,fps=30,format=yuv420p" -an -c:v libx264 -crf 14 -r 30`
  Check with `ffprobe -show_entries stream=sample_aspect_ratio` (must be `1:1` or `N/A`). If the timeline is already wrong, fix with `set_project_settings {projectId,timelineId,width:1080,height:1920,fps:30}`.
- Prepped clips: 1080x1920, 30 fps CFR, yuv420p, no audio (matches the data contract).
- Overlay: ProRes 4444 with alpha (`-c:v prores_ks -profile:v 4444 -pix_fmt yuva444p10le`), 1080x1920, 30 fps. Palmier reads it as 1080x1920, honours alpha. Generator: `palmier_notes/make_test_inputs.py`.
- Voice: wav is fine (44.1k mono also fine). Music: mp3 imports directly.
- Paths with spaces and the external volume work. Files are **referenced in place**, so do not move or delete them while a project is open.

## 3. Import

`import_media {projectId, source:{path:"/abs/file"}, name?, folder?}` -> `{mediaRef, status:"ready"}` (inline, instant, free). One call per file (or pass a directory path to import a folder recursively). Media ids are per project (the same file gets a different mediaRef in another project). `get_media {projectId}` lists assets + timelines; use it to read `width` (must be 1080) and `durationSeconds`.

## 4. Build the timeline (frame math at 30 fps)

Frame = round(seconds x 30). Ranges are half-open `[start, end)`.

### 4.1 Place V1 clips from the story timeline
Use `endFrame`, NOT `source` seconds. `source:[0,3.76]` is floored to 112 frames and leaves a 1-frame hole before the next clip.

```
add_clips {projectId, timelineId, entries:[
  {mediaRef:A, startFrame:0,   endFrame:113},
  {mediaRef:B, startFrame:113, endFrame:213},
  {mediaRef:C, startFrame:213, endFrame:333}]}
```
Omitting `trackIndex` on all entries auto-creates one shared V1 (clips without audio create no audio clip). Check the reply `frames:[s,e]` and then `get_timeline` (look for `gaps`). To use a later part of a source, use `source:[t0,t1]` and then verify frames; or place the full clip and `set_clip_properties {trimStartFrame}` (trim values are source offsets in project frames).

### 4.2 Overlay on V2
Second call, omit trackIndex: `add_clips {entries:[{mediaRef:OVERLAY, startFrame:0, endFrame:N}]}` -> new track "V2" **above** V1 (index 0 composites on top). The overlay needs no blend mode (normal source-over with alpha). Do not grade or vignette it (only V1 clips).

### 4.3 Audio on separate tracks
One `add_clips` call per audio track, each omitting trackIndex: voice first (-> A1), music second (-> A2).
`{mediaRef:VOICE, startFrame:0}` and `{mediaRef:MUSIC, startFrame:0, endFrame:N}`.
Timeline length = the longest clip on any track. If voice is longer than V1, you get black tail frames. Make V1, overlay, voice and music end on the same frame (`N`).

### 4.4 Speed ramps (do this BEFORE placing audio/overlay and before choosing cut frames)
```
edit_speed {projectId, timelineId, clipId, action:"curve", points:[
  {position:0,    rate:1.0},
  {position:0.4,  rate:1.0, curveAfter:"smooth"},
  {position:0.55, rate:0.5, curveAfter:"smooth"},
  {position:0.7,  rate:0.5, curveAfter:"smooth"},
  {position:1,    rate:1.2}]}
```
- `position` is 0..1 of the visible SOURCE (not timeline). First and last must be 0 and 1. `rate` range 0.1-10.
- The clip gets longer/shorter (100 source frames -> 129-132 frames here) and **ripples only the following clips on the same track**. Overlay/audio on other tracks do NOT move. So: apply all speed edits first, read the new `frames` from the reply, then place audio/overlay with the final length.
- To land the next cut on a beat, `move_clips {moves:[{clipId, toFrame:F}]}`. It overwrites the previous clip's tail (trimmed, speed curve renormalised, still valid), then `set_clip_properties {clipIds, durationFrames:<DURATION>}` to cut the last clip to the end. `durationFrames` is a duration (clip length), not an end frame. A wrong value extended the clip beyond its source (I fixed it with a second call).
- Quality: slow-mo repeats frames (measured consecutive-frame diffs alternate ~1 / ~5-7 instead of smooth). For the hero strike use 0.5-0.6 for <= 0.6 s, or pre-interpolate in ffmpeg (`minterpolate` / RIFE) in the prep lane and put the result in as a plain clip.

### 4.5 Colour + effects (football grade that looked right)
Apply to V1 clips only (clipIds of the footage):
```
apply_color {projectId,timelineId,clipIds, contrast:1.08, saturation:1.06, temperature:120,
  shadowsHue:215, shadowsAmount:0.08, highsHue:40, highsAmount:0.06,
  masterCurve:[[0,0],[0.25,0.22],[0.75,0.78],[1,1]]}
apply_effect {projectId,timelineId,clipIds, effects:[
  {type:"stylize.grain",    params:{amount:0.12, size:1.3}},
  {type:"stylize.vignette", params:{amount:-0.4, midpoint:0.45, roundness:0, feather:0.7}}]}
```
- `temperature` 250 shifted RGB mean by about +10 R / -2 B (too warm for "subtle"). Use 80-150.
- Corner/centre luma ratio went 0.384 (raw) -> 0.238 with vignette -0.4: visible, not heavy. -0.25 is the "barely there" setting for already dark footage.
- `apply_color` MERGES (only passed knobs change). To copy a grade to other clips pass the `color` object from `get_timeline`. `reset:true` starts neutral.
- Do not use `stylize.glow` (neon is banned).

### 4.6 Keyframes: punch-in and ducking
Frames are CLIP-RELATIVE (0 = first frame of that clip). Last duplicate frame wins. Default interpolation is smooth; `"linear"` or `"hold"` as last element.

Punch-in (clip of 113 frames, 1.00 -> 1.12): scale rows are `[frame, width, height]` (normalised, 1 = full canvas), position rows are `[frame, topLeftX, topLeftY]` (TOP-LEFT, not centre). Keep the picture covering the canvas: for scale s centred, top-left = `(1-s)/2`; allowed range for x is `[1-s, 0]`.
```
set_keyframes {property:"scale",    clipId, keyframes:[[0,1.0,1.0],[112,1.12,1.12]]}
set_keyframes {property:"position", clipId, keyframes:[[0,0,0],[112,-0.06,-0.06]]}
```
Slow pan at 1.15: scale `[[0,1.15,1.15,"linear"],[102,1.15,1.15,"linear"]]`, position x `-0.02 -> -0.13` (bounds 0..-0.15), y `-0.075` (centred). Checked on export: edge pixel columns/rows keep real content (std 21-103), no black bars. To follow a tracked subject, compute the position path from `subject_track` (cx,cy normalised in the OUTPUT frame): `topLeftX = 0.5 - cx*s`, clamped to `[1-s, 0]`, one row every 3-6 frames with `smooth`; smooth the path first (the prep lane filters it).

Music ducking (music clip on A2, starting at frame 0). Speech from the word timings; merge gaps shorter than 0.5 s into speech; 6-frame ramps:
```
python3 v13/tools/palmier_notes/duck_keyframes.py voice.json --seg-gap 0.4 --total-frames N
set_keyframes {property:"volumeDb", clipId:MUSIC, keyframes:[[0,-10,"smooth"],[159,-10,"smooth"],[171,-4,"smooth"],[189,-4,"smooth"],[201,-10,"smooth"],[344,-10,"smooth"]]}
```
(pilot values; voice 0-5.5 s, gap 5.5-6.5 s, voice 6.5-11.5 s.) Measurement on a muted-voice export: speech windows -10.1 dB vs source music, gap -4.0 dB. The dB values are relative to the music clip's own level, so first match levels: measure `volumedetect` mean of voice and of the music window; set the base `volumeDb` of the music clip (set_clip_properties) so that `music_mean - 10 == voice_mean - 10`, i.e. subtract `(music_mean - voice_mean)` from all rows. In the pilot the voice mean was -18.6 dB and music mean -16 to -22 dB, so music sat about 13 dB under the voice, a little below the -9..-11 target. `set_keyframes volumeDb` replaces `set_clip_properties volumeDb` (the latter clears keyframes). Voice itself: boost with `set_clip_properties {volumeDb:+3}` on the voice clip if it is too quiet, then loudnorm in ffmpeg.

### 4.7 Beat snapping
`detect_beats {projectId, mediaRef:MUSIC, startSeconds:0, endSeconds:20}` returns source-second `beats`, `downbeats` (and no bpm in practice). On `126.mp3` the intervals ranged 0.08-0.44 s (median 0.24 s, actual beat 0.43 s, ~139.3 BPM) and only 19 of 40 beats matched an independent onset detector within 60 ms. Palmier's own formula: timeline frame = `startFrame + (B*fps - trimStartFrame)/speed`.
Use the regular grid instead:
```
python3 v13/tools/palmier_notes/beat_grid.py <music.mp3> --max 60 --out work/<id>/grid.json
from beat_grid import grid, snap_frame   # snap_frame(t_sec, grid, fps=30, every=1|4, music_offset=0.0)
```
126.mp3: 139.33 BPM, first beat 0.36 s. Rule: plan cut times from the story, snap each to the nearest grid beat (every=4 for chapter changes), then place clips with `endFrame`. In the pilot, cuts at frames 113 and 242 matched Palmier hints and the grid within 1 frame. If the music clip starts later on the timeline, pass `music_offset` (seconds) and use `trimStartFrame` consistently.

## 5. Export

```
export_project {projectId, timelineId, mode:"video", codec:"ProRes", resolution:"1080p", outputPath:"/abs/work/<id>/palmier_master.mov"}
manage_exports {projectId, action:"list"}     # status queued|rendering|completed, progress %
```
Poll `manage_exports` or the file mtime. A `.<name>-<uuid>.partial.<ext>` file exists while rendering and is renamed at the end. Export only when asked to deliver (tool rule); in this pipeline the assembler lane is that request.

Facts measured (11.5 s, 1080x1920, 30 fps):

| Codec | Result | Wall time |
|---|---|---|
| H.264 | High, yuv420p, bt709, **10.5 Mbps** video, AAC LC 48k stereo 249 kb/s, 15.5 MB | first call ~15 s (cold), later 3 s |
| H.265 | Main10, yuv420p10le, 8.8 Mbps, same AAC, 13.0 MB | ~8-10 s (queued behind H.264, 79% at 16:03:01, done before 16:03:07) |
| ProRes | ProRes 422 Standard (`apcn`), yuv422p10le, 142 Mbps, audio PCM f32, 210 MB, **no alpha option** | ~10 s |
| H.264 `resolution:"2K"` | 1440x2560 upscale, only 15.7 Mbps | ~5 s |

There is no CRF/bitrate control. `resolution` accepts 720p/1080p/2K/4K/"Match Timeline". Do not upscale for quality.

**Master route (recommended):** Palmier ProRes -> ffmpeg (tested: 8.7 s, 38 Mbps, -13.7 LUFS, peak -1.3 dBFS):
```
ffmpeg -y -i palmier_master.mov -c:v libx264 -crf 14 -preset slow -pix_fmt yuv420p \
  -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 -c:a aac -b:a 256k -movflags +faststart out/<id>/<id>-v13.mp4
```
Then make `-upload.mp4` (<= 9.4 MB) from the master with the usual two-pass/CRF tune, the first-frame PNG, etc. Delete the ProRes afterwards (200 MB per 11 s; ~1 GB per 55 s Short).

## 6. Verification checklist (all done in the pilot)

1. `get_timeline`: no `gaps`, `width` 1080, `totalFrames` = voice length, track order V2 above V1.
2. ffprobe export: 1080x1920, r_frame_rate 30/1, nb_frames = totalFrames, audio 48 kHz.
3. Frames: extract with `ffmpeg -ss T -i file -frames:v 1` and LOOK (done: `fr/sheet_h264.png`, `fr/sheet_master.png`, `fr/crop_panel.png`, `fr/crop_sub.png`). Overlay alpha composited correctly: crisp Impact outline, soft shadow, gold hairline, panel shows the footage through at ~82%.
4. Cut frames: decode gray frames and look for diff spikes at the planned frames (spike at 113 and 242; other spikes (52, 111, 147, 193) were cuts inside the source clips themselves, confirmed on the source file).
5. Grade/vignette: compare centre vs corner luma and RGB means against the raw prepped clip.
6. Ducking: export the same timeline copy with the voice track muted (`create_timeline from` + `manage_tracks set muted:true`), compare `volumedetect` windows with the raw music file.
7. `inspect_timeline` is only a 288x512 preview with a grid; fine for layout, do not use it to judge grain, vignette or sharpness. Judge exported frames.
8. `ebur128` on the final master (-14 LUFS, TP <= -1.5 dBFS).

## 7. Palmier captions/text vs Remotion Impact captions

Tested `add_captions` (preset `condensedRedImpact`, then restyled), `add_texts`, and SRT import.
- Impact IS available: `style:{fontName:"Impact", fontSize:84-96, fontCase:"uppercase", color:"#FFFFFF", outline:{enabled:true,color:"#000000",width:7-8}, shadow:{enabled:true,color:"#000000",opacity:0.55,blur:10,offset:{x:0,y:4}}, alignment:"center"}`, `transform:{x:0.5,y:0.68-0.70}`, `animation:"off"`. `bold:false` is rejected ("Impact has no non-bold face"); the bold flag stays true.
- Free ASR (local) misheard the Kokoro voice ("Net 365 ... -300 about"). Palmier cannot take our word timings except through an SRT: `import_media` the `.srt` then `add_captions {subtitleMediaRef}` (cues placed exactly: 0.3 s -> frame 9, 4.2 s -> frame 126; styling afterwards with `update_text {captionGroupId,...}`). `subtitleMediaRef` cannot be combined with other args, so style in a second call.
- The caption box wraps: 3-word cards at 84 pt wrapped to 2 lines ("HAALAND / SCORED AGAIN"). Remotion controls line length, the pale-yellow `#FFE14D` number emphasis, safe-zone position and per-card timing deterministically.
- Verdict: Palmier can do plain Impact, but equal quality is not guaranteed and the caption layout is not frame-deterministic across fonts. Keep the Impact subtitles inside the Remotion overlay (as agreed). `add_texts` with a rounded translucent background + gold outline works and could serve simple lower-thirds if Remotion is down (`background:{enabled:true,color:"#0B0C0F",opacity:0.82,cornerRadius:24,padding:{x:40,y:24},outline:{color:"#C9A24B",width:2}}`, `animation:"slideUp"`), but use the overlay by default.

## 8. Concurrency (two agents, two `v13-*` projects)

Tested from one session: created `v13-pilot-b` while `v13-pilot` was rendering, imported/added clips/graded in B while A rendered, and queued both exports.
- Project/timeline/clip/media ids are scoped per project. Calls with another project's clip id fail with `Clip not found` (no cross-contamination; a parallel block of 4 calls on both projects returned correct per-project results).
- Edits are NOT blocked during an export (A rendering ProRes ~10 s while B imported, added, graded: all returned immediately).
- **Exports serialise machine-wide**: B's export returned `queuePosition:1, status:"queued"` while A's ProRes had position 0, and ran right after A (A done 16:03:59, B done 16:04:00). `manage_exports {projectId}` lists only that project's jobs, but the queue is global.
- Cost: with ~3-10 s per H.264 Short and ~10 s per ProRes Short, ten queued exports take under 2 minutes. Poll `manage_exports`; do not assume a "stuck" job.
- Not tested: two truly independent agent sessions hitting the MCP at once. Everything goes through one app instance and one HTTP endpoint, so keep every call carrying its own `projectId` and avoid `manage_project action:"show"` (it steals the window). Projects stay open (`openCount` grows; agents cannot close them). Prefer reusing one project per video (a `v13-<id>` per Short) and do not name two projects the same.
- `undo` takes an `actionId` and works per project; do not rely on it across agents.

## 9. Pitfalls hit (short list)

1. SAR != 1 on a prepped clip -> media width 1079 -> timeline auto-resized to 1079x1920. Always `setsar=1`.
2. `add_clips source:[a,b]` seconds is floored to frames and leaves 1-frame gaps. Use `endFrame`.
3. `edit_speed` ripples only the same track: audio/overlay keep their old end. Do speed first.
4. `set_clip_properties durationFrames` is a duration, not an end frame. A wrong value makes the clip longer than its media.
5. Vignette sign: positive `amount` brightens the edges (my first export had a faint reverse vignette: corner/centre ratio 0.366 vs raw 0.384). Use negative values to darken.
6. `temperature:250` is visibly warm. 80-150 for subtle.
7. `move_clips` onto an occupied range trims the clip underneath (non-destructive for curves, but check `get_timeline`).
8. Slow-mo is frame repetition. `detect_beats` is irregular. No loudnorm. Fixed low export bitrate. (Handled by sections 4.4, 4.7, 5.)
9. `inspect_timeline` is low resolution and does not replace judging exported frames.
10. Names are not unique; the timeline of a new project is "Timeline 1" with a per-project id. `create_timeline {from}` makes a safe A/B copy (new clip/track ids; re-read `get_timeline`).
11. `bold` cannot be turned off for Impact text; it did not change the look.
12. A `rm -f dir/*` in a shell was blocked by the Claude Code safety check; delete explicit file names instead.

## 10. Minimal call sequence for one Short (copy this)

1. `manage_project create` -> projectId, timelineId.
2. ffmpeg prep (SAR 1) done by prep lane; overlay `gfx.mov`; `voice.wav`; music mp3.
3. `import_media` x (clips, gfx.mov, voice, music) -> mediaRefs.
4. `add_clips` V1 (all cuts, `endFrame`) -> per-clip `speed` via `edit_speed` where needed -> re-read frames -> snap cuts to beat grid with `move_clips` + trim last clip.
5. `add_clips` overlay (V2), voice (A1), music (A2) with the final end frame `N`.
6. `apply_color` + `apply_effect` on the V1 clip ids. `set_keyframes` scale/position per clip (punch-in / tracked path). `duck_keyframes.py` -> `set_keyframes volumeDb` on the music clip.
7. `get_timeline` (gaps, width, totalFrames) -> `inspect_timeline` quick layout check.
8. `export_project codec:"ProRes"` -> poll `manage_exports` -> ffmpeg master (x264 CRF 14 + loudnorm) -> verify frames/audio -> delete ProRes.
