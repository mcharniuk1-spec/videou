export const meta = {
  name: 'v3-youtube-copy',
  description: 'Rewrite YouTube titles/descriptions/tags for videos 011-020 using Shorts stats, then audit facts',
  phases: [{ title: 'Write', detail: '5 writers x 2 videos' }, { title: 'Audit', detail: 'fact + format audit' }],
}
const H = '<VIDEO_OPS>/research/football100'
const PAIRS = [['011','012'],['013','014'],['015','016'],['017','018'],['019','020']]
const RULES = `STATS (from 1000 analysed football Shorts, top-quartile by views per subscriber, and the Ronaldo Shorts): median title 7 words; ~55% carry an emoji; questions and tension hooks ("Was Ronaldo actually the problem?", "Is Ronaldo tarnishing his Portugal legacy?") beat plain statements; top Shorts are 30-50 s; hashtags in title or first description line appear in ~25%.
Our current titles are 9-13 words, all caps, no emoji, statement-only. REWRITE each title: max 8 words and max 70 characters, ALL CAPS kept (the owner wants provocative, loud), one fitting emoji at the end, a hook with a question or a contrast, must name the main person, only facts present in the script. No betting wording, no invented quotes, no claims about injuries/crime/family.
DESCRIPTION (humanize-writing style, light mode: plain, direct, varied rhythm, no AI cliches like "delve", "game-changer", "in today's"): line 1 = the hook in 8-14 words (this is what shows in the feed); then 2 short paragraphs with the facts from the script (exact numbers unchanged); then one interactive question for the comments with two clear options; then the exact line: "More football news, free tips, results and predictions: https://aboutfootball.uk" ; then the exact line "18+ | BeGambleAware.org | Please gamble responsibly." ; last line 3 hashtags (#Shorts plus two topical). Total under 900 characters.
TAGS: 10-12 tags, mixed person, club, topic, "football shorts", "football news".`
const SCHEMA = {type:'object',properties:{items:{type:'array',items:{type:'object',properties:{no:{type:'string'},title:{type:'string'},description:{type:'string'},tags:{type:'array',items:{type:'string'}}},required:['no','title','description','tags']}}},required:['items']}
phase('Write')
const out = await pipeline(PAIRS,
  (pair) => agent(`Write YouTube copy for Shorts ${pair.join(' and ')}. Read ${pair.map(n=>`${H}/scripts/${n}.json (the narration, source of facts) and ${H}/publish/metadata_v2/${n}.json (current copy)`).join(', ')}. ${RULES} Do not write files; return the items.`, {label:'write:'+pair.join(','), phase:'Write', schema:SCHEMA}),
  (res, pair) => agent(`Audit this YouTube copy for Shorts ${pair.join(', ')} against the narration in ${H}/scripts/NNN.json. Check: every number/name/claim appears in the narration; title <= 8 words and <= 70 chars, ALL CAPS plus one emoji; description under 900 chars, hook first line, interactive question, the exact aboutfootball.uk line, exact 18+ line, 3 hashtags; no betting/injury/crime wording; no AI-sounding cliches. Fix any problem yourself and return the corrected final items (same schema). Copy to audit: ${JSON.stringify(res.items)}`, {label:'audit:'+pair.join(','), phase:'Audit', schema:SCHEMA}))
return out.filter(Boolean).flatMap(r => r.items)
