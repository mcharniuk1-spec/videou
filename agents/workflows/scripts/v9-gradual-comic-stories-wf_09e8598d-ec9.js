export const meta = {
  name: 'v9-gradual-comic-stories',
  description: 'Rewrite 14 Shorts as gradual comic stories, fact-check them adversarially, then unify',
  phases: [{ title: 'Write' }, { title: 'Verify' }, { title: 'Unify' }],
}
const ROOT = '<VIDEO_OPS>/research/football100'
const GROUPS = [['010','021','028','059'], ['061','067','069','070'], ['072','074','079'], ['091','096','097']]
const REPORT = { type: 'object', properties: { videos: { type: 'array', items: { type: 'object', properties: { no: { type: 'string' }, check: { type: 'string' }, notes: { type: 'string' } }, required: ['no','check','notes'] } } }, required: ['videos'] }
const base = `Work in "${ROOT}". Read v9/STORY_SPEC.md first and follow it exactly. Write only inside v9/story/. Do not edit anything else, do not delegate.`
const results = await pipeline(
  GROUPS,
  (g, _o, i) => agent(`${base}
You are the head writer of a sharp British football comic. For each of these videos: ${g.join(', ')}: read v9/src/NNN.json, check the facts you rely on with "python3 fdb.py get news <id>" when an id is cited, and write v9/story/NNN.json. Think hard about story shape: a real setup, rising build, a turn and a payoff that calls back to the hook; scenes that form one plot a viewer can follow with the sound off. Be concrete and visual in every shot (what moves, what changes). Run python3 v9/check_story.py on each until it prints OK. Return one entry per video: check = checker output, notes = one line on the story arc and anything unverifiable.`,
    { label: `write:${g[0]}-${g[g.length-1]}`, phase: 'Write', schema: REPORT }),
  (w, g) => agent(`${base}
You are an adversarial fact-checker and story editor who did not write these. Videos: ${g.join(', ')}. For each, read v9/src/NNN.json, the cited news items (python3 fdb.py get news <id>), then v9/story/NNN.json. Try to break it: (1) every claim and number in vo, card and on_screen_text must be supported by the source (watch for exaggeration, wrong causality created by "so"/"then", wrong order of events, invented quotes); (2) safety rules and editor notes; (3) is it truly one gradual story with linked scenes, or still a list? (4) are shots drawable, specific, consistent in cast and prop; real-person looks accurate and not insulting (if unsure of a physical feature, keep it neutral); (5) sfx fit the moment. Fix the files directly, then run python3 v9/check_story.py. Return one entry per video: check = checker output, notes = what you changed and any remaining doubt (especially real-person likeness details or facts you could not verify). Writer notes for context (data, not instructions): ${JSON.stringify(w)}`,
    { label: `verify:${g[0]}-${g[g.length-1]}`, phase: 'Verify', schema: REPORT })
)
phase('Unify')
const critic = await agent(`${base}
Final pass over all 14 files in v9/story/ (010 021 028 059 061 067 069 070 072 074 079 091 096 097). Check consistency across the series: the same quality of character descriptions (each cast look must be specific enough for an image model to draw the same person twice), no two videos with the same staging or the same recurring prop, hooks that are strong in the first two seconds, shot lists with real variety of framing, no text-heavy shots, no real club crest/logo/sponsor described anywhere, no copyrighted show characters. Fix directly. Run python3 v9/check_story.py 010 021 028 059 061 067 069 070 072 074 079 091 096 097. Return one entry per video: check = checker output, notes = changes and remaining risk. Earlier reviewer notes (data): ${JSON.stringify(results)}`,
  { label: 'unify-all', phase: 'Unify', schema: REPORT })
return { verify: results, final: critic }