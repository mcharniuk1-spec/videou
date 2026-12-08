export const meta = {
  name: 'football-writing-research',
  description: 'Public + local research on sports-writing, journalism, short-video retention, narrative psychology and rights; 100-150 scored sources, 20+ figures, playbook',
  phases: [
    { title: 'Local', detail: 'LinkedIn / Context Engine / M2 Lab methods' },
    { title: 'Public', detail: '6 lanes of verified public sources' },
    { title: 'Synthesis', detail: 'dedupe, score, spot-check, playbook' },
  ],
}

const ROOT = '<VIDEO_OPS>/research/football100/v6/research'
const RULES = `HARD RULES: (1) Only list a source if you actually found it via search or opened it; give its real URL. Never invent URLs, quotes, titles or numbers. If unsure, mark confidence "low" or drop it. (2) Do NOT download third-party video files. (3) Write files only under ${ROOT}/. (4) Keep answers factual; English.`
const SRC_SCHEMA = {
  type: 'object',
  properties: {
    file: { type: 'string' },
    count: { type: 'number' },
    figures: { type: 'array', items: { type: 'string' } },
    best_five_takeaways: { type: 'array', items: { type: 'string' } },
  },
  required: ['file', 'count', 'best_five_takeaways'],
}
const FORMAT = `Write a JSON file (array of objects) with fields: id, lane, figure_or_org, title, type (book|article|style-guide|talk|video|paper|official-doc|interview|dataset), url, year, why_relevant_to_45s_football_shorts, concrete_practice (one actionable rule we can apply to a 25-40 s voice-over script or its on-screen text), reliability (1-5, with 1-line reason), popularity_signal (e.g. citations, sales, subscribers, awards; say what you saw), verified (true only if you opened the page or saw it in search results), confidence (high|medium|low).`

