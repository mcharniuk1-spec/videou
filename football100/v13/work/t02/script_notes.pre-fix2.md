# t02 script notes (SCRIPT lane) - 2026-12-06

Story file: v13/stories/t02.json. Validator: `build13.py stories/t02.json --validate --today 2026-12-06` -> "story 't02' valid (12 lines)"; only warning: "spoken words 94 (quiz spec 115-135)".
Facts: v13/work/t02/facts.md. Voice: bm_george speed 1.1 (see "Deviations"). Music: dot-brainiac, start_s 4.069.

## Hook
- Claim (0-2.2 s, frame 1 title + L1): "ALONSO WAS 4/1 TO BE SACKED NEXT." (red full stop). Fact: Betano 4/1 "next Premier League manager sacked", 4 Dec 2026, Bookies.com.
- Quiz question (L2, to about 10 s): "Liverpool visited. Score? A, Chelsea three-nil. B, one-all. C, Liverpool two-nil." The card enters on "Liverpool" and the options on A / B / C.
- The claim sets the expectation (a manager one defeat from the sack); the question asks the viewer to guess what happened next. The answer is never given before the reveal.

## Beat table (estimated times from a real Kokoro + Whisper measurement at speed 1.1: total 55.6 s)
Line start / length come from lead_s + voice + gap_s (think = exact hold). Hero times are the Whisper trigger-word time minus 0.05 s.

| Beat | Line, role | Start / len (s) | VO | Picture (moment) | Hero / kicker / sub | Transition into the line |
|---|---|---|---|---|---|---|
| 1 | L1 claim | 0.00 / about 3.0 | Alonso was four-to-one to be sacked next. | m10 Alonso crouched on the touchline, tense | (hook title card, frame 1: status MARKET + 5 Dec date) | none |
| 1 | L2 quiz_q | 2.65 / 7.53 | Liverpool visited. Score? A, Chelsea three-nil. B, one-all. C, Liverpool two-nil. | m11 stand atmosphere (no claim) under the quiz card | (card: question + A/B/C) | none (quiz card enters on "Liverpool") |
| 2 | L3 story | 10.18 / 5.78 | Unbeaten champion with Leverkusen. Sacked by Real Madrid in January. | m13 Alonso face close-up, ball_marker XABI ALONSO / CHELSEA MANAGER at +3.0 s | UNBEATEN at about 10.5 s / kicker LEVERKUSEN 2023-24 / sub "Bundesliga title - Al Jazeera - 17 May 2026" | dot_wipe, anchored on Alonso (track m13), lead 0.4 s |
| 3 | L4 story | 15.96 / 5.18 | Three defeats running. Then Palace: seven losses in a row. | m15 wide of Chelsea v Palace at 0-0 (establishing only) | 7 at about 18.7 s / PALACE HAD LOST / "league games in a row - NBC Sports - 2 Dec 2026" | streak, label LAST PLACE |
| 4 | L5 story | 21.14 / 5.90 | Palace led. Colwill levelled late. Ninety-sixth minute: Estevao won it. | m17 Mateta goal replay (1.6 s), m03 Colwill replay (1.6 s), m09 Estevao replay (rest) | 90+6' at about 24.3 s / THE WINNER / "Estevao - VAVEL - 2 Dec 2026" | dot_wipe |
| 5 | L6 story | 27.03 / 4.40 | Ninety-fifth minute, last October: his winner sank Liverpool. | m18 official "ESTEWOW" replay (3.3 s, rate 0.85), m19 celebration | 90+5' at about 27.5 s / LAST OCTOBER / "v Liverpool - RTE - 4 Oct 2025"; lower_third CHELSEA V LIVERPOOL / ARCHIVE - 4 OCT 2025 at "October" (2.2 s) | halftone (archive look), lead 0.5 s |
| 6 | L7 story | 31.43 / 4.69 | Betano, Friday: four-to-one. Alonso called it paper talk. | m07 Alonso embraces a player, walks back clapping | 4/1 at about 32.9 s / BETANO, FRIDAY / "about 20% implied - Bookies.com - 4 Dec 2026" | streak, label 4/1 |
| 7 | L8 story (forecast) | 36.12 / 5.93 | Sunderland's Le Bris was shorter: five-to-two. My read: calm until City away. | m06 Chelsea celebration (3.2 s), m08 pile-on hug | 5/2 at about 38.4 s / SUNDERLAND'S LE BRIS / "Betano - Bookies.com - 4 Dec 2026" | hourglass |
| 8 | L9 lock_in | 42.05 / 1.52 | Lock in your answer. | m13 (second window) Alonso still, looking away | - | none |
| 8 | L10 think | 43.57 / 2.50 | (silent, hold_s 2.5) | m12 Estevao portrait pointing to the sky, slow push-in | quiz marker swings, hourglass window | hourglass window (builder) |
| 8 | L11 reveal | 46.07 / 3.89 | It's A. Three-nil. Estevao got the third. | m20 Estevao drives and shoots, 3-0 scorebug visible, slow-mo on the strike; SFX ding (-6 dB) | answer card "3-0." (builder) | reveal opens the window |
| 8 | L12 closer | 49.96 / 5.64 | Friday, four-to-one. Saturday, three-nil. Did you pick A? | m20 first 2 s (clip 24, 3-0 scorebug), then m10 Alonso (callback to frame 1) | end card in the last 1.2 s | none |

