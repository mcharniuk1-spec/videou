# Slice 2 of 6 — football Shorts (index % 6 == 2)

Source: `shorts_full.json` (293 items). Slice: 45 items. Computed with Python from the JSON. No video downloaded.
Reference date for age: 2026-11-26. View counts depend on age and are not normalised for it.

## Data limits (read first)
- n = 45. Top quartile = 11 videos (views >= 25,132). Every claim below is small-sample.
- Field coverage in this slice: upload_date 18/45, like_count 14, comment_count 10, follower count 17, description 16, tags 18. Rate and recency stats use only those items.
- Views are extremely skewed: median 51, p75 24,025, p90 316,927, mean 257,989 (one 8.56M outlier). Use medians.
- Like rate (median 7.7%) and comment rate (median 0.22%) come from 14 and 10 items. Tiny videos (e.g. 13 views, 1 like) inflate them. Do not use them as benchmarks.

## Distributions
| Metric | p10 | p25 | p50 | p75 | p90 |
|---|---|---|---|---|---|
| Duration, s | 10 | 15 | 27 | 51 | 61 |
| Views | 2 | 12 | 51 | 24,025 | 316,927 |
| Title length, words | 4 | 6 | 8 | 12 | 14 |
| Views / follower (n=17) | 0.08 | 0.69 | 3.7 | 16.9 | 831 |
| Age, days (n=18) | 13 | 41 | 128 | 138 | 1,720 |

- Duration buckets: <=15 s: 13; 16-30 s: 12; 31-45 s: 6; 46-60 s: 9; >60 s: 5. Top quartile median duration 27 s vs 29 s for the rest. Duration does not separate winners.
- Upload year (18 with a date): 2026: 14, 2025: 1, 2024: 1, 2022: 2. Mostly recent.
- Title style: ALL-CAPS-dominant titles 0 of 45 (single caps words like "ALL THE WAY", "REALLY", "WE FORGOT" are used for emphasis). Sentence/Title case is the norm.
- Emoji in title: 16 of 45 (36%). Median views with emoji 31 vs 191 without. In the top quartile 2 of 11 (18%) vs 41% in the rest.
- Question titles: 1 of 45. Statement titles dominate.
- Digit in title: 6 of 45 (13%): scorelines, "2025 ... Stats", "13". Top quartile 18% vs 12%. Too few to conclude.
- Hashtag in title: 24 of 45 (53%). Median views 28 with hashtags vs 24,025 without. Only 1 of the 11 top-quartile videos has one (`mDT4rP43hZU`, an NFL-themed clip, off-topic).
- Star name in title (list: Messi, Ronaldo, Haaland, Mbappe, Yamal, Kane, Musiala, Neymar, Bellingham, Modric, Lamine, Leo): 20 of 45 (44%). Median views 236 vs 36 without. In the top quartile 7 of 11 (64%) vs 38% in the rest.
- Description hashtags: only 6 of 45 descriptions contain any; median count 0.

## 1. Hook formulas of the top 25% by views
Real titles (id, views):
- `F2uc-wWccNc` 8,558,436 — "Haaland, Haaland!" — name repeated like a chant, 2 words, tied to a song/edit.
- `YXTOLuG5iB0` 923,582 — "Messi Takes It ALL THE WAY From Midfield To Score A Sensational Goal!" — star + verb of action + one capped intensifier. Official league channel.
- `wSFc3R2SyVM` 699,104 — "💀 Kylian Mbappé REALLY Owns the Dictator Meme 😂" — star + running meme + emoji bookends.
- `bGbvHvObtF8` 391,170 — "Kylian Mbappé in Different Languages" — star + curiosity-gap format ("in X").
- `GEna8Z48DVM` 316,927 — "Kylian Mbappé Goal | France 3-0 Iraq | FIFA World Cup 2026™" — Name | scoreline | event, official data-label format.
- `o8cYkq55CBI` 299,327 — "Jude Bellingham “Only Twenty Mate” Interview Free Clip For Edits" — star + direct quote in quotation marks + "Free Clip For Edits" (supply for editors).
- `M9dJCYQmN5s` 184,919 — "WE FORGOT A LEGEND… 🥹🚗 | Haaland Gives His Seat to Modrić | AI Football Film" — emotional caps hook, then a plain-language story line, then format label.
- `9uv_2SU8RMI` 77,972 — "Saddest Transfers In Football" — superlative list topic, no name.

