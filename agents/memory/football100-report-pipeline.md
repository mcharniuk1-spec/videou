---
name: football100-report-pipeline
description: "Football100 analytics workbook, cover-as-first-frame stage, and how to refresh both after Codex frames or new covers"
metadata:
  node_type: memory
  type: project
  originSessionId: 3ecc6dfa-3604-4227-9ef7-70d80dba7636
  modified: 2026-11-22T09:53:47.260Z
---

Football100 (`research/football100/`) now has two extra pipeline stages built 2026-11-21:

- `cover_frame.py`: last stage. Puts `deliver/NNN_cover.png` into frames 1-3 (0.1 s at 30 fps) of every final video; audio is copied (bit-identical), frame count unchanged. Masters in `deliver/` and `pilot/` stay cover-less; output goes to `FINAL_100/videos/` and `FINAL_100/pilot_extra/`. Re-run after any rebuild or new cover art. The user said "25th frame"; I read it as a one-frame-style flash at the start (3 frames); ask if they meant a different position.
- `report/`: `build_features.py` (code-computed fields, ctx files), `taxonomy.py` (single source for labels), `reconcile.py`, `export_report.py` -> `FINAL_100/football100_report.xlsx` + csv. Labels in `report/final/NN.json` + `CORRECTIONS.json` came from two blind annotators, an adjudicator and a QA critic. Scores are predictions; formulas were not recalculated by a spreadsheet engine here.

**Why:** the user wants to compare real view performance against hook type, topic, story structure, voice and poster.
**How to apply:** after Codex inserts are built, run `cover_frame.py`, then `report/build_features.py` and `report/export_report.py`. Labels are reused; only code-computed fields refresh. See [[football-shorts-pipeline]] and [[football100-plan]].

**Codex insert hand-off (2026-11-21):** `codex/CODEX_RUN_ALL.md` is the one-paste kickoff (261 scenes, resume via `codex/check_flip.py --todo`, `--fix` flattens alpha and resizes to 1080x1920). Inserts replace footage inside a line (build100 plays a 2.0 s flip clip), so video length does not change; they are about 11-12 percent of runtime. When the user says Codex is done: check_flip.py -> frames_to_clips.py -> rebuild all 100 (build100/batch) -> re-export deliver -> cover_frame.py -> report/build_features.py + export_report.py.

**Partial Codex build (2026-11-22):** Codex finished only 12/261 scenes (flip/001_1..005_1; frames are simple programmatic vector drawings, small figures). Videos 001-005 were rebuilt with them (005 has 1 of 2). Old masters backed up in `bak_pre_flip/` (original build100.py as `build100.py.orig`). build100.py now overlays each flip on the first 2.0 s of its line and keeps the footage plan unchanged (earlier version shifted all later footage). To finish: when more scenes pass `check_flip.py`, run `frames_to_clips.py`, then rebuild only the affected videos (scratchpad refin.py logic = build100 -> export100 -> loudnorm -> deliver + small), then `cover_frame.py N...` and the report refresh.

**v2 animation job (2026-11-22):** the user wants ~10+ s of 24 fps animation per video (hook questions, news cards, interviews, comic threads, polls, stat icons, transitions). Built `codex/v2/make_plan.py` -> `codex/v2/plan.json` + `plan/NNN.md` (100 videos, 761 sequences, 32,646 frames, 288-396 per video, timed to narration, waves W1 HOOK/NEWS/COMIC1, W2 INTERVIEW/PROVOC/COMIC2, W3 STATS/COMIC3), `codex/check_anim.py` (frame verifier, `--todo --wave N --fix`), `codex/CODEX_V2_MASTER_PROMPT.md` and `CODEX_V2_RUN_ALL.md` (the paste). Output goes to `anim/NNN/sKK/f0001..fNNNN.png`. Keyframes plus code in-betweening, because 32k independent image generations is not realistic.
**Why:** the first Codex run drew only 12 of 261 scenes and they were weak (tiny figures, no depth), so v2 works in waves across all 100 videos and sets a quality bar.
**How to apply (assembly, still to build):** `anim_to_clips` (24 fps frames -> mp4, resample to the 30 fps timeline), place each sequence at `plan.json` start time over footage (skip missing sequences), burn subtitles (max 2 lines, 3-6 words per chunk, bottom zone), then export, loudnorm, cover_frame, report refresh. The old flip inserts (`flip/`, `clips/flip_*`, videos 001-005) are superseded. Note: old build100 placed flips at `after_line+1`, v2 anchors comics at the start of line index `after_line`.
