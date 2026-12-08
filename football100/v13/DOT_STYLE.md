# v13 DOT STYLE — binding visual + motion + text language (owner request 2026-12-06)

Owner: "make this stylistics for our football video and apply it throughout the whole video"; integrate animation into the transitions between video shots in the same style; think deeply about how the text itself is worked. References (studied frame by frame in Chrome, 2026-12-06):
- Reel A — `instagram.com/reel/DgXwbgDIaEp` (tohidgolkar / togo.ai.studio, 31 s): light-grey and black scenes, bold geometric sans ("Hi, I'm Tohid Golkar." with a red full stop), small label → big word → subtitle ("I design / identities / Logo & brand identity", year + project caption), the red dot becomes: hourglass sand inside an "8", the dot of an "i", a toggle knob, the end of a chart line, the "o" of "Tokyo", the one red dot in a 4×4 dot grid, then a halftone dot-matrix portrait; letters flip/bounce into place.
- Reel B — `instagram.com/reel/DgaLJ7OIoUV` (ahmedhanwar, 35 s, 1080×1920): header micro-labels ("AHMED H ANWAR — SHOWREEL 2026"), footer chapter counter ("03 / 08 •" … "PORTFOLIO"), crosshair + red dot, "06" with red liquid in the 6, **hourglass transition** (two black wedges closing on a falling red particle stream), "Hi, I'm Ahmed H Anwar." with red full stop + thin red rule, "I build BRANDS & STRATEGIES." with a red "&" and **outlined ghost-echo copies** of the word, horizontal rules/guides, **RGB-split glitch + streak** transition, **giant red circle wipe**, dot-grid, halftone background, light↔dark scene alternation, end card with name + tagline + red full stop.
Facts measured from the frames: accent ≈ `#FF5620`, dark ≈ `#070707`, light ≈ `#EDEDED`; Poppins Bold named on-screen in Reel B (SIL OFL, Google Fonts). Music: both reels use **"Original audio"** of their authors (Instagram audio pages). It is NOT a library track and cannot be downloaded or re-licensed → **we do not rip or reuse it** (see §7).

## 1. Principle
One red dot is the protagonist of every video. It is the **ball**, the **marker of the player being discussed**, the **full stop** that closes a claim, the **selector** in the quiz, the **sand** in the think-time hourglass, and the **cut** between shots. Everything else is calm: black, light grey, ivory, one accent. No neon, no glow, no gold hairlines (this replaces the "champagne gold" accent of `BRIEF.md`; ivory/near-black stay).

