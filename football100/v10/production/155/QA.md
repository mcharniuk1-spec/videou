# Episode 155 production QA · 1 December 2026

| Check | Result |
| --- | --- |
| Event identity | `2023-03-22-cristiano-ronaldo-portugal-return-197`. Ronaldo explains his March 2023 decision after the 2022 World Cup. The 197th cap on 23 March is the consequence. The 2026 totals close the story. |
| Rights and visual lineage | The official Agencia LUSA YouTube metadata returned `Creative Commons Attribution license (reuse allowed)` for `LSTMLDYMFws`. Commons identifies the source as CC BY 3.0. All licensed source shots retain the complete 16:9 picture and original Lusa watermark, with a separate visible credit. Roberto Martínez’s separate, dated portrait is Bryan Berlin / WikiPortraits, CC BY-SA 4.0. [Source review](SOURCE-REVIEW.md) · [Attribution and facts](EDITORIAL.md) |
| Source coverage | 11 excerpts, 34.792 seconds of first-hand March 2023 press and training picture. The on-screen labels identify the two scenes. The match actions are labelled comic reconstructions. [Timeline](155-edit-timeline.json) |
| Source audio | 4.958 seconds of uninterrupted original Portuguese audio inserted at 4.792 seconds. Source and muxed-audio ASR agree on both spoken phrases. English translation appears in timed captions. |
| Illustration and captions | Original built-in ImageGen background and two atlases. Seven isolated alpha cels, 146 individually verified 540 × 960 comic frames, and 48 validated uppercase SRT cues. The compositor uses full-sized layers for the native 1080 × 1920 render. [Prompts](art/imagegen-prompts.json) · [Cels](qa/cels-contact.jpg) · [Captions](155.srt) |
| Picture review | Both poster dimensions passed. 19 shot midpoints were inspected on the full sequence contact sheets. The artwork, archive dates, score 4–0, 51′ and 63′ and cap metrics are visible. [Part 1](qa/final-contact-1.jpg) · [Part 2](qa/final-contact-2.jpg) |
| Final technical checks | 57.333 seconds, precisely 1,376 H.264 frames at 1080 × 1920 CFR 24 fps and 48 kHz stereo AAC. Entire file passed FFmpeg decode with `-xerror`. Programme mix −13.6 LUFS, −1.4 dBTP. Original 104 BPM instrumental, ten football and metric accents. SHA-256 `dafb65e25df26d0c9166cb2229239a58b3d1743b22c101423b126d8988872071`. |
| Preview and release files | Preview links resolved. [Final MP4](155-upload.mp4) · [Preview](preview.html) · [4K cover](poster-4k.jpg) · [Metadata](metadata.txt) |

Visual checks used the shot midpoints and source contact sheet. No separate continuous human listening pass is recorded. YouTube’s upload checks and public readback remain in the publication operator’s lane.
