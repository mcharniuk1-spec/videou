# STYLE_FINDINGS: 10 flagship football Shorts (v6)

Audience: UK, English VO, comic/sitcom-yellow art, FFmpeg assembly.
Sources: `slice_0..5.md` (third-party Shorts, 293 rows, search sample), `VISUAL_SAMPLE.md`, `our_stats.json` (18 of our own Shorts). No third-party video was downloaded.

Labels: **FACT** = number or text read from the files or computed from `our_stats.json`. **INTERPRETATION** = my inference. **GAP** = no evidence.

## 0. Evidence limits (read first)

- **FACT** `VISUAL_SAMPLE.md` is BLOCKED: 0 of 12 videos were watched (Google reCAPTCHA). Everything below about cuts, camera, banners, subtitles, sound and covers is craft judgement (INTERPRETATION), not observed competitor grammar. Nothing here was measured on screen. GAP: the visual grammar of top Shorts is unobserved.
- **FACT** The six slices read titles, durations, views and descriptions only. Only about half of rows carry upload date, likes or followers (slice 0: 24/49; slice 1: 22/49; slice 3: 22/49). Rates for small videos are noise. The slices computed their numbers themselves; I did not recompute them from `shorts_full.json`.
- **FACT** Reach is a power law. Top 5 items hold 99.9% of views in slice 0; the top 11 hold 99.6% in slice 1. Median views per slice: 27, 168, 51, 77, 64, 61.
- **FACT** Official and large channels explain most top views (slice 1: 8 of 11 top items from FIFA/UEFA/MLS/ESPN/TNT/NHL; followers 7M-36M). Title craft does not explain those.
- **FACT** Our own numbers are tiny: 18 Shorts, 9,705 views in total, median 466.5. Every conclusion about our own videos is a hint, not a test.

## 1. What our own data shows (item i, part 1)

All figures computed from `our_stats.json`.

| Group | Videos | Views per video | Median | Total |
|---|---|---|---|---|
| Hits | 001, 002, 003, 011, 017, 019 | 606, 1017, 1240, 1224, 1055, 1468 | 1,139.5 | 6,610 |
| Zero-ish | 004, 005, 006, 007, 008, 009, 012 | 12, 11, 19, 28, 56, 26, 10 | 19 | 162 |
| Middle | 013, 014, 015, 016, 018 | 201, 635, 893, 877, 327 | 635 | 2,933 |

- **FACT** The 7 zero-ish videos together hold 1.67% of our 9,705 views. The top 4 (019, 003, 011, 017) hold 51.4%.
- **FACT** Batch of 23 Nov (001-009): median 28 views, total 3,015. Batch of 24 Nov (011-019): median 877, total 6,690.
- **FACT** All 9 titles with an emoji are in the 24 Nov batch (median 877). All 9 without are in the 23 Nov batch (median 28). Emoji and batch are fully confounded. Within the 23 Nov batch, 001-003 (no emoji) got 606-1,240, so emoji cannot be the cause. INTERPRETATION: emoji is not the lever; do not claim it.
- **FACT** Question titles: 8 of 18. Views 12, 11, 1224, 10, 201, 1055, 327, 1468. Questions appear in both the best and worst groups, so the form does not separate them.
- **FACT** Duration is not the separator: hits run 38-48 s, zero-ish run 40-50 s.
- **FACT** Like rate (likes/views): hits 102/6,610 = 1.54%; all others 33/3,095 = 1.07%. Counts are tiny.
- **INTERPRETATION** The best separator by far is the subject. Hits name a top-tier, current name or event: Ronaldo 985 goals, Messi staff job, Dembele Ballon d'Or, Owen on Man United, Shevchenko (UKR audience in 001/002). Zero-ish videos are niche angles: a referee's cards (006), Cannavaro as Uzbekistan coach (005), Benzema's replacement at Al Hilal (009), Kaka's Madrid fee (008) and Milan story (007), an own-goal ruling (004), "Is Messi the only one fixing Miami" (012). 012 names Messi but with a club-health angle, and still got 10 views.
- **INTERPRETATION** Hit titles carry a single big claim a stranger can feel in one second ("985 goals, 15 from 1,000"; "now seventh?"). Zero-ish titles need background knowledge to feel anything.
- **GAP** We have no retention, no impressions, no click-through and no traffic source. We cannot tell whether low views came from the title, the cover, the first second or the subject.

