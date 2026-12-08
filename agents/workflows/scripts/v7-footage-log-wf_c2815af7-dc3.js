export const meta = {
  name: 'v7-footage-log',
  description: 'Haiku agents log the existing local clips and match segments to script lines',
  phases: [{ title: 'Log' }],
}
const S = '<TMP>'
const H = '<VIDEO_OPS>/research/football100'
const SEG = { type: 'object', properties: { line: { type: 'integer' }, clip: { type: 'string' }, ss: { type: 'number' }, dur: { type: 'number' }, shows: { type: 'string' }, match: { type: 'string', enum: ['this-event', 'person-or-club', 'generic'] } }, required: ['line', 'clip', 'ss', 'dur', 'shows', 'match'] }
const SCHEMA = { type: 'object', properties: { videos: { type: 'array', items: { type: 'object', properties: { id: { type: 'string' }, picks: { type: 'array', items: SEG }, rejected: { type: 'array', items: { type: 'object', properties: { clip: { type: 'string' }, why: { type: 'string' } }, required: ['clip', 'why'] } }, gaps: { type: 'string' } }, required: ['id', 'picks', 'rejected', 'gaps'] } } }, required: ['videos'] }
const GROUPS = [['079','097'],['091','096'],['010','021'],['028','059'],['061','067'],['069','070'],['072','074']]
const res = await parallel(GROUPS.map(g => () => agent(`You are logging already-downloaded football clips for an editor. Read-only: do not create, change or download any file in the project; you may write temporary frames only under ${S}/tmp.

For each video id in ${g.join(', ')}:
1. Read the contact sheet image ${S}/<id>.jpg (one row per clip c0..c4.mp4; frames at t=0.2,2.2,...12.2 s; each clip is 14 s).
2. Read ${H}/scripts/<id>.json ("subject", "lines" = narration lines, numbered from 1). 
3. If a clip's content is unclear between samples, extract more frames from ${H}/footage/<id>/cN.mp4 with ffmpeg and look at them.
4. Pick at most one segment for each of lines 1-6 (at most 5 picks per video), dur 2.0-3.0 s, 0 <= ss and ss+dur <= 14, that best illustrates that line. Never reuse overlapping time ranges.
Reject segments that are: studio/presenter/youtuber talking to camera, static graphics or thumbnails, video-game footage, a different sport, mostly black, large burned-in text from another creator, or content that has nothing to do with the story. A press conference or interview of the actual protagonist is fine.
Identify people and events ONLY from visible evidence (scoreboard, on-screen name captions, kit and crest, signage). Never identify anyone by face. "this-event" requires visible evidence it is the exact match or news in the script; otherwise use "person-or-club" or "generic". If a clip appears to be about a different person or club than the script, reject it. Fewer correct picks are better than filling all slots. In "gaps" say which lines have nothing suitable.`, { label: `log:${g.join('+')}`, phase: 'Log', model: 'haiku', schema: SCHEMA })))
return res.filter(Boolean).flatMap(r => r.videos)