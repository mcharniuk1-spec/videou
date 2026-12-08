export const meta = {
  name: 'v9-full-versions-prep',
  description: 'Find freely licensed real media (metadata only) and repair 14 defective cartoon shots',
  phases: [
    { title: 'Real media', detail: 'Haiku: Wikimedia Commons candidates, no downloads' },
    { title: 'Repair', detail: 'patch copies of defective shots' },
    { title: 'Verify', detail: 'adversarial check of repaired frames' },
  ],
}
const ROOT = '<VIDEO_OPS>/research/football100'
const MEDIA = { type: 'object', required: ['stories'], properties: { stories: { type: 'array', items: { type: 'object', required: ['no', 'candidates', 'gap'], properties: {
  no: { type: 'string' }, gap: { type: 'string' }, candidates: { type: 'array', items: { type: 'object',
    required: ['title', 'page', 'url', 'kind', 'bytes', 'license', 'author', 'date', 'shows', 'relevance'], properties: {
    title: { type: 'string' }, page: { type: 'string' }, url: { type: 'string' }, kind: { type: 'string', enum: ['video', 'photo'] },
    bytes: { type: 'number' }, width: { type: 'number' }, height: { type: 'number' }, license: { type: 'string' }, author: { type: 'string' },
    date: { type: 'string' }, shows: { type: 'string' }, relevance: { type: 'string', enum: ['the-event', 'the-person', 'the-club-or-venue'] } } } } } } } } }
const media = ids => `Find real videos and photos with a FREE licence for these football stories: ${ids.join(', ')}. Story files: ${ROOT}/v9/story/NNN.json (read title, logline, cast).
Source: Wikimedia Commons only, through its public API (https://commons.wikimedia.org/w/api.php, action=query, generator=search, gsrnamespace=6, prop=imageinfo, iiprop=url|size|mime|extmetadata). Use curl with a generic User-Agent "media-research/1.0"; send no personal data. Search videos (filetype:video) and photos of each real person, club and stadium.
RULES: metadata queries only. Do NOT download any image or video file. Never write outside the scratchpad. Accept only CC0, Public domain, CC BY, CC BY-SA (reject NC, ND, fair use, unclear). Copy licence, author and date exactly from extmetadata; never guess. The file must really show the named person/club (check title, description, categories); skip namesakes. For each story give at most 6 best candidates, preferring video, then recent, then portrait-friendly and >=1000px. In "gap" say plainly what does not exist (for example: no footage of the match itself).`
const FIX = [
  { key: 'r067', shots: '067: s3k2, s3k3, s5k1, s6k3', why: 'second name cards are covered by Mrs Quill so they read "P...9", "Mba...6", "Bel...am"; the journal of the earlier QA also flagged s5k1 as blocker, inspect it and fix what you find' },
  { key: 'r072_079', shots: '072: s2k3, s7k3 and 079: s6k2', why: '072 s2k3: flat blank cream rectangle fills the top 28% of the frame; 072 s7k3: sign "One goal short" covered by Sharp and Norm; 079 s6k2: rounded rectangle paste outline around hand and brush runs across the "Boreham Wood" card and the "Wimborne" card disappears behind the insert' },
  { key: 'r074', shots: '074: s3k3, s5k3, s7k2', why: 'blockers from visual QA: inspect the frames against the story brief and find covered lettering, broken or duplicated characters and paste outlines' },
  { key: 'rmix', shots: '059: s4k3, 069: s4k1, 070: s2k1, 091: s2k3', why: '059 s4k3: sign "Arteta: eight minutes" end covered by Arteta head in all frames; 069 s4k1: duplicated Tzolis figures, floating hand and a loose second armband; 070 s2k1: inspect against the brief; 091 s2k3: Barboza has no head or upper torso' },
]
const fix = f => `Repair defective cartoon animation shots. Project root: ${ROOT}. Shots: ${f.shots}. Defects: ${f.why}.
Originals are in v9/art/NNN/sSkK/f*.png and must NOT be modified. Write full replacement frames (same file names, same count, same size) to v9/art/_src/patch/NNN/sSkK/ — assemble24.py art() picks them up. Per-video renderers are in v9/art/_src/NNN/, earlier working repair scripts in v9/art/_src/fixwork/ (read fix_067.py, fix_072_s6k1.py, fix_097.py for the method). Put your scripts in v9/art/_src/fixwork/r3/ and never edit existing renderers. Briefs: v9/story/NNN.json.
After rendering, LOOK at a contact sheet of every frame of each repaired shot (Read the image) and fix until: all lettering complete and correct, no headless/duplicated/floating parts, no rectangular paste outlines, motion preserved. If a shot cannot be repaired well, delete only your own new patch folder for it and say so. Report per shot: fixed or not, what changed, what remains.`
const VERDICT = { type: 'object', required: ['shots'], properties: { shots: { type: 'array', items: { type: 'object', required: ['video', 'shot', 'pass', 'why'], properties: { video: { type: 'string' }, shot: { type: 'string' }, pass: { type: 'boolean' }, why: { type: 'string' } } } } } }

const mediaP = parallel([['010','021','028','059','061'], ['067','069','070','072','074'], ['079','091','096','097']].map((ids, i) => () =>
  agent(media(ids), { label: `media-${i + 1}`, phase: 'Real media', model: 'haiku', schema: MEDIA })))
const repairP = pipeline([[FIX[0], FIX[1]], [FIX[2], FIX[3]]],
  async group => (await parallel(group.map(f => () => agent(fix(f), { label: f.key, phase: 'Repair' })))).filter(Boolean),
  (reports, group) => agent(`Adversarially verify repaired cartoon shots; try to find faults. Root ${ROOT}. Shots: ${group.map(g => g.shots).join('; ')}. Patched frames: v9/art/_src/patch/NNN/sSkK/ (originals in v9/art/NNN/sSkK/). View contact sheets covering every patched shot (write sheets only to the scratchpad), compare with originals and story brief v9/story/NNN.json. pass=true only if no covered lettering, no broken/duplicated/headless characters, no paste outlines, frame count matches. A shot with no patch folder is pass=false. Do not edit project files. Repair reports: ${JSON.stringify(reports).slice(0, 6000)}`,
    { label: 'verify', phase: 'Verify', schema: VERDICT }))
const [m, v] = await Promise.all([mediaP, repairP])
return { media: m.filter(Boolean).flatMap(x => x.stories), verdicts: v.filter(Boolean).flatMap(x => x.shots) }