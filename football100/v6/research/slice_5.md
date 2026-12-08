# Slice 5 of 6 — football Shorts (index % 6 == 5)

Source: `shorts_full.json` (293 rows). Slice = 48 rows; 5 have no `views` (dropped) -> **n = 44**. Reference date for age: 2026-11-26. All numbers computed with Python from the JSON; no videos downloaded.

## Data-quality warnings (read first)
- Tiny and heavily skewed sample: median views 61, p75 121,026, max 2,405,483. Means are meaningless; use medians and quote ids.
- `upload_date` missing on 28/44 rows, `channel_follower_count` on ~30/48, `like_count` on 35/48, `comment_count` often missing. Recency, like-rate, comment-rate and views/follower rest on 6-16 rows only. Treat as anecdotal.
- Views depend on age: the top video by age-known rows (Footy-Boots, 2011 upload) is simply old. Newest uploads (2026, n=7) have median 146 views; that reflects time-on-platform, not weak hooks.
- Search-query bias: `q` strings (e.g. "football comic animation", "mbappe #shorts") shaped the pool; 9 rows come from the comic-animation query.

## Distributions (n=44; min / p25 / median / p75 / max)
| Metric | Values |
|---|---|
| Duration (s) | 5 / 16 / 26 / 45 / 61 |
| Views | 0 / 9 / 61 / 121,026 / 2,405,483 |
| Like rate % (n~9) | 0.13 / 1.10 / 1.96 / 13.1 / 50.0 (small-count outliers) |
| Comment rate % | 0.016 / 0.037 / 0.15 / 1.20 / 12.5 |
| Views/follower | 0 / 0.67 / 2.6 / 34.4 / 73.8 (n~14) |
| Title words | 4 / 7 / 10 / 13 / 18 |
| Age (days, n=16) | 18 / 57 / 951 / 1541 / 5777 |
| Description length (chars) | 0 / 0 / 0 / 183 / 400 |

Title style: ALL-CAPS-dominant 2/44; emoji in 14/44 (32%); question titles 3/44; any digit 11/44; `#` in title 29/44; description has hashtags 7/44; description empty 30/44. Star name in title: 17/44 (Mbappe 7, Messi 3, Son 2, Haaland 2, Musiala, Ronaldo, Yamal, Lamine, Kane, Neymar, Mourinho 1 each).

Duration vs median views: <15s n=11 -> 28; 15-30s n=13 -> 166; 30-45s n=9 -> 23; 45-60s n=8 -> 10,516; >60s n=3 -> 39. No clean length effect; the 45-60s bucket is lifted by Sky Sports/World Rugby/Filmoments.

## Top 25% by views (11 rows, >=121,026 views)
| id | views | s | title |
|---|---|---|---|
| sCWC9dTbCVA | 2,405,483 | 31 | Minions & Monsters \| Kylian Mbappe Enters The Match |
| rBa0abQiJ80 | 2,011,818 | 41 | Haaland Ha ha ha in different Bit |
| 38MYBo-nnh8 | 1,102,208 | 42 | Dictator Mbappe starts Doomsday |
| 354ajiLZcEE | 489,168 | 7 | Kylian Mbappe Goal \| France 3-1 Senegal \| FIFA World Cup 2026 |
| ReIFIQMROVI | 485,620 | 22 | Messi Juggles adiZero Prime Football Boot |
| txolpWxs1J8 | 375,033 | 25 | COMPILATION - Messi & Lamine Yamal - I need you and I miss you |
| o5BNCejdbnE | 224,777 | 49 | Kane claps home supporters for potentially the last time?! |
| AHzOcxBu0Fk | 213,245 | 11 | Jamal Musiala HORRIFIC Injury \| Full Incident & Reaction \| [PSG vs BAYERN] 2025 |
| yUfxcvQCknM | 157,027 | 48 | England star loses shorts during tackle at U20s |
| Oj7d4fuRcck | 156,794 | 16 | Saddest Transfers In Football PT.2 |
| DiFh80eNYsM | 121,026 | 55 | What is stats for nerds on Youtube (off-topic, ignore) |

Top vs rest (medians): title words 9 vs 10; duration 31s vs 25s; hashtags in title 0% vs 88%; caps 0% vs 6%; emoji 18% vs 36%; digit in title 36% vs 21%; question 9% vs 6%.

## (1) Hook formulas of the top quartile
1. **[Star] + [persona/genre mashup]**: "Minions & Monsters | Kylian Mbappe Enters The Match" (sCWC9dTbCVA), "Dictator Mbappe starts Doomsday" (38MYBo-nnh8), "Haaland Ha ha ha in different Bit" (rBa0abQiJ80). Star name first, comic/parody framing, no hashtags. Three of the top 3 are animation/parody.
2. **[Star] + [concrete action verb in present tense]**: "Kane claps home supporters for potentially the last time?!" (o5BNCejdbnE), "Messi Juggles adiZero Prime Football Boot" (ReIFIQMROVI), "England star loses shorts during tackle" (yUfxcvQCknM).
3. **[Emotion marker] + [Star] + [event] + [match tag]**: "Jamal Musiala HORRIFIC Injury | Full Incident & Reaction | [PSG vs BAYERN] 2025" (AHzOcxBu0Fk) — caps word, pipe separators, match and year.
4. **Ranked/series emotion list**: "Saddest Transfers In Football PT.2" (Oj7d4fuRcck) — superlative + "PT.2".
5. **Official score line**: "Kylian Mbappe Goal | France 3-1 Senegal" (354ajiLZcEE, FIFA channel, 7s).
Common trait: top titles carry no `#shorts` tag (0/11) and are 4-15 words.

