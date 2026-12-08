# v13 story craft (binding)

Goal: a 40–58 s Short that a football fan watches to the end, shares, and argues about. Informative first, entertaining second, never cruel, never unsourced.

## Arc (use all seven beats, 2–4 sentences each in total ≈ 120–150 spoken words)
1. **Hook (0–3 s):** a provocative, specific claim or question that sets an EXPECTATION ("Everyone said X will Y."). Concrete name + number. Open loop. On screen: the hero in the most dramatic real frame + Impact title.
2. **Who is this? (background):** one sharp line of character background that makes the stakes personal (where he came from, what he was supposed to be, the previous episode of this saga). Sourced. Picture: archive moment of that earlier chapter with a dated lower-third.
3. **The expectation:** what the table/odds/pundits/fans expected — with the dated number (odds %, price, probability, ranking).
4. **The reveal / twist:** what actually happened — the real moment, shown. Break the expectation with a number. This is where the strike punch-in + slow-mo lands.
5. **Why:** the explanation in plain words (tactics, injury, contract, money, rival) — one or two facts a casual fan did not know.
6. **Forecast:** what happens next with the best available probability/odds or the rumour's status (CONFIRMED / REPORTED / RUMOUR) and the source + date; then OUR clearly labelled take ("My read:") — a prediction, not betting advice.
7. **Closer:** a dry punchline or callback to the hook + a direct question to the audience (comment bait). Last 1.6 s = end card.

## Voice and humour
- Written for the ear: short sentences, active verbs, varied rhythm, a pause before the twist (use a comma/period, not "...").
- Humour = dry understatement, absurd-but-true comparisons, callbacks, deadpan stats ("That is not a slump. That is a lifestyle."). Jokes target situations, statistics, clubs' decisions, never a person's body/identity/private life; no defamation; rumours are never stated as facts; no insults.
- Provocation = a bold but provable framing ("The market just called him a flop") backed by a number on screen.
- No betting tips/advice; odds are dated snapshots ("bet365 / Opta / Polymarket, 4 Dec").
- Avoid filler ("so", "basically", "guys", "let's dive in"). Numbers spoken as words naturally ("twenty-six goals").

## Picture–text sync
- Write the script as a table: sentence | visual (exact shot/moment) | HUD item + trigger_word | sfx(optional, ≤2 total).
- The first mention of a player: his face/body on screen + player_tag. The word "goal"/scorer's name: the goal clip is on the strike frame. Numbers: card on the word. Backstory: matching archive clip. Forecast: prob_bars/rumour_card while speaking.
- Verify by extracting frames at each sentence's start/middle/end and checking that what is seen matches what is said; fix mismatches before rendering the final.

## UPDATE 2026-12-06 — quiz format overrides the arc below (see QUIZ_HOOK.md, PLAYBOOK.md §3)
New arc (8 beats, 115–135 words + 2.5 s silent think pause, 48–56 s): **1 Claim (0–2.2 s) → 2 Question with A/B/C (to ≈7 s) → 3 Who is this → 4 Expectation (dated number) → 5 Twist (real moment, strike punch-in) → 6 Why → 7 Forecast (status + source, "My read:") → 8 "Lock in your answer." → 2.5 s silence → Reveal + dry closer + audience question.**
- The question is part of the hook, not an add-on: the claim creates the expectation, the question asks the viewer to bet their guess on it (never money).
- The story gives clues, never the answer. The answer is a dated, sourced fact resolved at the reveal.
- Add to the sync table a column `role` (claim | quiz_q | story | lock_in | think | reveal | closer) and, for `quiz_q`, one `trigger_word` per option.
- Closer = callback to the claim + "Did you pick {letter}?"-style question (answerable in one word). No "comment YES", no "follow for more".

## UPDATE 2 — 2026-12-06: the text pipeline for the DOT style (owner: "think deeper how you work with the text itself")
The same words are used three times, each with a different job. Never let them fight each other.
1. **Voice (ear):** plain spoken sentences, 6–14 words, the story arc. This is the source of truth.
2. **Subtitles (Impact, plain):** the spoken words, 2–4 per card, exactly as said. Suppressed while an interlude / quiz-big-phase is on (the card is the text).
3. **Typographic beat (eye, DOT):** per sentence ONE extractable *hero* (number > name > status word > verb), at most one per 2.5 s, shown at the word's whisper time, held ≥ 2 s, **instead of** repeating that word in the subtitle band at the same moment.
Algorithm for every script (do it in this order, write the result in the story file):
- **A. Write the 8 beats as plain sentences** (QUIZ_HOOK arc). Read each aloud; cut any sentence that has no hero.
- **B. Pick the hero** of each sentence = the token with the highest surprise × concreteness ("75 %", "four draws", "Opta", "19th"). Put it in `hero.word`; `hero.trigger_word` = the spoken form ("seventy-five").
- **C. Kicker (≤ 3 words)** = the setup of the hero in the previous clause; this is where the **dry humour lives**: the kicker sets an expectation and the hero breaks it ("FOUR DRAWS LATER" / "61 %."). Never explain a joke in the kicker; never joke at a person.
- **D. Sub** = source + date from the facts ledger ("Opta · 3 Dec 2026"), never invented. Rumours carry the status pill (REPORTED/RUMOUR) in the sub line.
- **E. Dot grammar:** the red full stop closes the *claim* (frame-1 hook title) and the *answer* (reveal); one other glyph per video may be the dot (the "o" in a score, an "i" dot, the ampersand). Do not scatter dots.
- **F. Transition per beat boundary** (never inside a beat): 1→2 none (quiz card enters), 2→3 `dot_wipe` (new person), backstory 3 `halftone` + `lower_third` year/club, 4 expectation number `streak`, 5 twist `dot_wipe` anchored on the scorer, 7 forecast `hourglass` (cover), 8 think `hourglass` (window, 2.5 s), 8 reveal opens it. Cuts inside a beat: hard cut on the music beat or dissolve.
- **G. Timing check against the whisper words:** hero enter = trigger word start (−0.0…+0.1 s), hold ≥ 2 s, no hero inside a transition cover window, no two heroes < 2.5 s apart, nothing appears before it is spoken.
Line object (extends the story schema; `SCHEMA.md` is authoritative once written):
```json
{"role":"story","beat":4,"vo":"Bet365 had them at seventy-five percent.",
 "visual":"Arsenal squad lifting trophy 2024 / table graphic",
 "hero":{"kicker":"BEFORE THE DRAWS","word":"75%","sub":"Bet365 · 4 Dec 2026","dot":"period","trigger_word":"seventy-five","count":true},
 "transition_in":"streak"}
```