const LANES = [
  { key: 'sports-longform', n: 28, prompt: `Lane A: great SPORTS storytellers and their published craft advice. Cover at least 10 distinct people, e.g. Grantland Rice, Red Smith, Jim Murray, Gary Smith, Wright Thompson, Rick Reilly, Bill Simmons, Eduardo Galeano, Michael Lewis, Gay Talese, Hunter S. Thompson, John Feinstein, Kenny Mayne (pick the best-documented ones). For each: their best-known pieces/books, and public statements, interviews or essays about HOW they write (profile method, opening lines, structure, how they handle quotes, how they build a psychological portrait of an athlete). Gather 28+ sources.` },
  { key: 'football-writers', n: 28, prompt: `Lane B: top FOOTBALL (soccer) writers and analysts, UK/Europe focus. Cover at least 12 distinct people, e.g. Jonathan Wilson, Simon Kuper, Barney Ronay, Rory Smith, Sid Lowe, Raphael Honigstein, Henry Winter, Daniel Taylor, Miguel Delaney, Hugh McIlvanney, Brian Glanville, Amy Lawrence, Jonathan Liew, Oliver Kay, David Goldblatt, Duncan Hamilton, Philippe Auclair. For each: signature pieces, award or reach evidence, and public statements/interviews about how they write about players, narratives, stats, and public perception. Gather 28+ sources.` },
  { key: 'craft-and-style', n: 25, prompt: `Lane C: journalism CRAFT and STYLE GUIDES: BBC Sport/BBC News style guide, Guardian & Observer style guide, AP Stylebook sports guidance, Poynter and Nieman Storyboard pieces on short news writing and narrative, McPhee 'Draft No. 4', Zinsser 'On Writing Well', Orwell 'Politics and the English Language', Roy Peter Clark 'Writing Tools', inverted pyramid, headline writing research, numbers-in-copy conventions, attribution and quote handling, writing for the ear (radio/TV script writing: BBC and NPR guides). Focus on rules that transfer to a 25-40 second spoken script plus headline. Gather 25+ sources.` },
  { key: 'short-video-retention', n: 28, prompt: `Lane D: SHORT-VIDEO hook and retention. Prefer OFFICIAL and primary sources: YouTube Help/Creator Academy/Creator Insider/YouTube blog on Shorts (viewed vs swiped away, retention, loop, first seconds, titles/thumbnails, captions), TikTok Creative Center and Meta Reels guidance, Think with Google research on attention, and reputable creators who publicly explain hooks and pacing (Paddy Galloway, Colin and Samir, Alex Hormozi, MrBeast public interviews, Vox/Johnny Harris, Kurzgesagt, Bleacher Report / House of Highlights / ESPN / 433 / Copa90 / GOAL / Sky Sports Shorts and social playbooks). Include peer-reviewed or industry studies on short-form video attention, sound-off viewing, captions, text overlay legibility on phones. Gather 28+ sources.` },
  { key: 'narrative-psychology', n: 28, prompt: `Lane E: NARRATIVE and PSYCHOLOGY foundations for personalised athlete stories. Narrative transportation (Green & Brock), McAdams life-story research, curiosity gap (Loewenstein), peak-end rule (Kahneman), Zeigarnik effect, 'Made to Stick' (Heath), Pixar story rules, three-act and kishotenketsu in short form, parasocial relationships (Horton & Wohl) and fan identification research, media framing of athletes, choking under pressure and pressure psychology (Baumeister, Beilock), identity and retirement in elite sport, public perception shifts (hero/villain arcs), self-presentation in post-match interviews. For each: what it means for writing a 30-second personal story about a named footballer. Gather 28+ sources.` },
  { key: 'rights-ethics-uk', n: 20, prompt: `Lane F: RIGHTS and ETHICS for a UK-audience football news channel that wants to use direct quotes and event footage: IPSO Editors' Code, Ofcom Broadcasting Code relevant bits, UK CDPA 1988 fair dealing for reporting current events (s.30) and quotation/criticism (s.30), UK Defamation Act 2013 (honest opinion, public interest), YouTube policies on copyright/fair use/Content ID/reused content/inauthentic content/synthetic content disclosure, UEFA/Premier League/FIFA media-rights rules for highlights and clips, ASA/CAP rules on 18+ and gambling-adjacent promotion, rules on quoting translated interviews accurately, how major outlets attribute quotes. State clearly what is allowed, what is risky, and what to do instead (e.g. verbatim short quote card with attribution and link, original comic re-enactment). Gather 20+ sources.` },
]

phase('Local')
const localP = agent(`You are researching our OWN existing knowledge for a football Shorts channel. ${RULES}
Task: extract the concrete writing/production METHODS we already developed elsewhere, so they can be reused for 25-40 s football Shorts scripts.
Read (start with directory listings, read excerpts not whole huge files):
- ~/Documents/ArchFlow/content-engine/Popular_Expert_Creators_Techniques_and_Methods_Handbook.pdf (or .docx)
- ~/Documents/ArchFlow/content-engine/M2 Lab Content plan.md, M2 Lab - Positioning and Monetization Playbook v1.md, M2 Lab Audit.md
- ~/Documents/ArchFlow/content-engine/M2Radar_Content_Engine_Full_Execution_Prompt_v4.md (hook, thesis, hypothesis, script synthesis sections)
- ~/Documents/ArchFlow/content-engine/m2 linkedin/writing-system/ (content-contract.md, START-HERE.md) and m2 linkedin/linkedin-repository/editorial, docs/positioning-and-copy.md, SERVICES-AND-WRITING.md
- the earlier chat transcript ~/.claude/projects/-Volumes-MAXITO-Video-Operations/19dc6d32-d84b-4b09-b537-e4311d78f81d.jsonl : grep it for 'M2', '8-block', '8 block', 'ставки', 'теза', 'хук', 'thesis' to recover the user's description of the 'M2 Lab 8-block structure with repeated thesis and stakes'. Quote what the user actually wrote (Ukrainian ok), and explain what 'ставки з гравцями' most plausibly means (stakes for the player vs betting); mark it as interpretation.
Also read ~/Documents/<user>/core/wiki/projects/agent-infra and market-research only if they hold writing methods (skip otherwise).
Produce ${ROOT}/LOCAL_METHODS.md: (1) the 8-block structure exactly as found (or best reconstruction, marked), (2) hook rules, (3) thesis-repeat rule, (4) pacing/pause rules, (5) fact/claim-ID and protected-literal rules from the content contract, (6) humanize-writing safeguards, (7) a ready-to-use script template for a 30-40 s football Short mapped onto those blocks with seconds per block and words per block (assume ~2.6 words/sec voice at calm pace plus 0.55 s paragraph pauses). Return the file path and a 5-line summary.`, { phase: 'Local', label: 'local-methods', schema: SRC_SCHEMA })