## 2. Evidence summary from competitors (all FACT unless marked)

- **Star name in the title.** Slice 0: 9/13 top titles vs 13/36 rest. Slice 2: 7/11 top vs 38% of rest; median views 236 vs 36. Slice 3: 22/49 titles name a star, but 7 Mbappe titles have a median of 84 views. INTERPRETATION: a star name is necessary for reach but not sufficient; format and channel size matter.
- **Hashtags in the title are a low-view marker.** Slice 0: 0/13 top vs 24/36 rest. Slice 2: median 28 views with hashtags vs 24,025 without. Slice 3: 1/11 top vs 26/33 rest. Slice 4: 0% top vs 73% rest. Slice 5: 0/11 top vs 88% rest. INTERPRETATION: a proxy for small amateur channels, not proven as a cause. Rule: keep them out of titles.
- **Hard stats are almost absent from titles.** Slices 0, 1, 3, 4, 5 all report that digits in titles are scores, years or series numbers, not player stats. Slice 3 calls this "a gap competitors leave open". GAP: no evidence either way on whether a player stat in the title helps. Our hits 003 ("985 goals") are the only data point and it is our own.
- **Scoreline plus event is the proven stat device**, from official channels ("Erling Haaland Goal | Iraq 1-4 Norway | FIFA World Cup 2026"). Reach comes from the footage and channel.
- **Short claim hooks** on outlier channels: "Baby Haaland" 14.5M, "Haaland Is Not Human..." 4.4M (slice 0); "Harry Kane Won The 2026 Ballon D'or" 590,985 and "Haaland Actually Cut Off His Hair" 383,095 (slice 3, Schtein). Slice 3 notes the Kane title is labelled satire in its description. INTERPRETATION: a completed-event headline is strong, but we must never publish fake events as news.
- **Story format with a premise** is the one narrative item that over-performed its channel: `M9dJCYQmN5s` 184,919 views on a channel with 1,950 followers (about 95 views per follower, slice 2). AI film, not our format; direction only.
- **Quote in quotation marks** as hook: "Jude Bellingham 'Only Twenty Mate' Interview" 299,327 (slice 2). Relevant to our 5 interview Shorts.
- **Emotion plus named moment** (Panenka): "Jude Bellingham's HEARTWARMING Moment With Brother Jobe After England's Win Over Croatia" 90,624 (slice 0). "Leandro Paredes FAINTS During Post-Match Interview" 23,532 in 4 days (slice 4).
- **Recency.** Slice 3: Kane Ballon d'Or item 31 days old, about 19,064 views/day. Slice 1: a 3,520-subscriber channel got 12,564 views in 4 days on a red-card story. Slice 4: fresh news gives the best views per day. INTERPRETATION: last-days news plus a star gives the best chance for a small channel.
- **Duration** has no clean effect: slice 2 median 27 s vs 29 s; slice 3 top 50 s vs rest 30 s; slice 4 36 s vs 23 s; slice 5 no clean effect. Treat as undecided.
- **Descriptions and CTAs.** 54-68% empty in the slices (e.g. 30/44 in slice 5). No top video uses a hard CTA. Slices 3 and 5 both state that no one uses a "next video" provocation. GAP: no evidence that any CTA raises comments (median comment rate 0.03% in slice 0).

## 3. (a) Title and hook formulas, ranked with evidence