Formulas seen (INTERPRETATION, n=11):
1. Star name first, plus a concrete action or a meme (6 of 11 have a star).
2. Short chant or label (2-4 words) for edit-style clips.
3. Quote in quotation marks as the hook (Bellingham).
4. Caps emotional line + pipe + plain story line (MXfooty).
5. Name | scoreline | event for official clips.
No top-quartile title is a question. No hashtag-led title is in the top ten.

## 2. Cut-montage / edit channels vs news / storytelling channels
Channel types are my read from titles and descriptions (INTERPRETATION). Followers are missing for many channels.
- Edit / meme / clip channels (Moonneca, senortacoss, UnitedFanaticYT, Yesnt0073, AdilEditz07, JxF_editz, Drxft_edits, e-football10): titles are short, name-led, sometimes a chant or meme ("Haaland, Haaland!", "Kylian Mbappé in Different Languages"). They hold the biggest hits (8.56M, 699k, 391k, 299k) but also the long tail of 1-60 view uploads with hashtag strings ("Halaand is so cold🥶🥶🥶 #haaland #football #shorts", 29 views). The outcome is a lottery: a hit comes from a trending sound, meme or interview clip, not from the title.
- News / transfer / storytelling channels (Brief Football News, MAN UNITED PULSE, Transatlantic Footy, Football Untold, Offside Economics, Fun and Interesting Facts): titles are full sentences or a headline plus hashtags. Views are low: 1 to 24,025; only Brief Football News (24,025) is above the top-quartile cutoff area, and its title is a full descriptive sentence about a crowd moment, not a player. Transfer titles use alerts ("🚨 Man Utd Transfer Twist! Ederson OUT, Kone IN 👀 Shorts", 33 views) and look the same across small channels.
- Official / institutional channels (FIFA, Major League Soccer): 316,927 and 923,582 views with a plain label or sentence. The reach comes from the rights to match footage and a large channel, not from the hook.
- Story-led AI/film shorts (MXfooty `M9dJCYQmN5s`, 184,919 views on a channel with 1,950 followers, so about 95 views per follower): a narrative premise ("they suddenly notice someone walking alone along the road…") with a named legend (Modric). This is the only storytelling format in the slice that outperforms its channel size by a large margin.
- Similar AI-story or "injury / hospital" clips about Musiala (`8qbEzDielLI` 342 views, `R1rmig9iCdk` 28 views) did not travel.
- Separator: the winners have a recognisable star plus a visual hook that works without the title (meme, chant, interview quote, goal). Pure news recaps without footage do not.

## 3. How stats and key facts appear in titles/descriptions
- Facts in titles are rare: 6 of 45 titles contain a digit. Used forms: scoreline ("France 3-0 Iraq", `GEna8Z48DVM`, 316,927), year plus stats promise ("2025 Football Stats That Will Shock You 🤯⚽", `GyDr_MXqpTg`, 12 views), series number ("Funny Football Moments from tiktok 13", 0 views).
- Stat-promise titles without a named player did not perform in this slice.
- Names and events carry the fact load instead: "Haaland Gives His Seat to Modrić", "Takes It ALL THE WAY From Midfield", "Ederson OUT, Kone IN".
- Descriptions with specific facts exist only for storytelling items: Como 1907 (`zEjn45D0AQA`: "In 2019, Indonesia's billionaire Hartono family bought Como 1907, a football club playing in Italy's fourth division"; 6 views) and the Donnarumma wedding item (`cnQ_rH1Yxpk`, 5,721 views). The fact is in the description, the hook in the title.
- Implication (INTERPRETATION): in this slice, stats do not drive views. For our videos the stat should sit on screen and in the VO, while the title carries a named star and one concrete action or tension.

## 4. Description and CTA patterns
- 16 of 45 have a description. Patterns found:
  - Emoji-led recap sentence plus hashtag block (`wSFc3R2SyVM`, `cnQ_rH1Yxpk`, `QpWTQ8FcIHg`).
  - "Drop a ❤️ if you think Neymar is the most skillful player in football! Subscribe to the channel for more football highli…" (`_jAC0B_MNBE`, 51 views): comment/like CTA plus subscribe CTA. Low reach, so CTA wording is not a reach lever.
  - Channel intro text ("Welcome to Football Untold ⚽🔥 ... Subscribe for More!", `2wZ6g_SEmKQ`, 26 views).
  - Story premise in the description that continues the title (`M9dJCYQmN5s`, 184,919 views): "But while driving through the desert, they suddenly notice someone walking alone along the road…". No subscribe CTA seen in the visible part.
  - Credit or context line instead of a CTA (`F2uc-wWccNc`: "Made for my grandmother who loves this man…", 8.56M views).
  - External link ("HUGE ANNOUNCEMENT https://youtu.be/…", `mDT4rP43hZU`).
