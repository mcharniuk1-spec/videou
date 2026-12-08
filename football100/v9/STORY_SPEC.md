# v9 story spec (14 Shorts, channel About Football, UK audience)

Input per video: `v9/src/NNN.json` (current narration lines, facts_used with news ids / source URLs, editor notes).
Source check: `python3 fdb.py get news <id>` (run in research/football100). Output per video: `v9/story/NNN.json`.

## The goal
The old narration is a list of facts and jokes. Rewrite it as ONE gradual story: each beat follows from the previous one (time, cause or contrast: "Then...", "So...", "But..."), tension rises, there is one turn and one payoff. A viewer who knows nothing about the subject must understand who, what, why it matters, and how it ends. Keep dry British humour: at most one joke per beat, and the joke must come from the fact.

## Narration rules
- Exactly 8 beats: 1 hook, 2 who/context, 3 build, 4 build, 5 turn, 6 consequence, 7 payoff (callbacks to the hook), 8 CTA.
- Beats 1-7: 9 to 20 words each; beats 1-7 total 85 to 115 words.
- Beat 8 vo is exactly: "Football news, deep analysis and forecasts at aboutfootball dot UK."  card: "aboutfootball.uk"
- ONLY facts present in v9/src/NNN.json (lines, facts_used) or in the cited news item. No new numbers, dates, scores, names or quotes. Quotes only if the source has them verbatim; otherwise paraphrase and attribute ("he says").
- Numbers are written as spoken words (the voice is TTS): "fifty-seven", "two-nil". Non-English names stay spelt normally.
- Never the words betting, bet, tips, odds, bookmaker. Avoid "today / yesterday / this week / next week" (videos are published later).
- Respect the editor notes (no jokes about health, weight, age of non-players, family, legal trouble; no jokes about Mason Greenwood, he is only a scorer; real people are joked about only on football behaviour).
- card: 2 to 5 words per beat, on-screen headline.

## Visual story rules (a comic in a yellow-skinned TV-sitcom style, rich and detailed)
- 7 scenes = beats 1-7 (beat 8 is the brand end card, not drawn). One continuous plot: same cast, locations connected, one recurring prop introduced in scene 1 or 2, developed, paid off in scene 7. Each scene starts where the previous one ended (state the link).
- cast: 3 to 5 recurring characters. Real people of the story are recognisable caricatures: describe hair (shape, colour), face shape, facial hair, build, skin shading within the yellow-sitcom look, kit/outfit colours (generic, no crests, no sponsors, no brand logos), shirt number only if the source gives it, one signature prop. Add 1 or 2 original supporting characters (for example a fan, a reporter, a kit man) who react and carry the gag.
- Each scene has 3 or 4 shots. A shot = one new picture (cut on a music beat). For every shot give: framing (wide | medium | close-up | insert | low-angle | over-shoulder), who is in it, location, the action as start pose -> middle -> end pose (something visibly happens), facial expressions, camera move, and optional on-screen text (0 to 5 words, only words/numbers from this video's narration or card).
- Scene sfx: at most 2, football sounds only, from: whistle_short, whistle_full_time, ball_kick, net_swish, post_hit, crowd_roar, crowd_groan, crowd_chant, applause, boot_steps_tunnel. Give the shot number where it lands. Not every shot; never a sound on a cut just to mark the cut.
- Never draw: injuries, blood, drugs, alcohol being drunk, weapons, violence, politics, religion, children in the story, gambling, real logos, real crests, sponsors, copyrighted characters.

## Output JSON (exact keys)
{"no": 10, "title": "<=60 chars", "logline": "one sentence", "recurring_prop": "...",
 "cast": [{"id": "benzema", "name": "Karim Benzema", "real_person": true, "role": "...", "look": "...", "outfit": "...", "signature_prop": "..."}],
 "locations": [{"id": "pit_lane", "desc": "..."}],
 "beats": [{"n": 1, "role": "hook", "vo": "...", "card": "...", "link_from_previous": "...",
   "scene": {"location": "<location id>", "summary": "...", "shots": [{"k": 1, "framing": "wide", "chars": ["benzema"], "action_start": "...", "action_mid": "...", "action_end": "...", "expression": "...", "camera": "...", "on_screen_text": ""}],
             "sfx": [{"name": "crowd_roar", "shot": 2}]}},
   ... 7 beats with "scene", then {"n": 8, "role": "cta", "vo": "...", "card": "aboutfootball.uk"} without "scene"],
 "facts": [{"claim": "...", "source": "news id or src line/facts_used"}],
 "dropped_or_changed": ["facts from the old script that were left out or softened, with why"]}

Validate with: `python3 v9/check_story.py NNN` (must print OK).
