# t06 script notes (revision 2) - "Who is second in the Golden Boot table after Saturday?"

Story file: `v13/stories/t06.json` (build13 --validate: "valid (14 lines)", no warnings). Facts: `facts.md`. Correct letter **C** (Calvert-Lewin, 8). Music `dot-swish-swed`, start_s 27.975. Voice `bm_george`, speed 1.08.
Revision 2 answers the independent review (19 findings). Verdicts are at the bottom. Nothing was downloaded or rendered; no production voice file was written (the measurement voice lives in the session scratchpad only).

## Measured length (important for all v13 stories)
I synthesised the real voice with `voice13.py` (Kokoro bm_george) into a scratch folder and added the build13 lead/gap rules. Result: the planner's "2.7 words/s" is wrong for this voice. It speaks about 2.1 words/s including sentence pauses (132 words took 62 s of speech at speed 1.04; the old 128-word script would have run about 70 s, far over the 58 s cap). Revision 2 has 112 spoken words, speed 1.08, story lead_s 0.06 / gap_s 0.10 and lands at **56.7 s** (lines: 3.9 / 8.1 / 3.8 / 2.2 / 3.7 / 3.5 / 2.4 / 3.1 / 6.8 / 2.6 / 1.4 / 2.5 think / 4.9 / 3.6, plus gaps). This is an estimate; the production lane must re-measure after its own voice run and with whisper timings. If it ends above 57.5 s, cut in this order: "A free transfer from Everton." (-1.9 s), then "Isak eight to one" (-1.3 s). Never cut the think pause or the reveal.

## Beat table (times from the measured scratch voice; production will differ slightly)

| # | role / beat | start s | vo | picture (clip : moment) | hero / item | transition in |
|---|---|---|---|---|---|---|
| 1 | claim, b1 | 0.0 | Isak has seven league goals. Haaland has twelve. | 01: m04 Isak close-up, arms out | auto hook title "ISAK HAS 7 LEAGUE GOALS. HAALAND HAS 12." + CONFIRMED pill; stat_row HAALAND 12 / ISAK 7, Yahoo Sports, 5 Dec 2026 (on "Haaland") | none |
| 2 | quiz_q, b1 | 3.9 | Who is second in the Golden Boot table after Saturday? A, Isak. B, Evanilson. C, Calvert-Lewin. | 02: m02 Isak pointing (front view, no shirt name); 03: m04 tail, dissolve | quiz_card; card on "second", rows on the letters A / B / C (the whisper hears "A." "B." "C." reliably; it mangled "Isak" and "Evanilson") | none |
| 3 | story, b2 | 12.1 | Liverpool paid a reported one hundred and twenty-five million. | 04: m05 ISAK 9 back; 06: m07 neutral portrait | hero "£125M", kicker "British record", sub "Reported fee · Premier League · 1 Sep 2025" (on "hundred") | halftone |
| 4 | story, b2 | 16.0 | By December, a fractured fibula. | 05: m05 kneel (mostly hidden) | interlude ink: kicker "At Tottenham", hero "FIBULA", sub "Liverpool FC statement · 22 Dec 2025" (on "fractured", len 1.7); line gap 0.7 s so the card can hold | none |
| 5 | story, b3 | 19.0 | By November twenty-fifth: ten goals in all competitions. | 07: m01 Brugge; 08: m02 boards run; 09: m06 Ipswich strike (slow-mo) | hero "10 goals", kicker "By Brugge", sub "14 games, all competitions · The False 9 · 26 Nov 2026" (on "ten", len 2.0) | streak, label "BRUGGE · 25 NOV" |
| 6 | story, b4 | 22.8 | At Everton, a clear chance: thirty-sixth minute, wide. | 11: m11 hands on head, scorebug 36 MINS; 12: m11 same shot, head down | hero "WIDE." (the extra dot), kicker "Clear chance", sub "36th minute · Sky Sports · 29 Nov 2026" (on "wide") | dot_wipe centre-upper |
| 7 | story, b5 | 26.5 | Three league games later, still seven. | 05: m05 kneel (goals); 18: m10 shrug | hero "STILL 7", kicker "Since 26 Nov", sub "Yahoo Sports · 5 Dec 2026" (on "seven", len 1.6; 2.57 s after WIDE) | none |
| 8 | story, b5 | 29.3 | Saturday, Elland Road: a brace and a late winner. | 06 (hidden) | interlude paper: kicker "Saturday", hero "BRACE", sub "Elland Road · beIN SPORTS · 5 Dec 2026" (on "Elland", len 2.2). The clue before the lock-in. No name on it | none (wipe) |
| 9 | story, b6 | 32.5 | Market snapshot per TNT Sports, December fourth: Haaland seventy-five percent, Isak eight to one. | 06, 08, 03 (neutral Isak) | interlude ink hero "75%" kicker "Haaland" sub "bet365 via TNT Sports · 4 Dec 2026" (on "Haaland", len 1.7); prob_bars HAALAND 75% 1/3, ISAK 11% 8/1, title "TO WIN THE GOLDEN BOOT · IMPLIED", disclaimer "Not betting advice" (on "Isak") | none |
| 10 | story, b7 | 39.8 | My read: second place could keep changing hands. | 08, 07 | none | hourglass cover |
| 11 | lock_in, b8 | 42.6 | Lock in your answer. | 16: m04 hero slow push | none | none |
| 12 | think, b8 | 44.2 | (silence 2.5 s) | 16: same clip, no cut | window hourglass added by build13 | auto |
| 13 | reveal, b8 | 46.7 | It's C: Calvert-Lewin, eight goals. A free transfer from Everton. | 02 (hidden by the large card) | quiz reveal "CALVERT-LEWIN · 8." + Yahoo source; ding on "It's" (-6 dB); interlude paper kicker "Calvert-Lewin", hero "FREE", sub "From Everton · Aug 2025 · ESPN" (on "free", len 1.7) | window opens (auto) |
| 14 | closer, b8 | 51.7 | Friday's odds, Saturday's table. Did you pick C? | 17: m04 hero crop (loop) | stat_row HAALAND 12 / CALVERT-LEWIN 8 / ISAK 7, Yahoo Sports, 5 Dec 2026 (on "table"); end_card last 1.6 s. Auto source_card switched off (see below) | none |

