# p05 facts ledger (rewritten 2026-12-06, fix lane after independent review)

Codes: FETCHED = read on the source page this session; CALC = computed by us from fetched facts; SINGLE = one source only (medium confidence); GAP = not verified.

## Story facts used in the script
| # | Claim (as spoken) | Value | Source, date | Code |
|---|---|---|---|---|
| 1 | Ninety days without a Madrid goal | last goal 26 Aug 2026 (Real Sociedad 4-1), next goal 24 Nov 2026 = 90 days (5 Aug-rest + 30 + 31 + 24) | Gazeta Esportiva 24 Nov 2026 ("quase tres meses"); Operativ MM 25 Nov 2026 ("first time since Aug. 26") | FETCHED dates, CALC 90 |
| 2 | Signed at sixteen | signed 23 May 2017, born 12 Jul 2000 | Wikipedia Vinicius Junior, 6 Dec 2026 | SINGLE |
| 3 | First Champions League goal at nineteen | 11 Dec 2019, Club Brugge v Real Madrid | Wikipedia Vinicius Junior, 6 Dec 2026 | SINGLE |
| 4 | Last season 22 goals in 53 games | Real Madrid 2025-26, all competitions | Wikipedia, 6 Dec 2026 | SINGLE |
| 5 | This season 3 in 17 | 2026-27, all competitions, as of 6 Dec 2026 | Wikipedia, 6 Dec 2026 | SINGLE |
| 6 | Minute 87 v PSV, Bellingham lobbed it through, Vinicius finished | 87', Real Madrid 5-1 PSV, 24 Nov 2026; Bellingham lobbed pass; Madrid already 4-1 up | Goal.com 25 Nov; Al Jazeera 24 Nov; Wikipedia season listing | FETCHED |
| 7 | UCL goal 35 | 35 goals in 87 UCL games after PSV | UEFA.com 24 Nov 2026 | FETCHED |
| 8 | Only four Madrid players have more (Ronaldo, Benzema among them) | Madrid UCL/European Cup goals: Ronaldo 105, Benzema 78, Raul 66, Di Stefano 49, Puskas 35, Vinicius 35 | Wikipedia List of UEFA Champions League top scorers, as of 25 Nov 2026 | FETCHED |
| 9 | Opta: Madrid 10.7 %, Arsenal 18.6 % to win the Champions League | 10.69 % and 18.60 % (also Bayern 16.29, Barcelona 12.58, PSG 12.37); model probability, not a bookmaker price | Sports Illustrated (Opta supercomputer), 26 Nov 2026 | FETCHED |
| 10 | Wednesday they meet (Arsenal v Real Madrid) | 9 Dec 2026, Emirates, 20:00 UTC+0 (UK time) | Wikipedia 2026-27 Real Madrid CF season, 6 Dec 2026 | FETCHED (listing) |
| 11 | Last one: Sociedad 0-4 | Real Sociedad 0-4 Real Madrid, 2 Dec 2026, Vinicius scored (76') | TNT Sports 2 Dec; Wikipedia listing | FETCHED |
| 12 | "My read: he scores again" | our hunch, labelled as such on screen ("a hunch, not a tip") | none; basis: 2 goals in 3 games since 24 Nov, kind of fixture | OPINION |

## Quiz answer
- Question: who did he tie in Europe (Madrid's Champions League scorers)? Options RAUL (66) / PUSKAS (35) / DI STEFANO (49). Correct = B, Puskas.
- Reveal line: "Puskas needed thirty-nine games for thirty-five goals. Vinicius took eighty-seven. Different era." 35 in 39 = Wikipedia Puskas page, season rows sum to 39 apps / 35 goals. 87 games = UEFA.com.
- Fairness: the clue in the story is "only four Madrid players have more" (Ronaldo 105, Benzema 78, Raul 66, Di Stefano 49). So Raul and Di Stefano are both ahead of him; viewers can reason to Puskas. Distractor Raul 66 and Di Stefano 49 are real.
- Scope word is "Champions League" everywhere. Do NOT say "in Europe": Santillana has 47 goals in all European competitions, so "only four Madrid players have more in Europe" is false (reviewer suggestion not adopted).
- Puskas total is 36 incl. 1 for Honved in the European Cup; the 35 are for Madrid. We claim Madrid only.

## Rejected / dropped facts
- Mourinho / Athletic / contract lines from the earlier draft: single-source or unverifiable; removed. m13 (Sky Sports News footage) removed from credits.
- Athletic 1-1 result: single source, not used.
- realmadrid.com tie page: returns an error page; replaced as answer_source by UEFA.com + Wikipedia list.
- Dead URLs from the earlier source list dropped.

## Forecast basis
- Opta model snapshot (26 Nov 2026) is a model probability, shown with source, date and "not betting advice". Our read is labelled a hunch. No odds from bookmakers are shown.

## Gaps
- GAP: "90 days" is computed, no source states the number.
- GAP: facts 2-5 are Wikipedia only.
- GAP: opponent/date of Vinicius's 34th UCL goal (clip 05) not verified; label says "last season" only through the lower third / no opponent claimed.
- GAP: Puskas TTS pronunciation not ear-checked.
- Re-verify on publish day. If Vinicius scores a UCL goal at Arsenal (9 Dec 20:00 UK) the "tied" claim is false: publish before kick-off or pull the video.

## Freshness re-check 2026-12-07 (round 1 fix lane)
- FETCHED Wikipedia 2026-27 Real Madrid CF season (read 7 Dec): Athletic Club 1-1 Real Madrid, 6 Dec 2026 (Laporte 51', Huijsen 56', Tchouameni red 33'). Vinicius not among scorers. Arsenal v Real Madrid still listed: UCL MD6, Emirates, 9 Dec 2026, 20:00 UTC.
- FETCHED Goal.com player ratings (6 Dec 2026): Vinicius played, 6/10, substituted after 71', no goal. So "his last goal 2 Dec 2026" stays true; no Madrid goal on 6-7 Dec.
- FETCHED Wikipedia Vinicius Junior: "As of match played 6 December 2026": 2026-27 Real Madrid 17 apps / 3 goals (La Liga 12/2, UCL 5/1). 2025-26: 53 / 22. Unchanged line "three in seventeen" is current.
- FETCHED Wikipedia List of UCL top scorers (as of 25 Nov 2026): Vinicius 35 (87 apps); Puskas Real Madrid 35/39. No Madrid UCL match since 24 Nov, so the tie stands until 9 Dec kick-off.
- FETCHED SI / Opta matchday-5 snapshot, published 26 Nov 2026 (last modified same day): Arsenal 18.60 %, Real Madrid 10.69 %. No newer Opta UCL winner snapshot found (MD6 not yet played).
- Quiz wording changed: card question "WHICH LEGEND DID HE TIE?" with kicker "MADRID UCL GOALS" (QA: the old "IN EUROPE" contradicted the scope rule above). answer_sub "35 goals in 39 games" so the reveal number is on screen.
- Hook source on screen: Gazeta Esportiva, 24 Nov 2026 (source publication date; "90 days" remains CALC from 26 Aug to 24 Nov).
- Clip 04 window moved to raw 5.6-6.95 (celebration) because the Club Brugge shirt sponsor (a betting brand) was legible in the old window.

## Freshness re-check 2026-12-07 07:00 EET (round 1b, same lane)
- FETCHED Wikipedia 2026-27 Real Madrid CF season (read 7 Dec, page current to the 6 Dec match): 21 Nov Celta 2-1 (no Vinicius goal), 24 Nov PSV 5-1 (Vinicius 87'), 28 Nov Alaves 1-2 (no), 2 Dec Real Sociedad 0-4 (Vinicius 76'), 6 Dec Athletic 1-1 (Huijsen; no Vinicius goal). Next UCL match: Arsenal v Real Madrid, MD6, Emirates, 9 Dec 2026, 20:00 UTC+0. No Madrid UCL match since 24 Nov, so the 35-35 tie with Puskas stands until kick-off on 9 Dec.
- WebSearch (7 Dec) for a newer Opta Champions League winner snapshot: none found after SI's 26 Nov 2026 matchday-5 article; 18.6 % / 10.7 % stay the latest dated figures.
- Puskas pronunciation: voice13 respelling "Pooskash"; faster-whisper small.en on the production wavs hears "Puskash" (L2 0.61, reveal 0.76, closer 0.62) and "Vinicius" (L1 0.50, L5 0.77, reveal 0.68); reveal letter "B" at 0.62 s, prob 0.86. Nobody listened; ASR proxy only.
- Picture edits (no fact change): clip 08 dropped; reveal skips the PSV player crossing the lens; fixture lower third now says the clip is from 2 Dec v Sociedad; streak label "THE MODEL" (not "THE ODDS": it is a model probability, not a bookmaker price).

## Freshness re-check 2026-12-07 ~07:40 EET (round 2 story-fix lane)
- FETCHED Wikipedia 2026-27 Real Madrid CF season (7 Dec): 21 Nov Celta 2-1, 24 Nov PSV 5-1 (Vinicius 87'), 28 Nov Alaves 1-2, 2 Dec Real Sociedad 0-4 (Vinicius scored), 6 Dec Athletic 1-1 (Huijsen only). Arsenal v Real Madrid, UCL MD6, Emirates, 9 Dec 2026, 20:00 UTC+0, no result yet. So: no Vinicius goal on 6-7 Dec, last goal still 2 Dec, the 35-35 UCL tie with Puskas stands until kick-off on 9 Dec.
- FETCHED SI "Supercomputer predicts final 2026-27 Champions League table, matchday 5": published and last modified 26 Nov 2026; Arsenal 18.60 %, Real Madrid 10.69 %. WebSearch found no newer Opta UCL-winner snapshot.
- On-screen date fix: line-5 hero sub now "v PSV · Goal.com · 25 Nov 2026" (Goal.com article publication date, not the 24 Nov match date). answer_source "Wikipedia, 25 Nov 2026 · UEFA.com, 24 Nov 2026" (UEFA page dated 24 Nov).
- Scope on screen: question "WHICH UCL LEGEND DID HE TIE?", pill/reveal kicker "WHO DID HE TIE IN UCL?", answer_sub "35 UCL goals in 39 games" (the renderer ignores quiz.kicker; it is hard-coded "Guess before the end").
- New footage (no download): m14 = 1080p segment of UEFA's "EVERY Vinicius Junior Champions League Goal" (9:28-9:53, already in scratch since round 0): Vinicius (VINI JR 7) celebrating an earlier UCL goal; opponent/date NOT verified, so it is labelled only "archive clip" on screen and in publish.standins.