Rank by support in the files, then by fit for our UK, news-led, comic format. Strength: S = strong for us, M = medium, W = weak.

| # | Formula | Example (ours or seen) | Evidence | Strength |
|---|---|---|---|---|
| 1 | **Star + one hard number + tension**, ALL CAPS or sentence case, no hashtag | "RONALDO: 985 GOALS, 15 FROM 1,000. NO MAN HAS EVER REACHED IT" (our 003, 1,240 views) | Our top-3 by views (003, 019, 011) all pair a top name with one concrete claim. Competitors rarely put a player stat in the title (slices 1, 3, 4, 5) | S (INTERPRETATION; our n is small) |
| 2 | **Star + verdict-with-contrast** ("won X, now Y?") | "DEMBELE WON THE BALLON D'OR, NOW SEVENTH?" (019, 1,468 views, 37 likes, best like rate among the big ones at 2.52%) | Our best video. Matches the completed-event headline of Schtein items (slice 3) without faking an event | S |
| 3 | **Star + live decision / open question about now** | "WILL MESSI TAKE THE ARGENTINA STAFF JOB?" (011, 1,224) | Our data; fresh news hooks beat baseline in slices 1, 3, 4 | S |
| 4 | **Direct quote in quotation marks + name** (for the 5 interview Shorts) | "Jude Bellingham 'Only Twenty Mate' Interview" (299,327, slice 2) | One competitor hit; matches our brief. Use the real words only | M |
| 5 | **Name | scoreline | event** (match-based news) | "Kylian Mbappe Goal | France 3-1 Senegal | FIFA World Cup 2026" | Dominant stat device in official titles (slices 0-5); reach comes from channel, not craft | M for a match story; W for others |
| 6 | **Emotion word + named person + concrete moment** | "Leandro Paredes FAINTS During Post-Match Interview..." (23,532) | Slices 0, 4. One caps word only | M |
| 7 | **Chant / label of 2-4 words** | "Baby Haaland", "Haaland, Haaland!" | Highest views, but outlier meme channels (slices 0, 2) | W for us (INTERPRETATION: needs a viral anchor) |
| 8 | **Generic news or facts label** | "Transfer news", "football facts" | 60 views or fewer in every slice | Avoid |

Title rules, evidence-based:
- **FACT** Median hit title is 7-9 words in the slices. Our hits are 8-12 words in 4-8 line caps. Aim for 7-10 words.
- **FACT** Hashtags: none in the title (see section 2).
- **INTERPRETATION** Use the headline on the cover and in the title as the same claim, so the click matches the first second.
- **INTERPRETATION** Never use a fake event title (satire-style). Every claim in the title must be checkable on screen and in the description.
- Niche subjects (see section 1) need a big-name frame or should be dropped from the flagship 10. Pick flagships where a stranger knows the name: Messi, Ronaldo, Yamal, Kane, Musiala, Haaland, Mbappe.
- **GAP** Messi and Yamal show low reach in the generic edit slices (slice 0: no Messi item above 100 views; slice 2: Yamal median 8). But official Messi clips and the Messi-Yamal emotional compilation reach 375k-3.2M (slices 1, 5). INTERPRETATION: they travel with real footage or emotion, not with generic edit titles. Our own Messi title 011 got 1,224.

## 4. (b) Hook structure in the first 2 seconds

No competitor visual observation exists (GAP). The rules come from our titles' behaviour plus the brief.

- **INTERPRETATION** Second 0.0-0.3: the big claim is already on screen in a heavy comic font, over a close-up comic panel. No logo intro, no black frame, no "hey guys".
- **INTERPRETATION** Second 0.3-1.2: VO speaks the claim, the same words as the cover and title, in under 12 words. Subtitle appears on or up to 0.5 s before the first syllable (matches the brief).
- **INTERPRETATION** Second 1.2-2.0: the first hard number slams in (big number banner) and a contrast or open question is raised, so the viewer has a reason to stay for the explanation.
- **INTERPRETATION** Avoid: a long scene-setting sentence, a greeting, a recap of the title, a question that is not about the star.
- **INTERPRETATION** Hook must contain: a named star, one number or one contrast, one provocation. Test the first 2 s with the sound off: the viewer must still know who, what number, what is odd.
- **FACT** Our hits and misses show the same subject effect with the same intro structure (batch 23 Nov, 001-003 vs 004-009). Hook structure was not the visible variable. GAP: no retention data.

