export const meta = {
  name: 'football100-research2',
  description: 'Fill news gaps (6 empty lanes plus 12 new lanes) and add Harry Kane (Ballon d\'Or 2026) fact pack with verification',
  phases: [{ title: 'News gap fill', detail: '18 lanes, skip events already seen' }, { title: 'Kane pack', detail: 'recent-news pack then adversarial check' }],
}
const ROOT = '<VIDEO_OPS>/research/football100'
const TODAY = '2026-11-20'
const LANES = [
  [6, 'Premier League managers: sackings, appointments, press-conference rows'], [15, 'Champions League league-phase stories'],
  [29, 'Brazil and South America football'], [31, 'Africa and Asia: AFCON, stars in Europe'],
  [35, 'Football business: broadcasting, finance, FFP/PSR, sponsorship'], [36, 'Viral moments, funny incidents and memes of the last 6 weeks'],
  [41, 'Ballon d\'Or 2026 ceremony aftermath: Kane, Mbappe, Yamal, Dembele, reactions and fallout'], [42, 'Goalkeepers: heroes, howlers and records'],
  [43, 'Penalties, set pieces and stats oddities of the season'], [44, 'Derbies and rivalry stories (local derbies, Clasico, North London, Old Firm, Milan)'],
  [45, 'Player social-media controversies, celebrations, hairstyles and personal-brand stories (no family or health)'], [46, 'Youth academies, teenagers and record-young debuts'],
  [47, 'Managers\' quotes, rants and post-match interviews of the last 3 weeks'], [48, 'World Cup 2026 legacy: what happened to the stars after the tournament'],
  [49, 'Scottish, Dutch, Portuguese and Belgian league stories'], [50, 'Stadium, fan, ticket-price and matchday-experience stories in England'],
  [51, 'Loan stars, bench warmers and players who joined big clubs and flopped'], [52, 'Unusual wins, comebacks, red cards and last-minute drama of the last 3 weeks'],
]
const NEWS_SCHEMA = {
  type: 'object',
  properties: {
    count: { type: 'number' }, path: { type: 'string' },
    domains: { type: 'array', items: { type: 'string' } }, note: { type: 'string' },
  },
  required: ['count', 'path', 'domains'],
}


const lanePrompt = ([id, lane]) => `You collect football news for a video series. Today is ${TODAY}. Lane ${id}: ${lane}.

Goal: find about 28 DISTINCT, real news stories in this lane, strongly preferring the last 45 days (older only as background). A list of events we ALREADY have is in ${ROOT}/news/seen_headlines.txt (date|headline). Before you add an item, grep -i its main entity in that file and skip events that are already there; we need NEW events only.

How to search: use WebSearch (load it with ToolSearch "select:WebSearch" if needed). If WebSearch is unavailable or out of budget, do not stop: fetch pages directly with WebFetch or the web-fetch agent, for example https://www.bbc.co.uk/sport/football, https://www.theguardian.com/football, https://www.skysports.com/football-news, https://www.espn.com/soccer/, https://www.goal.com/en, club sites and national press pages, and open the individual articles. Each item needs a URL that you actually opened or saw in a search result. Prefer detailed public sources.

Rules:
- Facts only from sources you saw. Never invent a quote, score, fee, date or name. If unsure, leave it out or set "confidence":"low".
- No two items about the same event. Do not copy article text; write short paraphrased facts.
- Mark sensitive items (injury, health, doping, legal case, family, war) with "sensitive":true.
- Add "background": 1-2 verified sentences of history, "footage_terms": 2-4 YouTube search phrases for clean footage.

Write a JSON array with the Write tool to ${ROOT}/news/lane_${String(id).padStart(2, '0')}.json. Each element:
{"headline","date":"YYYY-MM-DD","source_domain","url","entities":["..."],"facts":["fact 1","fact 2","fact 3"],"background":"...","angle":"scandal|win|transfer|coach|record|history|viral|business","sensitive":false,"footage_terms":["..."],"confidence":"high|medium|low"}
Return count (items written), the file path, the source domains used, and a one-line note on gaps. If you find fewer than 28 real items, return what you have; do not pad.`

const BO = [['Harry Kane', '2026 (confirmed by Sports Illustrated and others; verify)']]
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


phase('News gap fill')
const news = parallel(LANES.map((l) => () => agent(lanePrompt(l), { label: 'lane' + l[0], phase: 'News gap fill', schema: NEWS_SCHEMA })))
const bo = pipeline(BO,
  ([n, y]) => agent(boPrompt(n, y), { label: 'bo:' + n, phase: 'Kane pack', schema: BO_SCHEMA }),
  (r, [n]) => r ? agent(verPrompt(n, r.path), { label: 'verify:' + n, phase: 'Kane pack', schema: BO_SCHEMA }) : null)
const [newsRes, boRes] = await Promise.all([news, bo])
const ok = newsRes.filter(Boolean)
log(`gap lanes ok ${ok.length}/${LANES.length}, raw ${ok.reduce((s, r) => s + r.count, 0)}; Kane ${boRes.filter(Boolean).length}`)
return { lanes: ok.map(r => [r.path, r.count, r.note]), bo: boRes.filter(Boolean) }
