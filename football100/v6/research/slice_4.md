# Slice 4 of 6 - football Shorts analysis (index % 6 == 4)

Source: `shorts_full.json`, rows with index % 6 == 4. Computed with Python on the JSON only; no video downloads. Reference date for age: 2026-11-26.

## 0. Data quality (read first)
- Slice = 49 rows. Views present for 44 (3 rows have `views=None`, no channel).
- Only 24 rows carry full metadata (upload_date, likes, comments, followers, description). The other 25 are flat records (title, views, dur, channel only). Like rate, comment rate, views/follower, recency and description stats therefore use n=9 to 24 and are indicative only.
- Many rows are noise from broad queries ("football comic animation", "#shorts"): WWE Kane (`Bqc_ogaWBcI`), an Audi ad (`8-YLOWKJMLI`), NFL (`1PpntAbPpgo`), FM26 cheat trainer (`1084VQSeG8M`), PUBG (`oG5jr6XGb5M`). Median views is 64, so the slice is dominated by tiny channels.
- Top 25% by views = 11 videos, threshold 23,532 views. Comparisons top (n=11) vs rest (n=33) are directional, not significant.

## 1. Distributions (all computed)
| Metric | n | p25 | median | p75 | p90 | max |
|---|---|---|---|---|---|---|
| Duration (s) | 49 | 16 | 31 | 43 | 60 | 61 (min 4) |
| Views | 44 | 7 | 64 | 23,532 | 581,873 | 3,326,583 |
| Like rate (% of views) | 15 | 1.47 | 2.53 | 13.64 | 20.0 | 22.5 |
| Comment rate (%) | 9 | 0.04 | 0.17 | 5.84 | 50.0 | 50.0 |
| Views / follower | 20 | 0.08 | 0.27 | 1.00 | 2.86 | 2.94 |
| Title length (words) | 49 | 6 | 8 | 11 | 13 | 16 |
| Age (days) | 24 | 138 | 220 | 980 | 1,918 | 3,972 |

Title style counts (of 49): ALL-CAPS-dominant 2; contains emoji 18 (37%); question 2; contains a digit 11 (22%); hashtag in title 27 (55%). Description empty: 30 of 49 (includes the 25 flat rows). Of 19 non-empty descriptions, hashtag count per description has max 15.

Like and comment rates on small videos are inflated (for example `oG5jr6XGb5M` 22.5% on 40 views). On videos above 20k views like rate is 0.34% to 2.53% and comment rate 0.014% to 0.17%:
- `MUoVHWZXfzA` 2.53% / 0.03%
- `QhS-7RiSPLI` 2.05% / 0.17%
- `QhJ4xioXkdU` 0.40% / 0.014%
- `WnyoJ8AD5qs` 0.34% / 0.042%

Reach was strongest relative to channel size for `QhS-7RiSPLI` (2.86x followers) and `WnyoJ8AD5qs` (1.56x).

## 2. Top 25% by views - hook formulas
| id | views | dur | Title |
|---|---|---|---|
| MUoVHWZXfzA | 3,326,583 | 46 | LIONEL MESSI REACTION: FIFA Ballon d'Or winner [SHORT] |
| 8-YLOWKJMLI | 2,597,334 | 31 | Thoughtful in every detail \| The Audi A2 e-tron x FC Bayern Munich (brand ad, not comparable) |
| jxDj4lRjje8 | 1,065,351 | 20 | Cristiano Ronaldo Siuuu At Ballon d'or 2014 |
| 4nhiomqTf-E | 1,040,947 | 36 | England song |
| QhJ4xioXkdU | 581,873 | 12 | Erling Haaland's First Ever FIFA World Cup Goal \| Iraq 1-4 Norway |
| Bqc_ogaWBcI | 410,617 | 24 | wwe kane does a hurricanrana (off-topic, name collision) |
| QhS-7RiSPLI | 219,577 | 52 | Messi is not short anymore (with emoji) |
| o6u5q2SqH9U | 199,749 | 57 | Haaland's Generational Meme Run (with emoji) |
| wEvpJCbvobM | 121,746 | 48 | Kylian Mbappe Funniest Off Pitch Moments \| Best Compilation |
| -WQC3gFD3r8 | 26,417 | 6 | Mbappe gets slap in head meme |
| WnyoJ8AD5qs | 23,532 | 60 | Leandro Paredes FAINTS During Post-Match Interview After Suffering in Extreme Heat! (siren emoji) |

Formulas seen:
1. **Star + iconic named moment + date/event**: "Cristiano Ronaldo Siuuu At Ballon d'or 2014", "Erling Haaland's First Ever FIFA World Cup Goal | Iraq 1-4 Norway". A "first ever" claim plus the scoreline is the only stat-in-title in the top group.
2. **Star + reaction/emotion word**: "LIONEL MESSI REACTION: ...", "FAINTS", "Funniest Off Pitch Moments".
3. **Meme/irony claim about the star**: "Messi is not short anymore", "Generational Meme Run", "slap in head meme". Short, one claim, a closing emoji (loss/skull/cry/laugh).
4. **Breaking alert**: siren emoji plus a CAPS verb plus a cause (`WnyoJ8AD5qs`, 4 days old at collection).

Top vs rest: hashtags in title 0% vs 73%; emoji 45% vs 36%; digit in title 27% vs 21%; median title 7 vs 9 words; median duration 36 s vs 23 s. Bottom titles are generic and hashtag-stuffed ("You Won't Believe This Football Moment! #football #shorts", `f6DPnVSFHpU`; "#football #shorts #cartoon", `gS3bABlfPls`). These have 60 views or fewer.

