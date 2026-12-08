export const meta = {
  name: 'v13-dot-production',
  description: 'Produce the 10 DOT-style quiz Shorts: clips -> voice -> overlay -> audio -> master/upload copy -> independent QA -> fix rounds',
  phases: [{ title: 'Clips', detail: 'prep_clip tracked 9:16 clips from clips_plan' }, { title: 'Build', detail: 'voice, gfx.json, DOT overlay, audio, master, upload copy, srt, publish.json' }, { title: 'QA', detail: 'independent frame/audio/facts QA' }, { title: 'Fix', detail: 'fix + rebuild + QA again' }],
}
const ROOT = '<VIDEO_OPS>/research/football100'
const V13 = ROOT + '/v13'
const KV = '<VIDEO_OPS>/research/video_build/kvenv/bin/python'
const IDS = ['p02', 'p03', 'p04', 'p05', 't01', 't02', 't03', 't04', 't05', 't06']

const CLIPS = { type: 'object', properties: { id: { type: 'string' }, clips_done: { type: 'array', items: { type: 'string' } }, clips_failed: { type: 'array', items: { type: 'string' } }, downloaded_new_sources: { type: 'array', items: { type: 'string' } }, notes: { type: 'string' } }, required: ['id', 'clips_done', 'clips_failed', 'notes'] }
const BUILD = { type: 'object', properties: { id: { type: 'string' }, master: { type: 'string' }, upload: { type: 'string' }, srt: { type: 'string' }, publish_json: { type: 'string' }, first_frame: { type: 'string' }, duration_s: { type: 'number' }, lufs: { type: 'number' }, qc_pass: { type: 'boolean' }, validator_errors: { type: 'number' }, story_edits: { type: 'array', items: { type: 'string' } }, known_defects: { type: 'array', items: { type: 'string' } }, notes: { type: 'string' } }, required: ['id', 'master', 'qc_pass', 'notes'] }
const QA = { type: 'object', properties: { id: { type: 'string' }, verdict: { type: 'string', enum: ['pass', 'fix', 'fail'] }, issues: { type: 'array', items: { type: 'object', properties: { severity: { type: 'string', enum: ['high', 'med', 'low'] }, t: { type: 'string' }, problem: { type: 'string' }, fix: { type: 'string' } }, required: ['severity', 'problem', 'fix'] } }, checks: { type: 'array', items: { type: 'string' } } }, required: ['id', 'verdict', 'issues'] }

