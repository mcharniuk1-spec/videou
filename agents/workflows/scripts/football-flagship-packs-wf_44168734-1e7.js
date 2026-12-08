export const meta = {
  name: 'football-flagship-packs',
  description: 'Write 10 flagship Shorts packs (script, banners, scene slots, Codex prompts, publish metadata) then independently fact-check and fix each',
  phases: [
    { title: 'Write', detail: 'one pack per flagship video' },
    { title: 'Verify', detail: 'independent fact/quote/rules check with fixes' },
  ],
}
const H = '<VIDEO_OPS>/research/football100'
const R = H + '/v6/research'
const PICKS = [
  { f: 'F01', src: '030', player: 'Harry Kane', interview: true },
  { f: 'F02', src: 'X_yamal', player: 'Lamine Yamal', interview: true },
  { f: 'F03', src: 'X_messi', player: 'Lionel Messi', interview: true },
  { f: 'F04', src: '062', player: 'Vinicius Junior', interview: true },
  { f: 'F05', src: '034', player: 'Nico Paz', interview: true },
  { f: 'F06', src: 'X_ronaldo', player: 'Cristiano Ronaldo', interview: false },
  { f: 'F07', src: '058', player: 'Kylian Mbappe', interview: false },
  { f: 'F08', src: '064', player: 'Erling Haaland', interview: false },
  { f: 'F09', src: '024', player: 'Rodri', interview: false },
  { f: 'F10', src: '025', player: 'Ronaldinho', interview: false },
]
const SCHEMA = { type: 'object', properties: { f: { type: 'string' }, words: { type: 'number' }, est_seconds: { type: 'number' }, scenes: { type: 'number' }, images: { type: 'number' }, quotes_used: { type: 'number' }, issues: { type: 'array', items: { type: 'string' } } }, required: ['f', 'words', 'scenes', 'images'] }

const RULES = `HARD RULES
- Today is 2026-11-26. Use ONLY facts and exact quotes in ${R}/cand/<src>.json (and ${R}/SELECTION.md). You may web-search to re-verify or to fix a fact, but never invent facts, stats, dates or quotes. A quote may appear only word-for-word from the cand file's verified_quotes (state speaker, date, outlet; mark translated ones as "(translated)").
- Forbidden in ALL text we publish or put on screen: betting, bet, tips, odds, wager, gamble, gambling, bookmaker, accumulator, BeGambleAware, 'free tips'. Do not say what About Football is NOT. Do not mention injuries/illness (so e.g. leave Kane's ankle out), family, politics, religion, crime, violence, sex. Cheeky but never abusive; no claims about character beyond sourced behaviour.
- English, UK audience. Calm steady voice-over, ~2.6 words/s, 0.55 s pause between paragraphs.
- Real third-party footage is NOT used. Events are shown as original cartoon re-enactments ("sitcom-yellow" caricatures: round eyes, yellow skin, overbite, flat colours, 3px outline; recognisable by hair, kit colour, number, signature prop, name label; no real crests/logos/sponsors, no existing cartoon franchise characters).`
const WRITE = (p) => `You are the lead writer-director for flagship Short ${p.f} (${p.player}, source id ${p.src}; interview video: ${p.interview ? 'YES' : 'no'}) of the channel About Football (brand site aboutfootball.uk).
${RULES}
READ FIRST: ${R}/cand/${p.src}.json; ${R}/STYLE_FINDINGS.md; ${R}/LOCAL_METHODS.md; ${R}/WRITING_PLAYBOOK.md if it exists; the old script ${H}/scripts/${p.src}.json only as a rough draft (it has factual errors, see script_errors_found in the cand file); style prompts ${H}/codex/v3/CODEX_V3_REDIRECT.md and ${H}/v6/typo.py (font styles SLAM, NUM, RED, TAG, QUOTE, CAP).
STRUCTURE (mandatory): 1 HOOK (first sentence <=9 words, provocative, true; same claim as title and poster) -> THESIS (<=8 words, spoken again once mid-video and once at the end: a short repeated main idea) -> CONTEXT/personal background (psychology: who he is, how fans/media now see him, how he behaves; sourced) -> 2-4 FACT beats each with a stat banner -> ${p.interview ? 'QUOTE beat(s): 2-3 verbatim quotes as quote cards with attribution (speaker, date, outlet); the VO sets up and reacts, never paraphrases a quote as if said' : 'a TWIST beat (surprising contrast)'} -> final PROVOCATION (a question that splits fans) + CTA line inviting viewers to aboutfootball.uk for more football news, analysis and forecasts. Total VO 80-100 words, 10-13 lines, each line one sentence of 6-16 words, numbers written as digits in banners but as words that voice well in VO.
FILES to write under ${H}/v6/packs/${p.f}/ :
1) pack.json with this exact schema:
{"id","source_id","player","thesis","header_text" (<=22 chars on-screen series header e.g. "KANE FILE"),"title" (<=8 words, CAPS, star + number + contradiction, one emoji at end, no hashtag),
 "poster":{"headline":"2-5 words","badge":"max 3 words or null","scene_prompt":"full-bleed 1080x1920 comic poster prompt: caricature centre, one prop carrying the claim, fan reacting, depth via layered panels and speed lines, no frame, no generic burst/arrow clipart"},
 "lines":[{"i":1,"block":"HOOK|THESIS|CONTEXT|FACT|QUOTE|TWIST|PROVOCATION|CTA","vo":"...","pause_after":0.55,"scene":"S01","banner":null or {"type":"SLAM|NUM|LOWER|COUNTER|VS|QUOTE|BREAKING","text":"<=5 words","sub":"<=8 words or null","anchor_word":"word in vo it appears on","lead_s":0.0-0.5,"hold_s":1.5-2.4},"claim_ids":["c1"]}],
 "scenes":[{"id":"S01","kind":"POSTER|HOOK|PRESENT|BACKGROUND|REVEAL|QUESTION|BLACK_BEAT|QUOTE_SCENE|GAG|STAT_SCENE|REACTION|CTA","distance":"wide|medium|close|extreme-close|insert","lines":[1],"seconds":2.4,"motion":"push-in|pull-out|pan|whip|shake|colour-morph|parallax","palette_a":"#hex","palette_b":"#hex","images":[{"slot":"S01a","role":"start keyframe","prompt":"...","art_text":"<=5 words or null"},{"slot":"S01b","role":"end keyframe: same shot, changed expression/pose/colour so a cross-dissolve reads as animation","prompt":"...","art_text":null}],"speech_bubble":null or "exact verbatim quote words"}],
 "sfx":[{"line":2,"type":"hit|riser|whoosh","why":"..."}] (MAX 2 for the whole video, none during quotes),
 "music_mood":"short phrase","claims":[{"id":"c1","text":"...","type":"fact|stat|quote","source_url":"...","source_date":"YYYY-MM-DD","verbatim":true|false}],
 "quotes":[{"speaker":"","exact_words":"","translated":false,"outlet":"","date":"","url":"","line":0}]}
 Scene rules: 9-13 scenes, 12-24 image slots total; sum(seconds) = the VO runtime incl. pauses (about 38-46 s); cut every 0.8-1.2 s in the hook (use 2-3 very short scenes) and 1.6-2.4 s afterwards; never repeat the same distance twice in a row; include 1 QUESTION card (full-screen bold colour, one question 2-7 words), 1 BLACK_BEAT (one word, held 0.4 s), 1 REACTION, 1 GAG (one-second visual pun) and the POSTER as first frame. Characters/place stay the same across scenes. Keep top 12% and bottom 20% of every image free of lettering and key action (subtitles live there); key text inside x=60..900.
 Banner rules: 3-6 banners total; each exits in 4-6 frames after hold; appears at the anchor word or up to 0.5 s earlier; types vary; stat banners use real numbers from claims.
2) CODEX_PROMPT.md: a self-contained prompt for the image generator (Codex) listing for ${p.f}: the global style block (sitcom-yellow rules, 1080x1920 opaque PNG, full-bleed, no frame, safe zones, no logos), the cast sheet (names, hair, kit colour, number, prop, expressions), then every image slot with its full prompt, output path codex/v6/${p.f}/<slot>.png, and a final checklist. Explain that slot b is the same composition as slot a with a different expression/pose/colour grade, because the editor will animate by cross-dissolving, pushing in and colour-morphing.
3) publish.json: {"title":same as pack title,"header_text":"","description":"... (provocative, human tone; 1 factual paragraph with the source named, 1 specific question for comments, a hook line promoting aboutfootball.uk: more football news, deep analysis and forecasts, then the URL https://aboutfootball.uk ; one line 'Illustrations are cartoon re-enactments.'; official source URLs for event footage as 'Watch the original:' lines when available)","hashtags":["#Shorts", 3-5 relevant],"tags":[10-15 keywords],"pinned_comment":"question that splits fans","caption_language":"en","thumbnail_text":"same as poster headline","altitle_variants":[3 alternative titles]}
4) FACTCHECK.md: table claim id | text | source URL | date | verbatim? Then a list of the facts you deliberately left out and why.
Run a self-check: count VO words, estimate seconds = words/2.6 + 0.55*pauses, scenes seconds sum, forbidden-word scan (case-insensitive) over all three files, quote strings identical to the cand file. Fix problems. Return the schema.`

