# 029 · Neo-Synthwave Archive Edit Review

**Status.** The photo-led alternate renders and decodes. It is an editorial review package with zero seconds of exact-match video. The footage-led public master and independent sound-and-motion review remain open.

| Check | Result |
| --- | --- |
| Picture and timing | Master and upload-size alternate each decode completely. 1,162 frames at 24 fps, 48.4167 seconds, 1080 × 1920, H.264 yuv420p, limited range, Rec.709, `moov` before `mdat`. |
| Sound | AAC 44.1 kHz stereo. Actual encoded master measures **−14.1 LUFS integrated, −1.5 dBTP**. Voice starts on the poster. Kokoro `bm_george` at 0.91. Faster Whisper aligned all 10 beats. Audio is technically checked and reviewed by transcript. An independent listening pass remains open. |
| Programme picture origin | 1,006 still-photo frames (86.6%), 144 illustrative frames (12.4%) and 12 opening poster frames (1.0%). No untraced `footage/029` clips. Real figures appear as dated archives. The art clips carry an `AI ILLUSTRATION` label. |
| Art proof | Six built-in ImageGen outputs. Stadium plate, four-view character study, and shot key sheets. Three cap-counter keys, six boot-and-ball technique keys, and three stadium-light keys form 144 unique, individually decoded 1080 × 1920 RGB PNGs. Each shot starts with three anticipation frames, blends directional movement and uses a travelling glow cue. |
| Layout | Inspected poster and the midpoint of every edit shot. Restored Kane's full face to the selected crop. Replaced unsupported directional and time marks after visual inspection. Both poster JPGs are below 50 MB. |
| Captions | 32 sequential SRT cues, four words maximum. Word timing comes from the actual narration track. Corrections applied for Kane, Petar Sučić, the 2–1 result and the website. Graphics remain inside project safe area. |
| Source package | Seven CC originals verified by SHA-256 and image decode. Story sources and original licence terms recorded. Photos cropped and resized with credits attached. Studio metadata draft has 12 tags and four hashtags. |
| Upload-size review | `029-upload-review.mp4`, 8,263,493 bytes. Technical pass as above. Held with master because the release picture requirements remain open. No Studio action taken. |

## Reproduce

Run `voice.py` using the existing `../video_build/kvenv` Python with `HF_HUB_OFFLINE=1`. Run `layout.py` and `build.py` with the bundled Codex Python. The archive scripts write into this episode folder. The OpenAI-generated originals are under `art/`. The cuts and actual frame numbers are in [render-plan.json](render-plan.json). Contact sheet is [picture-qa-contact.jpg](export/picture-qa-contact.jpg). The final caption blend uses a local RGBA overlay because the installed FFmpeg lacks the ASS filter. The matching SRT and ASS files are retained for further editing.

## Media to clear

Exact UEFA fixture 2047879 on 12 November 2026. ITV shows the full 2–1 match, and Reuters lists a verified exact presentation still. Request from the relevant rights holder an adult-only two-person presentation and the 64′ penalty, then preferably 24′ and 59′. Require explicit permission for YouTube and vertical framing. No consent, licence or expense was assumed. [Source ledger](SOURCES.md)
