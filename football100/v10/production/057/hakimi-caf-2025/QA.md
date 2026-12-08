# 057 readiness and source QA

**Local delivery only.** Release event is `2025-11-19-hakimi-african-player-of-year-rabat-knee-walker`, using the actual 19 November 2025 CAF Awards red carpet. The source does not show the award presentation or Bayern match footage. The public copy identifies arrival footage. Two family stills in each cover show the actual people on the red carpet on the same day. Prompt-derived art is visible separately and briefly below the real action.

## Editorial and visual checks

- The opening shows Hakimi's face in original clear motion. It then shows the actual medical knee walker. The CAPS sequence describes the arrival and injury before the CAF vote reveal.
- 533 and 317 are CAF voting points. Osimhen placed third with 240. Independent primary source review confirmed 1998 winner Mustapha Hadji, the 19 November date and preceding ankle sprain. The original reporter interview alternatives were removed to avoid making their faces appear to be named rivals.
- Fourteen picture windows track Hakimi, the knee walker or his family in a closer editorial portrait crop, preserving the complete original 16:9 view and Alyaoum24 marks in a synchronized companion below. Six context windows use the complete native picture wide. The animation uses wide camera with full marks. Subtitles stay below the moving portrait or wide panel. The clean portrait at 30.792s shows the same red carpet. The standalone poster uses separate intact 15.84s and 42.75s source stills, real Hakimi and mother, combined with original neo-synthwave rules and symbolic award art.
- Original knee-walker accent uses two separately extracted hero poses, award prop and flash prop, each with original transparency. Motion is 26 individually addressable PNG cels. The source provided no music or borrowed play audio. The project creates its own synth pulse, accent Foley and UK narration.
- Event and original provenance stay separate from the archived PSG–Le Havre 2026 pilot concept, 137's May 2025 title framing, and 124's Arsenal 2026 final. The delivery does not use a single frame of different coverage.

## Media provenance

- `media/alyaoum24-arrival-20251119-original.webm`: SHA-256 `40efc2f10edc484b26a7795575fec6d32f9452c799f5e13802647ab19779754a`. Exact first-party item, explicit public CC BY and all marks kept. Video track only.
- Same publisher's alternate reaction source remains in `media/` for editorial provenance. It does not contribute to the MP4, cover or public attribution.
- `edl.json` maps each rendered frame to a non-overlapping source window. [Sources and licence evidence](SOURCES.md).

## Encoded readback

| Check | Result |
|---|---|
| MP4 and sound | H.264 YUV420p, 1080×1920, CFR 24, 751 fully decoded frames, 31.291667s. AAC stereo at 44.1 kHz. |
| Authentic motion | 751/751 frames retain the intact original camera. 725/751 (96.54%) are pure camera apart from standard subtitles. The 26 animation frames (3.46%) retain the original camera fully visible. Zero archival still-only master frames. |
| Timeline | 20 distinct non-overlapping windows and 19 edits. 532 frames have a separately checked larger portrait and intact companion. 219 frames stay wide. All 728 eligible native change steps are recovered. Three low-motion steps. |
| Accessibility | 32 uppercase UK SRT cues, up to 3 words each, shortest 300ms, final cue 29.321s. Underlying speech is independently aligned. |
| Audio | −14.6 LUFS integrated, −1.5 dBTP, 1.1 LU range. |
| Duplicates | No match across 104 current queue rows, 100 legacy stories, 50 public-snapshot rows, 10 V10 and 10 V9 ledger rows at this freeze. |
| Covers | 1080×1920 and 2160×3840 checked by direct readback. 30.792s clean embedded portrait. |
| Master SHA-256 | `21974009bba175f6799fce2463a93bc6e82d492d5738d164381e67ddb7266f4f`. Digest manifest verified. |
| Event key SHA-256 | `4a33b4a6e6ab8692875d5e87f57e9f3bcf8c9855b3db61829343bd414825e353`. |

Files: `057-hakimi-caf-2025.mp4`, `057-en-GB.srt`, `metadata.txt`, `poster.jpg`, `poster-4k.jpg`, `OPERATOR.md`, `SOURCES.md`, `motion-coverage.json`, `qa/verification.json`, `qa/master-readback-contact.jpg`.