## 5. (c) Cut cadence and camera-distance variation plan

Structure: hard hook, then explanation, then final provocation and invite (brief). Target length 38-50 s, since our hits run 38-48 s (FACT) and top competitor medians range 27-50 s (slices 2, 3, 4). INTERPRETATION: length itself is undecided; keep to the story.

**Cadence (INTERPRETATION)**

| Segment | Time | Cut every | Panel count |
|---|---|---|---|
| Hook | 0-3 s | 0.8-1.2 s | 3 |
| Explanation | 3-34 s | 1.6-2.4 s, vary; never two equal-length shots in a row | 14-16 |
| Final provocation | 34-end | 2.0 s, one held hold of 1.5-2 s on the last line | 3-4 |

About 20-24 visual changes in 42 s. Mix hard cuts, whip cuts, push-ins. Cut on the VO breath so each pause carries a new image.

**Distance plan.** Each comic panel gets one of five frames. Rule: never repeat the same distance twice in a row; alternate wide and tight.

| Frame | Use | Length | Motion |
|---|---|---|---|
| Wide (stadium, bench, crowd, tunnel) | Set the scene; show scale (985 goals as a long wall of banners) | 1.8-2.4 s | Slow lateral drift 3-5% |
| Medium (player waist-up, two-shot) | Carry the explanation; interviews | 1.6-2.2 s | Slow push-in 4-6% |
| Close (face, hands, ball) | Emotion beat, the psychological point of the player story | 1.2-1.8 s | Push-in 8-12% |
| Extreme close (eyes, boot, trophy engraving, scoreboard digit) | The key fact or twist | 0.6-1.0 s | Hard push-in 15-20% or a punch zoom on the beat |
| Insert (map, table, comparison bar, headline paper) | Evidence | 1.0-1.6 s | Static plus the banner animation |

**Movement toolbox**
- **Push-in:** the default on every panel (3-12%); gives life to still comic art at 24 fps. Always alternate push-in and pull-out between neighbouring panels.
- **Whip pan or smear transition:** 3 to 4 frames, only between sections (hook to explanation, explanation to final). Maximum 2 per video.
- **Speed lines:** a radial speed-line overlay on extreme close-ups and on the number slam. 4-6 frames, not on every panel. Sound-free.
- **Shake:** 2-3 frames of 2-4 px on the impact word only.
- **Parallax:** two layers (player cutout and background) on wide frames.
- **Panel frame:** sometimes show a thick black comic border and a gutter that cracks open to reveal the next panel (one use per video, hook).
- **Do not** fast-cut every panel. Hold the extreme close-up for the line that needs it.

The brief asks for 10-30 s of comic-generated inserts per video at 24 fps (240-720 frames). INTERPRETATION: place generated motion inserts on the extreme-close and insert beats and on the interview-event reconstruction, and keep stills with push-ins for the rest.

**Visual references.** GAP: no observed grammar. Competitor animation items with reach are parody or star-led (Mbappe/Haaland animation hits 1.1-2.4M in slice 5), while generic kids-cartoon football rows have 5-46 views (FACT, slice 5). INTERPRETATION: our comic look must be star-specific and news-specific, not generic cartoon football.

## 6. (d) Stat banner system

