export const meta = {
  name: 'football-candidate-research',
  description: 'Per-candidate fresh-news check, verified direct quotes, footage rights, psychology profile for 21 existing videos + 5 fresh star stories; then ranking',
  phases: [
    { title: 'Candidates', detail: 'one agent per video or fresh story' },
    { title: 'Rank', detail: 'pick 10 (5 with interview quotes) + 2 extras' },
  ],
}
const ROOT = '<VIDEO_OPS>/research/football100'
const OUT = ROOT + '/v6/research/cand'
const RULES = `HARD RULES: today is 2026-11-26. Use WebSearch/WebFetch for CURRENT facts. Never invent facts, stats or quotes: a direct quote is allowed only if you saw its exact wording in a named source (give URL, outlet, date, speaker, language; mark if translated). Do NOT download third-party video files; only record URLs and the rights position. Content must stay cheeky but never abusive; nothing about injuries, illness, family, politics, religion, crime or betting. Write files only under ${OUT}/.`
const EXISTING = [23, 24, 25, 27, 28, 29, 30, 32, 34, 40, 43, 47, 50, 57, 58, 62, 64, 67, 75, 81, 85]
const FRESH = [
  { id: 'X_messi', who: 'Lionel Messi (Inter Miami / Argentina)', note: 'Find the 2-3 freshest genuinely newsworthy Messi stories of the last 14 days (e.g. Argentina staff-job talk, Miami, contract, World Cup 2026 aftermath, MLS Cup, awards).' },
  { id: 'X_musiala', who: 'Jamal Musiala (Bayern / Germany)', note: 'Find freshest Musiala stories of the last 14 days (return from injury is NOT allowed as a topic if it is about the injury itself; use performance, contract, tactical or reputation angles).' },
  { id: 'X_ronaldo', who: 'Cristiano Ronaldo (Al Nassr / Portugal)', note: 'Find freshest Ronaldo stories of the last 14 days (goals record, contract, Portugal, club).' },
  { id: 'X_yamal', who: 'Lamine Yamal (Barcelona / Spain)', note: 'Find freshest Yamal stories of the last 14 days, incl. Ballon d\'Or / ESPN ranking debate.' },
  { id: 'X_kane', who: 'Harry Kane (Bayern / England)', note: 'Find freshest Kane stories of the last 14 days (goals, records, trophies, England).' },
]
const CAND_SCHEMA = {
  type: 'object',
  properties: {
    id: { type: 'string' }, subject: { type: 'string' }, file: { type: 'string' },
    star_power: { type: 'number' }, freshness: { type: 'number' }, quote_quality: { type: 'number' }, story_arc: { type: 'number' }, comic_potential: { type: 'number' },
    newest_fact_date: { type: 'string' },
    script_errors_found: { type: 'array', items: { type: 'string' } },
    verified_quotes: { type: 'number' }, interview_ready: { type: 'boolean' },
    one_line_story: { type: 'string' }, hook_title_best: { type: 'string' },
  },
  required: ['id', 'subject', 'file', 'star_power', 'freshness', 'quote_quality', 'story_arc', 'comic_potential', 'verified_quotes', 'interview_ready', 'one_line_story', 'hook_title_best'],
}
const SPEC = `Produce ${OUT}/<id>.json with keys:
- id, subject, headline_fact (<=25 words), key_facts: array of {fact, source_url, source_date, confidence} (>=6; include 3-5 numeric stats suitable for on-screen banners),
- newest_development: what changed in the last 7-14 days vs our script (or null),
- script_errors_found: list any claim in our existing script that is wrong, outdated or unverifiable (existing videos only),
- verified_quotes: array of {speaker, exact_words, language, translated(boolean), date, outlet, url, context}. 3-8 entries if they exist; fewer is fine; NEVER paraphrase into quotes,
- event_footage: array of {description, official_owner (club/broadcaster/federation), url, rights_note}. We will NOT download or embed it; note the safest way to cover it (link, original comic re-enactment, verbatim quote card),
- psychology_profile: {background (3-5 sourced beats), career_arc, public_attitude_trend (how fans/media view the person now vs 12 months ago, with evidence), behaviour_patterns (sourced: how they talk, react, handle pressure), tension_or_stakes (what the player stands to win/lose right now)},
- hook_titles: 5 provocative but truthful titles of <=8 words in caps with one emoji at the end,
- ending_provocation: 3 options (a question that gets comments),
- scores 1-5: star_power, freshness, quote_quality, story_arc, comic_potential (justify each in one clause),
- interview_ready: true only if >=2 verified exact quotes exist from the last 60 days that fit the story.
Return the summary schema.`

