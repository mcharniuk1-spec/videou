# Football Shorts benchmark - patterns (data pulled 2026-12-11, yt-dlp metadata only, no media downloaded)

Basis: 98 records in shorts.json (top views, last 45 days unless flagged), ~1,400 shorts scanned across 34 channels. Formats are my judgement (format_is_inferred=true). Burned-in caption style and cut rate are NOT knowable from metadata: both null. Hooks marked "auto-caption" are YouTube ASR (52 of 98; the rest fall back to title, partly because of 429 rate limits).

## Headline findings
- Official club/league channels win on raw views via 6-17 s highlight/skill clips (median 2.06M views, median 15 s; top: Real Madrid 5.86M, UEFA 4.30M, PL 3.42M, CBS Golazo 3.04M).
- Long-form-clip channels win with personality formats at 45-180 s: Tifo "Who's on my head?" (1.0-2.0M at 134-177 s), The Overlap x Ronaldo Nazario (1.0-1.56M at 47-95 s), CBS Golazo UCL Today banter (0.8-3.0M).
- Median durations: highlight 15 s, show/appearance 34 s, interview 33 s, personal story 31 s, news 47 s, brand 54 s, conflict 60 s, quiz 63 s, podcast clip 71 s. Shorts up to ~3 min are common (Tifo, Transfermarkt, Goal Kane game 57 s).
- Weak formats by views in sample: player business (3 records, med 37k), transfer, brand deals (med 80k, but FedEx x UCL 1.58M and Geely x Coventry 473k outliers).
- Coverage caveat: "player business" has only 3 records (Beckham fragrance suit x2 via AP, Mbappe/On boots via BFM Business); searches found no high-view football-creator shorts about player businesses. "Personal story" is mostly club-channel behind-the-scenes (Nyoni's dad, Isak day-in-life, Bellingham brothers, Courtois 350 games).

## Hook formulas (first line, from captions/titles)
- Quiz/challenge: yes/no deduction opener, no preamble ("Do I currently play for a super club? Yes, you do." Tifo); "Blind ranking...", "See the kit, say the player", "Who makes it into R9's perfect player?".
- Interview: question in first second then answer ("Why do you have to do that like that to my team?" Golazo; "There's been a discussion about you getting a knighthood" Sky). 20 of 49 caption-bearing shorts have speech starting <=1 s (cold open, no intro).
- Podcast clip: strong opinion/verdict first ("No disrespect to Brentford, but Brentford shouldn't be rocking up to Old Trafford and tap dancing" - Rio); bait name + superlative ("R9 names the BEST team he played for").
- Conflict: "CHAOS at half-time!" / "Furious" / "EXPLOSIVE RANT" + two named players; UGC compilations from aggregators (Panenka Shorts, GBZZI, We Talk Football) put alarm emoji + ALL CAPS.
- News/transfer: siren emoji + CAPS ("HERE WE GO!"); note Fabrizio's top "HERE WE GO" shorts are paid Higgsfield AI promos, not transfers.
- Brand/ad: product-as-moment with a star, 10-30 s, no hard sell ("Unwrap Potential ft. Haaland", "even behind the scenes... #pedri #adidas").
- Highlight: one-line reaction title, 1-2 emoji ("Adeyemi", "Keep an eye on the ball", "Mbappe cooked", "CATCH HIM IF YOU CAN!").

## Title patterns
- Short reaction fragments (<=6 words) + 1-2 emoji dominate official channels; 28 of 98 titles contain emoji; ~10 of 61 sampled ALL-CAPS titles skew to aggregators and news.
- Credit pattern for UGC reposts: "(via @handle/TT|IG)" - ESPN FC.
- Question titles for debate/quiz: "Who's The Bigger Club?", "Has FFP Ruined Football?", "Would the PL be better without Man City?".
- Quote-as-title for interviews: `Nyoni: "My dad's a big Red, he's proud!"`.
- Series branding in title or hashtag: #UCLToday (Golazo), "Rio Reacts", "Stick to Football", "Who's on my head?", "Rog reacts".
- Hashtag stuffing in title (#football #shorts) mainly Goal, FC Barcelona, Rio Ferdinand Presents, Transfermarkt.

## Caption / text on screen (limited evidence)
- Burned-in styling cannot be read from metadata. Inferred only: quiz and podcast clips are speech-heavy (see speech_words_per_sec in shorts.json), so they almost certainly need on-screen captions; 7-10 s highlight shorts are speech-free (no ASR track).
- Sound tags in auto-captions: [laughter] x7 (Tifo, Golazo, TNT), [music] x5 (Arsenal, Panenka, Athletic, Higgsfield-style promos), [screaming] x1. No [Applause] seen in this sample.
- Music credits: yt-dlp track/artist metadata empty for all sampled football shorts; no named tracks in descriptions (a few mention "music cleared" for AP archive footage). So music choice is not recoverable; see sounds.json for general IG trends only.

## Per-format cues for a new English batch (inferred, treat as hypotheses)
- Quiz/challenge: cold-open on the question; 45-90 s works for Tifo/Overlap-level IP, 15-30 s untested here.
- Podcast/interview: open on the spiciest sentence, name the guest/club in title, 45-95 s.
- Conflict: show the clash first, caption names + verdict; keep claims sourced (several aggregator edits are unverified).
- Brand/ad: 10-30 s, brand named only in hashtags/description; spend on stars (Haaland, Pedri).
- Personal story: "my dad/family" quote hooks; 30-45 s.

## Gaps / honesty
- Instagram Reels: no reel URLs found via WebSearch (verified: false); see instagram_reels.json.
- Stale channels: OneFootball (last 2023), footballdaily (last 2024), SoccerAM, COPA90, Mark Goldbridge: reference only.
- Fabrizio Romano resolved to @FabrizioRomanoYT; @Pubity is not football (excluded). HITC Sevens, Stick to Football own channel: no shorts tab found.
