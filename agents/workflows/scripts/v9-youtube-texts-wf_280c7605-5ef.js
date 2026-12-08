export const meta = {
  name: 'v9-youtube-texts',
  description: 'Write YouTube Shorts titles, descriptions and overlay hooks for 14 videos, then fact-check them adversarially',
  phases: [{ title: 'Write' }, { title: 'Check' }],
}
const H = '<VIDEO_OPS>/research/football100'
const groups = [['010','021','028','059','061','067','069'], ['070','072','074','079','091','096','097']]
const SCHEMA = { type: 'object', properties: { changed: { type: 'array', items: { type: 'string' } }, concerns: { type: 'array', items: { type: 'string' } } }, required: ['changed', 'concerns'] }
const out = await pipeline(groups,
  (g) => agent(`Work in ${H}. Read v9/publish/SPEC.md fully and publish/metadata_v7/097.json. For each video ${g.join(', ')}: read v9/story/NNN.json and write v9/publish/NNN.json exactly per the spec. Make hooks sharp, provocative and specific to that story; vary sentence patterns between videos. Write only these files. Return a short list of what you wrote.`, { label: `write:${g[0]}`, phase: 'Write' }),
  (_, g) => agent(`Work in ${H}. You are a hostile editor. Videos ${g.join(', ')}. For each, compare every claim in v9/publish/NNN.json (title, hook, posthook, question, description, pinned_comment, thumbnail_text, tags) with the narration in v9/story/NNN.json and the rules in v9/publish/SPEC.md. Fix in place: anything unsupported or exaggerated beyond the narration, a hook that is unclear muted, a title that promises what the video does not deliver, one-sided or flat questions, mockery of a person. Also check dull wording and make it punchier without adding facts. Then run python3 v9/publish/check_pub.py and fix failures for your videos only. Return changed items and concerns (facts that look time-sensitive or doubtful in the narration itself).`, { label: `check:${g[0]}`, phase: 'Check', schema: SCHEMA })
)
return out