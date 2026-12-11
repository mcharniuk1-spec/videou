# v15 footage + clip lane brief (one agent per pair of stories)

Root: `<VIDEO_OPS>/research/football100`. Today 2026-12-11/12.

## Input
`v15/stories/<id>.json`, `lines[].shots[]`: each shot has `clip` (id "01".."NN") and `plan{source, moment, tc}`. One clip id = one distinct moment. Clip ids may repeat across lines (e.g. lock_in/think freeze); then one file serves both.

## Output (write ONLY in `v15/work/<id>/`)
1. `raw/mNN.mp4`: silent source windows (x264 CRF 10, original res/fps, ≤ 33 s each) from OFFICIAL channels only: clubs, leagues, UEFA, FIFA, broadcasters' official YouTube. Use yt-dlp `--download-sections` for short sections only, with downloads in `scratch/`. Listing chapters/metadata first is cheap.
2. `moments.json` and `FOOTAGE_NOTES.md` in exactly the format of `v13/work/p05/` (look at both files first).
3. **`clips/NN.mp4` + `clips/NN.json` for EVERY clip id in the story**, made with `v13/tools/prep_clip.py`:
   - 1080×1920, 30 fps;
   - subject tracking: pick the player with `v13/tools/peek.py`, look at the PNG, then pass `--subject-box`;
   - `--event-t` for goals/strikes/saves, so the builder centres the action;
   - `--zoom-punch 1.2–1.35` on goals.
   **Length:** ≥ the line's spoken length + 1.5 s. Estimate the spoken length as words ÷ 2.7 s, or use `v14_timing_est` if present. Shared clips: the sum of all their slots. Aim at ≥ 4 s; a clip is never looped.
   Look at a contact sheet of every finished clip (`v13/tools/sheet.py`):
   - the named player/moment is visible and matches the spoken words;
   - no burned-in logo in the centre.
4. If a planned moment does not exist in any official source, use the closest official shot that still matches the spoken words, and record it in `clip_subs.json` (`{"NN": {"planned": "...", "used": "...", "why": "..."}}`). Never reuse the same source window for two clip ids. Do NOT edit the story file.
5. Fact check: compare the story's on-screen numbers/minutes with what the footage shows (scorebug, captions) and with the story's `sources` (open them). Put mismatches in `FACTS_CHECK.md` (claim, story value, found value, source URL). Do not edit the story.

## Rules
- Heavy ffmpeg/prep jobs go through `v13/tools/slot.sh heavy 3 -- <cmd>`.
- Existing footage you may copy (not move):
  - `v14/work/t14_01/raw` (Arsenal 2-4 Real Madrid, 9 Dec, moments.json there);
  - `v13/work/*/raw`.
- No uploads, no publishing, no git.
- Final reply ≤ 250 words, per story:
  - clips made / clips needed;
  - substitutions;
  - fact mismatches;
  - weakest clip.
