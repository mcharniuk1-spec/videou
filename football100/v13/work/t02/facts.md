# t02 facts ledger (FIX lane after review) - 2026-12-06 (Europe/Sofia)

Story: "Alonso was 4/1 to be sacked next, then Chelsea v Liverpool" (quiz, correct = A, music dot-brainiac). Replaces the 21:00 EET ledger (backup: `facts.pre-fix2.md`).
Method: every row below was read from a page that WebFetch returned during the fix lane on 2026-12-06 (marked FETCHED-FIX) or in the earlier lane (marked FETCHED-PRIOR, kept only where the review confirmed it). Search snippets are never evidence. WebSearch was out of budget in this lane, so no new search was possible; no post-match sack-race price was found earlier either.

## 0. Corrections made in this pass (read first)
1. **Palace "seven straight defeats" REMOVED.** The old ledger (row 9) said Palace "had lost seven straight league games" going into 2 Dec. The NBC page, re-read in this lane, has only one such sentence and it is in the post-match recap: "Crystal Palace (7 points) remain bottom of the league and have now lost seven straight PL games." That describes the position AFTER full time. The VAVEL page shows a different form string for Palace ("DWLLD") and no straight-run claim. The two pages are not consistent, so the script no longer says "seven straight" or "defeat number eight" anywhere. The script now says only "Palace were bottom, on seven points" (20th, 7 points: NBC, confirmed; the points did not change because Palace lost).
2. **"Last October" REMOVED** (reviewer finding 2, valid): the Oct 2025 Estevao v Liverpool beat is cut from the script for time (see script_notes). No "last October" wording remains. RTE source and m18/m19 are no longer used.
3. **Quiz clues added** (reviewer finding 1, valid): the viewer now hears the pre-match table (Chelsea 9th, Liverpool 3rd, FootballTransfers 5 Dec 2026, 10:42 GMT, before the 12:30 kick-off per ESPN).
4. **"Calm until City away" and "paper talk" REMOVED** (reviewer findings 1/7/12, valid): both implied that Chelsea won. New forecast: "My read: City away, twelve December, matters more." It names no result.
5. **Reviewer claims checked and kept as correct:** Estevao 90+5 / Chelsea 2-1 Liverpool Oct 2025 facts (not used now); Colwill minute disagreement (still "late" only); Estevao 96th (NBC recap + VAVEL 90+6; NBC headline says 97th); Alonso quotes (not used now); 4/1 and 5/2 Betano prices on Bookies.com.
6. **Reviewer claim judged partly wrong:** finding 14 says the 5/2 Le Bris figure is "stale after a 3-0 win" and "not a forecast". Correct that it is a pre-match price, but the script never presents it as current: it is spoken as "Betano, Friday" and the hero sub says "4 Dec 2026". It is also not used as a forecast; the forecast is the labelled "My read".

## 1. Facts used in the script (voice-over, hero cards, subs, labels, publish text)

