# About Football Shorts — PLAYBOOK (v13)

One place for everything learned so far: script writing, editing, captions, description/title, QC, publishing and the feedback loop. Updated 2026-12-06 from our own 12 months of work (v1–v12 memory, `v6/research/WRITING_PLAYBOOK.md`, `v6/research/STYLE_FINDINGS.md`, `v12/research/BALLBLITZ_STYLE.md`, `v12/publish/metadata.json`) plus two web searches (see §12). Binding companions: `BRIEF.md`, `STORY_CRAFT.md`, `QUIZ_HOOK.md`.

Labels: **FACT** (observed/measured), **OWNER** (rule given by Max), **LESSON** (our own failure/success), **PRACTICE** (third-party creator advice — unverified), **GAP** (no evidence).

## 0. Evidence limits
- Our own view data are tiny (18 Shorts, 9,705 views in the Nov batch; median ≈ 470) — **FACT**. No retention/CTR data was ever read — **GAP**. All "what works" below is a hypothesis to be tested by §11.
- Third-party "best practice" numbers come from marketing blogs without methodology — **PRACTICE**. Use them as test ideas, not laws.
- Voice and music were never heard by a human in agent runs — **GAP**. Always disclose that in reports.

## 1. What our own channel says (FACT → LESSON)
1. Reach follows **subject**: a top-tier current name + one big claim won (Ronaldo "985 goals", Messi, Dembélé Ballon d'Or: 1,000–1,500 views each). Niche angles (referees, coaches abroad, old transfer fees) got 10–60 views. → Pick the most popular current personalities and one claim a stranger feels in a second.
2. Emoji vs no emoji is confounded with batch; **not a lever**. Duration (38–50 s) did not separate hits from misses. Hashtags *in the title* correlate with tiny channels. → Keep hashtags in the description, 3 max.
3. Channel top performers (Dec 2026): Messi, Yamal, Ronaldo, Mbappé, Dembélé titles.
4. Real-footage commentary channels (BallBlitz: 26 Shorts studied) open at frame 0 with a tight face/reaction + an open-loop caption, cut every ≈1.6 s (hard cuts ≈3.4 s), use word-pop captions and stat/proof cards, end on a punchline. We copy the grammar, not the content.

## 2. Topic and fact discipline
- Fresh (≤ 7 days), very popular people; story types: odds/probability vs outcome, rumour with status, record chase, contract/transfer, rivalry. Not already published (list in `BRIEF.md`).
- Every number: dated, named source, `facts.md` row (claim → URL → date). Odds = "snapshot per <source>, <date>"; model/market values are not predictions of ours. **No betting advice, no tips, no affiliate, no "bet" wording** (v6 rule; site risk flagged). Status pill: CONFIRMED / OFFICIAL / REPORTED / RUMOUR / MARKET. Rumours never in the first claim as fact; "reportedly" + source in the same sentence.
- Jokes target situations/statistics/decisions, never a body, family, health, legal trouble, war, doping (OWNER, safe-joke list).
- **LESSON (v9):** re-verify news facts on publish day; forward-looking mentions go stale (we dropped 3 stories). The quiz answer is the most perishable fact.
- Per character: one extra sourced background fact (origin/previous chapter) with a date — for the backstory beat and the archive clip.

## 3. Script (new default = quiz format, see `QUIZ_HOOK.md`)
Arc (8 beats): **1 Claim → 2 Question (A/B/C) → 3 Who is this (background) → 4 Expectation (dated number) → 5 Twist (real moment) → 6 Why (plain reason) → 7 Forecast (status + source + "My read:") → 8 Lock-in → silence → Reveal + dry closer + audience question.**
- 115–135 spoken words, 6–14 words/sentence (max 18), one number per sentence at the end, numbers spoken as words / shown as numerals, the number appears on screen **when it is said** (never before; hold ≥ 2 s) — OWNER rule 1.
- Write for the ear: contractions, active verbs, no filler ("so", "basically", "guys"), falling tone on options and on the reveal; pause (comma/period) before the twist.
- Humour: dry understatement, deadpan stats, callbacks. Provocation: a bold but provable framing with the number on screen. Never "shocking/incredible".
- Voice: Kokoro `bm_george`, storytelling energy, speed ≈ 1.04, −16 LUFS per line before the mix; words timed by faster-whisper; all HUD/captions retimed from measured timings (never from the plan).
- Each sentence has a `visual` intent (what must be SEEN) and optional `trigger_word` for a HUD card; no decorative footage under a specific claim; if no matching footage exists, **change the sentence, not the picture**.
- Closer: callback to the claim + a question the viewer can answer in a word ("Did you pick B?"). End on a high-arousal beat, not sadness.

## 4. Picture and editing
**Sources/footage** (LESSON v7–v9): real footage is the main flow; cartoon art only as b-roll. We hold no licence: every clip is logged in `provenance.json` with `rights: "uncleared – third-party broadcast footage; needs clearance or counsel decision"`. Highest resolution/fps available (≥1080p, ideally ≥1440p) so the 9:16 crop is not upscaled. Reject clips with visible betting-sponsor boards (bet365, Betway, Unibet … seen in v7 sources), other channels' watermarks or burned-in subtitles in the caption band — crop, blur or skip.
**Cut grammar:** first frame is the hero's tight face/gesture (a good first frame is also the cover — OWNER rule); new shot every ≈1.5–2.5 s in story beats, inserts ≥ 2.5 s when they carry a fact (OWNER 4); hard cuts on music hits/word boundaries, **dissolve / push / match-on-action** elsewhere (OWNER 2: no white flashes); the key action = tracked punch-in + short slow-mo on the strike frame (≥ 50 fps source native, else blended) with the tracked player sharp and the surroundings blurred (Apple Vision `vtrack` + One-Euro smoothing; no jitter). Zoom-ins/outs allowed on interviews and reactions (OWNER 9).
**Grade:** subtle S-curve, warm highlights/cool shadows, fine grain, soft vignette, identical across shots.
**HUD ("табло") — fly into the video:** scorebug, goal banner, player tag (follows the tracked player), stat row (count-up 1.2 s), prob/odds bars, rumour/transfer card, lower-third with date for archive clips, source card, end card. Palette/shape/motion in `BRIEF.md`. Never neon/glow. Safe zone x 48–1032, y 140–1500; right edge x>960 & y>1000 stays empty (Shorts buttons); bottom ≈420 px is YouTube UI.
**Palmier Pro:** assembly, grade, speed ramps, beat-synced cuts, audio keyframes (ducking), export — only the free tools; **never** `generate_*`, `upscale_media`, Magic Mask (cost credits). Recipe/pilot result: `PALMIER_RECIPE.md`. If Palmier is unreliable for a step, `build13.py` (ffmpeg) is the fallback; say which path produced each video.

## 5. Audio
- Mix: voice dominant; **music clearly audible** (≈ −10 dB under speech, −4 dB in pauses, 0.4 s fade-in, 1.8 s fade-out, duck attack ≥ 80 ms / release ≥ 350 ms), intense GTA-trailer-like or Latin-stadium energy **from open libraries only** (Mixkit/Pixabay/FMA CC0-BY/Incompetech); never the real GTA 6 or Shakira recordings (OWNER wants the energy, not the copyrighted track).
- SFX: **≤ 2 per video**, real recorded, quiet (card-ding at reveal: default −16 dB relative to the voice, clamp ≤ −14 dB, attack ends ≥ 0.12 s before the reveal word; one strike thud / crowd swell / whoosh). **No beeps, no 8-bit, no synth stabs** (OWNER v5/v11); no alarming hits at scene starts.
- Think pause: voice silent 2.5 s, music at gap level — it is part of the design, do not trim.
- Final: −14 LUFS, −1.5 dBTP, AAC 256 k master; upload copy ≤ 9.4 MB (browser upload tool limit ≈10 MB). Verify with `loudnorm` + `volumedetect`.

## 6. Captions (burned-in) and subtitles (track)
**Burned-in (OWNER v13):** plain, **Impact**, white, black outline ≈ 6–8 px + soft shadow, ALL CAPS, 2–4 words per card, progressive reveal, centre-lower (y ≈ 1160–1420), **plain white only — no yellow highlight** (fix round 2026-12-07; gfx `subtitle_hi: "white"`), names never split across two cards, no captions under the hook title (first 2 s), words already shown by a hero number are dropped from the overlapping card, no glow, no colour cycling, no emoji. Text equals the spoken words exactly; appears ≤ 0.1–0.3 s before the word, never after; ≤ ≈ 20 characters/s; legible muted; contrast ≥ 4.5:1; never over the HUD or the face of the tracked player (move band up/down within the safe zone if needed). During the large quiz card (options read aloud) and the think pause the band is empty — the card is the text.
**Closed-caption track (new, best practice PRACTICE):** also produce `<id>.srt` from the measured word timings (phrase cues, ≤ 42 chars/line, ≤ 2 lines, integer-ms timestamps, no overlaps, ≥ 300 ms, inside the video duration, display spellings; build13 `srt_check` fails the build on an invalid file) for upload in Studio → Subtitles. It gives YouTube clean text for search/accessibility and lets viewers turn captions on without covering our burned-in text; keep the burned-in version as the visual style.

## 7. Title, description, tags, comment (publishing copy)
Title (OWNER/LESSON): 1 star name + 1 stake + 1 number, statement form; front-load the name; **≤ 60–70 characters so it is not cut in the feed** (v12 titles ran longer — shorten); CAPS house style; one emoji at most (not a lever); no hashtags in the title; no "shocking". The title and the first spoken line share the same core phrase. Quiz Shorts may end the title with a question mark only when the question is the hook.
Description template (first ≈125 characters appear before "…more" — put the keyword + hook there):
```
{Hook sentence with name + number}. Can you pick the right answer? A, B or C — the answer is in the video.   <- no spoiler

{2–3 sentences: dated facts with named sources, same numbers as the video; odds/model figures labelled "snapshot, source, date"}
Next: {next dated fixture/decision}.

{Audience question — different from the video's closer}

Prices and odds are market snapshots for information only, with the source and date shown in the video. They are not betting advice.   <- only if the story shows odds/prices
(no odds: "Model figures and statistics are third-party snapshots for information only, with the source and date shown in the video. They are not betting advice.")
Footage: uncleared third-party broadcast footage, used for commentary; credits and takedown on request. Voice is AI-generated.   <- never call the footage "licensed"
{publish.standins line, if stand-in footage is used}

More football news and stories: https://aboutfootball.uk
#Shorts #{Player} #{Club or League}                     <- max 3 hashtags (YouTube shows the first 3)
```
Tags: ≤ 8 (player, club, topic, "football shorts") — low value, never keyword-stuffed. **Pinned comment** (prepare text in `publish`): the question + "Answer is in the video — drop your pick (A/B/C) and why" (no bait phrases). Studio settings: AI-generated/altered content = **Yes** (realistic synthetic voice), Not made for kids, Visibility Private → Public only after Checks are clean; never click Verify. Optional: YouTube's native **poll sticker** (2 options only, mobile app) is *not* used because our quiz has 3 options baked into the video — PRACTICE. Custom thumbnails for Shorts are limited; the video's first frame is the cover.

Pinned comment (fix round 2026-12-07): never contains the answer letter or value; default "Which did you pick: A, B or C? Tell me why." — build13 replaces a leaking pin and logs it. Name a bookmaker only as a dated source of a price, never as promotion (build13 warns on betting-brand names).

## 8. QC checklist (look, don't assume) — LESSON v9: a numeric checker cannot see visual defects
1. Contact sheet + frames at every sentence start/middle/end (Read the PNGs): the picture shows what is said; the tracked player is the named player; no black frames; no stray source watermarks/subtitles/betting boards; blur edges clean; HUD inside safe zone; captions legible and not covering the subject.
2. Quiz: answer not visible before reveal; letter spoken = letter highlighted = JSON; think pause ≈ 2.5 s silent.
3. Audio: −14 LUFS, true peak ≤ −1.5, music audible, ≤ 2 SFX, no clipping.
4. Facts: each claim in `facts.md` with source URL + date; re-check on publish day; opinions labelled "My read:".
5. Format: 1080×1920, 30 fps CFR, H.264 High yuv420p, duration 48–58 s, upload copy ≤ 9.4 MB, first frame = hook + hero.
6. Rights/disclosure: `provenance.json` complete; description matches reality (do not claim "illustration" when it is footage — v11 fix).
Report what was **not** verified (voice/music never heard by a human).

## 9. Publishing protocol (Studio lessons)
Only when Max asks. Own browser tab only (one agent hijacked the user's tab). One agent per ≤ 4 videos. Run `find "file input"`, wait ≈ 5 s, then `file_upload`; type title/description inside the wizard, then **verify on `/video/<ID>/edit`** (description typed inside the wizard once did not persist). Never press Escape in the upload dialog; dismiss the hashtag popup by clicking the header; per-row Visibility dropdown → Public; screenshot to find the moving Publish button; stop on "Daily upload limit reached" (≈ 10 uploads/day; thumbnails ≈ 7/day). Save ids in `publish/published_v13.json`.

## 10. Series identity (consistency)
Same palette, same HUD kit, same first-frame logic, same quiz card, same end card (`ABOUT FOOTBALL · aboutfootball.uk`, ≤ 1.2 s), constant small watermark top-right clear of Shorts buttons. A viewer should recognise the format in one second. Keep the format stable for ≥ 10 videos before judging it.

## 11. Feedback loop (to fill from YouTube Studio analytics after 48 h and 7 d)
Log in `v13/PERFORMANCE_LOG.md` (one row per video): id, title, quiz type, correct letter, length, hook type, views, **viewed vs swiped away %, average % viewed, retention at 3 s / 15 s / end, replays/loop rate, likes, comments (count + how many answered A/B/C), shares, subs gained**.
Questions to answer with the first 10 quiz videos vs v12 (no quiz): (a) does the question lift 3-second hold and average % viewed? (b) do comments increase and do they contain answers? (c) does the think pause cause a drop (look for a dip at T)? (d) does letter position matter? (e) does title length ≤ 60 beat longer titles? Decision rule: change one variable at a time, ≥ 8 videos per arm; hints with < 1,000 views are noise (FACT: our data are small). Update this playbook from results, remove rules that fail, never present a hypothesis as proven.

## 12. Sources for third-party practice (PRACTICE, unverified)
- Hook and first 3 s dominate retention; show the payoff early; end with a twist/callback; test lengths 15–35 s (but our owner wants 48–56 s with a story — we test it): [Hook Engineering (DEV)](https://dev.to/bulkdl/hook-engineering-the-science-of-the-first-3-seconds-in-short-form-video-2026-2jp9), [vidIQ — viral hooks](https://vidiq.com/es/blog/post/viral-video-hooks-youtube-shorts/), [Opus — hook formulas](https://www.opus.pro/blog/youtube-shorts-hook-formulas), [Opus — length/retention](https://www.opus.pro/blog/ideal-youtube-shorts-length-format-retention).
- Loop-friendly endings (last frame flows into the first) raise rewatch; viewed-vs-swiped is the first gate: [vidIQ — Shorts algorithm](https://vidiq.com/tr/blog/post/youtube-shorts-algorithm).
- Quiz/guess-then-reveal: question → guess → timer → reveal; the wait keeps viewers to the end and the reveal prompts replays and comments (claims such as "3–5× comments" are unsourced): [Typito — quiz reels](https://typito.com/blog/quiz-reels-trend-report-boost-engagement/), [Ghostshorts — quiz videos](https://ghostshorts.com/blog/how-to-make-quiz-videos-for-tiktok-and-youtube-shorts-2026). Official: YouTube Shorts poll sticker, two options: [YouTube blog — interactive Shorts](https://blog.youtube/creator-and-artist-stories/grow-youtube-channel-interactive-shorts/).
- Search found no usable guidance on captions/description/title specifics — §6–7 are our own conventions + general YouTube practice (SRT upload, first lines of the description, 3 hashtags).

## 13. What earlier videos missed (now adopted) — checklist for the batch
- Hook at frame 0 with a question + options (new). ☐ in all 10.
- Closed-caption `.srt` per video. ☐
- Pinned-comment text + audience question in the description. ☐
- Title ≤ 60–70 chars, name first. ☐
- Description: hook in the first 125 chars, dated facts, 3 hashtags, true disclosures. ☐
- Loop-friendly last frame. ☐
- Picture = words verified by frames. ☐
- Betting-sponsor boards/watermarks removed from footage. ☐
- Performance log started. ☐
