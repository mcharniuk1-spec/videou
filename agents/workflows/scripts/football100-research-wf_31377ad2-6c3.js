export const meta = {
  name: 'football100-research',
  description: 'Collect ~1000 deduplicated football news items and verified fact packs for every 21st-century Ballon d\'Or winner',
  phases: [
    { title: 'News sweep', detail: '40 lane agents collect latest news with source URLs' },
    { title: 'Ballon d\'Or packs', detail: '14 winners: fact pack, then adversarial verification' },
    { title: 'Dedupe and rank', detail: 'cluster overlapping items, rank sources by detail' },
  ],
}

const ROOT = '<VIDEO_OPS>/research/football100'
const TODAY = '2026-11-20'

const LANES = [
  'Premier League: Arsenal, Chelsea, Liverpool, Manchester City', 'Premier League: Manchester United, Tottenham, Newcastle, Aston Villa',
  'Premier League: Brighton, West Ham, Everton, Brentford, Fulham, Crystal Palace', 'Premier League: other clubs, promoted clubs, relegation fight',
  'EFL Championship and English lower leagues, FA Cup, Carabao Cup', 'Premier League managers: sackings, appointments, press-conference rows',
  'La Liga: Real Madrid', 'La Liga: Barcelona', 'La Liga: Atletico and the rest', 'Serie A: Juventus, Inter, Milan, Napoli, Roma',
  'Serie A: the rest and Italian scandals', 'Bundesliga: Bayern Munich and Dortmund', 'Bundesliga: the rest and 2. Bundesliga',
  'Ligue 1: PSG and the rest', 'Champions League league-phase stories', 'Europa League and Conference League stories',
  'International football: World Cup 2026 aftermath and national-team news', 'International football: qualifiers, Nations League, friendlies, national-team managers',
  'Transfers: done deals and loans of the last 3 months', 'Transfers: rumours, contract rows, free agents, January window talk',
  'Transfers: record fees, wages, agents, clause rows', 'Scandals, legal cases, bans and disciplinary hearings (facts only, no speculation)',
  'Referees, VAR controversies and rule changes', 'Fans, stadiums, protests, ownership and takeover stories',
  'Records, milestones and statistics of the season so far', 'Young talents and breakout players', 'Veterans, comebacks, late-career moves and retirements',
  'Ballon d\'Or 2026 race, awards and player of the year talk', 'Ukraine and Eastern Europe football (Ukrainian players abroad, Shakhtar, Dynamo, national team)',
  'Brazil and South America football', 'Argentina, Uruguay, Colombia and Copa Libertadores', 'Saudi Pro League, MLS and other money leagues',
  'Africa and Asia: AFCON, stars in Europe', 'Women\'s football: top stories', 'Portugal, Netherlands, Belgium, Turkey, Scotland leagues',
  'Football business: broadcasting, finance, FFP/PSR, sponsorship', 'Viral moments, funny incidents and memes of the last 6 weeks',
  'Interviews and quotes that went viral in the last 8 weeks (with YouTube video links)', 'Coaches and tactics: history of clubs and managers behind the current stories',
  'Club history angles tied to current news (derbies, anniversaries, trophy droughts)',
]

const NEWS_SCHEMA = {
  type: 'object',
  properties: {
    count: { type: 'number' }, path: { type: 'string' },
    domains: { type: 'array', items: { type: 'string' } }, note: { type: 'string' },
  },
  required: ['count', 'path', 'domains'],
}