Beats follow the task's STORY_CRAFT UPDATE 2 mapping (1 hook+question, 2 who/backstory, 3 expectation, 4 twist, 5 why, 6 context/odds, 7 forecast, 8 lock-in/think/reveal/closer).
`auto.source_card` is false: the stat_row at the closer would sit on top of the source card, and every number already carries its source and date on its own card (hero subs, prob_bars, stat_rows, reveal source line). Turn it back on if the owner wants the series source card; then move the closer stat_row (y 600) or drop it.

## Self-check (read as prose)
"Isak has seven league goals. Haaland has twelve. Who is second in the Golden Boot table after Saturday? A, Isak. B, Evanilson. C, Calvert-Lewin. Liverpool paid a reported one hundred and twenty-five million. By December, a fractured fibula. By November twenty-fifth: ten goals in all competitions. At Everton, a clear chance: thirty-sixth minute, wide. Three league games later, still seven. Saturday, Elland Road: a brace and a late winner. Market snapshot per TNT Sports, December fourth: Haaland seventy-five percent, Isak eight to one. My read: second place could keep changing hands. Lock in your answer. ... It's C: Calvert-Lewin, eight goals. A free transfer from Everton. Friday's odds, Saturday's table. Did you pick C?"
- Fair? "Second in the table after Saturday" removes the market reading. Isak is shown as stuck on seven, and the clue names the ground and the Saturday brace without a name. The informed guess is C; the reveal is earned, not a gotcha. A is the obvious wrong pick (Isak has the story), B is a sourced distractor (Evanilson 6).
- Answer given early? "Calvert-Lewin" is spoken once before the reveal, as option C. No card shows his name or 8 before t_reveal. The Elland Road card says BRACE and beIN SPORTS only.
- Every sentence true as written: Yahoo table (12 / 7), "reported" fee, fibula (Sky, 20 Dec, statement 22 Dec), 10 goals in all competitions by 25 Nov (False 9, 26 Nov), Everton 36' (Sky), "still seven" (inference from two fetched sources, facts row 8), Leeds brace (beIN), odds snapshot (TNT, 4 Dec, title market), "My read" hypothesis, Calvert-Lewin free transfer (ESPN).
- Humour: "STILL 7" after the shrug, "Friday's odds, Saturday's table." (dry, true), "WIDE." Kickers use set-up and break ("Since 26 Nov" / "STILL 7"). No joke targets a person's body or private life.
- Forecast: market snapshot (title market, Friday) plus "My read" (hypothesis). Not advice.

