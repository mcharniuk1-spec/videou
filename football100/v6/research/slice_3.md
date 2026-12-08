# Slice 3 of 6 - football Shorts (index % 6 == 3)

Source: `shorts_full.json` (293 items). Slice 3 = 49 items. Numbers below are computed with Python from that JSON. No video files were downloaded. Run date 2026-11-26 (used for age).

## Data-quality warning (read first)
- Only 22 of 49 items have full metadata (upload_date, likes, comments, followers, description). The other 27 have only id, title, views, dur, channel, query.
- 5 items have no views (nWYNWzkjvV4, rGVVo8kBK68, zYrsv4IQy0o, dy6Fn1RcH5M, ZfZ0tS43L24). View stats use n=44.
- Like rate n=13, comment rate n=9, views/follower n=18, age n=22. Treat all rate and recency findings as directional, not statistical proof.
- The top-25% cut is only 11 videos (views >= 83,571). Views depend on age: a video from 2026-10 and one from 2022 are not comparable without age.
- Several top items are not "football-player content" in the editorial sense: Minions & Monsters (animated film promo), Qatar Airways (brand anthem ad), Data Town (meme compilation). Treat them as reach outliers.

## Distributions
| Metric | n | min | p25 | median | p75 | max |
|---|---|---|---|---|---|---|
| Duration (s) | 49 | 8 | 19 | 31 | 47 | 62 |
| Views | 44 | 0 | 8 | 77 | 83,571 | 3,831,307 |
| Like rate (likes/views, %) | 13 | 0.66 | 2.02 | 6.59 | 9.76 | 31.25 |
| Comment rate (%) | 9 | 0.07 | 0.13 | 0.33 | 1.06 | 8.33 |
| Views / follower | 18 | 0.002 | 0.03 | 0.14 | 0.49 | 17.95 |
| Title length (words) | 49 | 1 | 6 | 8 | 11 | 15 |
| Age (days) | 22 | 2 | 135 | 471 | 1,467 | 2,232 |

- Views are extremely skewed (median 77 vs mean ~302k). A handful of items hold nearly all reach.
- Duration buckets: <=15s 8, 16-30s 15, 31-45s 12, 46-60s 11, >60s 3. Median duration of top quartile = 50s; the rest = 30s. Top-quartile videos run longer, but 2 of 11 are 8-16s (FIFA goal clip 8s, FTBLPAT 16s).
- Like rate is noisy: tiny-view videos show 12-31% (few views, some own-network likes). Large videos: Kane meme 2.02%, FIFA Mbappe goal 0.66%, Haaland edit 6.59%. Comment rate for the three big items with data: 0.125%, 0.072%, 0.391%.
- Views/follower: Schtein Kane meme 1.85 (590,985 views on 320k followers) is the standout. FIFA clip 0.008 (36.1M followers). FootyXboy facts 17.9 is an outlier (3,966 views, 221 followers).

## Title features (n=49)
| Feature | Count | Share |
|---|---|---|
| Contains emoji | 14 | 28.6% |
| Contains a digit | 14 | 28.6% |
| Hashtag in title | 28 | 57.1% (26 of them "#shorts") |
| Pipe "\|" structure | 10 | 20.4% |
| Question mark | 1 | 2.0% |
| Mostly ALL-CAPS (>70% upper letters) | 1 | 2.0% (KYLIAN MBAPPE NINJA, 4ulrA0fVnRI) |
| Star name in title (Mbappe, Ronaldo, Haaland, Kane, Messi, Yamal/Lamine, Musiala) | 22 | 44.9% |
| Statement (no "?") | 48 | 98% |

