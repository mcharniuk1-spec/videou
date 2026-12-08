# Slice 0 of 6: football Shorts (index % 6 == 0, n = 49)

Source: `shorts_full.json` (293 items), items 0, 6, 12 ... 288. All numbers computed with Python from the JSON. No video downloaded. Reference date for age: 2026-11-26.

## Data-quality caveats (read first)
- Only **24 of 49** items have full metadata (upload_date, likes, comments, followers, description, tags). The other 25 have only id/title/views/dur/channel. Like rate, comment rate, age and description stats use n = 24 or fewer. Like rate exists for 14, comment rate for 7 (the rest have null counts).
- Views are extremely skewed: median 27, p75 40,916, max 14,544,632. The top 5 items hold 99.9% of all views. 18/49 have <= 1,000 views and 15/49 <= 100. Many of those are low-quality or spam-like uploads, so the "rest" group is mostly noise.
- Views depend on age and distribution. Age (24 items): median 432 days, min 55, max 1,913. Median views by age bucket: 0-180 d = 41.5 (n=10), 180-365 d = 119 (n=1), 365-730 d = 9,022 (n=4), 730+ d = 20 (n=9). Old uploads do not reliably have more views. Reach is set by channel size and by one-off viral hits, not by age.
- Views/follower exists for only 22 items (median 0.15, p75 1.71, max 439). The 439x value is ImaginaryFootball "Baby Haaland" (14.5M views on 33.1k followers): a viral outlier from an animation/AI-style channel. Treat it as an outlier.
- "Kane" in the title can be the wrestler (WWE, k9z4KKZnwtI), not Harry Kane. Some items are not football (ESPN Deion Sanders = US college football; wrestling-game stats video hjF8-KFzJ2g). Search-query noise is real.
- Likes/comments are ratios of tiny counts for low-view videos (like rate up to 34% on 38 views), so like-rate "winners" are artefacts.

## 1. Distributions (n = 49 unless noted)
| Metric | min | p25 | median | p75 | max |
|---|---|---|---|---|---|
| Duration (s) | 8 | 14 | 36 | 57 | 62 |
| Views | 0 | 2 | 27 | 40,916 | 14,544,632 |
| Like rate % (n=14) | 0.28 | 0.46 | 1.11 | 5.00 | 34.21 |
| Comment rate % (n=7) | 0.01 | 0.02 | 0.03 | 0.38 | 33.33 |
| Views/follower (n=22) | 0.00 | 0.01 | 0.15 | 1.71 | 439.4 |
| Title length (words) | 2 | 6 | 9 | 12 | 15 |
| Age, days (n=24) | 55 | 151 | 432 | 1,185 | 1,913 |

Title style:
- ALL CAPS (>60% uppercase letters): 1/49 (2%). Almost everything is Title/sentence case.
- Emoji in title: 16/49 (33%). Question titles: 2/49 (4%); statements dominate.
- Digit in title: 10/49 (20%). Mostly scores ("Iraq 1-4 Norway"), years ("2009"), "24/25", "[4K]".
- Hashtags in title: 24/49 (49%).
- Star name in title: 22/49 (45%). Counts (title or tags; "mbapp" and "mbappe" match the same player): Mbappe 5, Haaland 4, Bellingham 4, Kane 3 (includes the wrestler), Ronaldo 3, Messi 3, Neymar 3, Yamal/Lamine 2.
- Descriptions (n=24): empty 5, hashtags present in 10/24, CTA-like words (subscribe/follow/like/watch/link) in 11/49 by a loose regex, so treat as an upper bound.
- Duration shape is bimodal: 12/49 are <= 20 s (goal clips, edits) and 7/49 are >= 50 s. Top 25% by views has median 44 s vs 26 s for the rest.

## 2. Top 25% by views (13 items) and their hook formulas
Real titles with ids:
1. `QM28J-3c7Tg` 14,544,632 views: "Baby Haaland" (2 words, 38 s, ImaginaryFootball)
2. `DE5DApR9DHA` 4,392,573: "Haaland Is Not Human...🤖" (46 s, Schtein)
3. `3-CqrBACHfY` 1,068,292: "Scary Good: Kylian Mbappé | Nike Football" (60 s)
4. `BuIC7Q3q6z4` 718,984: "[4K] KYLIAN MBAPPE「EDIT」(NIGHTCRAWLER)" (57 s, Hero Edit)
5. `XhYSxGmy3Lw` 447,280: "Erling Haaland Goal | Cote d'Ivoire 1-2 Norway | FIFA World Cup 2026™" (11 s)
6. `4_J-f3zQu_o` 208,252: "Erling Haaland Goal | Iraq 1-4 Norway | FIFA World Cup 2026™" (8 s)
7. `R6a86vVei8A` 270,707: "Kylian Mbappe | adidas Golden Boot Award Winner | FIFA World Cup 2026™" (41 s)
8. `kGiPcLxJoNY` 90,624: "🥹 Jude Bellingham's HEARTWARMING Moment With Brother Jobe After England's Win Over Croatia ❤️" (60 s, Panenka Shorts)
9. `Z8lMiTgQbt8` 55,666: "Interview with Cesc Fabregas (English) after the loss to USA at the 2009 Confederations Cup" (25 s)

