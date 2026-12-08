export const meta = {
  name: 'full-versions-qa',
  description: 'Haiku skeptics check every real-footage insert against its narration line',
  phases: [{ title: 'QA' }],
}
const S = '<TMP>'
const H = '<VIDEO_OPS>/research/football100'
const SCHEMA = { type: 'object', properties: { problems: { type: 'array', items: { type: 'object', properties: { id: { type: 'string' }, line: { type: 'integer' }, severity: { type: 'string', enum: ['block', 'minor'] }, what: { type: 'string' } }, required: ['id', 'line', 'severity', 'what'] } }, checked: { type: 'integer' } }, required: ['problems', 'checked'] }
const GROUPS = [['079','097','096'],['010','021','028'],['059','061','067'],['069','070'],['072','074']]
const res = await parallel(GROUPS.map(g => () => agent(`Read-only review; do not modify any project file. For each video id in ${g.join(', ')}: read the image ${S}/<id>.jpg (for each inserted clip: three frames of the finished video, start/middle/end, labelled with the narration line number) and ${H}/scripts/<id>.json ("lines", 1-based). The video is a cartoon with a white-framed card of real footage over it and captions below the card. Try to find real faults. "block" = the footage would mislead a viewer (clearly a different event, person or competition presented as what the line describes), shows something sensitive or inappropriate for a light-toned video, shows the word "bet"/"betting" or a bookmaker brand prominently, the card is black/blank/broken, or the card covers the caption text. "minor" = loosely related, blurred transition frame, small third-party watermark. Do not identify anyone by face; use names, scoreboards, crests, captions. "checked" = number of inserts you looked at.`, { label: `qa:${g.join('+')}`, phase: 'QA', model: 'haiku', schema: SCHEMA })))
return res