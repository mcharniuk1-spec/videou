export const meta = {
  name: 'football100-interlude-qa',
  description: 'Independent visual QA of the rendered interludes for videos 016-100, then fix blockers',
  phases: [{ title: 'Review', detail: '12 reviewers, ~7 videos each, contact sheets + full frames' }, { title: 'Fix', detail: 'one fixer per reviewed batch with blockers/majors' }],
}
const H = '<VIDEO_OPS>/research/football100'
const nos = []; for (let n = 16; n <= 100; n++) nos.push(String(n).padStart(3, '0'))
const groups = []; for (let i = 0; i < nos.length; i += 7) groups.push(nos.slice(i, i + 7))
const FIND = { type: 'object', properties: {
  findings: { type: 'array', items: { type: 'object', properties: {
    no: { type: 'string' }, seq: { type: 'string' }, severity: { type: 'string', enum: ['blocker', 'major', 'minor'] },
    issue: { type: 'string' }, fix: { type: 'string' } }, required: ['no', 'seq', 'severity', 'issue', 'fix'] } },
  clean: { type: 'array', items: { type: 'string' } }, summary: { type: 'string' } }, required: ['findings', 'clean', 'summary'] }
const results = await pipeline(groups,
  (g, i) => agent(
`Independent visual QA reviewer (READ-ONLY: do not edit content, clips or library code; you may write scratch images only under ${H}/v2/review/qa2/). Review the rendered Remotion interludes for videos ${g.join(', ')}.
For each video NNN: view ${H}/v2/review/NNN/contact.png (regenerate with python3 ${H}/v2/tools/contact.py NNN if missing; if that tool crashes on ffprobe output, extract frames yourself with ffmpeg), then view FULL-SIZE frames of every sequence: extract 3 frames per clip at 35%, 60%, 85% of its duration (ffmpeg -ss -i ${H}/v2/seq/NNN/sKK.mp4 -frames:v 1) and Read them. Also read ${H}/codex/v2/plan/NNN.md for the allowed on-screen text and the brief.
Judge each sequence against: (a) text clipped by the edge or panel, overlapping a prop/face/other text, or unreadably small; (b) anything important in the top 12% (y<230) or bottom 20% (y>1536) of the 1080x1920 frame (subtitles live there) - measure with the frame pixels, e.g. crop and look; (c) text that is not allowed (not in the plan's allowed list, not the author-written hook/poll question, not a short SFX word, not a number from the narration), invented quotes for real people, betting/odds wording, injuries/illness/crime/politics/religion/violence/sex, real logos/crests; (d) figures off-panel, tangled limbs, tiny figures, big empty middle, ugly colour clashes; (e) the story/gag is unreadable or contradicts the plan brief; (f) two neighbouring sequences look identical in layout/transition.
Severity: blocker = text clipped/overlapping so it cannot be read, forbidden content, figure or key prop cut off, safe-zone text, a broken/garbled scene; major = hard to read at phone size, confusing gag, clear overlap of important elements; minor = polish. Be strict but fair: the style is flat vector cartoon, generic characters are intended. Return findings with the exact sequence id and a concrete fix expressed as a content-JSON change (positions, text, prop/pose swap, shorter text) since fixers cannot edit the library. List videos with no blocker/major in clean.`,
    { label: `qa-${g[0]}-${g[g.length - 1]}`, phase: 'Review', schema: FIND }),
  (rev, g, i) => {
    const items = (rev && rev.findings || []).filter(f => f.severity !== 'minor')
    if (!items.length) return { batch: g, fixed: 'nothing to fix', findings: rev ? rev.findings : [] }
    return agent(
`You are a content fixer for the Remotion interlude content of videos ${g.join(', ')} (other fixers work on other videos in parallel). Fix EVERY finding below by editing ONLY ${H}/v2/content/NNN.json of those videos (never the library under ${H}/v2/remotion/src, validate.py, render.mjs, DSL.md). Read ${H}/v2/remotion/DSL.md first for the vocabulary. After each change: python3 ${H}/v2/remotion/validate.py ${H}/v2/content/NNN.json (must print OK), re-render only the affected sequences: cd ${H}/v2/remotion && nice -n 10 node render.mjs --content ${H}/v2/content/NNN.json --out ${H}/v2/seq/NNN --only sXX,sYY --concurrency 2, then python3 ${H}/v2/tools/check_clips.py NNN, extract full-size frames of each fixed sequence and LOOK at them (Read) to confirm the defect is gone and nothing new broke; up to 3 rounds per finding. If a finding cannot be fixed by content (a missing prop), choose the closest vocabulary substitute or simplify the scene rather than leave a clipped/overlapping result. Do not run codex/check_anim.py. Findings (JSON):\n${JSON.stringify(items, null, 1)}\nReturn for each finding: fixed true/false and a one-line note.`,
      { label: `fix-${g[0]}-${g[g.length - 1]}`, phase: 'Fix', schema: { type: 'object', properties: {
        results: { type: 'array', items: { type: 'object', properties: { no: { type: 'string' }, seq: { type: 'string' }, fixed: { type: 'boolean' }, note: { type: 'string' } }, required: ['no', 'seq', 'fixed'] } } }, required: ['results'] } })
      .then(r => ({ batch: g, review: rev, fix: r }))
  })
return results
