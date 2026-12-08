# YouTube football research

Snapshot collected from public YouTube HTML on 1 December 2026. The collector requested text and JSON metadata only. The older `corpus/` and `db/f100.sqlite` were preserved as historical evidence.

| Cohort | Long videos | Shorts |
| --- | ---: | ---: |
| Historical baseline | 1,227 | 1,000 |
| Fresh unique listings | 1,321 | 1,306 |
| Qualified football sample | 1,190 | 1,145 |
| Excluded listings | 131 | 161 |
| Qualified sample with watch-page enrichment | 44 | 129 |
| Qualified sample matched to official Atom feeds | 368 | 154 |
| Sampled opening in browser | 0 | 3 |
| Full browser viewings | 0 | 0 |

The comparison against all 2,227 finalized historical IDs returned zero matches. The qualified sample excludes multi-sport outlets as a conservative cohort filter, alternative sports title matches and rows without a source channel identity or views. “Fresh” refers to the collection date and novel IDs relative to the finalized old corpus. Publication timestamps come from official Atom or watch pages. Listings remain in `listings.jsonl`.

The separate Popular-tab sample contains 319 videos across 11 channels. The channel’s own Popular sort was verified in every returned page. The scope covers the first visible batch of the selected channels.

## Listing patterns

| Format | Source group | Videos | Median listing views | Questions in title |
| --- | --- | ---: | ---: | ---: |
| short | analysis | 195 | 18,000 | 89 |
| short | news | 204 | 28,000 | 32 |
| short | recap | 323 | 49,000 | 27 |
| short | stars_clubs | 304 | 102,000 | 12 |
| short | stories | 119 | 26,000 | 10 |
| long | analysis | 297 | 74,000 | 41 |
| long | news | 193 | 27,000 | 48 |
| long | recap | 248 | 63,000 | 14 |
| long | stars_clubs | 186 | 128,500 | 4 |
| long | stories | 266 | 230,500 | 19 |

Title topics and entities use reproducible literal matches. View counts show audience response. Test wording effects with matched cohorts. Many recaps benefit from match rights and established audiences.

## Most-viewed qualifying examples in the sampled sources

Historical channel Popular titles are restricted below to analysis, news and football stories. Numbers are first-party listing displays and may be rounded.

- Football Daily · 19,000,000 views · [Lionel Messi vs Cristiano Ronaldo](https://www.youtube.com/watch?v=xOToL-SSkKI)
- Football Daily · 8,700,000 views · [Messi vs Neymar](https://www.youtube.com/watch?v=u6exesogTGs)
- HITC Sevens · 4,800,000 views · [Best Footballer From EVERY Country on Earth](https://www.youtube.com/watch?v=QGecGP12pMM)
- ESPN FC · 4,600,000 views · [Erling Haaland, Alphonso Davies and Gio Reyna play ‘You Have To Answer’ / Bundesliga](https://www.youtube.com/watch?v=tWJ-O4bBAuU)
- ESPN FC · 3,600,000 views · [Leroy Sane plays 'You Have To Answer' / Premier League](https://www.youtube.com/watch?v=IZBeuSJPX_A)
- COPA90 · 3,300,000 views · [The Indonesian Ultras Rewriting Football Fandom](https://www.youtube.com/watch?v=4gprXc_gBmg)
- COPA90 · 3,200,000 views · [Boca vs River: The Copa Libertadores Final That Stopped Argentina](https://www.youtube.com/watch?v=rIG13KfUSkI)
- FourFourTwo · 2,700,000 views · [Can the UK's best 5-a-side team win Neymar Jr's Five?](https://www.youtube.com/watch?v=na1Eiu20QAE)
- FourFourTwo · 2,400,000 views · [Jesse Lingard / "Paul Pogba is always late!" / Manchester United teammates](https://www.youtube.com/watch?v=4Qg-NAiTcuw)
- HITC Sevens · 2,400,000 views · [Best Footballer From Each of the 7 Continents](https://www.youtube.com/watch?v=iea8Hb06N7o)

## Priority player signals

The table is based on named players in titles. Story and fixture opportunities must be verified independently.

| Name | Long titles | Shorts titles | Highest-viewed sample |
| --- | ---: | ---: | --- |
| Lamine Yamal | 4 | 12 | 1,136,429 views · [Spain win the World Cup🏆 #worldcup #football #yamal #spain](https://www.youtube.com/shorts/mSTw5mKv-70) |
| Lionel Messi | 20 | 16 | 805,159 views · [How "Kid Messi" RUINED His Career Before It Even Started...](https://www.youtube.com/watch?v=FuFq6Md2_AA) |
| Kylian Mbappé | 9 | 11 | 2,691,254 views · [😍 Mbappé did THIS with the MVP award!](https://www.youtube.com/shorts/-8D3qxIkydE) |
| Cristiano Ronaldo | 5 | 3 | 279,656 views · [The Day Portugal Let Cristiano Ronaldo Down](https://www.youtube.com/watch?v=WvGNatqM_ug) |
| Jude Bellingham | 10 | 20 | 2,142,611 views · [Jude Bellingham madness](https://www.youtube.com/shorts/a_OroDBZD_8) |

## Editorial hypotheses to test

- Test a named subject followed by one specific question. The sampled Popular analysis titles repeatedly give a research question the editor can answer before the end card.
- For a current-match hook, pick a single turning point or decision that connects the event to a consequence. A reaction title is a demand signal and still needs primary verification and supporting evidence.
- Compare star-led and stakes-led titles with a separate cohort for each format and channel size. Compare a 48-hour window on the user’s channel and retain audience-fit metrics where available.

## Remaining observation gaps

- `ranked_browser_review.csv` queues 150 Shorts and 50 long videos. It diversifies channels and ranks on relative audience and displayed views. See `VISUAL_REVIEW.md` for the limited opening samples. Full-length visual and audio review remains to be done.
- Exact publish times, available runtimes and views per day come from Atom or watch HTML. Listing views and subscriber counts are often rounded. Views per day are age-normalised cumulative averages.
- Presence of a caption language is metadata only. The first public caption text check returned an empty body. Spoken first sentences, most-replayed charts and retention require further direct observation where available.
- The collector classifies Shorts from YouTube’s own Shorts endpoint and observed Shorts run to nearly 3 minutes. The long sample uses greater than 60 seconds and YouTube’s separate Videos tab.
