export const meta = {
  name: 'v9-fix-blocker-shots',
  description: 'Repair the blocker shots in the 9 affected shorts into a separate fix folder, then verify each repair',
  phases: [{ title: 'Fix', detail: '5 repair agents' }, { title: 'Verify', detail: 'independent check per group' }],
}
const ROOT = '<VIDEO_OPS>/research/football100'
const groups = [
  { key: '079', shots: '079: s7k1, s7k2, s7k3' },
  { key: '097+096', shots: '097: s6k2 (s7k4 is already fixed, see v9/art/_src/patch/patch_097.py for a working pattern) ; 096: s6k1' },
  { key: '010+021', shots: '010: s6k4, s7k3 ; 021: s6k1, s6k3' },
  { key: '067+069', shots: '067: s4k1 ; 069: s2k3' },
  { key: '072+074', shots: '072: s4k1, s5k2, s6k3 ; 074: s6k3' },
]
const FIX = { type: 'object', required: ['shots'], properties: { shots: { type: 'array', items: { type: 'object', required: ['video','shot','fixed','how'], properties: {
  video: { type: 'string' }, shot: { type: 'string' }, fixed: { type: 'boolean' }, how: { type: 'string' } } } } } }
const VER = { type: 'object', required: ['shots'], properties: { shots: { type: 'array', items: { type: 'object', required: ['video','shot','pass','why'], properties: {
  video: { type: 'string' }, shot: { type: 'string' }, pass: { type: 'boolean' }, why: { type: 'string' } } } } } }
const COMMON = `Project root: "${ROOT}". The cartoon frames are v9/art/NNN/<shot>/f0001.png... (1080x1920 RGB, 24 fps). Compositing scripts and cel/plate assets are in v9/art/_src/NNN/. The visible-defect descriptions come from a QA pass; the story brief is v9/codex/NNN.md.`
const res = await pipeline(groups,
  g => agent(`${COMMON}
Repair these defective shots: ${g.shots}.
First get the full defect text: the JSON in <TMP> (entries with severity "blocker" for your videos), then look at the frames.
HARD SAFETY RULE: never create, modify, overwrite or delete anything under v9/art/NNN/ or v9/art/_src/NNN/. The existing render scripts write into those places, so never run them as they are: load their source, redirect every output path, and run the modified copy. Write only under v9/art/_src/fixwork/ (scripts at v9/art/_src/fixwork/fix_NNN.py, frames at v9/art/_src/fixwork/NNN/<shot>/fNNNN.png). Delete nothing anywhere.
Method: reproduce the shot from its script and assets and confirm which parts match the delivered frames; then change only what causes the defect (layer order, sprite position or scale, fit lettering inside its board, remove a stray sprite or paste outline, use a complete pose cel). If the script no longer reproduces the delivered frames, composite from the delivered PNG copy and the assets instead. A repaired shot must contain every frame of the shot (same count), 1080x1920 RGB, each frame different from its neighbour, with the same real motion and the same six-frame transition at its edges. Keep faces and key action below y=620 where the master layout requires it, and keep y>1475 usable for subtitles.
Judge your result by looking at sampled frames (start, quarter, middle, three-quarter, end) at readable size. Do not claim fixed unless the defect is gone and nothing new broke; if a shot cannot be repaired with the available assets, return fixed=false and say why. Be economical.`, { label: 'fix:' + g.key, phase: 'Fix', schema: FIX }),
  (r, g) => r && agent(`${COMMON}
Independently and sceptically check repairs for: ${g.shots}. Read-only: change nothing. Repaired frames are in v9/art/_src/fixwork/NNN/<shot>/. The original defect descriptions are the "blocker" entries in <TMP>
For each listed shot that has repaired frames (ignore 097 s7k4): check the frame count equals the original folder's, and view at least 6 frames spread over the shot including first and last, comparing with the originals. pass=true only if a viewer would no longer see a broken character, clipped or garbled lettering, paste outline or covered face, and nothing new is wrong. A shot with no repaired frames is pass=false. The repair agent reported: ${JSON.stringify(r.shots)}`, { label: 'verify:' + g.key, phase: 'Verify', schema: VER, model: 'sonnet' }).then(v => ({ group: g.key, fix: r.shots, verify: v && v.shots }))
)
return res