- Title case or sentence case dominates; caps-lock is rare. Titles are statements, not questions.
- Hashtag-in-title is a marker of the small channels: in the top quartile only 1 of 11 titles has hashtags (Data Town); in the other 33 items, 26 do. Large channels keep titles clean.
- Digits in the title: top quartile 5/11 (mostly scores or series numbers: "Paraguay 0-1 France", "England 0-0 Ghana", "PT.3", "#6", "2019/2026"), rest 8/33.
- Star counts: Mbappe 8, Haaland 4, Ronaldo 4, Kane 3, Yamal/Lamine 3 (via regex, incl. 1 "Lamine starboy"), Messi 2, Musiala 1. Median views by star (small n): Kane 590,985 (n=1), Messi 667,054 (n=2), Haaland 177,271 (n=3), Yamal 90,314 (n=2), Ronaldo 136.5 (n=4), Mbappe 84 (n=7), Musiala 5 (n=1). A star name alone does not carry reach; channel size and format do (7 Mbappe videos, median 84 views).

## Finding 1 - Hook formulas of the top 25% by views (11 items, views >= 83,571)
| id | views | dur | title |
|---|---|---|---|
| eN11Sbg6Lsw | 3,831,307 | 31 | Minions & Monsters \| Kylian Mbappe Enters The Match (Illumination) |
| VAv8aSkst7w | 3,686,340 | 56 | Ronaldo siuu Funny faces #6 ... (Data Town) |
| u7ietpYfW_I | 2,122,655 | 50 | When you hear this anthem do you get excited too? (Qatar Airways) |
| Q4PQEETKzqI | 1,334,102 | 55 | Lionel Messi \| FIFA PUSKAS AWARD 2019 FINALIST (FIFA) |
| 79R9uYQptTs | 590,985 | 58 | Harry Kane Won The 2026 Ballon D'or (emoji) (Schtein) |
| 6jYir1qOoho | 541,381 | 31 | England player loses shorts (Gary Cox) |
| v4ZWIfuS6tk | 383,095 | 50 | Haaland Actually Cut Off His Hair (emoji) (Schtein) |
| ffLy8YsNOhw | 285,557 | 8 | Kylian Mbappe Goal \| Paraguay 0-1 France \| FIFA World Cup 2026 (FIFA) |
| 6qjXBD9Dg6s | 180,627 | 62 | Yamal & Raphinha have located Mbappe as the Vinicius Junior cloning conspiracy gets DARKER (NE Scaling Ai) |
| UTwEinFQ6b4 | 177,271 | 43 | Erling Haaland Edit (Norway flag) (sanchezae) |
| DWn2WuZeMSA | 83,571 | 16 | Saddest Transfers In Football PT.3 (FTBLPAT) |

Formulas seen (observed, small n):
1. **"[Star] + surprising completed event" (past tense, claim as headline):** "Harry Kane Won The 2026 Ballon D'or" (79R9uYQptTs), "Haaland Actually Cut Off His Hair" (v4ZWIfuS6tk). Both Schtein, both end with the same crying+pray emoji pair. Both are satire/meme (description of 79R9uYQptTs says "football meme and satire"). Lesson: a short, factual-sounding event headline drives clicks; but do not copy fake news, label real facts.
2. **"[Player] [Event] | [Score] | [Tournament]" (official data headline):** "Kylian Mbappe Goal | Paraguay 0-1 France | FIFA World Cup 2026" (ffLy8YsNOhw). The score is the stats signal. Works with huge channel (36.1M subs), 8 s clip.
3. **Curiosity or social-proof question to the viewer:** "When you hear this anthem do you get excited too?" (u7ietpYfW_I). The only question-mark title among the top 11.
4. **Ranking/series with a number:** "Saddest Transfers In Football PT.3" (DWn2WuZeMSA). Emotional adjective plus list plus series number.
5. **Narrative/conspiracy hook with rising tension:** "...cloning conspiracy gets DARKER" (6qjXBD9Dg6s) - longest title in the top group (15 words), serialized storytelling.
6. **Short physical event, no hashtags:** "England player loses shorts" (6jYir1qOoho): 4 words, concrete visual.
7. **Format label:** "[Star] Edit [flag]" (UTwEinFQ6b4): minimal, relies on the edit itself and channel audience.

Median title in top quartile = 8 words; 3/11 have an emoji; 5/11 have a digit; 1/11 hashtags.