Formulas observed (FACT from titles; the interpretation is mine):
- **Name + label** (short): "Baby Haaland", "Haaland Is Not Human...". 2-4 words, a star plus a loaded noun or claim. Tops the list by an order of magnitude, but both are from outlier channels (see caveat).
- **Star + event + score** (official broadcaster): "Erling Haaland Goal | Iraq 1-4 Norway | FIFA World Cup 2026™". Pattern is "Player + action | scoreline | tournament". Informative and searchable, not provocative. Works because the channel (FIFA, 36.1M followers) and the event carry reach.
- **Brand tagline + star** ("Scary Good: Kylian Mbappé | Nike Football"): a short punchy adjective phrase, colon, name, pipe, brand.
- **Emotion + named person + specific context** (Panenka Shorts): emoji at both ends, one ALL-CAPS emotion word ("HEARTWARMING"), concrete event ("After England's Win Over Croatia"). The only top-25% title in the slice with a real narrative frame.
- **Edit tag**: "[4K] ... 「EDIT」 (SONG)". Bracket tag plus song name is the cut-montage signature.
- Hashtags in the title: 0/13 in the top group vs 24/36 in the rest. Hashtag-stuffed titles are a low-view marker here.
- Top group: star name in title 9/13 vs 13/36 rest; digits 5/13 vs 5/36; emoji 2/13 vs 14/36 (emoji-heavy titles cluster in low-view uploads); question 1/13 vs 1/36. Median words: 13 (top) vs 9 (rest), but this is driven by broadcaster-style pipe titles.

