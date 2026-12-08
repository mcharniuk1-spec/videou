export const meta = {
  name: 'v9-fix-round-2',
  description: 'Second repair pass for the three shots that failed verification',
  phases: [{ title: 'Fix' }, { title: 'Verify' }],
}
const ROOT = '<VIDEO_OPS>/research/football100'
const shots = [
  { v: '021', s: 's6k3', why: 'Painting out the name badge left a smeared rectangular patch with hard step edges on the jacket (about x 610-800, y 1250-1350 in f0022). The bust also ends in a straight flat cut floating above the corridor floor in every frame, so it looks pasted.' },
  { v: '072', s: 's4k1', why: 'The closing/opening door is a hard-edged rectangular paste over the plate\'s open door (f0001-f0021; straight top and bottom cut edges, corner of the underlying door pokes out, clear at f0005), and around f0018-f0021 a detached yellow fragment appears. Look for any further stray pieces.' },
  { v: '074', s: 's6k3', why: 'The added plank counter in front of Gwil is plainly a pasted square-cornered rectangle floating on the pitch for the whole shot, with Gwil cut flat along its top.' },
]
const FIX = { type: 'object', required: ['fixed','how'], properties: { fixed: { type: 'boolean' }, how: { type: 'string' } } }
const VER = { type: 'object', required: ['pass','why'], properties: { pass: { type: 'boolean' }, why: { type: 'string' } } }
const res = await pipeline(shots,
  x => agent(`Project root "${ROOT}". Cartoon frames: v9/art/${x.v}/${x.s}/f0001.png... (1080x1920 RGB). Assets and render scripts: v9/art/_src/${x.v}/. A first repair is in v9/art/_src/fixwork/${x.v}/${x.s}/ with script v9/art/_src/fixwork/fix_${x.v}.py (reuse what works). Brief: v9/codex/${x.v}.md. A verifier rejected it: "${x.why}"
Make a clean repair so a viewer sees no paste edge, floating cut-off bust, smear or stray fragment, and the originally intended action stays readable. Prefer natural solutions: feather or redraw edges, let a figure be cut by the frame bottom or by an object that already exists in the plate, or reframe/scale the figure, instead of adding new flat blocks.
SAFETY: write only under v9/art/_src/fixwork/ (frames to v9/art/_src/fixwork/r2/${x.v}/${x.s}/fNNNN.png, same count as the original). Never modify or delete anything under v9/art/${x.v}/ or v9/art/_src/${x.v}/, and delete nothing. Keep the six-frame edge transitions and real motion; subtitles occupy y>1475. Inspect sampled frames at full size before claiming success.`, { label: 'fix:' + x.v, phase: 'Fix', schema: FIX }),
  (r, x) => r && agent(`Sceptical read-only check of a repaired cartoon shot. Project root "${ROOT}". Original: v9/art/${x.v}/${x.s}/, repair: v9/art/_src/fixwork/r2/${x.v}/${x.s}/. Previous rejection: "${x.why}". Frame count must equal the original. View at least 8 spread frames at readable size including first and last, plus crops of the previously faulty area. pass=true only if an ordinary phone viewer would not notice a broken character, paste block, smear, floating cut or stray fragment. Mild cartoon compositing simplicity is acceptable; obvious faults are not.`, { label: 'verify:' + x.v, phase: 'Verify', schema: VER, model: 'sonnet' }).then(v => ({ video: x.v, shot: x.s, fix: r, verify: v }))
)
return res