# t02 facts ledger (SCRIPT lane) - re-verified 2026-12-06 (Europe/Sofia), second pass 21:00 EET

Second pass (21:00 EET): ESPN report (3-0, Caicedo 17', Emegha 82', Estevao 87', Barcola red 60', kick-off 5 Dec 2026 12:30, Stamford Bridge) and Bookies.com (4 Dec 2026: Alonso 4/1 Betano, Le Bris 5/2 Betano; 'Offers verified on December 4th', table has no timestamp) were fetched AGAIN and match rows 1, 4, 5. Searched again for a post-match sack-race price: none found on any fetchable page (Squawka still 403 / snippet only), so the newest dated price remains 4 Dec. Script change in this pass: hook now says 'sacked NEXT' because the Betano market is 'next Premier League manager sacked' (more exact than 'to be sacked').

Story: "Alonso was 4/1 to be sacked, then Chelsea v Liverpool" (quiz, correct = A, music dot-brainiac).
Method: every row below was read from a page that WebFetch actually returned on 2026-12-06 (marked FETCHED). A search snippet alone is never "verified". Pages that returned 403 or timed out were NOT used as evidence (see REJECTED).

## 1. Facts used in the script (every number and name in the voice-over, hero cards, subs, labels, publish text)

| # | Claim | Value | Source name | URL | Source date | How verified |
|---|---|---|---|---|---|---|
| 1 | Alonso's odds to be the NEXT Premier League manager sacked (hook 'sacked next', L1, L7 hero) | 4/1 at Betano; about 20% implied | Bookies.com | https://bookies.com/uk/news/next-premier-league-manager-sacked-odds-le-bris-faourite-to-be-the-third-manager-sacked-this-season | 4 Dec 2026 | FETCHED: table row "Xabi Alonso, Chelsea, 4/1, Betano". 20% = 1/(1+4), computed. |
| 2 | Same 4/1 price, 20% quoted by an Oddschecker spokesman (second source) | 4/1; "20%" | EADT (quoting Oddschecker) | https://www.eadt.co.uk/sport/26788687.premier-league-sack-race-latest-odds-next-boss-sacked/ | undated page (events of "this week") | FETCHED: lists Alonso 4/1 and the 20% figure. Date missing, so used only as a cross-check, never as the dated source. |
| 3 | "Friday" for the price | 4 Dec 2026 was a Friday | Bookies.com | (as row 1) | 4 Dec 2026 | Derived: ESPN says the Liverpool game was Saturday-dated 5 Dec 2026, so 4 Dec = Friday. Page dateline "December 4, 2026". |
| 4 | Le Bris (Sunderland) was shorter than Alonso | 5/2 at Betano (about 29% implied) vs Alonso 4/1 | Bookies.com | (as row 1) | 4 Dec 2026 | FETCHED: table row "Regis Le Bris, Sunderland, 5/2, Betano". 5/2 is a shorter price than 4/1. |
| 5 | Result: Chelsea 3-0 Liverpool (quiz answer, reveal, closer) | 3-0 at Stamford Bridge; Caicedo 17', Emegha 82', Estevao 87'; Barcola (Liverpool) red card 60' | ESPN | https://www.espn.com/soccer/report/_/gameId/401879213 | 5 Dec 2026 | FETCHED: final score, scorers and minutes read from the page. |
| 6 | "Then Liverpool visited" | Home game at Stamford Bridge, 5 Dec 2026 | ESPN; SI fixture list | ESPN URL above; https://www.si.com/soccer/chelsea-2026-27-premier-league-fixtures-dates-full-schedule | 5 Dec 2026 | FETCHED both: "Chelsea vs. Liverpool, Home, 5 December". |
| 7 | Estevao scored the third | Estevao 87' | ESPN | (as row 5) | 5 Dec 2026 | FETCHED (row 5). |
| 8 | "Three defeats running" (Chelsea before Palace) | A three-game losing run, ended by the Palace win | NBC Sports; FootballTransfers | https://www.nbcsports.com/soccer/live/chelsea-vs-crystal-palace-live-updates-can-blues-stop-the-rot-against-last-place-eagles ; https://www.footballtransfers.com/en/transfer-news/uk-premier-league/2026/12/xabi-alonso-chelsea-sack-more-paper-talk-than-real | 2 Dec 2026; 5 Dec 2026 | FETCHED both. NBC: "three-game losing streak"; FT: "ended a three-match losing run", form W L L L W. The earlier defeats are not named on either page (one is Leeds 1-4, row 15). |
| 9 | Palace were bottom and had lost seven in a row (hero "7", label LAST PLACE) | Last in the league (20th), 7 points, GD -16; seven straight league defeats | NBC Sports | (as row 8) | 2 Dec 2026 | FETCHED: "last in the Premier League... had lost seven straight league games". |
| 10 | "Palace led." | Mateta 49' put Palace 1-0 up after Martinez spilled a Pino shot | NBC Sports; VAVEL | NBC URL above; https://www.vavel.com/en/football/2026/12/02/1281760-chelsea-vs-crystal-palace-live-latest-score-goals-and-premier-league-updates.html | 2 Dec 2026 | FETCHED both; both give Mateta 49'. |
| 11 | "Colwill levelled late" | Colwill equaliser: 94' (NBC) / 90+4' (VAVEL scoreboard) / 90+5' (VAVEL timeline); from an uncleared corner (NBC) | NBC Sports; VAVEL | as row 10 | 2 Dec 2026 | FETCHED both. The sources disagree on the exact minute, so the script says only "late" and never a minute for Colwill. |
| 12 | Estevao won it in the ninety-sixth minute (hero "90+6'") | Winner 90+6' (assist Barco) per VAVEL; NBC recap "96th", NBC headline "97th" | VAVEL; NBC Sports | as row 10 | 2 Dec 2026 | FETCHED both. 90+6 = 96th minute (VAVEL + NBC recap). NBC's own headline says 97th, so this is a flagged minor source conflict; the script follows the two that agree. Final score Chelsea 2-1 Palace on both pages. |
| 13 | Alonso: "more paper talk than real talk" | Direct quote from Alonso | FootballTransfers; Goonerdaily (second source) | https://www.footballtransfers.com/en/transfer-news/uk-premier-league/2026/12/xabi-alonso-chelsea-sack-more-paper-talk-than-real ; https://goonerdaily.com/2026/12/06/chelsea-close-gap-on-liverpool-as-xabi-alonsos-3-0-demolition-job-ends-sack-speculation | 5 Dec 2026 10:42 GMT; 6 Dec 2026 | FETCHED both. Script says "Alonso called it paper talk" (a short paraphrase of the quote, no invented words). |
| 14 | Leverkusen: unbeaten champion 2023-24 | "historic unbeaten Bundesliga title" in 2023-24 | Al Jazeera | https://www.aljazeera.com/sports/2026/5/17/chelsea-appoint-xabi-alonso-as-new-manager-premier-league-club-says | 17 May 2026 | FETCHED. |
| 15 | Sacked by Real Madrid in January | Left Real Madrid in January, less than eight months after taking charge | Al Jazeera | (as row 14) | 17 May 2026 | FETCHED: "Real Madrid sacking: January". |
| 16 | Estevao's winner against Liverpool last October | Chelsea 2-1 Liverpool, Sat 4 Oct 2025; Estevao scored in 90+5 (fifth minute of stoppage time), his first Chelsea goal | RTE | https://www.rte.ie/sport/soccer/2025/1004/1536807-estevao-the-hero-as-chelsea-shatter-liverpool-late-on/ | 4 Oct 2025 | FETCHED. 90+5 = 95th minute ("ninety-fifth"). "Last October" is dated: 4 Oct 2025. |
| 17 | Forecast fixture: "calm until City away" | Chelsea away at Manchester City, 12 Dec 2026, 3 p.m. GMT | SI (fixture list) | https://www.si.com/soccer/chelsea-2026-27-premier-league-fixtures-dates-full-schedule | page states dates and times may change | FETCHED. Official Chelsea FC page about TV moves redirected to a sign-in (302), so the date is NOT confirmed by the club. Treated as scheduled-per-SI. |
| 18 | Footage (descriptive, not spoken) | m10-m15, m17 from "Chelsea 2-1 Crystal Palace | HIGHLIGHTS - Extended"; m18/m19 from "ESTEWOW! Chelsea 2-1 Liverpool"; m20 from "Chelsea 3-0 Liverpool | HIGHLIGHTS" (all Chelsea FC YouTube) | Chelsea FC (YouTube) | see story file footage_credits | 2025-10 / 2026-12 | Taken from v13/work/t02/FOOTAGE_NOTES.md and moments.json (previous lanes). Uncleared third-party footage, never described as licensed. |