const lanePrompt = (lane, i) => `You collect football news for a video series. Today is ${TODAY}. Lane ${i + 1}: ${lane}.

Goal: find about 28 DISTINCT, real news stories in this lane, strongly preferring the last 45 days (older only as background). Use WebSearch (load it with ToolSearch "select:WebSearch" if needed) and the web-fetch agent or WebFetch to open the source pages. Prefer detailed public sources: BBC Sport, The Guardian, Sky Sports, ESPN, The Athletic, official club and federation sites, Reuters, AP, Marca, AS, Gazzetta, Kicker, L'Equipe, Transfermarkt, Fabrizio Romano. Each item needs a URL that you actually opened or saw in a search result.

Rules:
- Facts only from sources you saw. Never invent a quote, score, fee, date or name. If unsure, leave it out or set "confidence":"low".
- No two items about the same event. Choose different events inside your lane.
- Do not copy article text. Write short paraphrased facts.
- Mark sensitive items (injury, health, doping, legal case, family, war) with "sensitive":true; these may be used as news but not as jokes.
- Add a "background" field: 1-2 verified sentences of history (club, coach, player career) that give the story context.
- Add "footage_terms": 2-4 YouTube search phrases that would find clean footage (match highlights, press conference, interview) for the story.

Write a JSON array to ${ROOT}/news/lane_${String(i + 1).padStart(2, '0')}.json (use the Write tool). Each element:
{"headline","date":"YYYY-MM-DD","source_domain","url","entities":["..."],"facts":["fact 1","fact 2","fact 3"],"background":"...","angle":"scandal|win|transfer|coach|record|history|viral|business","sensitive":false,"footage_terms":["..."],"confidence":"high|medium|low"}

Return count (items written), the file path, the list of source domains you used, and a one-line note on gaps. If you find fewer than 28 real items, return what you have; do not pad.`

const BO = [
  ['Luis Figo', 2000], ['Michael Owen', 2001], ['Ronaldo Nazario (R9)', 2002], ['Pavel Nedved', 2003], ['Andriy Shevchenko', 2004],
  ['Ronaldinho', 2005], ['Fabio Cannavaro', 2006], ['Kaka', 2007], ['Cristiano Ronaldo', '2008, 2013, 2014, 2016, 2017'],
  ['Lionel Messi', '2009, 2010, 2011, 2012, 2015, 2019, 2021, 2023'], ['Luka Modric', 2018], ['Karim Benzema', 2022], ['Rodri', 2024], ['Ousmane Dembele', 2025],
]

const BO_SCHEMA = {
  type: 'object',
  properties: { name: { type: 'string' }, path: { type: 'string' }, flags: { type: 'number' }, note: { type: 'string' } },
  required: ['name', 'path'],
}

const boPrompt = (n, yrs) => `Build a verified NEWS pack about ${n} (Ballon d'Or winner: ${yrs}) for a 30-40 second comedy-news football Short. Today is ${TODAY}. The video is mostly about WHAT HAS HAPPENED TO HIM LATELY: current club or role, current career, current life, and everything newsworthy in the last 90 days (older only if it explains a current story). Light context only: at most 3 sentences about his past. The tone is both admiring and cheekily teasing, so collect material for praise AND for friendly roasting of his past or his present.

Use WebSearch (ToolSearch "select:WebSearch" if needed) and page fetches. Prefer detailed public sources (BBC Sport, The Guardian, Sky Sports, ESPN, The Athletic, Reuters, official club sites, quality local press, Transfermarkt). Collect:
1. recent_news: AT LEAST 10 distinct dated stories from the last 90 days (as many as you can find, up to 20) about him, his current club or team, his current job, business, media work, social-media moments, interviews, awards, results and stats. Each: {date, headline, facts[2-3 short paraphrased facts], source_url, source_domain, tone:"praise"|"roast"|"neutral", sensitive:true|false}. Mark injury, health, doping, legal, family, war topics as sensitive:true (usable as news, never as jokes).
2. now: where he is and what he does today (club or role, contract, this season's results and numbers, what people are saying), as of ${TODAY}.
3. quick_context: max 3 verified sentences on his past (trophies, Ballon d'Or season numbers).
4. roast_past: 5-8 friendly teasing angles from his public past (famous quirks, gaffes on the pitch, hair, celebrations, rivalries, transfers, trophy droughts, social-media moments). roast_now: 4-8 teasing angles from the recent news. praise: 4-6 genuine praise angles with a verified number. Facts must be documented; never invent or exaggerate a claim about a real person.
5. no_joke_topics: list the topics writers must not joke about (doping, health, injuries, war, family, legal troubles).
6. viral_moments: 3-5 recent or classic interview/press-conference moments with YouTube links, what makes them provocative, timestamp if known.
7. footage_terms: 6-10 YouTube search phrases for clean footage (recent matches, goals, celebrations, interviews, press conferences) and which are likely to carry watermarks or burned-in subtitles.
8. flipbook_ideas: 4-6 hand-drawn cartoon gag ideas (2-second caricature insert, no health or family jokes) tied to the recent news.
9. image_reference_notes: signature look, current look (hair, beard), kit colours, expressions, signature pose.

Write JSON to ${ROOT}/bo/${n.toLowerCase().replace(/[^a-z0-9]+/g, '_')}.json with keys: name, years, recent_news, now, quick_context, roast_past, roast_now, praise, no_joke_topics, viral_moments, footage_terms, flipbook_ideas, image_reference_notes, claims[{claim,source_url,confidence}]. Every factual claim must also appear in "claims" with a source URL. If you find fewer than 10 recent stories, return what exists and say so. Return name, path, flags (number of claims you could not verify) and a note including the count of recent_news.`

