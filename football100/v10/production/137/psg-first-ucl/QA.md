# Episode 137 local release checks

**Passed, 1 December 2026.** The 32.000-second Short uses the Presidency’s first-party moving camera from PSG’s 1 June reception. Audio and captions describe the 31 May Munich final. The opening context gives the celebration date, and the final line says it is the next day. The 63′ comic insert is explicitly labelled as an illustration.

## Verification

- 1080 × 1920, CFR 24 fps, 768 frames, H.264 yuv420p with MP4 fast-start. Audio is AAC stereo 44.1 kHz. Complete audio and video decode passed. Measured −14.0 LUFS integrated and −2.6 dBTP.
- 768 of 768 frames compared by picture content to the original 1080p camera windows. The final master keeps every original source strip unobscured. No frames rely only on a still photograph.
- Independently detected 63 overlay frames out of 768 (8.20%). Fourteen opening frames use the real Doué portrait and a branded hook over ongoing footage. Sixteen additionally retain the opening event context. Thirty-three contain the superimposed comic graphic (4.30%, 1.375 seconds), with the original camera still visible. The 705 clean frames alone account for 91.80%; after also excluding 10 near-identical clean native frames, 695 visibly changed clean frames remain (90.49%).
- Verified 16 distinct archive cuts with no overlapping source windows, 49 ordered uppercase SRT cues, and the exact opening poster overlay range. Numeric pulses for 5–0, 12′, 20′, 63′, 2 GOALS and 1 ASSIST are separate from the verbatim subtitle track.
- Both real-image covers opened and matched 1080 × 1920 and 2160 × 3840. Frame 10 (0.417s) is the cover candidate inside the export. The genuine athlete remains prominent in the cover alongside a genuine trophy-room group image and a supporting original comic illustration.
- Reviewed the encoded contact sheet, selected frame and poster for visual legibility, natural facial features, source geometry, and separation of the two event dates. The source offers ceremony footage only. The match facts are sourced from the UEFA report and checked against the club match report.

## Files

- `137-doue-first-ucl.mp4`, SHA-256 `f7b7b7d8989e658d6cffcb5a9171cc26150cd1c8cbea614bb55e15b68b409c69`.
- `137.srt`, `metadata.txt`, `poster-1080x1920.jpg`, `poster-2160x3840.jpg`, `preview.html` and `SOURCE-REVIEW.md`.
- `137-edl.json`, `137-voice-timing.json`, `137-sound-cues.tsv`, `motion-coverage.json`, `qa/motion-pixel-audit.json`, `qa/verification.json` and `qa/encoded-contact.jpg`.

This review covers the local file and its publication materials. Studio publication is a separate operation.