### Background detail per featured character (3-6 each, all sourced)

**Xabi Alonso**
- Unbeaten Bundesliga title with Leverkusen in 2023-24 (Al Jazeera, 17 May 2026). Used in L3.
- Took charge at Leverkusen in 2022; the team also won the German Cup and reached the Europa League final (Al Jazeera, 17 May 2026). Not in the voice-over (space).
- Left Real Madrid in January, less than eight months after taking charge (Al Jazeera). Used in L3.
- Chelsea announced him on 17 May 2026 on a four-year deal, starting 1 July 2026 (Al Jazeera; FootballTransfers 5 Dec 2026 gives 1 July 2026, four-year deal). Not in the voice-over (space); in the description only as odds context.
- Chelsea lost 1-4 to Leeds at Stamford Bridge on Sat 21 Nov 2026; fans booed at half-time and some chanted "you don't know what you're doing" at him (Yahoo Sports, 21 Nov 2026). Not in the voice-over (cruel framing avoided); background only.
- In a reader poll, 72% of 40 voters said it was too early to sack him (FootballTransfers, 5 Dec 2026) - tiny poll, NOT used.

**Estevao (Chelsea)**
- Scored the 90+5 winner v Liverpool on 4 Oct 2025, his first Chelsea goal; he was 18 and a Brazil international (RTE, 4 Oct 2025). Used in L6 (minute) - age not spoken.
- Scored the 90+6 winner v Palace on 2 Dec 2026, assist Barco (VAVEL, 2 Dec 2026). Used in L5.
- Scored the third (87') v Liverpool on 5 Dec 2026 (ESPN). Used in the reveal.
- Only these three goals are claimed; no season tally is claimed.

**Levi Colwill (Chelsea)**
- Equalised v Palace on 2 Dec 2026 from an uncleared corner, 94' per NBC (90+4/90+5 per VAVEL) (NBC, VAVEL, 2 Dec 2026). Used in L5 ("levelled late").
- (Academy, loan and contract details were NOT used: only search snippets, no fetched page - see REJECTED.)

**Crystal Palace (context, not a person)**
- Bottom on 7 points, GD -16, seven straight league defeats going into 2 Dec (NBC, 2 Dec 2026). Used in L4.

## 2. Quiz answer

- Question: "CHELSEA V LIVERPOOL: THE SCORE?" Options A CHELSEA 3-0 / B 1-1 DRAW / C LIVERPOOL 2-0.
- **Correct = A (Chelsea 3-0).** Source: ESPN match report, https://www.espn.com/soccer/report/_/gameId/401879213, 5 Dec 2026 (FETCHED 2026-12-06: "Chelsea 3-0 Liverpool (Stamford Bridge, December 5, 2026)", Caicedo 17', Emegha 82', Estevao 87'). A second source, the Goonerdaily report dated 6 Dec 2026 (FETCHED), also says Chelsea beat Liverpool 3-0.
- The answer text "3-0" does not appear in any line before the reveal except inside option A's read-out ("Chelsea three-nil"), which the validator allows.

## 3. REJECTED facts (not used) with reasons

| Item | Reason |
|---|---|
| Sky Bet 9/4 "Alonso favourite" (Squawka 3 Dec headline) | Squawka returned 403 twice; only the search-result headline "Xabi Alonso favourite after poor Chelsea run" was seen. No fetched number. The bookmaker spread (9/4 vs Betano 4/1) is therefore not claimed. |
| Alonso 33/1 earlier price, Oddschecker 27 Nov / 23 Nov articles | Oddschecker returned 403. Snippets only. Rejected. |
| William Hill sack-race page (price and previous price) | Timed out twice (no data in 30 s). Rejected. |
| Chelsea "top six" at 5/4 (Oddschecker 5 Dec) | 403. Rejected. |
| Any odds AFTER the Liverpool result (5-6 Dec) | No fetched page gives a post-match price. The script therefore never says Alonso "is now X"; it names Betano's 4 Dec price and labels the forecast as "My read". |
| KickOff.com Chelsea v Liverpool report | 403. ESPN used instead. |
| Chelsea FC "four December fixtures moved for TV" | Redirected to a sign-in (302), not readable. Man City 12 Dec comes from SI only and "may change". |
| Research-JSON note "Leeds match 22 Nov" | Yahoo dateline is Saturday 21 Nov 2026. The "22 Nov" date is wrong and is not used anywhere. |
| Colwill exact minute (94' / 90+4' / 90+5') | Sources disagree (NBC vs VAVEL scoreboard vs VAVEL timeline). Script says "late" only. |
| Estevao minute "97th" (NBC headline) | Conflicts with NBC's own recap (96th) and VAVEL (90+6). Script uses 90+6 / ninety-sixth. |
| Chelsea league position after the Liverpool game | ESPN says 7th (22 pts), Goonerdaily says 6th, FootballTransfers (before the game) says 9th (19 pts). Sources disagree: not used. |
| Estevao transfer fee (Yahoo/ESPN snippets: EUR 60m / GBP 51m) | Search snippets only and the two figures differ. Not used. |
| Estevao age/birth date, Colwill academy path, Colwill contract | Search snippets only, no fetched page. Estevao's "18" is dated 4 Oct 2025 (RTE) and is not spoken. Not used. |
| "Alonso close to being sacked" (reports, Goonerdaily) | Vague "reports had suggested", no named source or club statement. Not stated as fact; the 4/1 market price is the only sack-risk claim. |
| FootballTransfers reader poll (72% of 40) | Tiny, self-selected sample. Not used. |
| Any claim about the Chelsea board's view of Alonso | No fetched page reports a statement from the owners. Alonso only says he speaks with them regularly. Not used. |
| Quote or caption naming the scorer in the Oct 2025 clips (m18/m19) | The clip shows no readable name; identity comes from the official clip title "ESTEWOW!". No on-screen name label is placed on that player. |

| Goonerdaily dateline 'Saturday, 6 December 2026' for the Liverpool game | ESPN gives kick-off 5 Dec 2026 12:30; 5 Dec 2026 is a Saturday, 6 Dec is a Sunday. The Goonerdaily weekday/date is wrong; ESPN is used. The score (3-0) agrees on both pages. |
| Goonerdaily scorer text 'Estevao Willian', 'Chelsea moved up to sixth' | Name spelling differs from ESPN; league position conflicts with ESPN (7th). Not used. |
| m11 frames after 4.5 s | Show betting-sponsor boards (playbook rule): only the first 4.5 s of m11 is used. |

## 4. Forecast statement and basis

**Spoken (L8, labelled):** "Sunderland's Le Bris was shorter: five-to-two. My read: calm until City away."

**Basis:**
- MARKET SNAPSHOT (fact): Betano, 4 Dec 2026, per Bookies.com - Alonso 4/1 (about 20% implied), Le Bris 5/2 (about 29% implied), as the "next Premier League manager sacked" prices. This is a price list, not a prediction by us, and it is from BEFORE the Liverpool game. No post-match price was verifiable.
- FACT used to support the read: Chelsea won 3-0 on 5 Dec 2026 (ESPN) and 2-1 on 2 Dec 2026 (NBC/VAVEL), ending a three-game losing run (NBC; FootballTransfers).
- HYPOTHESIS (ours, labelled "My read"): two wins in four days probably lower the short-term pressure until the next hard test, the scheduled away game at Manchester City on 12 Dec 2026 (SI, date may change). This is an opinion about narrative pressure, NOT a probability, NOT a tip, and NOT betting advice. The description repeats: "Odds are bookmaker/market snapshots for information... not betting advice."
- GAP: No odds after the Liverpool result were verified; the City date is from one source (SI) and not confirmed by the club.
- A single match is a weak signal. A hypothetical loss at City could reverse the mood, and the script does not claim certainty.