## 2. Tokens
| Token | Value | Use |
|---|---|---|
| `dot` | `#FF5620` | the dot, one accent word/ampersand/full stop per card, status "RUMOUR/MARKET" pill outline, answer highlight |
| `ink` | `#070707` | dark scenes, panels (86 % opacity over footage), text on light |
| `paper` | `#EDEDED` (centre) → `#D9D9D8` (edges, soft vertical vignette) | light interlude scenes |
| `ivory` | `#F4F1EA` | text on dark |
| `mute` | `#8E8E8E` (on dark) / `#6B6B6B` (on light) | kickers, micro-labels, tracked caps |
| status | green `#2ECC71` / amber `#FFAA1E` / red = the dot | pills only (CONFIRMED/OFFICIAL, REPORTED, RUMOUR/MARKET) |
Fonts: **Poppins** (Bold 700/ExtraBold 800 for hero words, Medium 500 for kickers/subs, SemiBold 600 for labels; download woff2/ttf from Google Fonts into `v13/gfx/fonts/`), tracked caps for micro-labels (letter-spacing 0.18 em). **Subtitles stay Impact, plain white, black outline** (owner rule v13 #1) — the DOT style does not replace them.
Shapes: thin 1.5–2 px rules (ivory 40 % or `dot` for the single "active" rule), 24 px radius panels, perfect circles. No gradients except the faint paper vignette and a 2 % film grain.
Safe zones as `BRIEF.md` (x 48–1032, y 140–1500; right x>960,y>1000 empty). Header micro-labels y≈150–190; footer counter y≈1440–1480 (left).

## 3. Persistent frame furniture (all video long, subtle)
- **Header** (y≈160): left `ABOUT FOOTBALL`, right `{DD MMM YYYY} · {TOPIC}` — Poppins Medium 22 px, tracked caps, `mute` at 70 %.
- **Chapter counter** (y≈1460, left): `03 / 08 •` — the 8 beats of the arc; the dot is `dot` coloured; counter increments on each beat boundary (dot "ticks" right with a 0.2 s ease).
- Hidden during: full-bleed quiz card, think-time hourglass, end card.

## 4. Transitions = cover-the-cut overlays (rendered into the alpha overlay `gfx.mov`; the actual cut happens under full coverage)
Usage rule: **one transition per beat boundary** (≈ every 4–7 s), never between two shots of the same beat; between shots inside a beat use hard cut on the beat / dissolve (OWNER rule 2). Each kind has a meaning:
| Kind | Motion (30 fps) | Meaning / when |
|---|---|---|
| `dot_wipe` | a 26 px `dot` pops at an anchor (tracked player's position or frame centre) → grows with ease-in-expo to a circle covering the frame in 0.30 s (cut under it) → shrinks from the new shot's anchor to a dot in 0.30 s → the dot becomes the player tag/marker | new beat, new person |
| `hourglass` | two `ink` wedges close from top and bottom into an hourglass neck with a stream of `dot` particles falling through (as in Reel B), 0.5 s close + hold + 0.5 s open | time, forecast, **quiz think-time (2.5 s hold with sand falling)** |
| `halftone` | a dot-matrix mask (grid 36 px) grows: dots swell until they merge into `ink`, then shrink away in the next shot; footage can also be seen *through* the dots at half-way | flashback/archive shot, backstory beat |
| `streak` | thin horizontal rules slide across with motion blur, a text label smears sideways, RGB-split on the label only | number/odds reveal, scoreline |
| `card` | a thin `dot` rule draws across the frame, the picture is replaced by an **interlude card** (§5) that stays 1.2–2.0 s, then reverses | hero stat, quiz question, end |
Rules: no white flash, no shake, no flicker; every transition is deterministic from `t`, same easing set (expo/cubic out, no overshoot); music hit lands on the half-way (covered) frame ±1 frame. Total covered time ≤ 0.2 s so the shot is never "hidden" long.

## 5. Typography system (how the text is worked)
Every spoken beat gets a **typographic beat** derived from its sentence, in three ranks (copy the references' hierarchy):
1. **Kicker** — ≤ 3 words, Poppins Medium, `mute`, sentence-case ("I build" → "Odds at kick-off", "Then came", "Nine days later").
2. **Hero** — ONE word or number (the sentence's `trigger_word`), Poppins ExtraBold 150–220 px (one line, ≤ 9 characters at full size, else two lines and 120 px), `ivory` on dark / `ink` on light. If the hero is a status, number or name, **one** glyph may be `dot`: the full stop, the ampersand, a "0"→ball, the "i" dot.
3. **Sub** — source/date/unit, Poppins Medium 30 px `mute` ("Opta · 3 Dec 2026"), plus a 2 px rule (`dot`, 90 px) between hero and sub.
Entrance choreography (≤ 0.45 s): letters rise 24 px with 45 ms stagger + opacity, hero word then leaves **ghost echoes** (2 outlined copies fading downwards, as in Reel B), the dot arrives last (drops in, bounces once without overshoot jitter), numbers count up 1.0–1.2 s, exit 0.2 s. Hold ≥ 2 s for facts (OWNER rule 1: appear on the spoken word, never before).
Placement: **hero cards over footage** sit in the upper third (y≈300–700, left-aligned x=72) on a 0–45 % `ink` scrim; **interlude cards** (full-bleed `ink` or `paper`) replace the picture for ≤ 2 s only for: the quiz question, a key number, the think-time, the end card. Subtitle band (Impact, y≈1160–1420) is hidden while an interlude card is on (the card is the text) and is never duplicated by a hero card of the same word (hero cards show the key word *instead of* repeating it in the subtitle: the subtitle for that word is suppressed or shown after the hero leaves).
Dot-as-letter match cuts (use sparingly, 1–2 per video): "O" in GOAL / "0" in a score / "6" → ball (a 2-frame morph), "8"-hourglass for time, "i"-dot → dot_wipe origin. The word's letters must still read.
Writing for this system: the script is also **written for the eye** — each sentence must contain one extractable hero (a number, name or status word), at most one hero per 2.5 s; kicker and sub are generated from facts (date/source), never invented; punctuation: the red full stop closes the *claim* (frame 1 title: "ARSENAL WERE 75 % TO WIN THE LEAGUE." with the red dot) and the *answer* ("61 %." with dot).

## 6. DOT items in the HUD contract (extends `gfx/PROPS.md`; the gfx lane for DOT implements them)
Existing types stay (scorebug, goal_banner, player_tag, stat_row, prob_bars, rumour_card, transfer_card, lower_third, source_card, end_card) but are **re-skinned** in DOT tokens (ink panels, Poppins, `dot` accents, no gold). New types:
- `transition` — `{kind: dot_wipe|hourglass|halftone|streak|card, t, len, anchor:{x,y}|{track:id}, props}` ; cut time = `t + len*0.5` (builder places the shot cut there).
- `hero_word` — `{kicker, hero, sub, dot:"period|ampersand|letter:<i>|none", pos:"upper|center", t, len, trigger_word}`.
- `interlude` — `{theme:"ink|paper", hero_word props…, rule:true}` full-bleed card.
- `frame_furniture` — header/footer counter, one item over the whole video: `{header_left, header_right, beats:8}` + `beat_times:[...]` so the counter ticks.
- `quiz_card` (see `QUIZ_HOOK.md`) — **DOT version**: question in Poppins ExtraBold; options A/B/C as three rows with hollow circles; a `dot` marker swings between rows during the think-time (pendulum, 2.5 s, decelerating) while the hourglass closes the scene; on reveal the dot lands on the correct row, the row fills `dot`, the others fall to 35 %; answer value counts up with a red full stop.
- `ball_marker` — the dot follows the tracked player (`subject_tracks`) as a small ring+dot, with the nameplate hanging from it (replaces the gold player tag).

## 7. Music and sound (decision)
- The reels' audio is "Original audio" by their authors; Instagram offers no download and gives no licence → **not downloaded, not used**. If Max owns one of these audios (his own account) or supplies the licensed file, drop it into `v13/music/` and record the licence in `MUSIC.md`.
- Replacement: the closest open-licence feel — **minimal, rhythmic, modern-tech pulse** (≈ 100–124 BPM, tight kick/tick, warm sub-bass, sparse plucks, clean space between hits so transition hits are audible), from Mixkit / Pixabay / FMA CC0-BY / Incompetech only; pick per video; cuts and transitions land on the beat grid (`tools/palmier_notes/beat_grid.py`). Keep intense GTA/Latin-stadium tracks as a second option for hype stories (owner v13 wish) — choose by story mood.
- SFX: the references are sound-designed with pops/whooshes; our owner rule stays ≤ 2 quiet real-recorded SFX per video (+ the `card-ding` at the quiz reveal counts as one). Transition "weight" comes from the music hits and a tiny low-pass/duck dip on the cover frame (no extra SFX). If Max wants the pop layer, raise the limit explicitly.

## 8. QC additions
Frame checks at: each transition's start / half-way (covered) / end (new shot visible, anchor dot at the right place), each hero card enter/hold/exit, header/counter present and legible, dot exactly `#FF5620`, subtitles Impact and not overlapped by hero cards, no more than 1 transition per beat, covered time ≤ 0.2 s per transition, the cut under the transition is really at its half-way frame.
