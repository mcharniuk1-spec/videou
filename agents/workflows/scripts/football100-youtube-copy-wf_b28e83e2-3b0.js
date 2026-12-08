export const meta = {
  name: 'football100-youtube-copy',
  description: 'Write provocative titles and human-sounding, audience-engaging YouTube descriptions for all 100 Shorts',
  phases: [{ title: 'Write copy', detail: '10 writers x 10 videos, facts checked against the scripts' }, { title: 'Audit', detail: 'one auditor checks all 100 for facts, rules and style' }],
}
const H = '<VIDEO_OPS>/research/football100'
const nos = []; for (let n = 1; n <= 100; n++) nos.push(String(n).padStart(3, '0'))
const groups = []; for (let i = 0; i < nos.length; i += 10) groups.push(nos.slice(i, i + 10))
const SCHEMA = { type: 'object', properties: { done: { type: 'array', items: { type: 'string' } }, notes: { type: 'string' } }, required: ['done'] }
phase('Write copy')
const res = await parallel(groups.map((g) => () => agent(
`You write YouTube copy for a football Shorts channel ("About Football", UK audience, 18+, site: https://aboutfootball.uk) for videos ${g.join(', ')}.
For each video NNN read ${H}/scripts/NNN.json (the narration is in lines[].vo; subject, title, facts_used) and write ${H}/publish/metadata_v2/NNN.json (create the folder if missing) with exactly: {"no": N, "title": "...", "description": "...", "tags": ["...", ...]}.
STYLE (apply the humanize-writing approach: concrete, specific, varied rhythm, a real voice, no filler or AI cliches such as "dive in", "buckle up", "game-changer", "in the world of football", "let's talk about", no empty hype, no rhetorical triplets everywhere, contractions OK, British spelling, light dry humour where the narration itself is cheeky):
- TITLE: provocative, loud, built to stop the scroll, ALL CAPS (or mostly caps), max 90 characters, one idea, may end with ? or !. It must be TRUE to the narration: no invented claim, no insult or accusation about a person's character, body, health, family or legal affairs, no betting wording. A tease is fine ("NOBODY SAW THIS COMING"), a lie is not. 0-1 emoji at most.
- DESCRIPTION (700-1300 characters, plain text with line breaks): (1) first line = a hook that works before the "more" fold, max 120 characters, different from the title; (2) 2-3 short paragraphs that tell the story with feeling and context in the channel's voice, using ONLY facts present in the narration (numbers, names, dates exact; keep "reported" or "claimed" where the narration does); (3) one direct question to the audience that invites a comment with a clear side to pick (e.g. "Fair or harsh? Tell us below"); (4) a line that sends them to https://aboutfootball.uk for the full story, more news, free tips, results and predictions (write the URL exactly like that, once or twice); (5) the line "18+ | BeGambleAware.org | Please gamble responsibly."; (6) last line 4-5 hashtags: the main person/club, #Football, #Shorts and one topical one. Do not invent quotes, personal anecdotes, emotions of real people, sources or numbers. No "link in bio". Never promise winnings or tips outcomes.
- TAGS: 8-15 relevant tags (people, clubs, topic, "football news", "shorts").
Make every video's copy clearly different in structure and wording from the others (different hooks, different question styles). After writing, re-read each file and verify against the script that every fact in title and description is in the narration, the JSON is valid, lengths are respected.
Return the list of video numbers completed and any concern.`,
  { label: `copy-${g[0]}-${g[9]}`, phase: 'Write copy', schema: SCHEMA })))
phase('Audit')
const audit = await agent(
`Audit ${H}/publish/metadata_v2/*.json (100 files) against ${H}/scripts/NNN.json. Check with code where possible (python3): all 100 present, valid JSON, fields no/title/description/tags, title <= 95 chars, description 600-1500 chars, contains https://aboutfootball.uk, contains the 18+ BeGambleAware line, ends with hashtags, no forbidden words (bet, betting tips promises, odds, guarantee), no near-duplicate hooks between videos (compare first lines). Then read at least 40 files in full against their narration for invented facts, defamatory or sensitive claims (health, injury, family, legal, politics, religion), forced clichés, repeated sentence patterns across files. FIX problems directly in the files (minimal edits, keep the voice). Return counts of files checked, fixed and any remaining concern.`,
  { label: 'copy-audit', phase: 'Audit', schema: { type: 'object', properties: { checked: { type: 'number' }, fixed: { type: 'number' }, remaining: { type: 'string' } }, required: ['checked', 'fixed'] } })
return { res, audit }
