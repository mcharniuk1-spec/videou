export const meta = {
  name: 'football100-scripts',
  description: 'Write 100 football Short scripts in batches of 10 (Haiku draft, Sonnet comedy punch-up)',
  phases: [{ title: 'Draft', detail: 'Haiku writes 10 scripts per batch from the DB' }, { title: 'Punch-up', detail: 'Sonnet sharpens jokes, keeps facts and limits' }],
}
const ROOT = '<VIDEO_OPS>/research/football100'
const OUT = { type: 'object', properties: { batch: { type: 'number' }, written: { type: 'number' }, note: { type: 'string' } }, required: ['batch', 'written'] }
const batches = args && args.batches ? args.batches : [1, 2, 4, 5, 6, 7, 8, 9, 10]
const range = (b) => `${(b - 1) * 10 + 1}-${b * 10}`
const draftPrompt = (b) => `Write 10 Short-video scripts, numbers ${range(b)} in ${ROOT}/scripts/assign.json (read only those entries). First read ${ROOT}/scripts/SCRIPT_GUIDE.md and follow it exactly (hard length limits per voice, fixed CTA last line with "aboutfootball dot UK", forbidden joke topics, output JSON schema). For each entry get the facts with: cd ${ROOT} && python3 fdb.py get news <ref> (kind news) or python3 fdb.py get bo "<ref>" (kind bo; the pack has recent_news, roast_past, roast_now, praise, no_joke_topics). Part A uses the newest stories, part B a different set. Use only facts in that data. Write each script to ${ROOT}/scripts/NNN.json (three digits, e.g. 007.json). After writing, run: python3 -c "import json;d=json.load(open('FILE'));print(sum(len(l['vo']) for l in d['lines']))" and shorten if over the limit in assign.json (limit_chars). Return the batch number, how many files you wrote and a one-line note (data gaps).`
const punchPrompt = (b) => `You are a stand-up comedy writer with football expertise (think a British panel-show comic who loves the game). Punch up the 10 script files ${ROOT}/scripts/${range(b).split('-').map(n => String(n).padStart(3, '0')).join('.json to ')}.json (numbers ${range(b)}; skip a number if its file does not exist). Read ${ROOT}/scripts/SCRIPT_GUIDE.md first. For each file: keep every fact and number unchanged, keep the hook-beats-twist-CTA shape, keep the fixed CTA as the last line (you may vary its wording but it must say "aboutfootball dot UK" with betting tips / news / predictions and never promise wins), keep within the character limit for its voice (assign.json limit_chars), simple clear English, no heavy slang. Make the jokes sharper: friendly roast of the star's past or present plus genuine praise with a number; callbacks, rule of three, deadpan understatement. FORBIDDEN: jokes on doping, health, injuries, war, family, legal troubles, sensitive items, appearance beyond hair/celebrations. Also sharpen the "inserts" stories (setup, gag, twist) for comic videos. Rewrite the JSON files in place, keep them valid, update chars/est_seconds/comic_score. Return the batch number, files updated and a one-line note.`
phase('Draft')
const res = await pipeline(batches,
  (b) => agent(draftPrompt(b), { label: 'draft' + b, phase: 'Draft', model: 'haiku', schema: OUT }),
  (r, b) => r ? agent(punchPrompt(b), { label: 'punch' + b, phase: 'Punch-up', model: 'sonnet', schema: OUT }) : null)
return res.filter(Boolean)