## Finding 2 - Cut-montage/edit channels vs news/storytelling channels
Classification by channel/title (manual, small n):
- **Edit/montage/cartoon:** sanchezae, Not_Ha7eeb, SasakiMA, Endrickplayzz, Football R9, Data Town, ARP, GoalVerse, ab, Fatakda Studios, Toonello, Ali M Hany, ORAZxMYRAT, Mr Nose, Rafael Auz. Mostly <1,000 views. The one big edit is sanchezae (177,271 views, 420k followers, 43 s, views/follower 0.42, like rate 6.59%, comment rate 0.39%). Edit channels show the highest like rates (6-12%) and, for sanchezae, the best comment rate in the slice, but their descriptions are sub-begging ("Subscribe so i can hit my goal", VxKEeJahokc), app/template credits or paid project files (Payhip/Boosty, UTwEinFQ6b4).
- **News/storytelling/analysis:** FIFA, DangerousAI, Matchdaycore, Tactical Buddy FC, ULTIMATE FOOTBALL LAB, Arsenal Daily Transfer News, FTBLPAT, Schtein, NE Scaling Ai. Only the big or format-driven ones reach scale (FIFA 285k, Schtein 591k and 383k, NE Scaling Ai 181k, FTBLPAT 84k). Small analysis channels get 5 to 307 views (OK0ySpQ4peo 70 views; MZEje7TnH1Y 5; NfgeUxhm2oQ 307; 4EPK5CrSkTk 9).
- **Separator:** edit channels sell "the visual", titles are short labels (2-5 words plus hashtags), long duration is not needed (median 20 s for the small ones). Story/news channels sell "the claim": titles contain a full predicate (Won, Cut Off, loses, Shocked) and run longer (top quartile median 50 s). In this slice no small tactics channel beats the meme-news format of Schtein, which suggests personality/event hook beats tactics at low subscriber counts.
- Gap: with 44 usable views points we cannot test statistical significance.

## Finding 3 - How stats/key facts are signalled
- **Score in title:** "Paraguay 0-1 France", "England 0-0 Ghana", "England 2-1 Congo DR" (FIFA). Title pattern `Player Event | Team A score Team B | Competition + year + (TM)`.
- **Year/anchor in title:** "2026 Ballon D'or", "FIFA PUSKAS AWARD 2019", "World Cup 2026" - date grounds the claim.
- **Series/count numbers:** "PT.3", "#6", "7 cror", "6th July 2022" - numbers signal a series or date, not performance stats.
- **Player stats (goals, xG, trophies) almost never appear in titles** in this slice. Digits appear in 14/49 titles and are scores, years or series numbers. This is a gap competitors leave open: a title with one hard number plus a name (e.g. goals, minutes, fee) is rare.
- **Description:** FIFA descriptions restate the fact in a sentence ("Kylian Mbappe's penalty for France in their 1-0 win against Paraguay in the Round of 16 match") plus date and hashtags. Tactical Buddy FC: question-style rationale ("Why did Norway beat Brazil? It wasn't luck - it was tactics."). Arsenal Daily: "latest on the likes of Bellerin, Tielemans". Stats claims inside the on-screen video cannot be judged from this JSON.

## Finding 4 - Description and CTA patterns (n=22 with description fields; 32 of 49 items have no description at all)
- 9 of 49 items have hashtags in the description; ~28 have hashtags in the title instead (title-stuffing).
- Common patterns: (a) hashtag list only (FootyXboy: 71 chars; Liw4UGPqogk); (b) subscribe/like begging (UTwEinFQ6b4 "Subscribe for more edit's! Like and share..."; VxKEeJahokc milestone checklist); (c) monetisation links (Payhip, Boosty, TikTok handle); (d) channel pitch (Matchdaycore: "fast football Shorts, bold hot takes, untold stories..."); (e) disclaimer/satire label (79R9uYQptTs "made for entertainment and satirical purposes only"); (f) official follow-the-channels line (FIFA); (g) SEO keyword dump with many "Haaland ... Animation" variants (oIbaF-3nkaM).
- No item uses a curiosity question to a next video or a specific "watch part 2" CTA in the description. The strongest descriptions (FIFA, Tactical Buddy) restate the fact and context; they do not push a hard CTA. This leaves the "end with provocation + invite" structure from the brief unoccupied by competitors in this slice (INTERPRETATION).
- Median description length is 0 chars because 32 items are empty; of 17 non-empty, many are capped near 400 chars (field truncated in the data).