## (2) Cut-montage/edit channels vs news/storytelling
- Edit/scene-pack channels (Reverse_Ftbl, AdilEditz07, Yerrs Edits, RILZXEDITZ, KE Sports): titles are keyword strings ("4K free clips", "scenepack", "Built Different."), many hashtags, small audiences (medians 38-166 views; Reverse_Ftbl 23,039 with 42.6k followers). Only the song-compilation "Messi & Lamine Yamal - I need you and I miss you" (Silvershade, txolpWxs1J8, 375k) breaks out — emotional framing + two stars + music line.
- News/story/official (Sky Sports, FIFA, GoalBlitz, FTBLPAT): titles name a specific event and often a score or match; top-quartile outputs (489k, 225k, 213k, 157k).
- Story-titled small channels ("Was This the CRAZIEST Tackle...", "Football NEWS || Henderson out...") have 3-39 views: story wording alone does not help without an established audience or a real event.
- Takeaway: edits win on mood/music; news wins on a named event. Neither wins on hashtags.

## (3) How stats/key facts appear
- Only 2/44 titles carry a count+unit pattern (goals/years/%): both are clip-pack titles, not news. Digit in title in 11/44 (25%), median views 166 vs 46 without — weak and confounded.
- Facts that do appear are **score lines and tags in titles**: "France 3-1 Senegal", "[PSG vs BAYERN] 2025", "FIFA World Cup 2026". Descriptions rarely repeat stats (30/44 empty).
- "Facts" channels (QuizFunFacts, Wondersphere, Anyexo "Ultimate Career Stats") get 664 / 16 / 10 views. Generic "facts you didn't know" is a weak formula in this slice.
- Implication for our videos: put the stat on screen and in the voice-over; in the title use one concrete number or score line instead of "facts".

## (4) Description and CTA patterns
- 30/44 empty. Where present: hashtag blocks (7), channel/link plugs (footy-boots.com), template leftovers ("[Match Name]" in AHzOcxBu0Fk), copyright disclaimers (Reverse_Ftbl), "Subscribe Follow Like and Share" (n=3 mention "subscribe"). Only 4 mention "comment", 0 contain explicit question prompts or links to a next video.
- No top-quartile video uses a CTA in its description. Opportunity: a one-line description with a question prompt and a "next" pointer is unusual here.

## (5) Players/topics and recency
- Mbappe dominates (7 title hits + 5 "mbappe #shorts" queries), then Messi (3), Haaland (2), Son (2). Yamal, Kane, Musiala, Ronaldo, Neymar appear once each. Topics: Mbappe parody/animation, Messi+Yamal emotional compilation, injury/transfer sadness, Kane farewell news.
- Recency: ages known for 16 rows (18-5777 days). 2026 uploads (n=7) median 146 views; 2025 (n=1) 213,245; 2022 (n=2) 60,532; 2011 (n=1) 485,620. Views accumulate with time, so the 2026 figures are not evidence of declining demand. For news-type hits, the date tag in the title ("2025", "World Cup 2026") is itself a recency signal.
- Comic/animation: of 9 "football comic animation" rows, 3 of the top 3 overall are parody/animation about Mbappe/Haaland, but kids-cartoon rows (VarGPT, Wmotions, StoryTimeKidTV, dream_in2) have 5-46 views. Star-led parody works; generic cartoon football does not.

## Patterns (10)
1. Star name first in the title; parody/persona twist after it (Mbappe/Haaland animation hits at 1.1-2.4M).
2. Top titles are 4-15 words, zero `#shorts`, almost no caps (HORRIFIC is the exception).
3. Present-tense action verb + named star beats abstract "facts" titles (Kane claps, Messi juggles).
4. Score line or match tag in title is the dominant "stat signal" (France 3-1 Senegal, [PSG vs BAYERN] 2025).
5. Emotional superlative + series marker ("Saddest Transfers PT.2") reaches 157k.
6. Two-star emotional compilation with song-line title (Messi & Yamal) reaches 375k; plain scene-pack titles stay under 25k.
7. Generic "facts you didn't know" and kids-cartoon football titles get under 700 views.
8. Duration shows no strong effect: hits range 7-55s; 15-30s is the commonest length (median 26s).
9. 68% of descriptions are empty; no top video uses a CTA — a short question + next-video pointer is whitespace.
10. Views are age-driven and the sample is tiny (n=44, dates missing on 64%): use as direction only, validate on the other 5 slices.

## 5 top example ids
- sCWC9dTbCVA — Minions & Monsters | Kylian Mbappe Enters The Match
- rBa0abQiJ80 — Haaland Ha ha ha in different Bit
- 38MYBo-nnh8 — Dictator Mbappe starts Doomsday
- txolpWxs1J8 — COMPILATION - Messi & Lamine Yamal - I need you and I miss you
- o5BNCejdbnE — Kane claps home supporters for potentially the last time?!
