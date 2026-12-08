# Slice 1 of 6: YouTube Shorts analysis (index % 6 == 1)

Source: `shorts_full.json` (293 items). Slice = 49 items. Computed with Python from the JSON; no videos downloaded. Reference date for age: 2026-11-26.

## Data limits (read first)
- Only 22 of 49 items have enriched fields (upload_date, likes, comments, followers, description, tags). 27 have none; 5 have `views = None`.
- Rates need views, likes and followers: 13 items have like/comment rates, 18 have views/follower. Only 6 of these have >=1000 views, so rate statistics are weak.
- No title in this slice contains a question mark (0/49). Question-vs-statement cannot be compared.
- Views depend on age. Upload date is known for 22 items only, so a recency-adjusted ranking is not possible for most items. The data is a search sample (queries such as "messi", "mbappe #shorts"), not a random sample of channels.

## 1. Distributions (n=49 unless noted)
| metric | min | p25 | median | p75 | p90 | max |
|---|---|---|---|---|---|---|
| duration, s | 6 | 15 | 21 | 38 | 57 | 61 |
| views (n=44) | 1 | 19 | 168 | 34,513 | 521,041 | 13,698,784 |
| title length, words | 1 | 6 | 10 | 11 | 13 | 16 |
| views/follower (n=18) | 0.0006 | 0.017 | 0.107 | 2.0 | 3.6 | 919 |
| age, days (n=22) | 4 | 121 | 663 | 1502 | 2095 | 6327 |

- Duration buckets: <=15 s: 14; 16-30 s: 18; 31-45 s: 6; 46-60 s: 9; >60 s: 2.
- Like rate, n=13: median 0.52%; the 6 items with >=1000 views: median 0.47%. Comment rate for the same 6: median 0.032%. Values above 1% in the tiny-view items (2-33 views) are noise.
- Views are extremely concentrated: the top 11 items hold 20.57M of 20.65M total views (99.6%). One item (AlnHNi0hdO0, 13.7M) is 66%.
- Title style: ALLCAPS 1; Title Case 22; sentence/mixed 26. Emoji in title: 9 (18%). Numbers in title: 10 (20%). Hashtags in title: 26 (53%); `#shorts` in title: 25. Pipe separator `|` in title: 14 (29%). Star name in title: 26 (53%). Questions: 0.
- Description (22 enriched items): 8 have hashtags; 7 have a URL; 12 match a CTA-word regex (subscribe/follow/like/comment/link/channel); 30 of 49 items have no description at all (mostly missing data, not proven empty).
- Years (22 dated): 2026: 10; 2025: 2; 2024: 2; 2023: 1; 2022: 3; 2021: 2; 2016: 1; 2009: 1.

## 2. Top 25% by views (11 of 44 with views; threshold 97,308 views)
| id | views | dur | channel | title |
|---|---|---|---|---|
| AlnHNi0hdO0 | 13,698,784 | 27 | Kivo YouTube | Ankara Messi Kara Messi |
| 8Fv5_LWQgfc | 3,225,822 | 49 | Major League Soccer | Messi MAGICAL FREE KICK GOLAZO! |
| 6m-Rg_qk6aw | 932,610 | 58 | England | England Women's team do Kolo/Yaya Toure chant \| Inside Access |
| BFxQfamAIUY | 760,281 | 10 | FIFA | Cristiano Ronaldo Scores Again ! \| Portugal 5-0 Uzbekistan |
| vKFUe3F-gfs | 521,041 | 46 | TNT Sports Football | Paul Pogba gatecrashes Juan Mata's post-match interview \| Juventus 1-2 Manchester United |
| SoQCKUDfpvo | 428,447 | 15 | FIFA | Kylian Mbappe Goal \| France 3-0 Sweden \| FIFA World Cup 2026 |
| pBICvXKksIY | 311,675 | 20 | ESPN FC | Erling Haaland scores ridiculous volley in Norway training \| #Shorts \| ESPN FC |
| f1tG0GVt7wI | 204,923 | 25 | skyaz | Mbappe Edit - World Cup 2022 - DEMONS IN MY SOUL - 4K [EDIT] |
| iACvWGjLYrw | 195,496 | 38 | Video 4Football | Lamine Yamal Celebrates World Cup Win With Girlfriend & Little Brother |
| wJZ9_KMHUJ4 | 193,886 | 54 | UEFA | Jamal Musiala \| EURO 2024 Goals & Assists |
| MVzVGhlocOI | 97,308 | 37 | NHL | Brandon Saad's spin-o-rama pass sets up to Patrick Kane (ice hockey, not football) |

