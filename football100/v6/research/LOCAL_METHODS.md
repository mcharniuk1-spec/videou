# LOCAL_METHODS: writing and production methods we already own, mapped to 25-40 s football Shorts

Compiled 2026-11-26. Scope: only local sources (no web search, no third-party video downloads). Every "Source" line below is a local file I opened. Labels: FACT = read in a file; INTERPRETATION = my inference; ASSUMPTION = a number I chose for the template, not a measured rule.

## 0. Sources actually read

| ID | File | What it gave |
|---|---|---|
| S1 | `~/Documents/ArchFlow/content-engine/Popular_Expert_Creators_Techniques_and_Methods_Handbook.pdf` (text extracted; parts I, II.1-II.3, IV, V, App. A) | Hook taxonomy, 8-12 hook variants rule, psychological engines, 35-50 s beat bands, visual grammar, payoff rule |
| S2 | `.../content-engine/M2_Lab_Reels_v10_Final/Scripts/M2_Lab_Reels_v10_Scripts.md` | The spoken structure Hook / Status / Rehook / Mechanism / Takeaway / Bring Home / CTA, with target seconds and word counts |
| S3 | `.../content-engine/M2_Lab_Reels_v11_Visual/Scripts/M2_Lab_Reels_v11_Scripts.md` and `..._Symphony_Scripts.md`, `M2_Lab_Reels_v11_Visual/README.txt` | The 8-scene storyboard table (# / visual type / on-screen / VO / FX / seconds) |
| S4 | `.../content-engine/M2 Lab Audit.md` (sections 2, 4.4, 5.6) | The 5-beat replacement (Hook 0-3 s etc.), "hook must be a statement", ban on invented timings, verdict flags NOURG/GEN/NOPROOF |
| S5 | `.../content-engine/M2 Lab Content plan.md` | Card fields (Hook, Problem, Solution, Tool, CTA, Why now, Utility, Verdict, Proof, Risk), "names the stake on step one" device |
| S6 | `.../content-engine/M2Radar_Content_Engine_Full_Execution_Prompt_v4.md` (sections 21B, 22, 23, 31, 45) | Hypothesis object (hook + thesis + proof + CTA), traceability of script to references, frame table, scene JSON |
| S7 | `.../content-engine/m2 linkedin/writing-system/content-contract.md` and `START-HERE.md` | Claim/source IDs, claim states, protected text, hash, review passes |
| S8 | `.../m2 linkedin/runs/20261112-methodology-completion-v3/public/docs/LINKEDIN-WRITING-ARCHITECTURE.md` (v2.1) and `.../runs/20261112-practical-publications-v2/public/knowledge/writing/linkedin/practical-writing-contract.md` | Hook-to-payoff contract, argument and story routes, review passes, critical failure list |
| S9 | `~/.claude/skills/humanize-writing/SKILL.md`, `.../human-like-rewrite-with-fact-preservation/SKILL.md`, `humanize-writing/references/max-voice.md` | Humanize safeguards |
| S10 | `~/.claude/projects/-Volumes-MAXITO-Video-Operations/memory/feedback-video-editing-style.md` and `football100-plan.md` | Max's nine football editing rules (fact timing, 4-word subtitles, safe-joke limits) |
| S11 | Chat transcript `19dc6d32-d84b-4b09-b537-e4311d78f81d.jsonl` (user message at JSONL line 8807, dated 2026-11-23; relayed request of 2026-11-26) | Max's own description of the structure |

Not used: `~/Documents/<user>/core/wiki/projects/agent-infra` and `market-research`. FACT: `grep -il` for hook/script/writing/storytelling/thesis found no matching files there; both have only short `rules.md` files (16 and 10 lines). Skipped as instructed.

Not found: the M2 brand files `04-voice.md`, `06-formats.md`, `rules/typography.md` that S4 and S5 cite are not present under `content-engine` (find returned nothing). So brand rules are known only through S4 quotes. The Radar prompt v4 (S6) contains no "8 block" structure; it is a pipeline spec.

## 1. The M2 Lab "8-block" structure

### 1a. What Max actually wrote (S11, user message, 2026-11-23, Ukrainian)

> "Є хук, е, постхук, потім подивись структуру Reels відоса, які ми використовували для M2Lab Radar. Е, І аналогічно структуруй, там начебто мало бути 8 блоків, якщо я не помиляюсь. Роби ставки з гравцями, знову ж таки. А, якщо це про нещодавні інтерв'ю або реальні події, що відбулися нещодавно. У відео має бути головна теза, вона коротка, і це має повторюватися і розповідатися протягом всієї історії про контекст та факти, що наявні"

Same message, nearby: "Між абзацами має бути певна пауза. Музика має наростати, а переходи між блоками мають бути поступовими, з поступовою появою написів ... статистики стосовно гравця, але розділене на блоки, весь текст структурований."

The sentence about recent interviews is cut off in the transcript (the message ends mid-thought). FACT.

Relayed request of 2026-11-26 adds: "жорсткий хук, і він має бути в заголовку, він має бути зрозумілим, він має бути провокативним. Потім його роз'яснення, інформація. В кінці ще одна провокація і залучення користувача далі." Also: subtitles and key text appear "одночасно або на півсекунди раніше" than the voice.

Max hedged ("начебто", "якщо я не помиляюсь"). So "8" is his recollection, not a verified number.

### 1b. What the M2 files actually contain (FACT)

There is no file that names "8 blocks". Four related structures exist:

| Structure | Where | Count |
|---|---|---|
| Spoken script blocks: Hook, Status, Rehook, Mechanism, Takeaway, Bring Home, CTA (S2 header: "Structure: Hook -> Status -> Rehook -> Mechanism -> Takeaway -> Bring Home -> CTA") | v10 Scripts | 7 spoken blocks |
| Storyboard scenes per reel: "exactly 8 scene PNGs" per card, 16 cards x 8 frames = 128; "order matches VO 1:1" (S3 README) | v10 README, v11 README and scene tables | 8 scenes |
| Brand beats after the audit: Hook 0-3 s, Context 3-12 s, Proof 12-38 s, Verdict 38-50 s, Next step 50-60 s (S4 5.6) | M2 Lab Audit | 5 beats |
| Max's original card: seven scenes x 60 s, later cancelled by the audit as "a plan, not a universal retention formula" | Audit 5.6 | 7 scenes |

INTERPRETATION: Max's "8 blocks" most plausibly means the v10/v11 Radar reel layout: 7 named spoken blocks laid over an 8-scene storyboard. The 8-scene layout in v11 is: 01 hook, 02 number, 03 split/contrast, 04 waffle or chart, 05 stack or list, 06 flow, 07 bars or quote, 08 CTA. The extra scene comes from splitting Mechanism across two or three visuals. Confidence: medium-high. The audit's caution still applies: scene count and length "are chosen after writing the body, not fixed in advance" (S4 5.6). So for football the 8-block layout is a default, not a law.

### 1c. "ставки з гравцями": what it most plausibly means (INTERPRETATION, unconfirmed)

Most plausible: "make the stakes with the players", meaning state, for each player, what is at risk or to be won now (contract, place in the squad, trophy, Ballon d'Or race, reputation, World Cup spot). Evidence:

1. In M2 vocabulary a "ставка" is the stake. S4 defines the verdict flag NOURG as "нет ни даты, ни числа, ни ставки" (no date, no number, no stake). S4 also calls a hook "вопрос без ставки" (a question without a stake) and praises "понятную ставку" (a clear stake). S5 names "a numbered settings walkthrough that names the stake on step one" as a top forwarding device.
2. Max's phrase "знову ж таки" ("again") points back to something already asked, and the earlier football brief already asks for psychological factors and stakes of each footballer.
3. The sentence continues straight into "if this is about recent interviews or real events", which is about content, not gambling.

Less plausible alternatives: (a) betting or odds ("bets"). No file supports it, and the channel has a safe-joke and risk boundary (S10 bans jokes on doping, health, injuries, war, family, legal troubles). Do not use betting odds or gambling framing without Max's explicit confirmation. (b) "bets" as predictions ("I bet Yamal does X"). Possible as a CTA device only, if framed as a viewer prediction question, not a wager.

Working rule for scripts: every video states one concrete stake in the hook or block 2, with a date or a number.

## 2. Hook rules (merged from S1, S4, S6, S8, S10, S11)

1. The hook is the title and the first spoken line. Max: hard, clear, provocative, in the title (S11).
2. Length: spoken hook 0-3 s (S4: norm 0-3 s; the audit flagged 4-7 s hooks as a defect in 9 of 10 cards). At 2.6 words/s that is 7-9 words. S1 uses a 0-1.5 s interrupt then a 1.5-5 s promise; treat the first 1.5 s as the part that must work without sound.
3. Form: a statement, not a question, and no teaser (S4: "одно утверждение про процесс, без вопроса и без тизера"). Exception only when the question contains a stake.
4. Content: name the player, one stake, one number or date. If the line has no date, number or stake it fails the NOURG test (S4).
5. Hook-to-payoff contract (S8): the hook creates a debt the body must pay. If the hook promises "the reason", blocks 4-5 give the reason. If it names a number, the body states the scope of that number. S1 4.7 says the same.
6. Write the body evidence first, then 8-12 hook variants that differ by mechanism, not by synonyms (S1 4.4; S8 section 4: draft 2-3 openings for the same supported content). Pick one on relevance, specificity and truthfulness, not on drama.
7. One primary psychological engine and at most one secondary (S1 4.3). Football mapping (INTERPRETATION): Story or Belief challenge for a comeback or decline arc, Loss/risk for contract or form threats, Proof for stat-led takes, Identity for how fans see the player, Curiosity for a real unresolved question.
8. Hook families worth reusing (S1 App. A1): Contradiction, Outcome first, Failure story, News implication, Identity challenge, Comparison, Open question (with a stake). Not to be used: universal secret claims, unsupported market statements (S8).
9. Title and spoken hook should carry the same core phrase so the thumbnail, title and first sentence agree. Thumbnail text: 2-7 words plus at most 2-3 small comic comments (Max, 2026-11-23).
10. Hook text is a protected literal after approval (see section 5): editing it later requires re-checking its claim IDs.

## 3. Thesis-repeat rule

Source: Max (S11): a short main thesis "повинна повторюватися і розповідатися протягом всієї історії". Method support: S1 "micro-promises, micro-questions, micro-payoffs" every 10-20 s; S6 hypothesis object carries a "proposed thesis" distinct from the hook; S8 "one dominant pattern per post".

Rule proposed for football Shorts (ASSUMPTION on numbers, FACT on source of the principle):

- One thesis per video, 3-7 words, a claim about the player now, not a topic. Example shape: "[Player] is paying for [cause]" (placeholder, not a real claim).
- It appears at least 3 times in the spoken script: block 1 (inside the hook), block 3 or 4 (as the turn or echo), block 7 (resolved, with the evidence added). Block 8 may recast it as a question.
- Keep the same key noun phrase each time, but change the sentence shape and add one new fact each time. A bare copy-paste of the same sentence reads as filler; a recast with new evidence reads as a refrain.
- It appears on screen as a banner or sticker at the same moments, always in the same position and font style, so the viewer recognises it.
- Test: delete everything except the three thesis lines; the video should still say one coherent thing.

## 4. Pacing and pause rules

From Max (S10, S11) and the M2 material (S3, S4):

1. Pause between paragraphs (blocks): 0.55 s, the figure in the task brief and in the session summary of Max's earlier feedback (FACT that it was recorded as Max's standing rule; I did not find the original message). Inside a block, sentences end with a natural falling intonation and a short breath; keep the voice at a stable tempo (~2.6 words/s calm). Pauses mark a change of logic; intonation changes mark question, reveal and CTA.
2. Text and voice timing: caption or stat banner appears 0 to 0.5 s before the spoken word, never after it (Max 2026-11-26; S10 rule 1: fact visible when narrator says it, held at least 2 s). Do not show a number before its explanation by more than 0.5 s; the viewer must not see a name or figure with no context.
3. Subtitles: progressive reveal, about 4 words at a time over a few lines, never the whole sentence, spoken word highlighted (S10 rule 8). S1 4.6: captions are a reading interface, short chunks, stable hierarchy, high contrast.
4. One visual change per cognitive beat, not on a timer (S1 4.6). v11 scene lengths ran from 3.8 s to 13.5 s per scene; for 30-40 s football Shorts use 3-6 s per scene, matching block length.
5. Inserts at least 2.5 s each; smooth transitions (dissolve, push, match-action); punch cuts only on a music hit; fewer chaotic effects; music builds up (S10, S11).
6. Sound: transitions minimal, 1-2 sound accents per video only where needed (Max, 2026-11-26).
7. Do not fix timings in advance and then force text into them: S4 4.4 criticised invented timings. Use the table in section 7 as a budget; replace it with measured word timings from TTS or Whisper once the voice track exists (S10 rule 1).
8. FX vocabulary already defined in v11 (S3), reusable for banners: kinetic type with 80 ms stagger, number count-up 1.2 s ease-out, panels sliding or wiping in, nodes appearing in voice rhythm, 3% push-in on hook, final card fade 0.8 s.

## 5. Fact, claim-ID and protected-literal rules (S7, S8)

From the content contract and architecture:

1. Evidence packet before drafting: write the strongest supportable point in plain words; list what is known, who knows it, where it is recorded, what is unresolved (S8 section 2). If material is missing, choose a lower-burden pattern, not an invented detail.
2. Sources have stable IDs with locator, version or hash, observation date and rights/use limits. Claims link to source IDs and carry one state: `fact`, `opinion`, `interpretation`, `hypothesis` or `gap` (S7 "Website pack").
3. Adaptation for video: every spoken sentence and every on-screen stat or banner carries one or more claim IDs (`C01`...). Store them in the scene JSON next to `script_text` (S6 section 45 scene object has `script_text`, `script_role`, `overlay_text`, `reference_video_ids`; add `claim_ids`). Numbers keep numerator, denominator, unit, period, population, source and comparison basis (S8).
4. Protected literals: exact approved strings, numbers, names, dates and direct quotes are protected; they must be byte-identical in script, subtitle file, banner text and thumbnail. A direct quote needs speaker, date, outlet or video URL, timestamp and exact words; never paraphrase inside quotation marks, never fabricate (S8 critical failures: fabricated source, altered quotation or number).
5. Illustrative or worked material is labelled: v11 used SOURCE for researched figures and NOTE for illustrative ones (S3 README). For football: comic-style inserts are fiction and carry no claim ID; the real stat is on a banner with SOURCE.
6. Critical failure list (cannot be averaged out by a style score; S8): fabricated source or experience, unsupported causal promise, altered quotation or number, contradiction between caption and visual, unresolved permission for private material.
7. Video packs add source-linked spoken beats, on-screen slots, timing assumptions, captions, footage and rights, and actual export checks. Scripts do not prove footage exists or grant voice or likeness authority (S7 "Channel differences").
8. Hash discipline: freeze reviewed exact copy, record SHA-256 of the ordered slots; if design changes text or truncates meaning, return the slot for review (S7). Optional for Shorts, but cheap: hash the final `slots` JSON per video.
9. Review passes (S8 section 9): structure, evidence, voice, audience/interest, format. A second agent agreeing is not independent factual evidence.
10. Football-specific limits (S10): every claim must be sourced; no jokes on doping, health, injuries, war, family, legal troubles; friendly roast only; admiring and teasing tone.

## 6. Humanize-writing safeguards (S9)

1. Never invent personal experience, quotes, dates, metrics or specificity. Do not add invented emotion or stance to sound human.
2. Protect names, dates, numbers, quotes, citations, technical terms: unchanged unless a factual correction is requested. Exclude quoted text from rewriting.
3. Rewrite clusters (repetitive signposting, empty contrasts, fake objections, generic praise, inflated certainty, padded endings), not single words. Use a reverse outline: label every sentence's job and delete the ones with none (S8 section 5).
4. Preserve uncertainty; do not strengthen an unsupported claim; keep needed caveats ("reported", "according to").
5. Match tendencies, not phrases, of the voice sample; Max-voice profile is provisional and applies only to prose written as Max. For the channel voice use the plan in S10: British, intense, funny, easy English, comedian-style punch-up.
6. No detector scoring, no remote humanizer, no translation hops. Humanizing is editorial quality, not a claim of human authorship.
7. Output check (S9 second skill): preserved-claims list, flagged unsupported claims, notes on changed tone or structure. Run it after the humanize pass, before TTS.
8. Order of operations (S7 stage 5 and S8): draft from the evidence packet, then natural-language edit, then a diff of every protected literal against the claim ledger.

## 7. Ready-to-use script template: 30-40 s football Short mapped onto 8 blocks

Voice maths (ASSUMPTION, from the task brief): 2.6 words/s net speech, 0.55 s pause between blocks, 7 pauses = 3.85 s. Total length = words / 2.6 + 3.85 s. Words = (target seconds - 3.85) x 2.6. Sentence gaps inside a block are assumed to be included in the 2.6 words/s figure. Counts below exclude the on-screen title, banners and any real-quote audio (quote audio is the player's voice, not narration; budget its seconds separately and cut narration words to match, 2.6 words per second removed).

### 7a. Block map and budgets (three target lengths, all verified by script)

| # | Block (M2 name, scene type) | Job | 30 s words / start-end s | 35 s words / start-end s | 40 s words / start-end s |
|---|---|---|---|---|---|
| 1 | HOOK (hook) | Provocative claim naming player + stake + number or date; this is the title; thesis first appears | 7 / 0.00-2.69 | 8 / 0.00-3.08 | 9 / 0.00-3.46 |
| 2 | STAKES / STATUS (number) | What happened now, dated, with one hard figure; what the player stands to win or lose | 9 / 3.24-6.70 | 11 / 3.63-7.86 | 13 / 4.01-9.01 |
| 3 | REHOOK (split/contrast) | The turn: what the public believes vs what the data or the player's own words show; thesis echo | 8 / 7.25-10.33 | 9 / 8.41-11.87 | 11 / 9.56-13.79 |
| 4 | BACKGROUND / PSYCHOLOGY (stack or flow) | Personalised story: history, public attitude, behaviour pattern; the psychological factor | 10 / 10.88-14.73 | 13 / 12.42-17.42 | 15 / 14.34-20.11 |
| 5 | EVIDENCE (bars/number banner) | Key stat(s) as banners, paid off exactly as promised in the hook; one limit or caveat | 10 / 15.28-19.12 | 13 / 17.97-22.97 | 16 / 20.66-26.82 |
| 6 | VOICE / QUOTE (statement scene) | Interview videos: the player's real words, then one-line reaction. Non-interview videos: a second proof or a counter-point | 9 / 19.67-23.13 | 10 / 23.52-27.37 | 12 / 27.37-31.98 |
| 7 | TAKEAWAY (thesis resolved) | Thesis repeated with all facts attached; what it means for the player now | 8 / 23.68-26.76 | 9 / 27.92-31.38 | 10 / 32.53-36.38 |
| 8 | PROVOKE + CTA (cta) | One more provocation and a real question that needs an opinion; no "comment YES" bait (S1 4.7) | 7 / 27.31-30.00 | 8 / 31.93-35.00 | 8 / 36.93-40.00 |
| | Total words | | 68 | 81 | 94 |
| | Total length with 7 x 0.55 s pauses | | 30.0 s | 35.0 s | 40.0 s |

Check: 68/2.6 + 3.85 = 30.0; 81/2.6 + 3.85 = 35.0; 94/2.6 + 3.85 = 40.0. Times above computed from those numbers. Add 0.5-1.0 s end-card hold if wanted; that makes a 35 s script a 36 s file.

Interview version (5 videos with direct speech): in block 6 let the player's clip play 3-6 s (ASSUMPTION), shorten blocks 4 and 5 by the matching word count, and keep total at or under 40 s. Subtitle the clip word for word; the banner names speaker, date and source video.

### 7b. Fill-in skeleton (placeholders in square brackets; nothing here is a real claim)

```
TITLE / THUMBNAIL (2-7 words): [PLAYER] + [STAKE WORD]  (same noun phrase as the thesis)
THESIS (3-7 words): [PLAYER] [verb] [consequence]
STAKE: [what is at risk or to win], DATE/NUMBER: [fact, claim ID]

1 HOOK (7-9 w, <= 3.5 s)       [Statement: PLAYER + stake + number/date]. Thesis words appear here.
  [pause 0.55 s]
2 STAKES (9-13 w)              [What happened, when, one hard figure C01]. [What he stands to win or lose.]
  [pause]
3 REHOOK (8-11 w)              [Public belief] [turn: but ...]. Thesis echo, new fact C02.
  [pause]
4 BACKGROUND (10-15 w)         [One personal beat: history/attitude/behaviour pattern]. [The psychological factor in plain words.]
  [pause]
5 EVIDENCE (10-16 w)           [Stat C03 with unit, period, source]. [One limit or caveat.]
  [pause]
6 QUOTE or PROOF 2 (9-12 w)    [Lead-in, then exact quote C04 (speaker, date, URL, timestamp)] OR [second stat / counter-point].
  [pause]
7 TAKEAWAY (8-10 w)            [Thesis resolved with C01-C03 attached]. What it means now.
  [pause]
8 PROVOKE + CTA (7-8 w)        [One more provocation]. [One question that needs a real opinion.]
```

On-screen plan per block (one visual change per block, banners follow section 4 timing):

| Block | On-screen | Banner / FX (from S3 vocabulary) |
|---|---|---|
| 1 | Title in the comic display face, player art | Kinetic type, 80 ms word stagger, 3% push-in |
| 2 | Stake banner (date + number) | Number count-up 1.2 s; source tag last |
| 3 | Split: belief vs fact | Panel wipe L to R, highlight on the key word |
| 4 | Comic insert scene, 24 fps cells | Soft dissolve in; subtitle 4-word chunks |
| 5 | Stat bars or key-fact banner | Bars grow from 0, 120 ms stagger, value ticks up |
| 6 | Real clip or second proof; speaker label | Clip gets name and date banner |
| 7 | Thesis banner, same position as block 1 | Slide-in and hold at least 2 s |
| 8 | CTA card, one question | Chip bounce; fade-out 0.8 s |

### 7c. Acceptance checklist before voice and render

1. Hook 7-9 words (<= 3.5 s), contains player, stake, number or date, no question unless it holds a stake.
2. Thesis present at least 3 times (blocks 1, 3 or 4, 7).
3. Word count per block within the table; total words match target length by the formula in section 7.
4. Every sentence and banner has a claim ID with state `fact`, `opinion`, `interpretation`, `hypothesis` or `gap`; no `gap` stated as a fact.
5. Quotes exact, with speaker, date and source; none in quotation marks if not verified.
6. No jokes on the banned topics (S10); roast aimed at the situation or the game, not the person's health, family or legal troubles.
7. Humanize pass done; protected literals diffed unchanged.
8. Hook payoff check: blocks 4-5 deliver exactly what the hook promised.
9. After TTS: measure real word timings; move banners to 0-0.5 s before their word; each banner held at least 2 s; replace the budget in 7a with measured values.

## 8. Gaps and cautions

- GAP: the 8-block count rests on Max's recollection plus the v10/v11 8-scene layout; no file defines "8 blocks" by name.
- GAP: the 0.55 s pause and 2.6 words/s are the brief's numbers; I did not find a measured study or the original message for them in the files I opened. The M2 Lab Audit (S4, section 4.4) names invented timings as a defect, so these are budgets, not findings.
- GAP: S1 handbook performance and revenue claims are creator-reported and the handbook itself marks them contextual; I used only its structural methods.
- GAP: `04-voice.md`, `06-formats.md`, `rules/typography.md` (M2 brand rules) were not found locally; any brand rule above comes from the Audit's quotations.
- Football-specific facts, stats and quotes are not in these sources; they must come from the current news and interview research with claim IDs.