Counts: 12 lines, 94 spoken words, 16 distinct clip files from 15 moments (m10 twice, m13 twice, m20 twice), 1 SFX (ding), 5 beat-boundary transitions + 1 quiz hourglass.

## Text pipeline checks (done with Whisper word times from the real voice)
- Hero starts (s): 10.5, 18.7, 24.3, 27.5, 32.9, 38.4. All at least 2.5 s apart.
- Every hero ends before the next transition window starts (checked with a script: hero 7 ends 20.7 s, dot_wipe window opens 20.8 s; 90+6' ends about 26.5 s, halftone window opens 26.6 s). No hero crosses a cover cut.
- Transition starts (line centres): 10.18, 15.96, 21.14, 27.03, 31.43, 36.12 s, at least 4.4 s apart (rule: 3.5 s).
- Kickers are 2-3 words. Subs are source + date from the ledger. Dot grammar: the red full stop closes the claim and the answer; no other dots added.
- Lines were reordered so that the hero word comes early in each sentence ("Ninety-sixth minute: Estevao won it", "Betano, Friday: four-to-one") because every beat boundary carries a transition.

## What each shot proves (picture must match the words)
- m10 (L1, L12 end): Alonso on the touchline. Shows the person in the claim. No fact claimed by the picture.
- m11 (L2): stand atmosphere under the quiz card, no scorebug, no result visible.
- m13 (L3, L9): Alonso face close-up. The ball_marker names him. Supports "Unbeaten champion... Sacked by Real Madrid" only as a portrait of the subject.
- m15 (L4): wide establishing shot of Chelsea v Palace at 0-0, trimmed before Mateta's goal. Supports "Then Palace" only. Players are tiny; the shot is atmosphere, no tag.
- m17 (L5, "Palace led."): replay of Mateta's 49' goal with the 0-1 scorebug. Proves "Palace led."
- m03 (L5, "Colwill levelled late."): Colwill #6 pokes in at the near post. Proves the equaliser.
- m09 (L5, "Estevao won it"): Estevao #41 strikes. Proves the winner; strike lands near "Estevao won it".
- m18 + m19 (L6): official "ESTEWOW" Chelsea v Liverpool replay and the celebration. Proves the Oct 2025 Liverpool winner. The scorer's shirt is not readable (wide), so no name label is placed on the player; identity comes from the clip title only.
- m07 (L7): Alonso embracing and clapping. Does NOT prove the quote. The line is about a price and a quote; the picture is the subject only.
- m06, m08 (L8): generic Chelsea celebrations. These are neutral b-roll under a market line; they claim nothing about Sunderland or Le Bris (no Sunderland footage in the pool).
- m12 (L10): Estevao pointing to the sky, no scorebug. Does not show the answer.
- m20 (L11): Chelsea 3-0 Liverpool scorebug and Estevao #41 shooting. Proves the answer. Used ONLY at the reveal and the closer (the scorebug would give the answer away earlier).

## Forecast (L8) and its basis
- Spoken: "Sunderland's Le Bris was shorter: five-to-two. My read: calm until City away."
- Market snapshot per Bookies.com, 4 Dec 2026 (Betano): Alonso 4/1 (about 20%), Le Bris 5/2 (about 29%). Fixture per SI: Manchester City v Chelsea, 12 Dec 2026, 3 p.m. GMT (may change).
- "My read" is our labelled opinion that two quick wins buy Alonso calm until the next hard game. It is not a probability, not a tip, not betting advice. It is NOT a post-match market price: none was verifiable.

## Self-check
- Would a fan keep watching? The claim is one number about a famous manager; the quiz asks for a score; the story gives clues (a 96th-minute win on 2 Dec, an October 95th-minute winner, "calm until City") that make "Chelsea 3-0" feel plausible but not certain; the think-pause and reveal pay it off; the closer calls back to frame 1.
- Answer not given early: "three-nil" appears only inside option A before the reveal. m20 and the 3-0 scorebug appear only after the reveal. The description and pinned comment do not state the score. Verified by grep of the story file.
- Every sentence true: each line maps to a fetched source in facts.md. Soft spots are labelled: the Colwill minute (omitted), Estevao 90+6 vs NBC headline 97th (script uses 96th), Palace "last place" (label), the 4/1 claim is a Betano price on 4 Dec, not a statement about the club's plans.
- Every shot exists in moments.json and shows what is said: checked per shot above. Known soft matches: m15 is wide; m18/m19 name-by-title only; m06/m08 are generic celebration b-roll; m07 shows Alonso but not the quote.

## Deviations from the brief (reported)
- Spoken words are 94, below the quiz spec of 115-135. The real Kokoro bm_george pace measured about 1.9 words per second (about 0.5 s per word plus 0.3-0.45 s per pause), not the 2.7 words per second the spec assumes. A 130-word draft measured about 71 s of speech. 94 words at speed 1.1 gives a 55.6 s timeline (target 48-56 s, hard cap 58 s).
- Voice speed is 1.1 instead of the example's 1.0, needed to stay under the cap. Nobody has listened to the voice or the music yet.
- Total timeline 55.6 s is close to the 56 s target and 2.4 s under the 58 s cap; any change to the voice or lead/gap values must be re-measured.


## Second pass (21:00 EET, 2026-12-06)
- Re-fetched ESPN (3-0 confirmed) and Bookies.com (4/1 and 5/2 confirmed, 4 Dec). No post-match price exists on a fetchable page, so no newer number was substituted.
- L1 and hook now say 'sacked next' (the market is 'next Premier League manager sacked'). +1 word (95 spoken words); L1 grows by roughly 0.3 s, so the 55.6 s estimate becomes about 55.9 s (cap 58 s). Re-measure with voice13 before the final build.
- Picture-risk fixes (peeks viewed): m10 and m11 carry a burned-in 2-1 CHE-CRY scorebug (x 0.12-0.28). Under the question 'Liverpool visited. Score?' a viewer could read 2-1 as the Liverpool score. clips_plan now forces a 9:16 crop that excludes the scorebug (m10 cx about 0.52, m11 cx about 0.62). m11 uses rate 0.62 over its first 4.5 s (wide pitch with sponsor boards after that).
- Backup of the previous story: work/t02/t02.pre-relane.json.