phase('Candidates')
const existingP = EXISTING.map(n => {
  const k = String(n).padStart(3, '0')
  return agent(`You research candidate video ${k} for a UK-audience football Shorts channel (About Football, 18+). ${RULES}
First read our local files: ${ROOT}/scripts/${k}.json (voice-over lines), ${ROOT}/publish/metadata_v2/${k}.json (title/description). Identify the main player(s)/person and the story. Then search the web for the CURRENT state of that story (what happened after our script's date; our news pack is from about 2026-11-15..23). ${SPEC.replace(/<id>/g, k)}`, { phase: 'Candidates', label: 'cand-' + k, schema: CAND_SCHEMA })
})
const freshP = FRESH.map(f => agent(`You research a FRESH story (not in our 80 scripts) about ${f.who} for a UK-audience football Shorts channel (About Football, 18+). ${RULES}
${f.note} Pick the single best story and research it fully. Use id "${f.id}". ${SPEC.replace(/<id>/g, f.id)}`, { phase: 'Candidates', label: 'fresh-' + f.id, schema: CAND_SCHEMA }))
const all = (await Promise.all([...existingP, ...freshP])).filter(Boolean)
log('candidates researched: ' + all.length)

phase('Rank')
const rank = await agent(`You are the editorial chief. Inputs: ${OUT}/*.json (${all.length} candidate files) and ${ROOT}/v6/research/our_stats.json (view counts of our already-published Shorts: tiny audience, so treat as weak signal: star names + a direct question title in the title did best; Dembele Ballon d'Or 1468, Messi staff job 1224, Ronaldo 985 goals 1240, Owen 1055).
Task: choose the 10 best videos to produce as flagship, weighting: star relevance (Messi, Yamal, Kane, Musiala, Ronaldo, Mbappe, Haaland first), freshness (<=10 days of news is best), clear personal story arc with psychological depth, safe + verifiable facts, comic-scene potential, and diversity (not 10 of the same player; at most 2 per player). Choose 5 of the 10 as 'interview' videos: each needs >=2 verified exact quotes, newest first, that can be used as text quote cards with attribution (no third-party video is downloaded; footage is covered by original comic scenes and linked sources). Add 2 reserve picks (for extra interview-eligible news if fewer than 5 qualify).
Verify yourself: re-open at least 8 of the quote source URLs of your picks with WebFetch and confirm exact wording; drop any quote that fails.
Write ${ROOT}/v6/research/SELECTION.md (table: rank, id, player, story, why it wins, interview yes/no, quotes, newest fact date, risks) and ${ROOT}/v6/research/selection.json with {"picks":[{"id","player","story","interview","reason"}],"reserve":[...],"rejected_notable":[{"id","reason"}]}. Return the picks.`, { phase: 'Rank', label: 'selection', schema: { type: 'object', properties: { picks: { type: 'array', items: { type: 'object', properties: { id: { type: 'string' }, player: { type: 'string' }, story: { type: 'string' }, interview: { type: 'boolean' } }, required: ['id', 'player', 'story', 'interview'] } }, reserve: { type: 'array', items: { type: 'string' } }, quotes_rechecked: { type: 'number' }, quotes_failed: { type: 'number' } }, required: ['picks'] } })
return { candidates: all.map(c => ({ id: c.id, subject: c.subject, s: [c.star_power, c.freshness, c.quote_quality, c.story_arc, c.comic_potential], q: c.verified_quotes, iv: c.interview_ready, errs: (c.script_errors_found || []).length })), rank }