const VERIFY = (p) => `You are an independent fact-checker and compliance editor for pack ${p.f} (${p.player}) in ${H}/v6/packs/${p.f}/ (pack.json, CODEX_PROMPT.md, publish.json, FACTCHECK.md). You did not write it.
${RULES}
Do: (1) for every claim in pack.json open its source_url with WebFetch (or search) and confirm the claim and date; fix or delete anything unsupported, wrong, stale (<2026-11-26 developments that change the story) or defamatory; (2) confirm each quote is word-for-word in the cited page; (3) run a Python check: forbidden-word scan (betting|bet\\b|tips|odds|wager|gambl|bookmaker|accumulator|BeGambleAware) over all 4 files; VO word count 80-100; scene seconds sum within 1.5 s of VO runtime estimate; every line.scene exists; every banner anchor_word occurs in its vo; max 2 sfx; 9-13 scenes; slots unique; top/bottom safe-zone sentence present in CODEX_PROMPT.md; title <=8 words with one emoji; (4) read the voice-over aloud in your head: fix clunky sentences, make sure the hook, thesis x3, personal psychology beat and final provocation + aboutfootball.uk CTA are present; (5) make sure the description does not say what the brand is not, and promotes news/analysis/forecasts only. Apply all fixes directly to the files (keep JSON valid). Return the schema with issues = list of what you changed or could not fix.`

phase('Write')
const results = await pipeline(PICKS,
  p => agent(WRITE(p), { phase: 'Write', label: 'write-' + p.f, schema: SCHEMA }),
  (w, p) => agent(VERIFY(p), { phase: 'Verify', label: 'verify-' + p.f, schema: SCHEMA }).then(v => ({ write: w, verify: v })))
return results.map((r, i) => r ? { f: PICKS[i].f, w: r.write && { words: r.write.words, scenes: r.write.scenes, images: r.write.images }, v: r.verify && { words: r.verify.words, est: r.verify.est_seconds, scenes: r.verify.scenes, images: r.verify.images, issues: r.verify.issues } } : { f: PICKS[i].f, failed: true })
