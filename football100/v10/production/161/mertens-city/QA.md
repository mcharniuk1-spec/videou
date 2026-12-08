# Episode 161 release verification

**Final local master.** Event `2025-06-06-napoli-dries-mertens-honorary-citizenship`. The edit matches the assigned neo-synthwave style and centres the actual civic ceremony. The final master does not share the title or event key of any record found in the saved publishing ledger. [Preview](preview.html) · [Rights and match evidence](SOURCE-REVIEW.md)

| Check | Result |
| --- | --- |
| Master | 29.875 s, 717 frames, 24 fps CFR. H.264, 1,080 × 1,920, yuv420p. Stereo AAC at 44.1 kHz. Fast-start and full audio/video decode passed. [MP4](161-naples-called-him-ciro.mp4) |
| Original camera | All 717 encoded central picture regions match 16 selected windows of the original Naples municipal camera. Opening starts on Mertens signing the book. Mertens, Gaetano Manfredi and the names engraved on the actual award are visible. All source marks and selected embedded bylines remain legible at source geometry. [Edit list](161-edl.json) · [Encoded contact](qa/encoded-contact.jpg) |
| Motion split | 653/717 clean moving frames, 91.0739%, after excluding the fixed thumbnail overlays, the 17-frame flag and the illustrated frames. No still-only frames and no near-identical clean source frames. The illustrated accent is 33 frames, 4.6025%. [Canonical motion check](motion-coverage.json) · [Frame proof](qa/verification.json) |
| Captions | All 27 uppercase cues match the entire English UK script. Positive length, ordered timing and non-overlap passed. The visible caption emphasises 34 and 148 separately. The Belgian flag is brief and timed to the spoken nationality. [SRT](161.srt) |
| Audio | Measured −14.1 LUFS and −2.6 dBTP. Original 112 BPM synthesiser, soft press shutter, football impact and score accents. Encoded audio readback recovers every story line and both goal counts, with phonetic spelling of Ciro and Dries. [Cue sheet](161-sound-cues.tsv) · [Encoded audio readback](qa/final-audio-asr.tsv) |
| Covers | Genuine Mertens and Manfredi photographs from the original 6 June award camera, AboutFootball badge, 148, and neo-synthwave props. Both dimensions rendered and checked. [1080p](poster-1080x1920.jpg) · [4K](poster-2160x3840.jpg) · [Embedded thumbnail frame 10](qa/thumbnail-frame.jpg) |
| Release text | Uppercase exact title, English UK description, hashtags, AboutFootball.uk, and original rights and author credit. [Metadata](metadata.txt) |
| SHA-256 | `3804245791097ec36684e63052afbe0550319834bf4117574abdbc3b136b3a1a`. [Delivery digests](SHA256SUMS) |

Run `voice.py` using the existing offline Kokoro interpreter. Run `render.py` with the project Pillow and FFmpeg tools, then run `verify.py` against the generated master. [Art record](art/generation.md)
