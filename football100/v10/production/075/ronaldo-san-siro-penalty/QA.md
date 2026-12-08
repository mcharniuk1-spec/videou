# QA · 075 · Ronaldo’s last penalty

Locally cleared for integration. Status verified 1 December 2026. Package title `JUANFRAN HIT THE POST. RONALDO GOT THE LAST KICK.`

| Check | Result |
| --- | --- |
| Master | `075-ronaldo-san-siro-penalty.mp4`, 30.500 s, 732 H.264 frames at constant 24 fps, 1080×1920, yuv420p, fast start |
| Audio | AAC stereo 44.1 kHz, -14.2 LUFS, -1.4 dBTP, both streams fully decoded without errors |
| Cut | 20 marked source windows, sequential output, no repeated source intervals, zero photo-only frames |
| Real moving coverage | All 732 frames individually match the native camera plane. The conservative release tally credits 674/732 frames (92.0765%) after excluding 14 photographic-hook overlays, 37 generated drawing frames, and seven near-identical frame advances |
| Original illustration | 37/732 (5.0546%) transparent artwork frames under the complete moving 16:9 camera. QA identified all 37 by comparing decoded pixels with the source-only background |
| Captions | 33 ordered, non-overlapping uppercase timed English cues. Reconstructed spoken word sequence exactly matches `story.json`. The on-screen graphic aliases `1–1`, `7 PENALTIES`, `5–3` and `NO. 11` correspond to spoken words |
| Hook and cover | Opening 14 frames preserve native Ronaldo motion at Madrid’s civic reception, alongside the attributed 2013 Juanfran photo. Frame 10, 0.4167 s, is the checked embedded thumbnail candidate. Both standalone JPGs decode and meet 1080×1920 and 2160×3840 |
| Picture review | Reviewed source contact, opening, encoded contacts through all cuts, focus on club crest, Juanfran graphic, and 5–3 payoff. Rechecked size, date cues and recognisability at 420 px width |
| Sources | UEFA plus Real Madrid match reports for every outcome. Visually distinctive, original local Madrid civic cameras licensed CC BY 3.0. No Milan match clips or suspect UEFA ceremony angles. One clear next-day caption and narration distinguish the footage. Juanfran crop is attributed and CC BY-SA 3.0 |
| Duplicate check | 2016 final vs Atlético / shootout / exact dates / source IDs compared against the programme queue, news plan and project v9 ledgers. Distinct from 147 (2017 Juventus final and Cibeles statue). Original 075 Leipzig–City remains untouched |

Master SHA-256 `63ca419c24c9d78dc31f1724ec57a0ea85f26bc478d6ba72a7481ea88c9ba0e0`.

Reproduce with `python3 verify.py`, then `shasum -a 256 -c SHA256SUMS`. The licensed source and two remaining failed City media avenues are documented in `SOURCE-REVIEW.md`. No Studio ID or channel change by this lane.
