# Video 019 — approved production assets

## Scope and production notes

- Render target: this folder only (`anim3/_src/approved-production/019`). No canonical `anim3/019`, `poster3/019.png`, or `anim3/PROGRESS.md` writes.
- One source illustration plate per distinct comic setup, with deterministic camera moves, transitions, overlays, and hand-lettered graphic cards. Frames render as opaque RGB PNG at 1080 × 1920.
- The local approved typography reference is `anim3/_src/typography-tests/transfer-names-1080x1920.png`.
- The depicted player characters are fictional cartoon caricatures; name labels carry identity. No real club crest, sponsor, outlet mark, or betting text appears.
- Exact story framing takes priority over beats that conflict with the narration. `s05` visualises Messi fifth above Dembele seventh. `s06` visualises PSG top of Ligue 1 while the award ranking remains seventh. `s02` keeps the polishing-to-medal gag and omits the unscripted line “Still shiny.”

## Sequence cards and visual beats

| Sequence | Frames | Card text / visual |
| --- | ---: | --- |
| s01 HOOK | 36 | Question: “Winner to seventh?”; card: “Seventh place”. Shocked fan and trophy over a seven-step podium. |
| s02 COMIC1 | 48 | “Last year's award”; name label “Ousmane Dembele”. Golden football trophy, polishing cloth, medal shrinking gag. No invented quote. |
| s51 THOUGHT | 24 | “Last year's award”. Thought bubble shows trophy shrinking into a medal. |
| s52 CROWD | 24 | “Last year's award”. Five fans react in a wave. |
| s53 ZOOMFACE | 18 | “Ousmane Dembele” only. Fast face push, flash, and stop. |
| s03 INTERVIEW | 42 | “REPORTER ASKS”; “33 goals, 15 assists”; “Ousmane Dembele”. Reporter gestures; player answers with a thumbs-up and ball icon, not a fabricated quote. |
| s54 TICKER | 18 | “33 goals, 15 assists”. Red strip sweeps across with a rolling ball. |
| s55 REACTION | 24 | “WOW”. Close-up reaction with moving comic burst. |
| s04 NEWS | 42 | “1,055 vs 418”; “Ousmane Dembele”. Bar comparison shows Kane’s score greater than twice Dembele’s; no extra claim. |
| s56 STICKER | 18 | “1,055 vs 418”. Number sticker slams in beside a ball. |
| s05 COMIC2 | 48 | “Messi finished above”. Fictional veteran caricature stands on the fifth step above the blue-shirt player; ranking markers show 5 and 7. |
| s06 COMIC3 | 48 | “Top of Ligue 1”; “Seventh place”. League table stays topped while the award medal hangs lower. |
| s07 STATS | 36 | “New arrivals”; “Ousmane Dembele”. Three new cartoon arrivals enter the dressing room; a booted pigeon remains a harmless gag. |
| s08 PROVOC | 36 | Question: “Pick the headline?” Choices: “New arrivals” / “Top of Ligue 1”. Two vote bars animate. |

## Poster

- Main thesis: “WINNER TO SEVENTH” (three words), with “Ousmane Dembele” label and small “WAIT WHAT”, “OOF”, and “HA” reactions.
- Hero prop: a generic golden football trophy beside a seventh-place medal.

## Transition pairs

Each sequence uses a distinct pair of named in/out transitions in `render.py`. Scene transitions span 6 frames; micro-inserts span 4 frames. Camera modes vary by sequence (push, snap, pan, shake, float, wide).