const COMMON = `
Project: ${ROOT}. v13 DOT-style quiz Shorts. Today 2026-12-06. Read the files you need (binding): ${V13}/DOT_STYLE.md, ${V13}/QUIZ_HOOK.md, ${V13}/SCHEMA.md (plus the new fields documented in the story files themselves), ${V13}/gfx_dot/PROPS_DOT.md, ${V13}/tools/TRACKER.md. Story file: ${V13}/stories/<id>.json (final, reviewed script: do not rewrite the story/facts; you may edit timings, shot durations, hero/transition placement, trigger words, 'show' captions, and trim words only if the 58 s cap or a validator error forces it, logging every edit). Facts/sources: ${V13}/work/<id>/facts.md and script_notes.md.
Commands (run from ${ROOT}; use ${KV} as python for voice only; heavy jobs already go through tools/slot.sh):
- clip:  python3 v13/tools/peek.py --src <raw.mp4> --t <s> --out v13/work/<id>/peek/<name>.png   (LOOK at the PNG)  then  python3 v13/tools/prep_clip.py --src ... --in .. --out .. --subject-t .. --subject-box x,y,w,h [--waypoints ..] --event-t .. --zoom-punch .. [--slowmo ta:tb:rate] --blur 1.0 --grade subtle --out-file v13/work/<id>/clips/NN.mp4 --src-url <url> --keep ; QC with  python3 v13/tools/sheet.py <clip.mp4> --step 0.25 --cols 11 --boxes --width 200  and LOOK at the sheet.
- voice: ${KV} v13/voice13.py <id>          (offline Kokoro bm_george + Whisper word timings -> v13/voice/<id>.json + wavs)
- plan/gfx: python3 v13/build13.py <id> --stage gfxjson      (writes work/<id>/gfx.json + timeline.json + out/<id>/<id>.srt + publish.json; runs gfx_dot/validate.mjs and exits non-zero with its error list)
- overlay: v13/gfx_dot/render.sh <id> gfx       (work/<id>/gfx.json -> work/<id>/gfx.mov ProRes 4444 alpha; validates first; chrome copy lives in ~/.cache/v13-remotion; look at 2-3 composited stills with v13/gfx_dot/preview.sh <overlay.mov> <bg.mp4> <outdir> if unsure)
- audio: python3 v13/build13.py <id> --stage audio          (mix.wav -14 LUFS)
- video: python3 v13/build13.py <id> --stage video --require-gfx   (master out/<id>/<id>-v13.mp4 + upload copy <=9.4 MB + first-frame png + qc.json)
Hard rules: 1080x1920, 30 fps, <= 58 s, -14 LUFS, silent 2.5 s think pause (voice stem digital silence, music audible), <= 2 quiet SFX, plain Impact subtitles (hidden in quiz ask/think/reveal-large phases), picture matches words, the answer never visible/spoken before the reveal, correct letter == story.quiz.correct in JSON, frame and voice. Footage is uncleared third-party broadcast footage: never call it licensed. No betting advice. Nobody can listen: measure audio, look at frames (Read tool on PNG/JPG), never claim you heard it.
Frame extraction: ffmpeg -ss <t> -i master.mp4 -frames:v 1 file.png then Read it. Scratch dir: <TMP>
`

