# V9 montage handoff (2026-11-27, ~20:30 Europe/Sofia)

Stopped because the 5-hour usage window reached 93%. Resets 2026-11-27 23:00 Europe/Sofia.

## Done
- Read v9/art/CLAUDE_V9_MONTAGE.md, PROGRESS.md, assemble.py, brand.py, v2/tools/captions.py, plan structure.
- `python3 v9/check_art.py` -> 318/318 shots, 13,249/13,249 frames, all good.

## Not done
No assembler, no master, no short, no exports (v9/art/exports/ does not exist), no QA, nothing published.

## Facts for the next session
- Inputs present for all 14: v9/voice/NNN.wav + NNN.json (words, line_starts, line_ends; 8 lines, line 8 = CTA), v9/publish/NNN.json, v9/art/NNN/cover.png.
- plan.json per video: track, music_ss, endcard_start, total, frames, scenes[s, vo_start, start, end, shots[id, frames], sfx[name, t, shot]].
- Order: 079 097 091 096 010 021 028 059 061 067 069 070 072 074.
- v9/assemble.py is 30 fps: do not edit it. Write v9/art/_src/assemble24.py: import brand (BR.layers) and captions (CAP.caption_track(words, 0.1, cap_end, dir)), reuse GAIN/LEN and the audio filter graph, take frames from MONTAGE_TIMELINE.csv, end card = v8/brand/outro_v8.png, all video at fps=24, -r 24, AAC 44.1k stereo, faststart.
- Master: report animation frames (sum of shots) and total exported frames (animation + end card) separately. Cover: overlaying it on the first 3 frames would hide 3 animation frames, which breaks "each PNG once"; keep cover as a separate thumbnail file.
- Short (240-720 frames incl. end card): scenes and voice lines align, so cut whole scenes (keep 1, the turn, 7 = outcome) and concatenate the matching voice line segments + CTA line; recompute word times, SFX times and music; write an EDL per video (shot, first/last source frame, first output frame, audio edits). Do not speed up. Check the six-frame transition halves at each new join, otherwise hard cut.
- Output: v9/art/exports/{master,short,edl}/ plus REPORT.md.
- QA: ffprobe -count_frames, 1080x1920, SAR 1:1, 24/1, yuv420p, AAC 44100 stereo; loudness about -14.5 LUFS; contact sheets of exports muted; known visual caveats in PROGRESS.md and v9/art/_src/NNN/ QA notes (079 articulation/sign matte s2k3/legs s5k2; 010 match cut s6k4->s7k1). "Sound-on viewing" by an agent is not possible: report audio checks as measurements only.
- Time-sensitive: 079 must be published before Wimborne v Bradford (about 4-5 Dec 2026). Recheck 010, 061, 021, 067 facts on publish day.

## Publishing
The user wrote: "Публікую ці всі змонтовані відео з кепшеном і дескріпшеном, відповідно." The pasted brief says no external publication. Prepare the package (v9/publish/PUBLISH_SHEET.md, check_pub.py 14/14) and publish NOTHING until the user confirms in chat. YouTube limit is about 10 uploads per day.

## Continuation prompt
Work in <VIDEO_OPS>/research/football100. Read v9/art/HANDOFF_MONTAGE.md and v9/art/CLAUDE_V9_MONTAGE.md and finish the V9 montage: 14 masters, 14 shorts of 10-30 s, EDLs, verification report. Reply in Ukrainian, economically. Check 5-hour usage (mcp__ccd_session_mgmt__get_usage) at start and after each major step; run renders as background shell jobs that need no model attention; at 90% stop, update this handoff, and set a one-time scheduled task a few minutes after the reset to continue. Do not publish, upload or delete anything.
