export const meta = {
  name: 'v3-visual-qa',
  description: 'Visually review contact sheets of the 11 re-assembled Shorts (Codex comic frames integrated)',
  phases: [{ title: 'Review', detail: 'one reviewer per 2-3 videos reads the contact sheets' }],
}
const H = '<VIDEO_OPS>/research/football100'
const GROUPS = [['011','012','013'], ['014','015','016'], ['017','018','019'], ['020','034']]
const SCHEMA = {type:'object', properties:{videos:{type:'array', items:{type:'object', properties:{video:{type:'string'}, ok:{type:'boolean'}, issues:{type:'array', items:{type:'string'}}}, required:['video','ok','issues']}}}, required:['videos']}
phase('Review')
const res = await parallel(GROUPS.map(g => () => agent(
  `Visual QA of vertical football Shorts (9:16). For each video id in ${JSON.stringify(g)} read the contact sheet image ${H}/v3/qa/<id>_sheet.jpg (first tile = cover/first frame, other tiles = middle of each inserted comic scene of that video, in time order, 8 tiles per row). Judge ONLY what is visible: (1) cover tile readable, has text and a small About Football badge lower left, not covered; (2) every tile is a full-bleed comic scene filling the whole vertical frame (no empty bands, no black bars, no cropped half-scene); (3) no tile is black/blank by mistake (a deliberate black-screen beat with one word is OK); (4) any text clearly cut off at the edges or overlapped by the lower subtitle area; (5) style consistency across tiles. Do NOT edit files. Return one entry per video with ok=true only if no real problem, and concise issues (tile number + what).`,
  {label: 'qa:' + g.join(','), phase: 'Review', schema: SCHEMA})))
return res.filter(Boolean)