## 3. Cut-montage/edit channels vs news/storytelling channels
Edit/montage (n small, all inferred from title/channel): Hero Edit, Madrow Editz, StevenEditz, Pablo-Footballedits, AdilEditz07, Peak Clips Hours, Footballegendary.
- Titles: bracket/quality tags ([4K], "EDIT", "rare clips", "Sceenpack"), song name, matchup ("Mbappe VS Morocco"), several hashtags (#shorts #mbappe). Short, 2-8 words.
- Duration: edits cluster at 11-20 s (e.g. `Bkvws92DXgY` 11 s, `991jtVXubl8` 20 s, `WjHv84I35tk` 27 s), but the one edit with real reach is 57 s (`BuIC7Q3q6z4`, 718,984 views).
- Descriptions: empty or hashtags only. No CTA, no fact content.
- Outcome: only 1 of 7 edit-type uploads exceeds 1,000 views. The rest sit under 100 views.

News/storytelling (Premier League Football News, Football Diary, Panenka Shorts, Crumbs#22, English Football Interviews, transfer-news channels):
- Titles are full sentences or a label plus a story hook ("The Match That BROKE Ronaldo's Heart 💔", "Football transfers that broke our hearts part 3", "Interview with Cesc Fabregas ... 2009 Confederations Cup"). Longer (9-15 words), a context date or event, an emotion word.
- Descriptions are longer and include a channel intro and a CTA when present (see section 5).
- Outcome is mixed: Panenka (90,624) and English Football Interviews (55,666) do well; small transfer-news bots get 2-1,165 views. The winners name a **specific person and a specific moment**; the losers use generic "Transfer news #shorts".
- INTERPRETATION: the separator is not format but specificity. Titles with person + concrete event + emotion beat generic edit tags and generic news labels. Official-source clips beat both on raw reach because of channel size, not title craft.

## 4. How stats and key facts are signalled
- **Scoreline in title** is the dominant stat device: "Iraq 1-4 Norway", "Cote d'Ivoire 1-2 Norway", "Panama 0-2 England". It is used by the official FIFA channel, with the tournament tag "FIFA World Cup 2026™".
- Descriptions of official clips restate the fact in one sentence ("Watch Erling Haaland's second goal of the game against Iraq in Norway's opening match...") plus date and round (e.g. "16 June 2026 | Post-game").
- Season/year tokens appear as stats proxy: "24/25", "2009", "[4K]". Digits appear in 10/49 titles. None of the top 13 uses a player stat (goals count, age, fee) in the title.
- "Stats" channels (JLA Tactics Board `04TOkm0Yp9I`, M&B Football Stats `SlvE-4XFMOY`, `1N8HT3jKR1c` "every stats") use the word "stats" literally but have 6-203 views. Naming the word "stats" did not drive reach. GAP: titles carry no concrete numbers, so there is no data here on whether a specific number (e.g. "45 goals") helps.
- Implication for our banners: the data shows scoreline plus event as the proven title device; a concrete stat in the title is untested in this slice.

## 5. Description and CTA patterns (n = 24 with metadata)
- 5/24 empty; 10/24 contain hashtags; typically 3-9 tags such as `#haaland #erlinghaaland #football #soccer`. The top item (14.5M views) uses a pure hashtag block with no sentence.
- Official channel pattern: one factual sentence, 3-4 hashtags (`#FIFAWorldCupOnYT #norway #iraq #haaland`), then match/date line, then "FOLLOW ..." links.
- Media (ESPN): one-sentence context, then "Subscribe to ESPN+" and app links.
- Small channels: generic intros ("Welcome to Football Diary! ... Subscribe for more"), "Don't forget to LIKE SUBSCRIBED", and a debate question ("Is he still your GOAT? Who is the Best Messi or Ronaldo still 2026 World cup?" in `Xl6oy5Nxmzg`). The debate-question CTA is the only engagement-prompt CTA with comments; that video has 38 views, so no performance evidence.
- Comment rate is tiny (median 0.03%, n=7). No CTA pattern is linked to high engagement in this slice. GAP.

## 6. Players, topics and recency
- Dominant: Haaland (4 videos, all in the top 8 by views: 14.5M, 4.4M, 447k, 208k), Mbappe (5 videos, 3 of them in the top 7), Bellingham (4), Kane (3, one is the wrestler), Ronaldo (3), Messi (3), Neymar (3), Yamal (2).
- Messi and Yamal in this slice: low reach (`nQNLdIqngS0` 0 views, `WjHv84I35tk` 27 views, `LRshsfRuNxM` 27 views). The slice has no Messi item above 100 views. GAP: sample too small to judge Messi/Yamal appeal.
- Musiala: 0 items in this slice.
- World Cup 2026 clips (FIFA channel, 149-162 days old) are present for Haaland, Mbappe (Golden Boot Award) and Kane. Official event clips hold the view lead over fan edits. The Kane clip `SRUBapryAes` shows 0 views in the JSON (probably a missing field, not a true zero; do not use it).
- Recency: the highest-view items span ages 149 to 1,325 days. The viral "Baby Haaland" is 1,325 days old. There is no recency advantage visible, and view counts mix age with channel size, so compare per-age cautiously.
- Topics that are low-reach: "football moments / funny moments / gameplay highlights" (1-2 views each), generic transfer-news bots, and anime/3D football cartoons (5-45 views, except the 14.5M outlier). The ImaginaryFootball outlier is the only animation/AI-style item with major reach, and its format is a star plus a stylised idea ("Baby Haaland").

## 7. Ten patterns for our videos
1. Star name in the first words of the title: 9/13 top titles have one, vs 13/36 for the rest.
2. A short, loaded hook beats a long label: "Haaland Is Not Human..." and "Baby Haaland" top the slice. Keep a claim of 2-6 words, then context.
3. Scoreline plus event is the proven stat signal for match news ("Iraq 1-4 Norway"); use it where a match exists.
4. Do not put hashtags in the title: 0/13 top titles, 24/36 of the rest. Put tags in the description.
5. Emoji is a weak signal: 2/13 top vs 14/36 rest. Use at most one, in the Panenka style (one at the start, one at the end), and only with a concrete event.
6. Concrete person plus specific moment beats generic labels ("HEARTWARMING Moment With Brother Jobe After England's Win Over Croatia" vs "Transfer news").
7. Duration: top group median 44 s vs 26 s for the rest; clips under 20 s do well only from an official source. Aim for 40-60 s for stories.
8. Questions are rare (4%) and show no lift here. Use a provocation as a statement, not a question, in the title.
9. Descriptions: one factual sentence, 3-5 hashtags, one debate question as CTA. No evidence in this slice that any CTA drives comments (median comment rate 0.03%).
10. Treat reach claims with caution: the sample is dominated by one viral outlier, about half of the items lack metadata, and views mix age with channel size.

## Top 5 examples (by views; broad relevance to a Haaland/Mbappe/Bellingham angle)
- `QM28J-3c7Tg` "Baby Haaland" (14,544,632 views)
- `DE5DApR9DHA` "Haaland Is Not Human...🤖" (4,392,573)
- `3-CqrBACHfY` "Scary Good: Kylian Mbappé | Nike Football" (1,068,292)
- `XhYSxGmy3Lw` "Erling Haaland Goal | Cote d'Ivoire 1-2 Norway | FIFA World Cup 2026™" (447,280)
- `kGiPcLxJoNY` "🥹 Jude Bellingham's HEARTWARMING Moment With Brother Jobe After England's Win Over Croatia ❤️" (90,624)