## Finding 5 - Players/topics and recency
- Search-query mix (slice): 'football comic animation' 6, 'mbappe #shorts' 4, 'football moments #shorts' 4, 'harry kane' 3, 'football documentary' 3, 'player edit stats' 3, plus single queries for ballon d'or, haaland, messi, yamal, ronaldo, transfer news.
- Players in titles: Mbappe 8, Haaland 4, Ronaldo 4, Kane 3, Yamal/Lamine 3, Messi 2, Musiala 1 (22 of 49 titles name a star). Not one of the requested hype names dominates by views except Kane (Ballon d'Or meme) and Haaland (edit, Schtein hair meme); most Mbappe/Ronaldo items are tiny.
- **Recency (age n=22):** 11 videos are under one year old, the rest 1-6 years. The three big items that have dates are all from 2026 (Kane meme 31 days old, 590,985 views, ~19,064 views/day; Mbappe World Cup clip 144 days; Haaland edit 128 days). Strongest signal: topical, current-event hooks (Ballon d'Or 2026, World Cup 2026) pair with big reach. Old videos (2020-2023) in the slice have under 4,000 views.
- Caveat: Q4PQEETKzqI (Messi Puskas 2019, 1.33M) and 5 other top items have no upload date, so age cannot be computed. Absolute view counts rise with age and with channel size; do not compare raw views across channels or ages.
- Musiala, Yamal and Messi are under-represented in this slice with strong results only for the FIFA Messi item.

## Summary patterns (10)
1. Reach is a power law: median 77 views, top 25% start at 83,571; 3 items exceed 2M (non-editorial: promo, meme compilation, brand).
2. Best editorial hook is a short completed-event headline about a star (Kane Won the 2026 Ballon D'or; Haaland Cut Off His Hair), 6-8 words, one emoji pair.
3. Official channels use `Player Event | Score | Competition Year`; the score is the only stat in titles.
4. Hard player stats (goals, fees, minutes) are almost absent from titles; digits are scores, years, series numbers.
5. Large channels keep titles clean; small channels stuff `#shorts` and tags in the title (26 of 33 non-top items).
6. Top-quartile videos are longer (median 50s vs 30s) but 8-16s goal/list clips can also win.
7. Edit channels: highest like rates (6-12%), thin text, sub-begging descriptions; story/news only scale with a strong event or series format.
8. Tactics explainers from small channels (<1k subs) get under 100 views; personality/event beats analysis at low reach.
9. Recency matters: all dated big items are 2026 events; old items rarely exceed 4k views.
10. Descriptions are mostly empty or hashtag/begging; no competitor uses a hard "next video" provocation CTA, an open slot for our end-of-video hook.

## Top 5 example ids
1. 79R9uYQptTs - Harry Kane Won The 2026 Ballon D'or (emoji) - 590,985 views, 58 s, 31 days old
2. v4ZWIfuS6tk - Haaland Actually Cut Off His Hair (emoji) - 383,095 views, 50 s
3. ffLy8YsNOhw - Kylian Mbappe Goal | Paraguay 0-1 France | FIFA World Cup 2026 - 285,557 views, 8 s
4. 6qjXBD9Dg6s - Yamal & Raphinha have located Mbappe as the Vinicius Junior cloning conspiracy gets DARKER (emoji) - 180,627 views, 62 s
5. UTwEinFQ6b4 - Erling Haaland Edit (Norway flag) - 177,271 views, 43 s, 420k followers
