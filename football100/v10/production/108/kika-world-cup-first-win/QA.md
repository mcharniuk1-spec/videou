# QA · 108 · Kika’s World Cup goal

Locally cleared for integration on 1 December 2026. Package title `KIKA SCORED AT A WORLD CUP YOUNGER THAN RONALDO.`

| Check | Result |
| --- | --- |
| Master | `108-kika-world-cup-first-win.mp4`, 29.500 s, 708 H.264 frames at constant 24 fps, 1080×1920, yuv420p, fast start |
| Audio | AAC stereo 44.1 kHz, -14.3 LUFS, -1.5 dBTP. Both streams fully decoded without errors |
| Cut | 19 native windows, contiguous timeline, no repeated source intervals, zero photo-only frames |
| Real moving coverage | All 708 frames matched at the full native plane. Conservative coverage is 656/708 frames (92.6554%) after excluding 14 photographic-hook overlays, 37 artwork frames and one near-identical frame advance |
| Original illustration | 37/708 (5.2260%) transparent comic frames below the moving camera. Pixel verification located the art exactly. Original split cels and every composited frame are included |
| Captions | 44 ordered non-overlapping uppercase English cues. Word sequence matches `story.json`. Ages, 7′, 21′, and 2–0 match the narration and the primary accounts |
| Hook and cover | The first 14 frames preserve Kika’s actual moving face and add the exact 2006 side photograph. Frame 10, 0.4167 s, is the checked embedded thumbnail candidate. Both standalone JPGs decode at 1080×1920 and 2160×3840 |
| Picture review | Reviewed all camera cuts from the encoded master plus the 420 px poster and opening. Both marks remain visible. Real Kika face, exact dated Ronaldo celebration, clear contrast between photos and the illustration |
| Dates and roles | The opening 2023 build-up label and the description distinguish the genuine sources from match play. Title and narration separate the men’s 2006 and women’s 2023 tournaments. Telma is named and her role animated; a separate eligible face-labelled photograph of her remains unverified |
| Sources | FIFA and FC Barcelona for the facts, two exact CC BY 3.0 LUSA camera exports, intact CC BY 4.0 photo from Mahdi Zare / Mehr News Agency. No live match broadcast or recovered regional video used |
| Duplicate check | 2023 Portugal–Vietnam, exact date, Kika and Telma reviewed across the queue/programme and available V9 ledgers. 172 Portugal’s qualification is a separate story with no reused footage |

Master SHA-256 `91d18d78cda3ecc8e1f5fce180ed7102e80493d772cd01f2a4a154adb69e1073`.

Reproduce with `python3 verify.py`, then `shasum -a 256 -c SHA256SUMS`. See `SOURCE-REVIEW.md` for the held Greenwood and alternate leads. No Studio action by this lane.
