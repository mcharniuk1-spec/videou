export const meta = {
  name: 'v13-publish-prep',
  description: 'Prepare 7 v13 Shorts in Studio up to the Visibility step (Public selected, no Publish click) and finish post-publish steps (SRT, pinned comment, metadata check) for p03 and t06',
  phases: [{ title: 'Prep', detail: 'one agent and one tab per video' }, { title: 'Post', detail: 'SRT + pinned comment + metadata on published videos' }],
}
const OUT = '<VIDEO_OPS>/research/football100/v13/out'
const IDS = ['p02', 'p04', 't02', 't04', 't01', 't03', 't05']
const TOOLS = 'select:mcp__claude-in-chrome__tabs_context_mcp,mcp__claude-in-chrome__tabs_create_mcp,mcp__claude-in-chrome__navigate,mcp__claude-in-chrome__computer,mcp__claude-in-chrome__find,mcp__claude-in-chrome__read_page,mcp__claude-in-chrome__file_upload,mcp__claude-in-chrome__form_input,mcp__claude-in-chrome__get_page_text,mcp__claude-in-chrome__browser_batch'
const PREP = { type: 'object', properties: { id: { type: 'string' }, tab_id: { type: 'number' }, ready_for_publish: { type: 'boolean' }, copyright_check: { type: 'string' }, title_ok: { type: 'boolean' }, description_ok: { type: 'boolean' }, tags_ok: { type: 'boolean' }, srt_added: { type: 'boolean' }, problems: { type: 'string' } }, required: ['id', 'tab_id', 'ready_for_publish', 'copyright_check', 'problems'] }
const POST = { type: 'object', properties: { id: { type: 'string' }, video_id: { type: 'string' }, title_ok: { type: 'boolean' }, description_ok: { type: 'boolean' }, tags_ok: { type: 'boolean' }, srt_uploaded: { type: 'boolean' }, pinned_comment: { type: 'boolean' }, problems: { type: 'string' } }, required: ['id', 'video_id', 'problems'] }
const prep = (id) => `YOUTUBE STUDIO UPLOAD PREP for Short ${id} on the signed-in channel "About Football". The owner asked to publish all finished new videos; the orchestrator will click the final Publish button itself. YOUR JOB ENDS ON THE VISIBILITY STEP WITH "Public" SELECTED: DO NOT click Publish/Save/Schedule.
Files: video ${OUT}/${id}/${id}-v13-upload.mp4 (<10 MB), metadata ${OUT}/${id}/publish.json (Read it first: title, description, tags, made_for_kids false, altered_content_disclosure), captions ${OUT}/${id}/${id}.srt.
Tools: load with ToolSearch "${TOOLS}". Create ONE new tab with tabs_create_mcp and use ONLY it (other agents work in parallel in their own tabs; existing tabs belong to the user - never touch them). Never press Escape in the upload dialog. Never click Verify, never enter credentials, never change channel settings.
Steps: open https://studio.youtube.com, Create > Upload videos; find "file input", wait ~5 s, file_upload the mp4. Details: set title = publish.json title; description = publish.json description exactly (paste/type; keep blank lines - use shift+Enter or form_input if typing loses newlines; re-read the field and compare); audience "No, it's not made for kids"; Show more: tags (comma-separated), category Sports, language English if offered; altered content per publish.json (normally No). Video elements: if a Subtitles "Add" control is offered, upload the .srt with timing (skip after 2 failures). Next to Checks and WAIT until the copyright check finishes (screenshot every ~10 s, up to 4 min). Then Next to Visibility and select Public if the copyright check says "No issues found"; if there is any claim/restriction select Private and say so. Take a final screenshot to confirm the Publish button is visible and the step is Visibility. Leave the tab open on that dialog.
If "Daily upload limit reached" appears, stop and report it. Return id, tab_id (your tab), ready_for_publish, copyright_check text, title_ok, description_ok, tags_ok, srt_added, problems.`
const post = (id, vid) => `POST-PUBLISH steps for the already PUBLIC Short ${id} (video id ${vid}) on channel "About Football". Metadata: ${OUT}/${id}/publish.json (Read it). Captions: ${OUT}/${id}/${id}.srt.
Tools: load with ToolSearch "${TOOLS}". Create ONE new tab, use only it, close it at the end. Never touch other tabs, never click Verify, never change channel settings, never delete anything, do not change visibility.
1) Open https://studio.youtube.com/video/${vid}/edit: compare title, description (including blank lines) and tags with publish.json; fix any difference and click Save.
2) Subtitles: Studio left menu Subtitles for this video: set video language English if needed (do not tick "make default for channel"), Add language English > Upload file > With timing > the .srt; publish the subtitles. Skip after 2 failures.
3) Pinned comment: on https://www.youtube.com/shorts/${vid} (or Studio comments) post publish.json pinned_comment as the channel and pin it. Skip after 2 failures (if the click is denied by a permission system, stop and report; do not work around it).
Return id, video_id, title_ok, description_ok, tags_ok, srt_uploaded, pinned_comment, problems.`
phase('Prep')
const [preps, posts] = await Promise.all([
  parallel(IDS.map(id => () => agent(prep(id), { label: `prep:${id}`, phase: 'Prep', schema: PREP, model: 'sonnet' }))),
  parallel([['p03', 'YUA93JX6-Kg'], ['t06', 'lPzlvMgXez0']].map(([id, v]) => () => agent(post(id, v), { label: `post:${id}`, phase: 'Post', schema: POST, model: 'sonnet' }))),
])
return { preps, posts }