## 3. Edit/montage channels vs news/storytelling channels
Edit, meme and moment channels (N5 Football, Schtein, miko, Keyoz, Demomaster, asiyafootball) own most of the 100k+ non-official views. Their titles are short (6 to 8 words), carry one star name and one claim, and rely on clip footage.

News/transfer channels in the slice (Inside Spurs `TlTh3hlZJ4Y`, Top Football Moments `2lM2lNlKs4M`, Random Football News `2LPc_9nDQV0`, Sports City `_hQ-7qaSN5E`) have 9 to 154 views. Titles are long (9 to 15 words), carry a hashtag block, and name a club or transfer rather than a star-reaction. The one news short that broke out, `WnyoJ8AD5qs` (Panenka Shorts, 15.1k followers, 23.5k views in 4 days), is a visual-event story, not a transfer rumour.

GAP: 29 of 44 rows have no follower data, so channel size cannot be controlled. Official FIFA (36.1M followers) explains `MUoVHWZXfzA` and `QhJ4xioXkdU`.

Inference: the clipped star moment plus a one-line verdict or reaction beats written storytelling in this slice. Narrated stats/storytelling channels here have too few views to show a formula.

## 4. How stats and key facts appear
- Titles: digits appear in 11 of 49. Real uses are a scoreline ("Iraq 1-4 Norway"), a year ("2014"), "Top 5", "5 Incredible Secrets" (`l0XK0-HsEz0`, 68 views), and "Season 18" (a game). Digit titles are not over-represented in the top group (27% vs 21%).
- Descriptions: facts live as one factual sentence. Examples: official match line "Iraq 1-4 Norway | FIFA World Cup 2026 | 16 June 2026" (`QhJ4xioXkdU`); "Messi was sent off 47 seconds into his international debut" (`l0XK0-HsEz0`); the transfer fact "Bissouma attracting interest from Crystal Palace, OGC Nice, Marseille" (`TlTh3hlZJ4Y`).
- Stat-led Shorts (rankings like "football stats video", "Top 5 Fastest Players", FM stats) have 5 to 75 views. Stats rarely carry reach by themselves here; the star plus a surprising claim does.
- Implication for our videos: put the stat inside a named event ("first ever World Cup goal", scoreline, date) rather than as an abstract list.

## 5. Descriptions and CTA
- 30 of 49 have no description. Of 19 present: 8 contain a subscribe/like/link/follow/URL element (regex match), 11 do not.
- Patterns: (a) official: one sentence plus tournament line plus channel links (FIFA); (b) fan/meme: a one-line description plus 4 to 6 hashtags (`QhS-7RiSPLI`, `WnyoJ8AD5qs`); (c) compilation: bullet list with emoji plus "Subscribe for more football videos!" (`wEvpJCbvobM`); (d) engagement bait: "have you ever celebrated a goal like this?" plus like/comment ask (`HndisdoifdI`, 11 views); (e) membership link (`TlTh3hlZJ4Y`).
- CTAs do not correlate with reach in this slice. The top videos use either none or a standard channel link.

## 6. Players, topics and recency
Counts by star name in title (n=49): Mbappe 7, Messi 4, Ronaldo/Cristiano 3, Haaland 2, Kane 3 (one is a WWE namesake, `Bqc_ogaWBcI`; two are Harry Kane, `gJ9xcrCO2Bk`, `3PP2Co3tqcM`, which have no views), Yamal 1, De Bruyne 1, Musiala 0, Bellingham 0. Mbappe titles are numerous but small (median 9 views across 7 titles) except `wEvpJCbvobM` (121,746) and `-WQC3gFD3r8` (26,417). Messi and Haaland titles carry most of the star-driven reach: `MUoVHWZXfzA`, `QhS-7RiSPLI`, `QhJ4xioXkdU`, `o6u5q2SqH9U`. Yamal has only a 1-view title ("Lamine Yamal is different", `D9NLY2IFQWI`).

Recency: of the 24 dated rows, 12 are from 2026, 2 from 2025, 4 from 2024, 1 each from 2022 and 2016, 2 from 2021. The two newest relevant dated hits, `QhJ4xioXkdU` (17 June 2026, 12 s, 581,873 views) and `WnyoJ8AD5qs` (22 Nov 2026), show that a fresh news event produces the highest views per age day. Views depend on age: `MUoVHWZXfzA` (Jan 2016) has had about 10 years to accumulate. Views per follower and age-normalised views are not reliable here because follower data is missing for most rows.

## 7. Patterns for our 10 videos
1. Open with star name plus one concrete event noun ("First Ever World Cup Goal", "Ballon d'Or 2014"), not a generic claim.
2. Add a scoreline, date or "first ever" fact in the title. This is the one stat form seen in the top group.
3. Use one emoji at the end (siren for news; skull/cry/laugh for irony), never a hashtag block in the title.
4. Keep titles near 7 words; top-quartile median is 7 vs 9 in the rest.
5. Durations of 12 to 60 s all appear; top median is 36 s, rest 23 s.
6. Reaction/emotion words (REACTION, FAINTS, Funniest) help, but only with a real star in a real moment.
7. Meme-ironic one-liners work for Messi, Haaland, Mbappe ("not short anymore", "Generational Meme Run").
8. Fresh news hooks (siren plus CAPS verb plus cause) can outperform small-channel baselines within days.
9. Keep descriptions short: one factual line with the stat, 4 to 6 hashtags at most, one subscribe line.
10. Avoid generic "Football Facts/Moment!" and hashtag-only titles; all have 60 views or fewer here.