| # | Claim | Value | Source | URL | Source date | How verified |
|---|---|---|---|---|---|---|
| 1 | Alonso's price to be the NEXT Premier League manager sacked (hook, L1, closer) | 4/1 at Betano; about 20% implied (1/(1+4), computed) | Bookies.com | https://bookies.com/uk/news/next-premier-league-manager-sacked-odds-le-bris-faourite-to-be-the-third-manager-sacked-this-season | 4 Dec 2026, 5:49 AM EST ("Offers verified on December 4th", no verification time) | FETCHED-FIX: table row "Xabi Alonso, Chelsea, 4/1, Betano". |
| 2 | Le Bris (Sunderland) is the shortest on the list; Alonso is second shortest | Le Bris 5/2 Betano (about 29% implied); Alonso 4/1 Betano; next is Glasner 9/2 TalkSport Bet | Bookies.com | (as row 1) | 4 Dec 2026 | FETCHED-FIX: page order Le Bris, Alonso, Glasner 9/2, O'Neil 6/1, Jaissle 8/1, Arbeloa 6/1, Frank 10/1, Pochettino 12/1. Spoken: "Sunderland's Le Bris, five-to-two. Alonso: second favourite." The rows come from several bookmakers (Betano, TalkSport Bet, BetVictor): the claim is "on Bookies.com's list", not "at one bookmaker". |
| 3 | "Friday" = 4 Dec 2026 | Friday | Bookies.com dateline; ESPN (Liverpool game Sat 5 Dec) | as row 1 / row 6 | 4 Dec 2026 | Derived from 5 Dec 2026 being a Saturday (ESPN). |
| 4 | Alonso backstory: unbeaten Bundesliga title with Leverkusen 2023-24 | "historic unbeaten Bundesliga title in the 2023-2024 campaign" | Al Jazeera | https://www.aljazeera.com/sports/2026/5/17/chelsea-appoint-xabi-alonso-as-new-manager-premier-league-club-says | 17 May 2026 | FETCHED-FIX. |
| 5 | Alonso was sacked by Real Madrid in January | "sacked by Real Madrid in January, less than eight months after taking charge" | Al Jazeera | (as row 4) | 17 May 2026 | FETCHED-FIX. |
| 6 | Result: Chelsea 3-0 Liverpool (quiz answer, reveal, closer) | 3-0 at Stamford Bridge, 5 Dec 2026; Caicedo 17', Emegha 82', Estevao 87'; Barcola (Liverpool) red card 60'; kick-off 12:30 PM | ESPN | https://www.espn.com/soccer/report/_/gameId/401879213 | 5 Dec 2026 | FETCHED-FIX. |
| 7 | "Liverpool visited" (home game) | Chelsea vs Liverpool, home, 5 Dec, 3 p.m. GMT per SI (ESPN says 12:30 PM; neither time is spoken) | SI; ESPN | https://www.si.com/soccer/chelsea-2026-27-premier-league-fixtures-dates-full-schedule | 5 Dec 2026 | FETCHED-FIX (SI: Chelsea home, 5 Dec). |
| 8 | Estevao scored the third | 87' | ESPN | (as row 6) | 5 Dec 2026 | FETCHED-FIX. |
| 9 | "Palace were bottom, on seven points" | Crystal Palace 20th, 7 points, "remain bottom of the league" | NBC Sports | https://www.nbcsports.com/soccer/live/chelsea-vs-crystal-palace-live-updates-can-blues-stop-the-rot-against-last-place-eagles | 2 Dec 2026 (4:36 PM EST) | FETCHED-FIX. Points are the same before and after the game because Palace lost. |
| 10 | "Palace led." | Mateta 49' after Martinez spilled a Pino shot; Chelsea 2-1 final | NBC Sports; VAVEL | NBC URL above; https://www.vavel.com/en/football/2026/12/02/1281760-chelsea-vs-crystal-palace-live-latest-score-goals-and-premier-league-updates.html | 2 Dec 2026 | FETCHED-FIX (NBC), FETCHED-PRIOR (VAVEL). |
| 11 | "Colwill levelled late" | 94' (NBC) / 90+4' (VAVEL header) / 90+5' (VAVEL text) | NBC; VAVEL | as row 10 | 2 Dec 2026 | FETCHED-FIX (VAVEL: "90+5 per match text, header 90+4"). Minute never spoken. |
| 12 | "Ninety-sixth minute: Estevao won it" (hero 90+6') | 90+6', assist Barco (VAVEL); NBC recap "96th", NBC headline and a caption "97th" | VAVEL; NBC | as row 10 | 2 Dec 2026 | FETCHED-FIX both. 90+6 = 96th minute. NBC headline 97th is a flagged minor conflict; the script follows VAVEL + the NBC recap. Option if the owner wants zero risk: say "in stoppage time". |
| 13 | "Blame Leeds: four-one at home, twenty-first of November. Fans booed." | Chelsea 1-4 Leeds at Stamford Bridge, Sat 21 Nov 2026 (Emegha 1-0, Okafor equaliser 28', Calvert-Lewin penalty, Okafor, Aaronson). Fans booed at half-time (1-1) and chanted in the second half. Alonso: "We are disappointed and sad", Chelsea "in a fragile moment". | Yahoo Sports | https://sports.yahoo.com/articles/alonso-admits-chelsea-fragile-4-195644869.html | 21 Nov 2026 | FETCHED-FIX. INTERPRETATION: "Blame Leeds" is our dry framing of why the sack-race price was short; no source says the price moved because of this game. Whether Leeds was one of "three defeats running" is NOT claimed (Yahoo says three of the last four league games were lost, not necessarily in a row). |
| 14 | Pre-match table: Chelsea ninth, Liverpool third (quiz clue) | Chelsea 9th on 19 points from 13 games; Liverpool 3rd on 25 points, behind leaders Arsenal on 30 | FootballTransfers | https://www.footballtransfers.com/en/transfer-news/uk-premier-league/2026/12/xabi-alonso-chelsea-sack-more-paper-talk-than-real | 5 Dec 2026, 10:42 GMT | FETCHED-FIX. Before kick-off (ESPN: 12:30 PM). ESPN's post-match record cell shows Liverpool 25 points and Chelsea 22 points (after the game: 19 + 3). Consistent. |
| 15 | Forecast fixture: City away, 12 December | Manchester City v Chelsea, 12 Dec 2026, 3 p.m. GMT; "dates and/or kick-off times remain subject to change" | SI | (row 7 URL) | page undated, fixture list for 2026-27 | FETCHED-FIX. Not confirmed by the club (Chelsea FC page was a sign-in redirect in the earlier lane). Labelled "may change" in the hero sub. |
| 16 | Chelsea's three-game losing streak (NOT spoken now; description does not use it either) | "three-game losing streak"; FootballTransfers form W L L L W | NBC; FootballTransfers | as above | 2 and 5 Dec 2026 | FETCHED-FIX. Kept only as background. |
| 17 | Footage (descriptive) | m03, m06, m07, m08, m09, m10, m11, m13, m15, m17 from "Chelsea 2-1 Crystal Palace | HIGHLIGHTS - Extended"; m21 from "Chelsea 1-4 Leeds United | HIGHLIGHTS"; m20 from "Chelsea 3-0 Liverpool | HIGHLIGHTS" (all Chelsea FC official YouTube) | Chelsea FC (YouTube) | see story file footage_credits | 2026-11-21 / 2026-12-04 / 2026-12-05 | FOOTAGE_NOTES.md + moments.json + peeks viewed in this lane (m21, m13, m15, m10, m03, m09). Uncleared third-party footage, never described as licensed. |

### Background per featured character (all sourced)

**Xabi Alonso**
- Unbeaten Bundesliga title with Leverkusen, 2023-24 (Al Jazeera, 17 May 2026). Used in L3.
- Sacked by Real Madrid in January, less than eight months after taking charge (Al Jazeera). Used in L3.
- Chelsea appointment announced 17 May 2026, four-year deal from 1 July (Al Jazeera). Not spoken.
- 4/1 and second shortest on the Bookies.com sack list, 4 Dec 2026. Used in L1, L7, closer.
- Lost 1-4 at home to Leeds on 21 Nov 2026 and said Chelsea were in "a fragile moment" (Yahoo, 21 Nov 2026). Used in L6 (score and booing only).

**Estevao (Chelsea)**
- 90+6' winner v Palace on 2 Dec 2026, assist Barco (VAVEL). Used in L5.
- 87' third goal v Liverpool on 5 Dec 2026 (ESPN). Used in the reveal only.
- Only these two goals are claimed. The Oct 2025 winner v Liverpool (RTE, 4 Oct 2025, 90+5') is still verified from the earlier lane but is not in the script.

**Levi Colwill:** equaliser v Palace, minute disputed, "late" only (NBC, VAVEL).

## 2. Quiz answer

- Question: "CHELSEA V LIVERPOOL: THE SCORE?" Options A CHELSEA 3-0 / B 1-1 DRAW / C LIVERPOOL 2-0.
- **Correct = A (Chelsea 3-0).** ESPN, 5 Dec 2026 (FETCHED-FIX: Chelsea 3-0 Liverpool, Stamford Bridge, 5 Dec 2026; Caicedo 17', Emegha 82', Estevao 87'). Second source from the earlier lane: Goonerdaily (3-0; its weekday/date is wrong, not used).
- Distractors are sourced as plausible: B 1-1 (the scoreline Palace had at Colwill's equaliser, and the draw outcome), C Liverpool 2-0 (Liverpool were third, 25 points, against Chelsea ninth, 19 points: FootballTransfers). The viewer can reach A only by weighing the clues, not by tone: the story names no result and no Chelsea win after the Palace game other than 2 Dec.
- "three-nil" appears before the reveal only inside option A's read-out (the validator allows it). The pinned comment and the description do not name a letter or a score.

## 3. REJECTED / not used

| Item | Reason |
|---|---|
| "Seven straight defeats" for Palace before the game; "defeat number eight" | NBC post-match: "have now lost seven straight PL games" (after full time); VAVEL form "DWLLD". Pre-match count unverifiable and the sources disagree. Removed. |
| "Last October" wording; the Oct 2025 beat (RTE) | Wrong-year risk for a 6 Dec 2026 video and no time left in the 58 s cap. If the beat comes back, say "October 2025" and use "A YEAR AGO". m18 scorebug reads 1-1 CHE-LIV (option B's score) and m19 reads 2-1: both must be cropped out. |
| "Calm until City away"; "paper talk" (Alonso quote) | Both imply the result. The quote is a pre-match answer to a sack question (FootballTransfers, 5 Dec 2026 10:42 GMT), not about the odds. |
| Any odds AFTER the Liverpool result | None found on a fetchable page (WebSearch budget used up in this lane). The script never says Alonso "is now X". |
| Sky Bet 9/4, Oddschecker 27 Nov, William Hill, Chelsea top-six 5/4 | 403 / timeout in the earlier lane; snippets only. |
| Chelsea league position after the game | ESPN 7th, Goonerdaily 6th: sources disagree. |
| Estevao fee, age, Colwill academy path | Search snippets only. |
| "Alonso close to being sacked" reports | No named source or club statement. |
| FootballTransfers reader poll | 40 voters, not representative. |
| m11 after 4.5 s | Betting-sponsor boards. |
| m15 after 3.4 s | The keeper spill and Mateta's goal appear from about 3.7 s (peek m15_3.7). |

## 4. Forecast statement and basis

**Spoken (L9, labelled):** "My read: City away, twelve December, matters more."

- MARKET SNAPSHOT (fact): Betano via Bookies.com, 4 Dec 2026: Alonso 4/1 (about 20% implied), Le Bris 5/2 (about 29%). A price list, from BEFORE the Liverpool game. Not a prediction by us.
- FACT: next fixture Manchester City v Chelsea, 12 Dec 2026, 3 p.m. GMT per SI (may change).
- HYPOTHESIS (ours, "My read"): one league game rarely settles a manager's future; a hard away game decides more of the mood. This names no result of the Liverpool game, is not a probability, a tip or betting advice.
- GAP: no post-match price verified; City date from one source; re-check both on publish day. If a post-match price appears, treat it as new data and consider a "was four-to-one" revision in L1/closer.

## 5. Freshness re-check, 7 Dec 2026 (story fix lane round 1, Europe/Sofia)

| Claim | Result 7 Dec | Source (publication date) | Action |
|---|---|---|---|
| Alonso 4/1, Le Bris 5/2 (Betano), next PL manager sacked | Unchanged: page still shows Le Bris 5/2 Betano, Alonso 4/1 Betano, Glasner 9/2; "Offers verified on December 4th" | Bookies.com (4 Dec 2026, 5:49 AM EST), WebFetch 7 Dec | Kept. Hook source set explicitly: `story.hook {source: Bookies.com, date: 2026-12-04}`. |
| Conflicting price (FLAG) | FootballTransfers says Alonso was 4/1 before the Palace game and "lengthened to 8/1" after the 2 Dec win (bookmaker not named) | FootballTransfers (3 Dec 2026, 09:05 GMT), WebFetch 7 Dec | INTERPRETATION: different bookmakers; Bookies.com's 4 Dec list (after the Palace game) still had Betano at 4/1. The script attributes 4/1 to the 4 Dec list only ("Friday"), never says "is". Description now says prices differ between bookmakers and move after results. |
| Chelsea 3-0 Liverpool, 5 Dec 2026, Caicedo 17', Emegha 82', Estevao 87', Barcola red 60' | Unchanged | ESPN (updated 5 Dec 2026, 10:54 am), WebFetch 7 Dec | Quiz answer A still correct. |
| Was Alonso sacked after 5 Dec? | No report found. Yahoo Sports 6 Dec 2026 (12:21 UTC) calls him Chelsea's manager after the 3-0 win; next game away at Manchester City | Yahoo Sports "Inside Chelsea" (6 Dec 2026); WebSearch 7 Dec | Premise holds; no hold. GAP: no post-Liverpool sack price found on a fetchable page. |

Wording change in this lane: L7 "Betano, Friday:" -> "Friday's odds:" (hero kicker "SACK ODDS, FRIDAY"); the bookmaker is no longer named in the voice, kicker or description (source on screen stays Bookies.com, 4 Dec 2026). Facts unchanged.

### 5b. Second freshness pass, 7 Dec 2026 (story fix lane r1, later run)

- Bookies.com page re-fetched 7 Dec: Le Bris 5/2 (Betano), Alonso 4/1 (Betano); article dated 4 Dec 2026, 5:49 AM EST, "Offers verified on December 4th". Unchanged.
- ESPN report (gameId 401879213) re-fetched 7 Dec: Chelsea 3-0 Liverpool, 5 Dec 2026, Stamford Bridge (att. 39,619); Caicedo 17', Emegha 82', Estevao 87'; Barcola second yellow 60'. Unchanged; quiz answer A correct.
- Sacking news since 5 Dec: web search 7 Dec found no report of Alonso or Le Bris being sacked. FootballTransfers ("Chelsea's Xabi Alonso sack decision confirmed", Dec 2026) and Football365 report Chelsea decided against sacking Alonso after the Palace win. Premise holds; no hold, no wording change.
- Pronunciation: Regis Le Bris is French ("luh BREE", s silent). The core TTS map has no entry (QUIZ_HOOK.md section 7: GAP), so the story sets `voice.respell {"Le Bris": "Luh Bree"}`. Display spelling stays "Le Bris".

### 5c. Third freshness pass, 7 Dec 2026 (story fix lane r2)

- Bookies.com (article dated 4 Dec 2026, 5:49 AM EST; "Offers Verified on December 4th"), WebFetch 7 Dec: Le Bris (Sunderland) 5/2 Betano, Alonso (Chelsea) 4/1 Betano; Glasner 9/2 is a TalkSport Bet price (sources[].claim corrected: it is not Betano). Unchanged otherwise.
- ESPN report gameId 401879213 (updated 5 Dec 2026, 10:54 am), WebFetch 7 Dec: Chelsea 3-0 Liverpool, Caicedo 17', Emegha 82', Estevao 87', Barcola second yellow 60'; calls it Chelsea's "best performance under Xabi Alonso". Quiz answer A correct.
- Sacking news since 5 Dec (WebSearch 7 Dec): no report of Alonso or Le Bris being sacked; 6 Dec coverage (Yahoo Sports "What Alonso said", goonerdaily 6 Dec) describes the 3-0 easing pressure on Alonso. A 4 Dec sack-ranking column (Tribuna) says no manager lost his job in the midweek round. Premise holds; no hold, no wording change. GAP: no post-Liverpool sack price on a fetchable page (the video only claims the 4 Dec snapshot, "Friday").
- On-screen change (no fact change): L7 now shows a prob_bars card "SACK ODDS, FRIDAY · LE BRIS 5/2 Sunderland / ALONSO 4/1 Chelsea", source line "Bookies.com · 4 Dec 2026", "Not betting advice". Bars use implied probability (5/2 = 28.6 %, 4/1 = 20 %); the percentages are not printed.
