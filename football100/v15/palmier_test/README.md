# v15 palmier_test — proof that Palmier presets apply through MCP on our footage

- Palmier project: `v15-palmier-test` (projectId `2E51DD75`, timeline `26637508`, `~/Documents/Palmier Pro/v15-palmier-test.palmier`). Local test only, nothing uploaded.
- Footage: `v13/work/p05/clips/07.mp4`, `10.mp4`, `09.mp4` (referenced in place). Music `v13/music/dot-tech-house-vibes.mp3`; SFX `v13/music/sfx/stadium-whoosh.wav`, `bass-hit-deep.wav`.
- `v15_palmier_test.mp4`: Palmier H.264 export, 1080×1920, 30 fps, 284 frames (9.47 s), AAC; integrated −16.4 LUFS (not mastered).
- `contact_sheet.png`: 24 frames of the final export (see `../MOTION_SPEC.md §5` for frame numbers). `fr/full_095.png` = title frame at full res; `fr/tilt_241_245_252.png` = tilt check.
- `mcp_log.jsonl`: every MCP call with arguments and result (includes the first export with the wrap bug and the tilt retest).
- `timeline_final.json`, `texts_receipt.json`, `ids.json`: ids and the timeline state.
- `mcp_client.py` + `pm.py`: minimal JSON-RPC client and logger (`import pm; pm.call(tool, args)`). Palmier must be running.
