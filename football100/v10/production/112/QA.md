# 112 · Offline master verification

**Full archive-based review cut.** The 29 November 2026 fixture has zero authorised match frames in this cut. The five rights-clear photos are authentic contextual archives. Each appears with its source-event date and author. The 70th-minute action is an illustrated reconstruction with schematic positions. [Rights ledger](SOURCES.md) · [Narration and edit](SCRIPT.md)

| Check | Result |
| --- | --- |
| Picture and timing | Entire MP4 decoded with FFmpeg `-xerror`. 1,307 frames at 24 fps, 54.458 s picture, 54.500 s container, 1080 × 1920, H.264 yuv420p, limited-range Rec.709, `moov` before `mdat`. Longest shot 3.417 s. |
| Provenance by frame | 982 real archive-photo frames (75.13%), 250 comic frames, 61 schematic frames and 14 mixed poster frames. Count excludes the cover from the authentic share. |
| Visual inspection | Inspected a decoded mid-frame from all 22 cuts plus five additional keeper/ball states. Corrected four photo crops and re-checked the face area, rights overlays and scoreboard. The generated view shows approach, clearance of the keeper, the far upright and the finish behind the line. |
| Audio | AAC stereo 44.1 kHz, −14.1 LUFS integrated, −1.6 dBTP. Offline ASR recognised the 35th-minute opener and the 35-minute interval, Robertson, score, first-in-league scope and the closing question. It returned phonetic spellings for Maddison, Roefs and nil. Caption spellings follow the official match sources. |
| Captions | 47 checked UTF-8 SRT cues with increasing, non-overlapping times. The master carries burned captions. |
| Posters | Both JPEGs decoded at 1080 × 1920 and 2160 × 3840. They preserve the visible and EXIF photo credits. Each is under 50 MB. |

[Master MP4](export/112-archive-review.mp4) · [Technical record and digest](export/technical-qa.json) · [Contact sheet 1](export/picture-qa-1.jpg) · [Contact sheet 2](export/picture-qa-2.jpg) · [Narration ASR readback](export/112-asr-readback.json) · [SRT](export/112.srt) · [Metadata](export/112-metadata.txt)

To rebuild, run `../render_narration.py` with the project’s offline Kokoro Python and pass `story.json`. Run `build.py` with Python, Pillow, NumPy and FFmpeg. The cut is local. Release status stays with the project owner. [Narration script](../render_narration.py) · [Master build](build.py)