Formulas observed (FACT from titles; the sample is small, so INTERPRETATION is flagged):
- **Star name + event verb + scoreline/competition tag** (5 of 11): "Player Goal | France 3-0 Sweden | FIFA World Cup 2026" (SoQCKUDfpvo), "Cristiano Ronaldo Scores Again ! | Portugal 5-0 Uzbekistan" (BFxQfamAIUY). Facts are stated as score and event, not as a question.
- **Superlative/emotion adjective + star + moment**: "Messi MAGICAL FREE KICK GOLAZO!" (8Fv5_LWQgfc, only ALLCAPS-word emphasis in the top group); "Erling Haaland scores ridiculous volley in Norway training" (pBICvXKksIY).
- **Surprise/odd-social-moment** with named stars: "Paul Pogba gatecrashes Juan Mata's post-match interview" (vKFUe3F-gfs); "Women's team do Kolo/Yaya Toure chant" (6m-Rg_qk6aw). Behind-the-scenes angle ("Inside Access", "in training").
- **Compilation label**: "Jamal Musiala | EURO 2024 Goals & Assists" (wJZ9_KMHUJ4); "Mbappe Edit - World Cup 2022 - DEMONS IN MY SOUL - 4K [EDIT]" (f1tG0GVt7wI), which signals song and quality in the title.
- **Meme/curiosity**: "Ankara Messi Kara Messi" (AlnHNi0hdO0), a joke about a lookalike. It is the single largest item and also dated 2021, so age helps it.
- Top-quartile vs rest (medians): duration 37 s vs 20 s; numbers in title 45% vs 12%; star name 82% vs 33%; hashtags in title 9% vs 67%; title words 10 vs 9. INTERPRETATION: hashtag-stuffed titles mark low-view amateur uploads; top titles use clean names plus scores, not hashtags.
- NOTE: median channel followers differ hugely (top 21.7M vs rest 466), so reach follows channel size more than title formula.

## 3. Cut-montage/edit channels vs news/storytelling/official channels
Channel type by manual reading of channel names and titles (INTERPRETATION).
- **Official / broadcaster (FIFA, UEFA, MLS, ESPN FC, TNT Sports, NHL)**: 8 of the 11 top items. Titles are clean, factual, with the score and tournament. Channel followers 7M-36M. Descriptions (FIFA, UEFA) are one factual sentence, e.g. "Watch Cristiano Ronaldo's goal for Portugal in their 5-0 win over Uzbekistan in the group stage match at the 2026 FIFA World Cup." (BFxQfamAIUY); UEFA adds a question CTA, "What was your favourite moment?" (wJZ9_KMHUJ4).
- **Edit / clip channels (skyaz, Football news, Official_KingXEdits, TOP_EDITS365, Footballs Edits, Pixel_levi5., MRpomar, "Kane 4K Topaz Upscaled Clips")**: only 1 of 11 in the top quartile (f1tG0GVt7wI). They put hashtags in the title (`#shorts #football #messi #ronaldo...`), use emoji strings ("Bellingham Goal Today" + fire/skull/shock emoji), and often name only the star or just one word ("MBAPPE#shorts", 23 views; "Ronaldo #shorts #foryou...", 360 views). Median views of this group are in the tens.
- **Storytelling / news-style small channels (Daily Sport Pills, GoalRush TV, Hustle Highlights, Sports Oasis, ScoreKick)**: "VICTOR OSIMHEN The Untold Story of a GOAL MACHINE! #shorts #football" (ZrksqvDT-pk) has 4,977 views, the best of this type; others use broad "Latest/Daily ... news" titles and get under 100 views. Titles with a named star and a story promise ("Untold Story") do better than generic "Sports updates" titles. GoalRush TV describes itself as "cinematic football storytelling" (z5hkCGFSLQk, 110 views).
- Difference in one line: official channels earn views from the footage and brand; small edit channels use tag-spam titles; small news/story channels have generic titles. None of the small channels in this slice has more than 12,564 views. The three non-football items in the sample (NHL, college football, Free Fire/Roblox-style) show search noise.

## 4. How stats and key facts appear in titles and descriptions
- Scoreline in title: 3 of 11 top items (BFxQfamAIUY "Portugal 5-0 Uzbekistan", SoQCKUDfpvo "France 3-0 Sweden", vKFUe3F-gfs "Juventus 1-2 Manchester United"). All three are FIFA/TNT items with the score after a pipe.
- Competition/year tags: "FIFA World Cup 2026", "EURO 2024", "World Cup 2022" appear in 4 of 11.
- Stat-type words: "Goals & Assists" (wJZ9_KMHUJ4); "Season Stats, Standings & Squad Analysis" (SVh974rC5wE, 1 view) - generic stat promise without a number.
- Hard player stats (xG, goal count, age, fees) in titles: none in this slice (FACT from the 49 titles). Digits in titles are mostly scores, years, "4K", "Football Skills 54", or "2026/27".
- Descriptions: official channels give one factual sentence about the player, the score and the stage (FIFA); they add hashtags (`#FIFA...`). Small channels copy hashtags or keyword lists ("Leny Yoro / Leny Yoro red card / Leny Yoro straight red", nrJDEg--XC0).