**Which facts (INTERPRETATION, backed by section 2: stats inside a named event work better than abstract lists, slice 4).** Show 2-4 facts per video, never more. Each is one number and one noun:
1. The hook number (appears in the title too): e.g. 985 goals.
2. The gap or contrast number: e.g. 15 from 1,000; seventh place.
3. One context number: date, age, caps, fee, minutes.
4. Optional: one comparison (player vs rival or vs his own past).

Every number on screen must match the VO and the checked source. A fact appears when the VO says it, or up to 0.5 s earlier.

**Banner types**

| Type | Use | Position (9:16) | Size |
|---|---|---|---|
| Big number slam | Hook number; one per video, two at most | Centre, upper third, behind the player | Number 30-35% of frame width, one label line below |
| Lower third | Name plus role plus date; quote attribution for interview inserts | Bottom third, above the subtitle zone | One line name, one line detail |
| Corner counter | Running count (goals, caps, minutes) that ticks up with the VO | Top-left, below the platform UI safe zone | Small, numeral plus unit |
| Comparison bar | Two values, e.g. 985 vs 1,000 | Centre or lower | Two bars, animated fill, one label each |
| Quote card | Interview insert; real words only | Lower-centre | Quote marks as comic glyph, name below |

**Entry and exit timing (24 fps; INTERPRETATION).**

| Phase | Frames | Seconds | Motion |
|---|---|---|---|
| Entry | 6-8 | 0.25-0.33 | Slide in from the left or bottom with overshoot of 8%, settle in 2 frames |
| Hold | at least 36 | at least 1.5 | Static, slight 1% breathing allowed |
| Exit | 4-6 | 0.17-0.25 | Fast slide out or snap-scale to 0; no fade over 0.25 s |
| Big number slam | entry 4 frames | 0.17 | Scale from 160% to 100%, 2-3 frames of shake, speed lines |
| Corner counter | tick | per VO word | Number rolls up in 8-10 frames |

Timing with the VO: banner start = the VO word start minus 0 to 12 frames (0 to 0.5 s). This matches the brief: text appears at the same time or half a second before the voice. Banners must not overlap each other; one banner at a time except the corner counter.

**Style.** Heavy rough comic display type, similar to Impact but slightly torn; thick black outline, yellow or white fill, offset block shadow for depth, halftone dots in the shadow. One display face for numbers and headlines, one clean condensed face for lower thirds. The same style on every video (brief: stylistically standardised). Contrast check: each banner readable on a bright yellow background.

## 7. (e) Subtitle style

Evidence: none observed (GAP). The brief requires subtitles and key facts to appear together or up to 0.5 s ahead of the VO.

- **INTERPRETATION** Two lines at most, 3-6 words per card, break at phrase boundaries, not mid-phrase. Show numbers in the accent colour so they match the banner.
- **INTERPRETATION** Sit in the lower middle, above the platform UI zone (leave about 18-20% of the bottom free) and below the banners. Never cover the face in close-ups.
- **INTERPRETATION** Weight: heavy condensed sans, white fill, thick black outline, a short drop shadow. Not the comic display face (keep that for banners), so the two layers read as different jobs.
- **INTERPRETATION** Word-level emphasis: key word pops 110% for 4 frames, no karaoke bounce on every word.
- **INTERPRETATION** Lead time: card in = VO start minus 6-12 frames; card out = VO end plus 2-4 frames. Pause rule: during a VO pause the subtitle clears, so the pause is visible.
- **INTERPRETATION** Generate subtitles from the VO timing file (forced alignment), not by guess, so cards stay locked after edits.
- UK spelling and style: use "football", "pitch", "fixture", "quid" if money; use pounds or euros as in the source.

## 8. (f) Sound design: minimum, 1-2 accents per video

Evidence: none observed (GAP). The brief says sound transitions must be minimal, 1-2 accents where needed.

