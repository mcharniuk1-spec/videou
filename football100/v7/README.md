# v7 (2026-11-26): full re-export of all 100 Shorts

- Voice: the 33 videos that used ElevenLabs (EL_A/B/C: 002 005 008 011 014 017 020 and 023..098 step 3) were re-voiced with the free Kokoro `bm_george` (same chain as the other 67). Originals kept: `voice/NNN_el.wav`, `scripts.bak_el/`, `v7/bak_el/`. ASR match of the final mix vs script: re-voiced mean 0.888, other Kokoro mean 0.891.
- Pipeline `assemble_v7.py` = v5 (soft topic SFX, rising music, 0.55 s paragraph gaps, slow fades, no micro-inserts, captions on the word) + v2 plan for 001-010 + new animated end card (no betting wording, never a frozen frame) + footage shots moved off black source spans.
- Covers: `v7/cover/NNN_cover.png` (`cover_v7.py`): footer NEWS - ANALYSIS - FORECASTS, emoji no longer covers the speech-bubble text.
- Interludes: 001-015 Codex PNG (`anim/`), 016-100 own Remotion renders (`v2/seq/`); 011-020 use the Codex v3 art.
- Output: `FINAL_100_v7/videos/` (100 files). Earlier exports untouched (FINAL_100, _v2.._v5).
- Checks: `verify_v7.py` (contract, loudness, frame integrity, interludes at timecode, voice pauses, captions), `qa/audit_workflow*.json` (independent visual audit of contact sheets with adversarial verification), `asr_check.py`.