## 5. Description and CTA patterns (22 enriched items)
- Question CTA: UEFA "What was your favourite moment?" (wJZ9_KMHUJ4); "Hope you guys enjoy!" plus contact links (02bbuZGfJ6s, an edit with 179,254 likes and 5,000 comments from a 14-second Messi-English joke clip, views missing).
- Subscribe/follow CTA: local-news "Subscribe to Local 5 on YouTube" (Ks7doNvcrtE); `#subscribe #like` tag blocks in edit channels (ltmMJC0UxNo, 1yEvKSuAfHI).
- Emotional-bond copy: "Some bonds in football go beyond words... A legend. A rising star. One beautiful game." (aDVAW5Dgm4Q, Messi + Lamine Yamal, 1,635 likes, 63 comments, views missing). Quote of a player in the title: "Lionel Messi vs Lamine Yamal- I need you and I miss you..".
- Highest comment rates come from small items: 02bbuZGfJ6s has 5,000 comments on 179,254 likes; AlnHNi0hdO0 has 5,800 comments (0.042% of views). INTERPRETATION: Messi-themed humor and rivalry drive comments; generic CTAs do not.
- Hashtags: 26 of 49 have hashtags in the title; none of the top-quartile items except pBICvXKksIY (`#Shorts | ESPN FC`) use them as the main hook.

## 6. Players/topics, recency
- Star names in titles (counts): Messi 6, Mbappe 6, Ronaldo 4, Kane 3 (one is NHL's Patrick Kane), Yamal 2, Bellingham 2, Musiala 1, Haaland 1, Pogba 1, Neymar 1, Benzema 1, Osimhen 1, Owen 1, Yoro 1. 26 of 49 titles carry a star name.
- Messi and Mbappe dominate by count; Messi has the biggest single hits (AlnHNi0hdO0, 8Fv5_LWQgfc, 02bbuZGfJ6s). Haaland, Yamal, Musiala appear once or twice with 190k-310k views each for official/large channels.
- Topic types in the top 11: goals (5), humor/behind the scenes (3), compilations/edits (2), off-sport (1). Nothing in the top group is a stat explainer or a long-story piece.
- Recency: 10 dated items are from 2026; the strongest are FIFA World Cup 2026 clips posted 2026-06-23 and 2026-07-01 (760k and 428k views in about 5 months; age-adjusted about 4,900 and 2,900 views/day). The 13.7M-view Messi item is from 2021 (5.7 years old; about 6,500 views/day over 2,100 days) - high total partly from age. Items from Nov 2026 (4-16 days old) have 2-12,564 views; one (nrJDEg--XC0, Leny Yoro red card vs Liverpool, 12,564 views in 4 days) shows breaking-news speed from a 3,520-subscriber channel. FACT for these three; the sample is too small for a general rule.
- Age caveat: views/day was computed for 19 items with dates; a total-view ranking favors old uploads.

## 7. Patterns
1. Top performers are almost all official/broadcaster channels (8 of 11) with 7M-36M followers; channel size explains most of the view spread.
2. Top titles use "Star + event verb + score/competition" with a pipe separator; scoreline and tournament tags carry the key fact.
3. Emotional/superlative words appear in the top titles ("MAGICAL", "ridiculous", "gatecrashes"); ALLCAPS is rare (1 of 49).
4. No title uses a question mark; a hook as a question is untested in this slice.
5. Hashtag-heavy titles belong to low-view amateur uploads; the top group avoids them.
6. Median duration of top items is 37 s vs 20 s for the rest; 16-30 s is the most common bucket overall (18 of 49).
7. No hard stats (xG, goal totals, fees) in any title; digits are scores/years. A title with a verifiable number is an open gap versus this sample.
8. CTAs are weak: official channels end with a question ("What was your favourite moment?"); small edit channels use generic subscribe/hashtag blocks.
9. Messi and Mbappe lead by title count; Messi has the largest hits, often humor or rivalry framing (Messi vs Yamal, Messi vs Kane).
10. Recency matters: 2026 World Cup clips and a Nov 2026 breaking-news item (Yoro red card) show fast uptake; the largest item is a 2021 meme, so totals are age-biased.

## Top 5 example ids
1. AlnHNi0hdO0 - Ankara Messi Kara Messi
2. 8Fv5_LWQgfc - Messi MAGICAL FREE KICK GOLAZO!
3. BFxQfamAIUY - Cristiano Ronaldo Scores Again ! | Portugal 5-0 Uzbekistan
4. vKFUe3F-gfs - Paul Pogba gatecrashes Juan Mata's post-match interview | Juventus 1-2 Manchester United
5. SoQCKUDfpvo - Kylian Mbappe Goal | France 3-0 Sweden | FIFA World Cup 2026