- **INTERPRETATION** Base: the VO only, clean, steady tempo. Optional very low bed (-26 to -30 LUFS under VO) with no melody; or none.
- **INTERPRETATION** Accent 1: a single low hit or "thud" on the big number slam (hook).
- **INTERPRETATION** Accent 2: one short riser or whoosh only for the section change into the final provocation, or a record-stop on a reveal. Use at most one of the two if the video is calm.
- **INTERPRETATION** No sound on every cut, no meme sounds, no stock laugh tracks. The interview inserts keep their original audio at full clarity, ducking the VO by 10-12 dB.
- **INTERPRETATION** Leave real silence of 0.2-0.4 s before the last line; it makes the final provocation louder.
- Loudness target for Shorts: about -14 LUFS integrated, true peak below -1 dBTP (INTERPRETATION; confirm against the platform's current guidance before the final).
- Rights: the brief calls for real interview audio and event video; check the source and licence per clip before publishing (not covered in the slices; see `sources_rights-ethics-uk.json`).

## 9. (g) Cover and first-frame rules

Evidence: none observed (GAP). Titles with reach (section 2) pair a clear name with a single claim.

- **INTERPRETATION** The cover and frame 1 show one extreme close-up of the star in comic style, and one number or one short claim, 3-5 words maximum. The title and cover must not repeat each other word for word: the cover carries the number, the title carries the sentence.
- **INTERPRETATION** Clear, not banal: no stock "SHOCKING" burst, no red arrow, no generic glow, no faces stacked in a circle. Depth through layered comic panel: player cutout with thick outline, halftone shadow, a torn paper strip carrying the number, offset block shadow.
- **INTERPRETATION** One focal point, one colour accent on the sitcom-yellow field. High contrast black outline. Readable at thumbnail size (about 120 px wide) and with a 1:1 crop in the profile grid.
- **INTERPRETATION** The first frame of the video equals the cover (same crop, same claim) so the grid and the player match. Keep the key content inside the central 80% to avoid UI overlap.
- **INTERPRETATION** Each of the 10 covers uses the same template with different star and number, so the series reads as one brand.
- **GAP** Our own cover effect on views is unknown (no impressions or CTR data).

## 10. (h) Description and CTA patterns

- **FACT** Competitors: most descriptions are empty or hashtag blocks. Official channels use one factual sentence, 3-4 hashtags, then follow links (slice 0). The two biggest hits use no hard CTA (slice 2). Slices 3 and 5 say no one uses a "next video" provocation; slice 4 says CTAs do not correlate with reach.
- **INTERPRETATION** Our pattern (3 to 5 lines):
  1. One factual sentence repeating the main claim with its number and date.
  2. One line of context or the source name (builds trust for news and quotes).
  3. One provocation question to the viewer, specific to the story (not "what do you think?").
  4. One pointer to the next relevant Short, by name.
  5. 3-5 hashtags at the end, none in the title.
- **INTERPRETATION** The last line in the video (VO and on-screen) asks the same question as the description, so the comment prompt is repeated twice. Hedge: no data says this raises comments.
- Facts in the description must match the video. State when a line is an opinion.
- If an item is satire or an AI reconstruction, label it. Slice 3 shows a competitor doing this for a satire video; for us, comic insert scenes are illustrations and should be labelled as such in the description (see `sources_rights-ethics-uk.json` for UK context).

## 11. (i) What we did wrong in 004-009 and 012 vs what worked (hedged)

All statements are INTERPRETATION unless marked FACT; our views are tiny, and publishing day, channel history, recommendation luck and thumbnail are unknown.

**Zero-ish: 004, 005, 006, 007, 008, 009, 012 (views 12, 11, 19, 28, 56, 26, 10; FACT)**
- Subject too niche or specialist for a stranger: a refereeing/Opta ruling (004), a coach of Uzbekistan (005), a card record and a coaching CV (006), an old Milan scene (007), an old fee (008), a Saudi club replacement (009), Miami health (012).
- Titles ask the viewer to know context first. They carry numbers (11, 9, 690, 67, 29, 120) but the numbers are not the surprising kind. 003's "985" is a number everyone knows is huge.
- Title long and flat: 11-13 words (FACT, 004-009 median about 12 words vs 8-9 in the strongest 24 Nov titles).
- Question titles in 004, 005, 012 gave no strong answer to feel; but questions also appear in hits 011, 017, 019, so the form is not the cause (FACT: 8 of 18 are questions).
- 012 shares the star (Messi) with a hit (011) but changes the angle to the club's internal fix. INTERPRETATION: a famous name does not rescue an angle nobody asked about.
- **GAP** Retention, CTR and traffic sources are unknown. These could show a hook, cover or recommendation problem, not a subject problem.

**What worked: 001-003, 011, 017, 019 (606-1,468 views; FACT)**
- Current, widely known names and a claim with an obvious yes/no stake: goal record (003), job decision (011), fall from a Ballon d'Or to seventh (019), a pundit's prediction vs the table (017), a Ukrainian icon for a Ukrainian audience (001, 002; INTERPRETATION: the UK-audience brief differs, so do not generalise these two).
- Short, high-contrast contradiction in the title ("WON... NOW SEVENTH?", "TIPPED UNITED TOP FOUR. NOW RELEGATION ZONE?").
- Best like rate among bigger videos: 019 at 2.52% (37 likes / 1,468 views; FACT). Still tiny.

**Middle: 013-016, 018 (201-893 views; FACT)**
- Big names with a smaller angle (Figo FIFA list, Figo Clasico guess, Modric age 41, Modric and Kane, Owen as Ballon d'Or judge). INTERPRETATION: named-figure plus a mild hook gives a middle result, so the number and the contradiction matter.

**Not a cause we can show:** emoji, question form, length, hashtags (we use none in titles; FACT from our titles) and day of upload (23 vs 24 Nov is confounded with emoji and subject mix).

## 12. Ten headline rules for the 10 flagship Shorts

1. **Pick famous, current subjects.** Flagships go to Messi, Ronaldo, Yamal, Kane, Musiala, Haaland, Mbappe or a top-tier current event. Niche angles (referee, coach CV, fee history) got 10-56 views in our data. (FACT for the numbers; INTERPRETATION for the cause.)
2. **Title = star + one hard number + one contradiction or open decision**, 7-10 words, no hashtag, no fake event. Model: 003, 019, 011.
3. **Put the same claim on the cover, in frame 1 and in the VO's first sentence.** Cover carries the number; title carries the sentence.
4. **Hook in 2 s:** big claim on screen at 0.0 s, VO in 0.3 s, first number slam by 1.2-2.0 s. Check it with sound off.
5. **Structure:** hard hook, explanation (one fact per beat, 2-4 facts in all), final provocation plus an invite to the next Short.
6. **Cut every 0.8-1.2 s in the hook and 1.6-2.4 s afterwards; never repeat the same distance twice in a row.** Wide, medium, close, extreme close, insert; push-in as the default, max two whip transitions, speed lines only on impact beats.
7. **One banner system:** big number slam, lower third, corner counter, comparison bar, quote card. Entry 6-8 frames with overshoot, hold at least 1.5 s, exit 4-6 frames; text appears with the VO word or up to 0.5 s before it.
8. **Subtitles:** 3-6 words per card, two lines at most, heavy condensed white with black outline, numbers in the accent colour, forced-aligned to the VO, cleared in pauses.
9. **Sound: VO only plus 1-2 accents** (a hit on the number slam; one whoosh or riser at the section change). Interview inserts keep original audio; duck the VO under them. Silence before the last line.
10. **Description = factual sentence + source + one specific question + named next Short + 3-5 hashtags.** For the 5 interview Shorts use only real quotes, label comic scenes as illustrations, and verify the licence of every clip. Treat every rule here as a hypothesis: our views are tiny, the visual sample was blocked, and the next 10 Shorts must be tracked (views, retention, click-through) to test them.