phase('Clips')
const out = await pipeline(
  IDS,
  (id) => agent(`CLIPS lane for story ${id}.
${COMMON}
Task: execute story.clips_plan in ${V13}/stories/${id}.json -> ${V13}/work/${id}/clips/NN.mp4 + NN.json for EVERY clip id used by any shot (check shots across all lines, including the think line). For each: peek the raw moment at the subject time, look at the PNG, pick/confirm the subject box (never guess; plan boxes are estimates), run prep_clip, view the contact sheet, and re-run with waypoints/other windows if the tracker slips or the player is soft/occluded. Burned-in graphics/sponsor boards (bet365, betway, Ladbrokes etc.) must be cropped out of the 9:16 window or the window changed; if impossible choose another window of the same moment and update clips_plan + the shot (log it). A clip must be at least as long as its shot slot requires (see timeline: shots without dur_s share the line); prefer real motion over freezes; slow-mo only per the plan.
If the plan/notes flag a missing key picture (e.g. a named goal, kit, match) you MAY fetch it with yt-dlp (~/.agent-reach-venv/bin/yt-dlp) ONLY from the club's/league's OFFICIAL YouTube channel, 1080p max, no audio kept, saved to ${V13}/work/${id}/raw/ with a moments.json entry (id, desc, src_url, channel, published, rights:"uncleared"), at most 3 downloads; verify by viewing frames that it shows what the line says. Otherwise keep the stand-in and say so.
Return clips_done/failed and notes (what each clip shows, any change vs the plan).`, { label: `clips:${id}`, phase: 'Clips', schema: CLIPS }),
  (c, id) => agent(`BUILD lane for story ${id}. Clips are ready (report: ${JSON.stringify(c).slice(0, 3000)}).
${COMMON}
Task: voice -> gfx.json (fix every validator ERROR and meaningful WARNING by adjusting hero/transition/interlude timing, trigger words (Whisper may mangle names: use t_offset or letter triggers), shot durations, line gaps; keep >=3.5 s between cover cuts and >=2.5 s between heroes; hero len >= 2.4; no hero spanning a cut) -> render the DOT overlay -> audio -> master + upload copy. Iterate until qc.json pass is true: total <= 58 s (if over, shorten gaps first, then trim words with the least loss, never the think pause or reveal), LUFS -14 +-1, TP <= -1, music vs voice -10 dB in speech, upload copy <= 9.4 MB, no black frames, cuts match plan. Then LOOK at frames yourself: frame 0 (cover), hook end, each quiz phase (card enter, each option on its spoken word, pill, think start/mid/end, reveal start/end), each transition at start/half/end, each hero enter/hold, one frame in the middle of each line, the last frame. Fix visible defects (text overlap with player, Impact subtitle collisions, burned-in boards, wrong player tag, answer visible early). Measure the voice stem during the think line (must be digital silence for 2.4-2.6 s) and the music level there. Verify publish.json checks pass (title <=70, <=3 hashtags, description first 125 chars hook, music credit if required) and fix the text if not. Return paths + qc + every story/timing edit + known defects.`, { label: `build:${id}`, phase: 'Build', schema: BUILD }),
  (b, id) => agent(`INDEPENDENT QA of ${id}. Trust nothing the build lane says. Default to finding defects.
${COMMON}
Build report: ${JSON.stringify(b).slice(0, 3000)}
Check, with evidence (frames you extracted and LOOKED at, ffprobe/ebur128 numbers, JSON): (1) format 1080x1920/30fps/H.264+AAC, duration <= 58 s, -14 LUFS (+-1), true peak <= -1 dBTP, upload copy <= 9.4 MB; (2) frame 0 is a strong hook frame and equals the loop echo at the end; (3) quiz: card enters on the spoken question, options appear on A/B/C words, answer not visible before reveal, think line voice-silent 2.4-2.6 s (extract the voice stem work/${id}/stems/voice.wav in that window and measure), reveal highlights the letter == story.quiz.correct and the voice says the same letter, ding SFX <=1; (4) every transition: cut hidden under full cover (check 3 frames around each cut), none within 3.5 s of another, none on first line; (5) subtitles plain Impact, no overlap with hero/ball_marker/cards, hidden in quiz phases; (6) PICTURE = WORDS for every line: open frames at the start/middle/end of each line and compare with the vo; list every mismatch/stand-in honestly; (7) scorebug/sponsor boards/watermarks of betting brands visible in frames; (8) facts: every number on screen or spoken equals facts.md and the sources (spot re-verify the quiz answer and 3 other claims with WebFetch); no betting advice; (9) .srt exists, matches the vo, timestamps inside the video; publish.json passes. Return verdict pass|fix|fail and concrete fixable issues (with timestamps).`, { label: `qa:${id}`, phase: 'QA', schema: QA }).then(q => ({ id, clips: c, build: b, qa: q })),
  (r, id) => {
    if (!r || !r.qa) return r
    if (r.qa.verdict === 'pass' && !r.qa.issues.some(x => x.severity === 'high')) return { ...r, fixed: false }
    return agent(`FIX lane for ${id}. Independent QA found these issues:
${JSON.stringify(r.qa.issues, null, 1)}
${COMMON}
Previous build report: ${JSON.stringify(r.build).slice(0, 2500)}
Fix every high and med issue (re-prep clips, edit timings/shots/items in the story file, rebuild voice only if words changed, re-render overlay, audio and video as needed). Re-verify each fix by extracting and LOOKING at the frames; re-run qc. If an issue cannot be fixed (missing footage, impossible timing) say so precisely. Return the BUILD-shaped report plus what is still wrong in known_defects.`, { label: `fix:${id}`, phase: 'Fix', schema: BUILD }).then(f => ({ ...r, fixed: true, fix: f }))
  },
  (r, id) => {
    if (!r || !r.fixed) return r
    return agent(`SECOND INDEPENDENT QA of ${id} after fixes. Same checks as a first QA (format/loudness, quiz phases, transitions, subtitles, picture=words per line, sponsor boards, facts, srt/publish.json) but focus on whether the earlier issues are really gone: ${JSON.stringify(r.qa.issues.slice(0, 12))}.
${COMMON}
Return verdict pass|fix|fail plus remaining issues.`, { label: `qa2:${id}`, phase: 'QA', schema: QA }).then(q2 => ({ ...r, qa2: q2 }))
  },
)
return out
