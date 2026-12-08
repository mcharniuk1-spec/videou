export const meta = {
  name: 'v7-publish-metadata',
  description: 'Write and fact-check YouTube metadata (title, description, hashtags, tags) for 15 selected Shorts',
  phases: [{ title: 'Write', detail: 'one writer per video' }, { title: 'Check', detail: 'independent fact + rules check' }],
}
const H = '<VIDEO_OPS>/research/football100'
const NOS = ['010', '021', '028', '035', '059', '061', '067', '069', '070', '072', '074', '079', '091', '093', '096']
const META = { type: 'object', properties: { title: { type: 'string' }, description: { type: 'string' }, hashtags: { type: 'array', items: { type: 'string' } }, tags: { type: 'array', items: { type: 'string' } }, thumbnail_text: { type: 'string' }, pinned_comment: { type: 'string' } }, required: ['title', 'description', 'hashtags', 'tags', 'thumbnail_text', 'pinned_comment'] }
const CHK = { type: 'object', properties: { ok: { type: 'boolean' }, problems: { type: 'array', items: { type: 'string' } }, fixed: META }, required: ['ok', 'problems'] }
const RULES = `HARD RULES for the YouTube copy of one vertical football Short for the channel "About Football" (UK audience, English):
- Source of truth: ${H}/scripts/NNN.json (lines[].vo = the narration, facts_used, title, subject). Use ONLY facts that appear in the narration or facts_used. Never add numbers, quotes, names or claims that are not there. If a line is time-sensitive, phrase it as "as reported" or give the date context only if it is in the script. No jokes about doping, health, injuries, war, family or legal trouble.
- TITLE: ALL CAPS, 45-75 characters including one closing emoji, a hard provocative hook with a real number/name, ends with ? or a punchy statement. Same style as: "DEMBELE WON THE BALLON D'OR, NOW SEVENTH? 😳", "OWEN TIPPED UNITED TOP FOUR. NOW RELEGATION ZONE? 😬".
- DESCRIPTION (human voice, 700-1100 chars): line 1 = the hook as a plain sentence; 2-4 short sentences explaining the story with the script facts; one engagement question to the viewer ("Your turn: ... Tell us below."); then a platform line that sells the site: "Want more? Football news, deep analysis and forecasts live at https://aboutfootball.uk" (you may vary the wording slightly but keep: more news, analysis, forecasts, and the exact URL https://aboutfootball.uk); then the line "Illustrations are cartoon re-enactments." Then the hashtags on the last line.
- FORBIDDEN anywhere (title, description, tags, hashtags, thumbnail_text, pinned comment): the words bet, betting, bets, tips, tipster, gamble, gambling, bookmaker, odds, wager, BeGambleAware, and any sentence saying it is "not" a bookmaker/betting product. Do not mention 18+.
- hashtags: 4-5, start with #Shorts, then player/club/competition tags. tags: 10-14 plain keywords (no hashtags, no forbidden words), include "About Football", "football news", "football analysis".
- thumbnail_text: 2-5 words in caps, max 28 chars, readable in a tiny thumbnail. pinned_comment: one short question to the viewers.`
const results = await pipeline(NOS,
  no => agent(`${RULES}\n\nWrite the copy for video ${no}. Read ${H}/scripts/${no}.json first (use the Read tool).`, { label: `write-${no}`, phase: 'Write', schema: META }),
  (m, no) => agent(`${RULES}\n\nYou are the independent checker for video ${no}. Read ${H}/scripts/${no}.json, then check this draft against every rule: each fact traceable to the script, no forbidden word (case-insensitive, also inside hashtags/tags), title style and length, description length and structure, exact URL present once, 'Illustrations are cartoon re-enactments.' present, hashtags valid. If anything is wrong, return ok=false with the problems and a fully corrected 'fixed' object; if everything is right return ok=true.\n\nDRAFT:\n${JSON.stringify(m)}`, { label: `check-${no}`, phase: 'Check', schema: CHK }).then(c => ({ no, draft: m, check: c })))
return results.filter(Boolean)