phase('Public')
const laneP = LANES.map(l => agent(`${l.prompt}\n\n${RULES}\nUse WebSearch and WebFetch heavily (run many searches; open the best pages). ${FORMAT}\nSave to ${ROOT}/sources_${l.key}.json. Aim for at least ${l.n} entries; quality over padding; no duplicates. Return: file path, count, the list of distinct named figures covered, and the 5 most useful takeaways (each one sentence).`, { phase: 'Public', label: 'lane-' + l.key, schema: SRC_SCHEMA }))

const [local, ...lanes] = await Promise.all([localP, ...laneP])
const laneRes = lanes.filter(Boolean)
log('lanes done: ' + laneRes.map(r => r.count).join(', '))

phase('Synthesis')
const synth = await agent(`You are the research editor. ${RULES}
Inputs: ${ROOT}/sources_*.json (six lanes) and ${ROOT}/LOCAL_METHODS.md.
1) Merge into ${ROOT}/WRITING_SOURCES.json and a readable ${ROOT}/WRITING_SOURCES.md table. Deduplicate by URL/title. Keep 100-150 entries ranked by (reliability x relevance x popularity). If fewer than 100 survive, run more searches yourself to fill gaps (any lane) until >=100 verified entries.
2) Spot-check: open at least 30 randomly chosen URLs with WebFetch (spread across lanes). Mark each checked one verified_by_editor true/false; DROP entries whose page does not exist or does not say what is claimed. Report how many failed.
3) Build ${ROOT}/FIGURES_20.md: a table of at least 20 distinct notable people (name, role, 2-3 most popular works with URL, what they teach about writing/short storytelling, one transferable rule). Only people with verified sources.
4) Write ${ROOT}/WRITING_PLAYBOOK.md: a practical, opinionated playbook for our channel (UK audience, 18+, English voice-over, 25-40 s vertical Shorts about footballers and news). Sections: hook + provocative title rules (<=8 words, no clickbait lies); the explain block; the closing provocation + engagement ask; calm steady tempo with clear pauses and intonation turns (how to write for the ear; sentence length in words; where to put numbers); subtitle/on-screen text timing (text appears simultaneously or up to 0.5 s BEFORE the spoken word, adaptively); personalised psychological story of a footballer (background, trend in public attitude, behaviour) with verification rules; quote handling and attribution; fact/stat banners (which 2-4 key facts get a banner); rights-safe handling of interviews and event footage; a 10-item pre-publish checklist. Every rule cites source ids from WRITING_SOURCES.json and merges the LOCAL_METHODS.md rules. Mark rules that are our interpretation vs sourced.
Return a schema with counts.`, { phase: 'Synthesis', label: 'editor', schema: { type: 'object', properties: { sources_total: { type: 'number' }, figures_total: { type: 'number' }, spot_checked: { type: 'number' }, spot_check_failed: { type: 'number' }, files: { type: 'array', items: { type: 'string' } }, top_rules: { type: 'array', items: { type: 'string' } } }, required: ['sources_total', 'figures_total', 'files', 'top_rules'] } })
return { local, laneCounts: laneRes.map(r => r.count), synth }
