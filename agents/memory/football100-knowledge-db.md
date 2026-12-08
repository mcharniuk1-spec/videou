---
name: football100-knowledge-db
description: "Compact SQLite+zstd knowledge DB for the 100-football-videos project (news, Ballon d'Or packs, corpus metadata/transcripts, frame notes, scripts) and how to query it cheaply"
metadata:
  node_type: memory
  type: project
  originSessionId: 3ecc6dfa-3604-4227-9ef7-70d80dba7636
  modified: 2026-11-20T15:42:26.020Z
---

Path: `<VIDEO_OPS>/research/football100/db/f100.sqlite`, tool `football100/fdb.py` (`init`, `ingest-news|bo|corpus|old`, `q "<terms>" --t news|vids|scripts -n 8`, `get news|bo|vid|script <key>`, `put-script`, `stats`, `pack`).

**Why:** Max asked (2026-11-20) for a small DB (MySQL or similar) with compressed materials so frames, transcripts and news do not load into context or fill the disk. SQLite chosen over MySQL: one file, no server, FTS5 built in; long text is zstd blobs and the search index is contentless.
**How to apply:** query with `q`/`get` and read short rows; never `cat` whole JSON files. Ingest agent outputs (news/*.json, bo/*.json, corpus/corpus_all.json) after each workflow, then work from the DB. Old frame notes (4942 rows, 220 videos) are already stored (0.25 MB vs 61 MB of jpg frames/sheets in `research/frames` and `research/sheets`; do not delete those without asking).

Related: [[football-shorts-pipeline]], [[feedback-video-editing-style]]
