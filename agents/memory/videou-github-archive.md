---
name: videou-github-archive
description: "Public repo mcharniuk1-spec/videou holds the full text archive of the football Shorts project (data, methods, agent logs); how it is built and refreshed"
metadata:
  node_type: memory
  type: project
  originSessionId: 98ff7acc-d75b-4e3d-bf6b-f882df69230a
  modified: 2026-12-08T13:38:17.655Z
---

2026-12-08: the user asked to publish all methods, automation, data, sources, logs and roles of the football video work to https://github.com/mcharniuk1-spec/videou (public). Pushed commit 6f871ac: 9,433 text files, ~123 MB, no media.

Local checkout: `<VIDEO_OPS>/_github/videou`. Rebuild with `python3 _github/tools/export_repo.py _github/videou` (the private copy in `_github/tools/` holds the real email/IP filters; the repo copy in `videou/tools/` reads them from env vars), then `python3 tools/build_catalog.py` (123 published IDs from all publish ledgers), rescan for secrets, commit, push.

**Why:** reuse of the dataset and methods by others; supersedes the older text-only repo news_on_sport (its docs copied to `docs/legacy_news_on_sport/`).
**How to apply:** after a new edition or publish batch, add its ledger to `tools/build_catalog.py` LEDGERS and re-export. Exporter drops yt-dlp `*.info.json`, `dl/ scratch/ cand/ media/` dirs and any file containing googlevideo signed URLs (they leaked the home IP), plus `projects.json`, skill-archive, `*.bak*`. Licences since 2026-12-11: MIT for code, CC BY 4.0 for own texts (LICENSE, LICENSE-CONTENT.md); music and public videos only as name + link, never uploaded. Docs: README (UA + EN summary), docs/VIDEO_TYPES, METHODOLOGY, ARCHITECTURE, DATASET, AGENTS_AND_ROLES, OWNER_RULES, RIGHTS_AND_LIMITS.

Related: [[football100-youtube-publish]], [[football100-v13-quiz-playbook]], [[football100-knowledge-db]]

2026-12-11 (commit f3b1e16): repo is handed to a team integrating About Football into article writing. Added `docs/FOR_ARTICLE_WRITERS.md`, `catalog/PERFORMANCE.md` + `performance.csv` + `charts/`, `data/channel_snapshot_YYYYMMDD.jsonl`. Refresh stats: `bash tools/fetch_channel_snapshot.sh && python3 tools/channel_stats.py`. Our channel ID is `UCn0Kt7EZUh9RTzPsO_qpo4g` (UC9LQ…, often mentioned in the files, is another channel). Story 020 ID hjoYEpe96V4 is hard-coded in build_catalog.py (missing from its ledger).
Owner verdict 2026-12-11: the best video type is the v13 Vinícius quiz (big text + A/B/C question); apply quiz to some new videos.