## Review verdicts (what I changed, what I kept)
1. High, fairness: ACCEPTED and fixed (question now "after Saturday" and "table"; "second favourite" removed; "six on six" removed; a clue before the lock-in that names no one). The reviewer's example clue used "So did Leeds"; I used "Elland Road" + BRACE instead.
2. High, "Table and market disagree": ACCEPTED, verified (TNT page says last updated 04/12/2026 and is an outright top-scorer market; the 3 Dec Yahoo table already had Isak second). Closer is now "Friday's odds, Saturday's table."
3. Med, perishability: ACCEPTED. "After Saturday" is in the question and in the reveal source. Sunday fixtures found: Everton v Fulham (Barry on 6) and Newcastle v Sunderland (Barnes on 6). Sunday results could not be searched (budget). Re-check table after the last Sunday kick-off and on publish day (see facts.md section 2).
4. Med, claim: PARTLY accepted. Units ("league goals") added; Isak first so his face matches his name. "Golden Boot" is in the question, topic and title. I did not use "Everyone says Isak is second" (unsourced generalisation). Hook: ISAK HAS 7 LEAGUE GOALS. HAALAND HAS 12.
5. Med, scope of 10 in 14: ACCEPTED. Voice says "in all competitions"; hero sub says "14 games, all competitions". GAP: the only source is a fan stats site; no club/UEFA page with totals was found.
6. Med, picture = words: PARTLY accepted. No new footage could be hunted or downloaded here (no permission to download; production lane). Fixed by cards: Haaland 75%, Elland Road brace, Calvert-Lewin free transfer, reveal card. Residual: "Haaland has twelve" over Isak footage with the stat_row naming him; flagged for the footage lane.
7. Med, m10 smile: ACCEPTED, verified by viewing frames (m10 shows scorebug EVE 1-1 only; m11 shows "36 MINS" until about 1.9 s, then "1-1"). Clip 14 dropped, clip 12 now m11 1.9-2.9, m10 shrug only under a neutral line, no "wry" text.
8. Med, fibula picture: ACCEPTED (text interlude, "By December"). The 3.5-month gap is why "Then" went.
9. Med, pinned comment: ACCEPTED and fixed (no spoiler).
10. Med, length: ACCEPTED and measured with the real voice; the original would have overrun badly (see top). Now 56.7 s estimated.
11. Med, backstory / why / beats: PARTLY accepted. Calvert-Lewin backstory added (free transfer, ESPN) in the reveal; the "why" beat is now the sourced "still seven" (False 9 to Yahoo). REJECTED: renumbering the beats to claim=1, question=2 ... lock-in=8. The task spec and STORY_CRAFT UPDATE 2 define beats 1..8 as hook+question, who/backstory, expectation, twist, why, context/odds, forecast, lock-in..closer, and build13 / frame_furniture use exactly that.
12. Med, "will" forecast: ACCEPTED ("could", still labelled "My read"). "it's early" dropped for time.
13. Low, hero timing: ACCEPTED. The 8/1 hero is gone (prob_bars carries 8/1). STILL 7 starts 2.57 s after WIDE (needs hold >= 2.5 s). Re-run cuts.mjs and the overlay validator after the production voice.
14. Low, ear and disclaimer: PARTLY. "one to three", "about", "before margin" removed from the voice. REJECTED the claim that no "Not betting advice" text exists: PROPS.md says prob_bars shows it by default; I also set it explicitly.
15. Low, clip 10 betting board: ACCEPTED, verified in the frame ("betwa..." board at the bottom); clip 10 dropped.
16. Low, clip 03 "ISAK 9" under B/C: ACCEPTED. Clip 02 moved to m02 6.4-8.6 (front view, no name), clip 03 is the m04 tail.
17. Low, Sky date: PARTLY. Article date is 23 Dec 2025 09:24 (verified). The reviewer said no statement date was visible; the page does say Monday night 22 Dec. Sources updated.
18. Low, description: ACCEPTED ("had ... on 26 Nov"). The footage wording "used for commentary/news reporting" is the owner's standard disclosure line; it still needs owner/counsel approval (flagged).
19. Low, humour / long sentence / footage repeats: PARTLY. Longest sentence is 11 words. Isak footage still repeats (only about 11 Isak moments exist).

## Open points for the next lanes
- Re-read the Yahoo table after the last Sunday kick-off and on publish day.
- Run voice13 + whisper, then re-time; check hero spacing (WIDE, STILL 7), interlude holds (FIBULA needs about 1.7 s; if the voice is faster, widen gap_s on that line), and that the interludes do not collide with transitions (cuts.mjs).
- Whisper mangled "Isak", "Haaland", "Evanilson", "Elland" in the scratch run; the quiz rows therefore trigger on "A", "B", "C". The interlude at_word "Elland" and "free" and the hero triggers should be checked; fall back to t_offset if a word cannot be aligned.
- Clip lane: run prep_clip from `clips_plan` (clips 01-09, 11, 12, 16, 17, 18). Peek the new windows (03: m04 1.9-3.2 box is estimated; 12: m11 1.9-2.9).
- Optional: official Haaland footage for line 1.
- Rights: all footage uncleared; never claim a licence.
