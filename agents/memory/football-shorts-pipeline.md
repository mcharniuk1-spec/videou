---
name: football-shorts-pipeline
description: "Where the football Shorts research, builders and finished videos live, and what tools and limits apply (Palmier MCP over HTTP, Kokoro voice, CC0 music, Codex flipbooks)"
metadata:
  node_type: memory
  type: project
  originSessionId: 3ecc6dfa-3604-4227-9ef7-70d80dba7636
  modified: 2026-11-20T15:48:23.084Z
---

Work folder: `<VIDEO_OPS>/research/video_build/` (research data one level up: `football_shorts.db`, `REPORT_frame_by_frame.md`).
Finished (2026-11-20): `deliver/football_1_ronaldinho_46.mp4` (57 s), `football_2_mudryk_dump_truck.mp4` (67 s), `football_3_ronaldo_number7.mp4` (30 s). Rebuild with `python3 build3.py ron2|mud2|por`, export `python3 exp3.py <name>`, then `fix_black.py` and loudnorm. Specs and timings live in `build3.py`; scripts in `v3/scripts.json`; notes in `V3_NOTES.md`, `WRITING_CHECK.md`.
Tools: Palmier Pro driven through its HTTP MCP at 127.0.0.1:19789 via `mcp.py` (the app must be open); voice Kokoro `bm_george` in `kvenv`; music CC0 "Phonk Song" (freesound 704410); HTML cards with HyperFrames (`hf/cards.py`); flipbook frames from Codex in `gfx/flip2/`, assembled with `assemble_flipbook.py`.
ElevenLabs (connected 2026-11-20, tools `mcp__f604d3ef-…__creative_*`, `account_get_usage`): free plan 10,000 credits/month, 0 used at start. Estimates for a ~500-char script: `eleven_v4` 500 credits, `eleven_flash_v2_5` 240 credits (≈0.5 credit/char). Candidate British sports voice: Nathaniel, id TdfSA3lJhYDuSNaJJ1GD (library, not yet auditioned). Always pass `generations_count:1` (default 2 doubles the cost) and never retry a generation. ~600 chars per 35 s video -> Flash covers about 33 videos per month, v4 about 16.
Open items: footage is third-party (internal draft only); style rules in [[feedback-video-editing-style]] still to apply.
