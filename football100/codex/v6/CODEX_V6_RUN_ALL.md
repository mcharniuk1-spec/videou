# CODEX V6: draw the keyframes for the 10 flagship Shorts (F01-F10)

You work inside `research/football100`. Job: generate ~234 opaque 1080x1920 PNG keyframes. The editor (`v6/assemble_v6.py`) animates them: cross-dissolves slot a->b(->c), push-ins, pan, whip, shake and colour-morph. You do NOT draw animation frames and you do NOT write code.

## Order of work
Wave 1: `S01a` (poster) of every video, F01..F10. Wave 2: all HOOK/PRESENT/BACKGROUND scenes. Wave 3: everything else. After each wave run `python3 v6/check_art.py` and fix what it lists. Resume after a break from the first missing slot (`python3 v6/check_art.py` prints it).

## For each video FNN
Read `v6/packs/FNN/CODEX_PROMPT.md` (the full per-slot prompts, cast sheet, global style, OVERRIDE note). Save each slot as `codex/v6/FNN/<slot>.png` (for example `codex/v6/F01/S02a.png`).

## Non-negotiable
1. Style: sitcom-yellow cartoon (round eyes, yellow skin, overbite, flat colours, thin dark outline #1b1b1b), original characters only, real players as caricatures (hair, kit colour, number, prop, small name label). No real crests, sponsors, logos, no existing cartoon characters.
2. NO lettering in the art (OVERRIDE): headlines, stats, quotes, subtitles are typeset by the editor. Only a small name label on a character. Speech bubbles stay blank.
3. 1080x1920, opaque PNG, full-bleed (no frame, no bands). Top 12 percent (y<230) and bottom 20 percent (y>1536) contain art but no key action. Middle band y=300..1000 stays reasonably clear (banners slide in there).
4. Slot b/c = the SAME composition as slot a with a changed expression/pose/prop state/colour grade (camera, layout, character position identical) so a dissolve reads as animation. Slot S01a (poster) must be the strongest, most readable image: understood in one second at 270x480.
5. Vary camera distance exactly as each slot says (wide, medium, close, extreme-close, insert). Characters stay identical across all slots of a video.
6. Content safety: cheeky, never abusive; no injuries, illness, family, politics, religion, crime, violence, sex; no betting imagery (no odds boards, slips, chips, bookmaker props); no invented speech.
7. If a named person is refused by the generator, draw the caricature by hair, kit colour, number and prop with the name label only, and log the substitution.

## Logging
Append one line per finished video to `codex/v6/PROGRESS.md`: `FNN done, n images, note`. When `python3 v6/check_art.py` prints all slots present for every video, reply `ALL V6 ART DONE`. Do not touch any other folder.