const verPrompt = (n, path) => `Adversarial fact check. Read ${path} (a fact pack about ${n}, as of ${TODAY}). Try to REFUTE each entry in "claims", every item in "recent_news" (check the date, the facts and that the URL supports them) and every statement in "now" and "quick_context": open the cited URLs or search for independent sources. Fix wrong claims in place, delete unverifiable ones, add a top-level "verification":{"checked":N,"corrected":N,"removed":N,"notes":"..."} to the JSON file and keep it valid JSON. Pay special attention to current club, current-season numbers, trophy counts and dates. Return name, path, flags (= corrected + removed) and a note.`

phase('News sweep')
const bo = pipeline(
  BO,
  ([n, y]) => agent(boPrompt(n, y), { label: 'bo:' + n, phase: "Ballon d'Or packs", schema: BO_SCHEMA }),
  (r, [n]) => r ? agent(verPrompt(n, r.path), { label: 'verify:' + n, phase: "Ballon d'Or packs", schema: BO_SCHEMA }) : null,
)
const news = parallel(LANES.map((lane, i) => () =>
  agent(lanePrompt(lane, i), { label: 'lane' + (i + 1), phase: 'News sweep', schema: NEWS_SCHEMA })))
const [newsRes, boRes] = await Promise.all([news, bo])
const ok = newsRes.filter(Boolean)
const raw = ok.reduce((s, r) => s + r.count, 0)
log(`news lanes ok ${ok.length}/${LANES.length}, raw items ${raw}; BO packs ${boRes.filter(Boolean).length}/${BO.length}`)

phase('Dedupe and rank')
const dd = await agent(`Deduplicate and rank. Today is ${TODAY}. Files: ${ROOT}/news/lane_*.json (JSON arrays of news items; see keys headline, entities, facts, url, source_domain, date, angle, sensitive, confidence).
Write and run a Python script ${ROOT}/news/dedupe.py (python3 -I not required) that:
1. loads all lane files, drops items with no url or confidence "low" unless nothing else covers the event,
2. clusters items about the same event: normalise headline and entities, token-set Jaccard on headline+entities plus URL equality; items in a cluster are merged (keep the most detailed facts, union the urls as "sources"),
3. writes ${ROOT}/news/news_dedup.json (one merged item per event, with "sources", "n_sources") and ${ROOT}/news/clusters.json (cluster id -> member headlines),
4. writes ${ROOT}/news/source_ranking.json: per source_domain: items, avg number of facts per item, share of items with background, and a "detail_score"; sorted best first,
5. prints counts: raw, after dedupe, per angle, per month.
Then spot-check at least 30 random merged items and 30 near-duplicate pairs by reading them; if the clustering is wrong (merging different events or missing duplicates) tune thresholds and rerun. Report the final numbers honestly. If the deduplicated count is below 1000, say so; do not pad.`,
  { label: 'dedupe', phase: 'Dedupe and rank', schema: { type: 'object', properties: { raw: { type: 'number' }, deduped: { type: 'number' }, top_sources: { type: 'array', items: { type: 'string' } }, note: { type: 'string' } }, required: ['raw', 'deduped'] } })
return { lanes_ok: ok.length, raw, dedupe: dd, bo: boRes.filter(Boolean) }
