# v9: 14 Shorts as full animated comics (010 021 028 059 061 067 069 070 072 074 079 091 096 097)
Replaces the v8 plan for 079/091/096/097. Codex: `v9/CODEX_V9_MASTER_PROMPT.md` + `v9/codex/NNN.md` (single-file copy: `v9/CODEX_V9_FULL_PROMPT.md`).
Pipeline: story `v9/story/NNN.json` (check_story.py) -> `voice.py` (kvenv python) -> `beats.py`, `make_plan.py` -> Codex art `v9/art/NNN/` -> `check_art.py NNN --fix` -> `assemble.py NNN` -> `v9/stage/`.
`assemble.py NNN --draft` = placeholder test (v9/draft). It builds without a cover if `cover.png` is missing: check the printed `cover=True`.
After a story text change re-run voice.py for that video, then make_plan.py (art frame counts change).
Not yet written: YouTube titles/descriptions for the new stories (publish/metadata_v7 describes the old narration).
Before publishing: recheck Benzema's contract status (010), Brighton's league position (061); real-person likenesses are not verified against photos.

## 2026-11-27: publish package and brand layer
- Texts: `v9/publish/NNN.json` (rules `SPEC.md`, check `check_pub.py`), copy-paste sheet `v9/publish/PUBLISH_SHEET.md` (`make_sheet.py`).
- `v9/brand.py`: frame + logo chip, hook/post-hook (0-5.4 s) and question card (last 3.5 s before end card); wired into `assemble.py`.
- Stories 061, 072, 074, 079 updated for events after the first version; after any story edit: voice.py NNN, make_plan.py, rebuild_prompts.py.
