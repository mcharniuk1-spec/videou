export const meta = {
  name: 'football100-author-render-017-100',
  description: 'Author Remotion content JSON for videos 017-100 from the plan briefs, validate, render all interludes, self-review contact sheets',
  phases: [{ title: 'Author + render', detail: '21 agents x 4 videos: write content, validate, render, review' }],
}
const H = '<VIDEO_OPS>/research/football100'
const nos = []; for (let n = 17; n <= 100; n++) nos.push(String(n).padStart(3, '0'))
const groups = []; for (let i = 0; i < nos.length; i += 4) groups.push(nos.slice(i, i + 4))

const SCHEMA = { type: 'object', properties: {
  videos: { type: 'array', items: { type: 'object', properties: {
    no: { type: 'string' }, ok: { type: 'boolean' }, rendered: { type: 'number' }, expected: { type: 'number' },
    issues: { type: 'array', items: { type: 'string' } }, notes: { type: 'string' } }, required: ['no', 'ok', 'rendered', 'expected'] } },
  library_requests: { type: 'array', items: { type: 'string' } } }, required: ['videos'] }

phase('Author + render')
const results = await parallel(groups.map((g, gi) => () => agent(
`You are a content author + renderer for a football Shorts project. You author the interlude content for videos ${g.join(', ')} and render them with the Remotion library that already exists.

READ FIRST (in this order): ${H}/v2/remotion/DSL.md (the ONLY reference for the content format), ${H}/v2/SPEC_INTERLUDES.md (rules: allowed text, safety, safe zones), then the worked reference ${H}/v2/content/016.json together with ${H}/codex/v2/plan/016.md (to see how a plan brief becomes content).
FOR EACH VIDEO NNN in your list: read ${H}/codex/v2/plan/NNN.md (narration with timestamps, allowed text, per-sequence briefs, comic story + beat table, characters) and ${H}/scripts/NNN.json. Then:
1. Write ${H}/v2/content/NNN.json with EVERY sequence id in the plan (HOOK, NEWS, INTERVIEW, PROVOC, STATS, COMIC1-3 as listed). Follow the briefs: hook = punchy question that poses the video's tension; news = subject name + one fact copied from the narration; interview = reporter question or a phrase that appears in the narration of that sequence's window, never an invented quote; poll = two-option vote on a team/decision/stat/trend (never a person's character/body/private life, never betting); stats = numbers that appear in the narration/card text; comics = the plan's story and characters turned into beats (SETUP, GAG, optional second GAG, BEAT, TWIST), a recurring prop in every comic of the video, the last comic calls back to the first one's prop, one cast defined at the top and reused by NEWS/INTERVIEW subjects as DSL.md explains. Vary boards, backgrounds, props, poses and camera moves across the sequences of one video and across your videos; do NOT copy 016's strings. Keep NEWS facts <= 7 words (longer wraps to tiny text). Respect the style label of the plan (the library re-skins it).
2. Run: python3 ${H}/v2/remotion/validate.py ${H}/v2/content/NNN.json  -> must print OK (also fix warnings that mention clipping, panel edges or overlaps).
3. Render: cd ${H}/v2/remotion && nice -n 10 node render.mjs --content ${H}/v2/content/NNN.json --out ${H}/v2/seq/NNN --concurrency 2   (it prints one JSON line per sequence; every sequence must report ok:true).
4. Check: python3 ${H}/v2/tools/check_clips.py NNN (must say all clips pass) and python3 ${H}/v2/tools/contact.py NNN, then LOOK at ${H}/v2/review/NNN/contact.png with the Read tool. Also extract 2-3 full-size frames of any sequence that looks doubtful (ffmpeg -ss T -i clip -frames:v 1 out.png into ${H}/v2/review/NNN/) and view them. Fix what you see: clipped text, text over props, figures off-panel, tiny figures, empty frames, unreadable text, wrong story. Edit the content JSON (not the library), re-validate, re-render only the affected sequences (--only s03,s05) and re-check, up to 3 rounds per video.
RULES: Write ONLY ${H}/v2/content/NNN*.json, ${H}/v2/seq/NNN/, ${H}/v2/review/NNN/ for your own videos. NEVER edit the library code under ${H}/v2/remotion/src, validate.py, render.mjs or DSL.md (other agents render in parallel; if something you need is missing from the vocabulary, choose the closest existing item and mention it in library_requests). Do not run ${H}/codex/check_anim.py. Do not use Palmier. All text must be English. No betting/odds wording, no invented quotes, no injury/crime/politics/etc., no real logos.
Return the structured result: for each video whether all sequences rendered and passed, the number rendered vs expected, remaining issues (honest, short), notes.`,
  { label: `author-${g[0]}-${g[g.length - 1]}`, phase: 'Author + render', schema: SCHEMA })))
return results
