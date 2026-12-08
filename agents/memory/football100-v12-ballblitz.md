---
name: football100-v12-ballblitz
description: v12 BallBlitz-style 10 Shorts (2026-12-05): pipeline files, published ids, Studio publish lessons
metadata:
  type: project
---

2026-12-05: user asked for BallBlitz-like style (full-screen zoomed clips, provocative titles, WhoScored/Transfermarkt-style animated cards, odds/rumours on popular players, louder Kokoro storytelling voice, audible Mixkit music, 1-2 quiet real SFX). Built 10 videos (Messi redo = worst one, before/after sent). All public on YouTube; ids in `research/football100/v12/publish/published_v12.json`. Code: `v12/engine.py`, `v12/stories.py`, `v12/voice12.py`; style notes `v12/research/BALLBLITZ_STYLE.md`.

**Why:** user wanted the whole channel moved to this style; 10 first as a test, ~66 older remain.
**How to apply:** continue from stories.py (add stories, run voice12 with kokoro venv, render, fact-check dated claims, upload copies ~8 MB). Caveats: voice never heard by a human; odds are dated snapshots; footage is press/archive (copyright risk); GTA 6 music skipped for copyright; no sourced player ratings.

Studio flow lessons: never press Escape in upload dialog (closes it; reopen via Content > Shorts > Edit draft; dismiss hashtag popup by clicking the header). Run `find "file input"` and wait ~5 s before file_upload. Bulk checkbox select fails; use per-row Visibility dropdown, pick Public, screenshot, then click the actual Publish button (it moves). See [[football100-youtube-publish]].
