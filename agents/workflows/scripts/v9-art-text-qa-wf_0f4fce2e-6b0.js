export const meta = {
  name: 'v9-art-text-qa',
  description: 'Review every shot of the 14 football videos for broken text and glaring visual defects',
  phases: [{ title: 'Review', detail: '7 reviewers, 2 videos each' }],
}
const ROOT = '<VIDEO_OPS>/research/football100'
const pairs = [['079','097'],['091','096'],['010','021'],['028','059'],['061','067'],['069','070'],['072','074']]
const SCHEMA = { type: 'object', required: ['videos'], properties: { videos: { type: 'array', items: { type: 'object', required: ['video','sheets_read','defects'], properties: {
  video: { type: 'string' }, sheets_read: { type: 'integer' },
  defects: { type: 'array', items: { type: 'object', required: ['shot','severity','what'], properties: {
    shot: { type: 'string' }, severity: { type: 'string', enum: ['blocker','minor'] }, what: { type: 'string' } } } } } } } } }
phase('Review')
const out = await parallel(pairs.map(p => () => agent(
`Pre-publication visual QA of cartoon football videos ${p.join(' and ')} in "${ROOT}". Read-only: do not modify or create any file.
Read EVERY review sheet v9/art/_src/textqa/<NNN>_*.jpg for those two videos (each row = one shot, 4 sampled frames; the first cell caption shows the expected on-screen text). The story brief is v9/codex/NNN.md.
Report, per video, defects a viewer would see. severity "blocker" only for: misspelled, clipped or garbled lettering that is clearly visible in a finished state (not mid-wipe, not a deliberate reveal that completes in a later frame); a wrong name, number, score or date compared with the brief; a broken/missing character or obvious rectangular paste artefact covering a face or text; offensive or brand/logo content. Everything else (stiff animation, small seams, scale) is "minor".
When a suspected lettering defect is at all uncertain, open the full-resolution source frames v9/art/NNN/<shot>/f%04d.png (including the last ones of the shot) before calling it a blocker. Text hidden briefly by the six-frame transitions at a shot edge is not a defect. Be precise: quote the lettering exactly as drawn.`,
  { label: 'qa:' + p.join('+'), schema: SCHEMA, model: 'sonnet' })))
return out