- The two biggest hits use no hard CTA in the description. Hard CTAs appear mainly on small channels (GAP: no causal test possible).
- Only 6 descriptions carry hashtags; titles carry them more often (24 of 45) and these have the lowest medians.

## 5. Players, topics, recency
- Star mentions in the slice (titles): Mbappe 6 (median views 158,529), Haaland 4 (95,320), Musiala 3 (342), "Leo" 2 (55; both are animation or kids content, not Messi), Yamal 2 (8), Messi 1 (923,582), Bellingham 1 (299,327), Modric 1 (184,919), Kane 1 (15,376), Neymar 1 (51), Lamine 1 (16). Ronaldo: 0 in this slice.
- Mbappe and Haaland dominate the hits. Messi appears once but with the 2nd-highest view count (an MLS official clip).
- Yamal and Musiala titles are weak here (8 and 342 median views), mostly low-effort edit packs, injury clips and rare-clip compilations. This slice cannot show that the players are weak; it shows that generic edit titles about them do not travel.
- Topic clusters outside players: World Cup 2026 context (Mbappe goal, "Names", Haaland/Modric film), meme sounds ("Kylian Dictator"), transfers (low reach), kids/cartoon/AI animation (many, very low reach), Free Fire / non-football spam (noise).
- Recency (18 dated items): of the four highest-viewed dated videos, three were uploaded in July 2026 (`F2uc-wWccNc` 8.56M, `bGbvHvObtF8` 391k, `M9dJCYQmN5s` 185k) and one on 2026-10-20 (`wSFc3R2SyVM` 699k). INTERPRETATION: attention follows the World Cup 2026 period; this slice cannot prove it.
- Age confound: top-quartile median age 138 days vs 100 days for the rest (dated items only). Older videos have had longer to collect views. Views per day were computed for the 18 dated items (median 3.4, p90 18,895) but remain noisy. Undated items (27 of 45, including the 923k MLS and 316k FIFA clips) cannot be age-adjusted.

## Patterns (summary)
1. Star name in the title: 64% of top-quartile vs 38% of the rest; median views 236 vs 36.
2. Hits are tied to a trending anchor (World Cup 2026, "Kylian Dictator" meme, interview quote), not to stat claims.
3. Titles are short (median 8 words); the top quartile is shorter (mean 8.1 vs 9.3 words).
4. Hashtags in the title correlate with low reach (median 28 vs 24,025). Keep them out of titles.
5. Almost no ALL-CAPS titles; hits use one or two capped words for emphasis ("ALL THE WAY", "REALLY", "WE FORGOT A LEGEND…").
6. Emoji are not a hit factor (36% of titles; lower median views). Use at most one or two, at the ends.
7. Statement, not question, titles (1 of 45 is a question).
8. Quote-in-quotes and "Name | scoreline | event" formats work for interview and official clips.
9. The best storytelling result (`M9dJCYQmN5s`) pairs a caps emotional hook with a plain story line and an on-premise description; it earned about 95 views per follower.
10. Duration does not separate winners (median 27 s vs 29 s); 10-30 s clips hold 25 of 45 videos and most hits.

## Top 5 example ids
1. `F2uc-wWccNc` — "Haaland, Haaland!" (8,558,436 views, 30 s, 20260711)
2. `YXTOLuG5iB0` — "Messi Takes It ALL THE WAY From Midfield To Score A Sensational Goal!" (923,582 views, 53 s)
3. `wSFc3R2SyVM` — "💀 Kylian Mbappé REALLY Owns the Dictator Meme 😂" (699,104 views, 15 s, 20261020)
4. `o8cYkq55CBI` — "Jude Bellingham “Only Twenty Mate” Interview Free Clip For Edits" (299,327 views, 11 s)
5. `M9dJCYQmN5s` — "WE FORGOT A LEGEND… 🥹🚗 | Haaland Gives His Seat to Modrić | AI Football Film" (184,919 views, 56 s, 20260721)
