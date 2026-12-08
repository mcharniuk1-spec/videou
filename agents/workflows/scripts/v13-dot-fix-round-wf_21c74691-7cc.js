export const meta = {
  name: 'v13-dot-fix-round',
  description: 'Fix systemic DOT/builder defects, verify them on one full build, then fix + independently QA each of the 10 v13 quiz Shorts',
  phases: [
    { title: 'Core', detail: 'builder/voice lane + gfx_dot lane in parallel' },
    { title: 'Integrate', detail: 'full rebuild of one story, verify every systemic fix' },
    { title: 'Stories', detail: 'per-story content fixes + freshness + rebuild' },
    { title: 'QA', detail: 'independent QA, second fix round if needed' },
  ],
}
const ROOT = '<VIDEO_OPS>/research/football100'
const V13 = ROOT + '/v13'
const KV = '<VIDEO_OPS>/research/video_build/kvenv/bin/python'
const SP = '<TMP>'
const IDS = ['p03', 'p05', 'p02', 't06', 'p04', 't01', 't02', 't03', 't04', 't05']
const FRESH = {
  p03: 'Barcelona v Man City UCL Tue 8 Dec 2026 (kick-off time, venue), Yamal injury status/return ("out until January", source ESPN 3 Dec), KickOff/Opta model numbers (48/20/32 or current), Barca 4-1 Celta (5 Dec), quiz answer (City UCL wins v Barca count) still B.',
  p05: 'Vinicius Madrid goal drought (still no goal since 26 Aug? did he score 6-7 Dec?), 35 UCL goals tie with Puskas, Opta UCL title percentages (Madrid 10.7 %, Arsenal 18.6 % or current), next Madrid UCL match 9 Dec.',
  p02: 'Salah (Trabzonspor) Super Lig goals after the 6 Dec match (quiz answer 10 goals after 14 games: still correct? if he scored on 6 Dec the count/games changed), StatsUltra title probabilities (pre-match 75/11 vs post-match ~74/12), Corum 3-0 result.',
  t06: 'Premier League scorers after Sunday 6 Dec (Calvert-Lewin 8, Haaland 12, Isak 7 or current), quiz answer "second after Saturday" wording still true, TNT/bet365 Golden Boot prices 1/3 and 8/1 dated 4 Dec.',
  p04: 'Arsenal v Tottenham 6 Dec result and the table: is Liverpool still 5 points behind Arsenal? Chelsea 3-0 Liverpool archive answer C unaffected. Barcola red card facts.',
  t01: 'Opta Analyst relegation numbers (41.3 % dated 3 Dec), Coventry 3-1, live table/18th-20th chances on publish day, "10 of 17 (58.8 %)" answer.',
  t02: 'Alonso sack odds 4/1 (Bookies.com/Betano 4 Dec), Le Bris 5/2, Chelsea 3-0 (ESPN 5 Dec), any sacking news since 5 Dec (if Alonso was sacked the story must change or be held).',
  t03: 'Bruno Fernandes extension/Ornstein report status, any new reporting since 28 Nov, answer "NEXT SUMMER" still the reported timeline.',
  t04: 'Olise Ballon d\'Or price (bet365 8/1 on 17 Nov) and Hainer quote date, current position, any Olise news since 5 Dec.',
  t05: 'Football Whispers index 64/100 for Haaland, Madrid lunch/Perez report, any new Haaland-Madrid reporting since 5 Dec.',
}

const BUILD = { type: 'object', properties: { id: { type: 'string' }, master: { type: 'string' }, upload: { type: 'string' }, srt: { type: 'string' }, publish_json: { type: 'string' }, first_frame: { type: 'string' }, duration_s: { type: 'number' }, lufs: { type: 'number' }, qc_pass: { type: 'boolean' }, story_edits: { type: 'array', items: { type: 'string' } }, fresh_check: { type: 'array', items: { type: 'string' } }, fixed_issues: { type: 'array', items: { type: 'string' } }, known_defects: { type: 'array', items: { type: 'string' } }, core_bugs: { type: 'array', items: { type: 'string' } }, hold_reason: { type: 'string' }, notes: { type: 'string' } }, required: ['id', 'master', 'qc_pass', 'known_defects', 'notes'] }
const QA = { type: 'object', properties: { id: { type: 'string' }, verdict: { type: 'string', enum: ['pass', 'fix', 'fail'] }, issues: { type: 'array', items: { type: 'object', properties: { severity: { type: 'string', enum: ['high', 'med', 'low'] }, t: { type: 'string' }, problem: { type: 'string' }, fix: { type: 'string' } }, required: ['severity', 'problem', 'fix'] } }, checks: { type: 'array', items: { type: 'string' } } }, required: ['id', 'verdict', 'issues'] }
const CORE = { type: 'object', properties: { lane: { type: 'string' }, done: { type: 'array', items: { type: 'string' } }, not_done: { type: 'array', items: { type: 'string' } }, contract: { type: 'string' }, files_changed: { type: 'array', items: { type: 'string' } }, verification: { type: 'array', items: { type: 'string' } }, notes: { type: 'string' } }, required: ['lane', 'done', 'not_done', 'verification', 'notes'] }
const INTEG = { type: 'object', properties: { pass: { type: 'boolean' }, checks: { type: 'array', items: { type: 'object', properties: { item: { type: 'string' }, ok: { type: 'boolean' }, evidence: { type: 'string' } }, required: ['item', 'ok', 'evidence'] } }, failures: { type: 'array', items: { type: 'string' } }, notes: { type: 'string' } }, required: ['pass', 'checks', 'failures'] }

const COMMON = `
Project: ${ROOT}. v13 DOT-style quiz Shorts (YouTube channel About Football). Today is Mon 2026-12-07 (Europe/Sofia). Binding docs: ${V13}/DOT_STYLE.md, ${V13}/QUIZ_HOOK.md, ${V13}/SCHEMA.md, ${V13}/gfx_dot/PROPS_DOT.md, ${V13}/tools/TRACKER.md. Story files ${V13}/stories/<id>.json; facts ${V13}/work/<id>/facts.md + script_notes.md.
Commands (run from ${ROOT}; heavy jobs go through tools/slot.sh automatically):
- clip: python3 v13/tools/peek.py --src <raw> --t <s> --out <png> (LOOK at it); python3 v13/tools/prep_clip.py ... --out-file v13/work/<id>/clips/NN.mp4 --src-url <url> --keep; QC: python3 v13/tools/sheet.py <clip> --step 0.25 --cols 11 --boxes --width 200 (LOOK).
- voice: ${KV} v13/voice13.py <id>
- plan/gfx: python3 v13/build13.py <id> --stage gfxjson   (gfx.json, timeline.json, srt, publish.json; runs gfx_dot/validate.mjs)
- overlay: v13/gfx_dot/render.sh <id> gfx ; composited stills: v13/gfx_dot/preview.sh <overlay.mov> <bg.mp4> <outdir>
- audio: python3 v13/build13.py <id> --stage audio ; video: python3 v13/build13.py <id> --stage video --require-gfx
Hard rules: 1080x1920, 30 fps, <= 58 s, -14 LUFS, TP <= -1, think pause 2.5 s of voice digital silence with music audible, <= 2 quiet SFX, plain WHITE Impact subtitles with black outline (no yellow highlight), picture matches the words, answer never visible/spoken before the reveal, reveal letter == story.quiz.correct in JSON, frame and voice. Footage = uncleared third-party broadcast footage: never call it licensed. No betting advice, no bookmaker promotion, no visible betting-brand boards/shirts. Every number dated and sourced; on-screen source dates are the SOURCE's publication date in "3 Dec 2026" style, never the news date.
Nobody can listen: measure audio (ebur128, stems, faster-whisper), look at frames (ffmpeg -ss t -i file -frames:v 1 x.png, then Read the PNG). Never claim you heard anything. Scratch: ${SP}/<id>/ .
QA findings from the first full build (all 10 stories, verdict fix): ${SP}/v13_qa.json (per id: issues with severity/t/problem/fix). Build reports: ${SP}/v13_build.json. Clip reports: ${SP}/v13_clips.json.
`

phase('Core')
const BUILD_LANE = `CORE BUILDER LANE. You own ONLY ${V13}/build13.py, ${V13}/voice13.py, ${V13}/tools/** and doc updates in ${V13}/QUIZ_HOOK.md / SCHEMA.md / PLAYBOOK.md. Do NOT edit gfx_dot/** (a parallel lane owns it) and do NOT edit stories/*.json except the mechanical batch edits named below. Back up build13.py and voice13.py first (*.bak_pre_fixround).
${COMMON}
These defects recur across all 10 stories (read v13_qa.json to see the evidence). Fix them centrally:
B1 SRT (write_srt): ts() rounding bug produced '00:00:32,1000' -> compute total integer ms first, then split. Clamp every cue end to min(end, next_start - 0.001). No zero/negative cues. Use the DISPLAY text (line 'show' override or a display-spelling map with accents, e.g. Raúl, Puskás, Di Stéfano, Estêvão) not TTS respellings. Cues at sentence/phrase level, <= 42 chars/line, <= 2 lines, inside the video duration. Keep quiz-phase cues (accessibility) but non-overlapping.
B2 Caption chunking (group_cards/build_captions): never split between consecutive capitalised tokens of one name ('LE / BRIS'). Remove yellow highlight entirely (hi and number auto-highlight off): plain white. Suppress captions while hook_title is on screen (it carries the claim). While a hero_word or interlude is visible, drop from the overlapping caption chunk the tokens the hero represents (the trigger word plus its number/unit words, e.g. 'seventy-four seconds' for '74 SEC', 'twenty-two goals' for '22'); keep the other words; skip empty chunks. Quiz ask subtitles must be hidden exactly from card entry, not earlier (p04/p05 had ~0.9 s with no text). Default card trigger = first spoken word of the quiz_q line unless the story sets one.
B3 hook_title source/date: today the builder takes sources[0] + news_date, which put wrong sources/dates on 5 covers. Support story.hook = {source, date} (date = source publication date) and sources[i].hook=true; fall back to sources[0] with sources[0].date (publication), never news_date. Format dates '3 Dec 2026'. The header right side may keep the news date.
B4 run_qc no_black_frames: whitelist black intervals that coincide (+-0.1 s) with designed covers from gfx.json (transition items' covered spans, interludes, quiz hourglass window and reveal pinch). Fail only on unplanned black. Add warnings (not failures) for designed covers whose black exceeds 0.2 s. Add SRT validity checks (ms < 1000, no overlaps, inside duration) to qc.
B5 Ding/SFX: card-ding default gain -16 dB relative to the voice and clamp any story ding gain to <= -14; place the ding so it ends its attack >= 0.12 s before the reveal voice onset (it must not mask the letter). Batch-edit all 10 stories' ding gain to -16 (mechanical, log it).
B6 Think silence: for quiz stories force lock_in gap_s = 0 and reveal lead_s = 0 in plan() so measured voice silence (last voice sample -> next) is 2.45-2.6 s; verify by measuring stems.
B7 Loop echo: the final 0.45 s of the video must show the same base picture as frame 0 (freeze of the frame-0 picture, same crop) so the last frame matches frame 0 apart from overlay text; coordinate with the gfx lane contract: end_card gets prop fade_out_s (default 0.45) and is fully transparent on the last frame. Measure last-vs-first base-frame mean abs diff (target < 6/255 on the base picture).
B8 Uncovered cut into the think shot: if the think line's first shot differs from the previous shot, apply a 6-frame dissolve at that cut automatically (or extend the previous clip), so no hard cut sits at the think start (t01, t04, t03, t02 had one).
B9 write_publish: pinned comment must NEVER contain the answer letter or value ('Which did you pick: A, B or C? Tell me why.'). Odds disclaimer only if the story has odds/prices; otherwise 'third-party model/statistics, not betting advice'. Keep 'Footage: uncleared third-party broadcast footage, used for commentary' style wording (never 'licensed'). Include story.publish.standins disclosure line if present.
B10 voice13 pronunciation: add a TTS-only respelling map (display/captions keep the real spelling, word timings must still map 1:1 to display tokens): Puskas, Vinicius, Opta, KickOff, Celta, Yamal, Ornstein, Estevao, Calvert-Lewin, Evanilson, Le Bris, Chavarria, plus answer letters: in reveal/closer lines speak letters as an unambiguous form (e.g. "It's C." -> TTS "It's... see." or "The answer is C"), verify with faster-whisper (base.en or small.en) that each respelt name/letter is recognised (prob >= 0.6) on a quick test synthesis; document the map in QUIZ_HOOK.md. Do not re-voice whole stories yourself (story lanes will), but prove the map on short test sentences.
B11 Quiz props passthrough for the gfx lane contract: quiz.answer_sub -> quiz_card props.answer_sub (e.g. '58.8 %', '39 games'); quiz_card props.reveal_large_s default 2.0; kicker/question strings passed with correct casing (never lower-case proper nouns/acronyms); prob_bars rows passed in the order the voice speaks them, each row {label, pct, sub?} where sub carries a quoted price like '8/1' if the story has it.
B12 Regression: run --stage gfxjson for all 10 stories and node gfx_dot/validate.mjs on each (0 errors); run a full srt+publish write for each and check B1/B9 mechanically. Do not render full videos (the integration lane will). Return done/not_done, files changed, exact verification evidence, and the contract fields you emit.`
const GFX_LANE = `CORE GFX LANE (Remotion DotOverlay). You own ONLY ${V13}/gfx_dot/** (src, docs PROPS_DOT.md/HUD.md/TYPE.md/TRANSITIONS.md, examples, validate.mjs, cuts.mjs, render scripts). Do NOT edit build13.py, voice13.py or stories (a parallel lane owns them). Back up gfx_dot/src first (cp -R src src.bak_pre_fixround).
${COMMON}
Render with v13/gfx_dot/render.sh on example gfx.json files (chrome copy in ~/.cache/v13-remotion); verify by extracting frames and LOOKING, plus alpha/pixel measurements and tsc. Fix these recurring defects (evidence in v13_qa.json):
G1 Reveal pinch: the quiz hourglass window 'cover' end currently leaves 0.30-0.33 s of near-black and the reveal letter/answer becomes legible ~0.3-0.5 s after the reveal voice starts. Make total black <= 0.2 s (<= 6 frames) and the letter + answer text legible no later than t_reveal + 0.1 s.
G2 Quiz option chips/rows overflow ('NEXT SUMM', 'CHELSEA 3-' + invisible '0', 'THIS JANUARY' into chip B, CALVERT-LEWIN tiny while ISAK large). Auto-fit: one uniform font size for all three options = the largest that fits every option (up to 18 chars, e.g. 'CALVERT-LEWIN · 8', 'LIVERPOOL 2-1', 'NEXT SUMMER'), no overflow in ask/pill/think/reveal phases, highlighted chip text fully visible with contrast.
G3 Casing: never lower-case supplied text (kickers rendered 'City ucl wins v barca?', 'Liverpool at chelsea?', 'Second after saturday', '17 pl teams on 8 pts'). Render kicker/question/answer strings verbatim; if a sentence-case transform exists, only apply it to ALL-CAPS input and keep acronyms (UCL, PL, UEFA), proper nouns and anything with digits.
G4 Think pendulum must come to rest on no option (neutral centre), never above a wrong or right option.
G5 Paper interlude enter/exit flashes (luma 55->215 in 4 frames). Use an >= 8-frame dot-grow/wipe reveal so there is no white flash.
G6 Count-ups on multi-row cards (stat_row, prob_bars) pass through wrong values (e.g. CALVERT-LEWIN 7 / ISAK 6, 61 % equal to a quiz option). Multi-row cards appear at their final values (slide/fade); count-up only for single hero numbers.
G7 prob_bars: rows rendered in the given order; variant 'hero' big number = rows[0]; render optional row.sub (quoted price, e.g. '8/1') under the percentage; ink panel behind the card for legibility on footage.
G8 ball_marker: while the quiz pill is visible, ring+dot+nameplate must stay below the pill zone (y >= 296) - clamp or hide the marker; no overlap with the pill.
G9 Reveal-large card: default length 2.0 s (props.reveal_large_s), and the footage stays visible dimmed (ink ~65 % panel, not opaque) so the picture is not removed for 2.8 s; optional props.answer_sub line under the answer (e.g. '58.8 %', '39 games'); exit animation >= 0.3 s; ghost option plates leave with the card.
G10 end_card: prop fade_out_s (default 0.45) - fully transparent on the last frame so the last frame shows the clean picture (the builder freezes the frame-0 picture there for the loop echo).
G11 Hero/card overlap: hero ghost echoes reach y~960; make the validator warn when a hero overlaps a card/lower_third in time, and when a lower_third overlaps the quiz card rows region during the ask.
G12 validate.mjs: keep strictness; document every new/changed prop in PROPS_DOT.md (answer_sub, reveal_large_s, fade_out_s, row.sub).
Verification: tsc clean; validate examples; render the quiz example and a prob_bars/stat_row/interlude/end_card example; LOOK at frames for G1-G10 (reveal frames t_reveal-0.2..+0.3, chips with the long options above, pendulum end, paper interlude enter frames, last frame alpha=0); determinism md5 on a re-render. Return done/not_done, files, evidence, and the exact prop contract.`
const core = await parallel([
  () => agent(BUILD_LANE, { label: 'core:builder', phase: 'Core', schema: CORE }),
  () => agent(GFX_LANE, { label: 'core:gfx', phase: 'Core', schema: CORE }),
])
const coreB = core[0], coreG = core[1]
log(`core builder: ${coreB ? coreB.done.length + ' done / ' + coreB.not_done.length + ' not done' : 'FAILED'}; core gfx: ${coreG ? coreG.done.length + ' done / ' + coreG.not_done.length + ' not done' : 'FAILED'}`)

phase('Integrate')
const integPrompt = (extra) => `INTEGRATION CHECK of the core fixes. Two lanes just changed the builder and the gfx kit:
BUILDER LANE REPORT: ${JSON.stringify(coreB).slice(0, 6000)}
GFX LANE REPORT: ${JSON.stringify(coreG).slice(0, 6000)}
${extra || ''}
${COMMON}
Do a FULL rebuild of story t02 (voice -> gfxjson -> overlay render -> audio -> video). Do not change t02's content beyond what the core lanes changed. If the two lanes' contracts do not meet (prop names, missing passthrough, validator errors), FIX the glue in either build13.py or gfx_dot (you may edit both; keep backups), then rebuild. Then verify each systemic item with evidence (frames you LOOKED at, measurements): B1 SRT valid & non-overlapping & display spellings; B2 white captions, no hero-word duplication, no caption during hook_title, captions hidden exactly from card entry; B3 hook source/date = Bookies.com 4 Dec 2026 style (from story or fallback rules; if t02's story lacks a hook field, set stories/t02.json hook = the 4/1 price source); B4 qc pass true with designed covers whitelisted and an unplanned-black test still failing (synthesize a test if needed); B5 ding RMS at least 12 dB under voice RMS and not overlapping the letter; B6 voice silence 2.45-2.6 s; B7 last frame base == frame 0 base; B8 no hard cut at think start; B9 pinned comment without answer; B10 reveal letter recognised by Whisper; G1 black <= 0.2 s and letter legible by t_reveal+0.1; G2 chips fit; G3 casing; G4 pendulum neutral; G9 reveal card 2.0 s with footage visible; G10 end card gone on last frame. Also run --stage gfxjson + validate on all 10 stories (0 errors). Return pass (all items ok) + per-item evidence + failures.`
let integ = await agent(integPrompt(), { label: 'integrate:t02', phase: 'Integrate', schema: INTEG })
if (integ && !integ.pass) {
  log(`integration failures: ${integ.failures.join(' | ').slice(0, 400)}`)
  integ = await agent(integPrompt(`A first integration pass FAILED these items: ${JSON.stringify(integ.failures)}. Evidence: ${JSON.stringify(integ.checks).slice(0, 5000)}. Fix the root causes in build13.py / voice13.py / gfx_dot (you own all three now), then rebuild t02 fully and re-verify EVERY item.`), { label: 'integrate:repair', phase: 'Integrate', schema: INTEG })
}
log(`integration pass=${integ && integ.pass}`)
const INTEG_NOTE = `Core fixes status (integration on t02): pass=${integ && integ.pass}. Remaining core failures: ${JSON.stringify(integ ? integ.failures : ['integration agent failed'])}. New contract fields: story.hook {source,date}; quiz.answer_sub; quiz_card reveal_large_s (2.0 default); prob_bars row.sub; end_card fade_out_s; TTS respelling map in voice13 (see QUIZ_HOOK.md); captions auto-drop hero tokens and hide during hook_title; ding -16 dB; lock_in gap 0 / reveal lead 0 forced; loop-echo freeze automatic; 6-frame dissolve into think shot automatic; qc whitelists designed covers. Builder lane: ${JSON.stringify(coreB ? coreB.contract || '' : '').slice(0, 1500)} Gfx lane: ${JSON.stringify(coreG ? coreG.contract || '' : '').slice(0, 1500)}`

phase('Stories')
const fixPrompt = (id, issues, round) => `STORY FIX LANE ${round} for ${id}. You own ONLY ${V13}/stories/${id}.json, ${V13}/work/${id}/**, ${V13}/voice/${id}*, ${V13}/out/${id}/**. Do NOT edit build13.py, voice13.py, tools or gfx_dot (shared by 10 parallel lanes): if you find a core bug, work around it in the story file if possible and report it in core_bugs.
${COMMON}
${INTEG_NOTE}
Issues to resolve (from independent QA): ${JSON.stringify(issues).slice(0, 9000)}
Tasks:
1) FRESHNESS (today 7 Dec): re-verify with WebSearch/WebFetch from primary/reputable sources: ${FRESH[id] || 'all time-sensitive numbers and the quiz answer'}. If a fact changed, update the story (vo, items, quiz, sources with dates, facts.md with a dated note) so every statement is true as of today and dated; if the quiz answer is no longer clean, rewrite the quiz minimally and keep it correct; if the story's premise collapsed, set hold_reason and stop after documenting.
2) Fix EVERY high and med issue and every low issue that is cheap. Priorities: picture contradicting words (a different identifiable player/event under a named person/event) -> swap to an on-topic shot from work/${id}/raw/moments.json or other v13 work/*/raw pools with the same player, re-prep clips, or reorder shots; generic mood stand-ins are allowed only if they do not contradict the words and carry an ARCHIVE-type label; betting-brand boards/shirts in frame -> re-crop/re-window/blur; hero/label timing must appear on the spoken word; no hero/lower_third over the quiz rows; reveal card must not hide shots tied to spoken names. You MAY fetch at most 3 new sources with yt-dlp (~/.agent-reach-venv/bin/yt-dlp) only from official club/league YouTube channels, 1080p max, logged in moments.json with rights "uncleared".
3) Use the new core features: set story.hook {source,date} for the claim; set quiz.answer_sub where the voice gives a number not on the card; check TTS respellings cover every name in your vo (add story-level respellings only if the core map lacks one and voice13 supports it).
4) Rebuild: voice (only if words changed or respellings apply to your names - re-voice if the reveal letter or a key name was mis-recognised in v13_qa.json), gfxjson (0 validator errors), overlay, audio, video. qc.json pass must be true.
5) Verify yourself: frames at frame 0 (cover), each quiz phase, every transition (3 frames around each cut), each hero, start/middle/end of every line, the last frame; measure think silence, ding level, LUFS/TP; run faster-whisper on the reveal wav to confirm the letter; check srt and publish.json (no answer in pinned comment, honest stand-in/footage wording, sources dated).
Return the BUILD report: paths, qc, story edits, fresh_check (what you re-verified, with source + date), fixed_issues, known_defects (anything still imperfect, honestly), core_bugs, hold_reason (empty if publishable).`
const qaPrompt = (id, build, prev) => `INDEPENDENT PUBLISH-GATE QA of ${id}. Trust nothing the fix lane says; default to finding defects. This verdict decides whether the video is published on YouTube today.
${COMMON}
${INTEG_NOTE}
Fix lane report: ${JSON.stringify(build).slice(0, 4000)}
Earlier issues that must now be gone: ${JSON.stringify(prev).slice(0, 5000)}
Check with evidence (frames you extracted and LOOKED at, ffprobe/ebur128, stems, JSON, Whisper): (1) format/duration/LUFS/TP/upload copy <= 9.4 MB; (2) frame 0 strong hook (also the cover first-frame.png) and loop echo; (3) quiz: card enters on the spoken question, options on their words, answer hidden before reveal, think voice silence 2.45-2.6 s, reveal letter == story.quiz.correct in JSON/frame/voice (Whisper), ding quiet and not masking; (4) every cut hidden under a cover or a deliberate in-beat hard cut/dissolve, no hard cut at think start, covers >= 3.5 s apart, black <= 0.2 s per cover; (5) plain white Impact subtitles, no overlap with hero/marker/cards, no hero-word duplication, hidden in quiz phases; (6) PICTURE = WORDS for every line (frames at start/middle/end of each line): any shot that shows a different identifiable person/event while the words name one is HIGH; (7) betting-brand boards/shirts visible = HIGH if legible; (8) facts: re-verify the quiz answer and every time-sensitive number with WebFetch/WebSearch as of today 7 Dec; any false/undated/wrongly sourced on-screen claim = HIGH; no betting advice; (9) srt valid (ms<1000, no overlaps, display spellings) and publish.json (title <= 70, <= 3 hashtags, description hook, no answer in pinned comment, footage never called licensed).
Verdict: pass only if no high and no med issues remain (honest generic stand-ins that do not contradict the words are low). Return verdict + issues + checks.`

const results = await pipeline(
  IDS,
  (id) => {
    let qa = null
    return Promise.resolve().then(() => agent(fixPrompt(id, 'see ' + SP + '/v13_qa.json key ' + id + ' (all issues)', 'round 1'), { label: `fix1:${id}`, phase: 'Stories', schema: BUILD }))
  },
  (f1, id) => {
    if (!f1) return null
    if (f1.hold_reason) return { id, f1, held: true }
    return agent(qaPrompt(id, f1, 'all issues for ' + id + ' in ' + SP + '/v13_qa.json'), { label: `qa1:${id}`, phase: 'QA', schema: QA }).then(q1 => ({ id, f1, q1 }))
  },
  (r, id) => {
    if (!r || r.held || !r.q1) return r
    if (r.q1.verdict === 'pass') return r
    const open = r.q1.issues.filter(x => x.severity !== 'low').concat(r.q1.issues.filter(x => x.severity === 'low').slice(0, 6))
    return agent(fixPrompt(id, open, 'round 2'), { label: `fix2:${id}`, phase: 'Stories', schema: BUILD }).then(f2 => ({ ...r, f2 }))
  },
  (r, id) => {
    if (!r || r.held || !r.f2) return r
    if (r.f2.hold_reason) return { ...r, held: true }
    return agent(qaPrompt(id, r.f2, r.q1.issues), { label: `qa2:${id}`, phase: 'QA', schema: QA }).then(q2 => ({ ...r, q2 }))
  },
)
const summary = results.map((r, i) => {
  if (!r) return { id: IDS[i], status: 'agent_failed' }
  const last = r.q2 || r.q1
  const build = r.f2 || r.f1
  return { id: r.id, status: r.held ? 'held' : (last ? last.verdict : 'no_qa'), hold_reason: build ? build.hold_reason || '' : '', master: build ? build.master : '', upload: build ? build.upload : '', srt: build ? build.srt : '', publish_json: build ? build.publish_json : '', first_frame: build ? build.first_frame : '', fresh_check: build ? build.fresh_check : [], known_defects: build ? build.known_defects : [], core_bugs: build ? build.core_bugs : [], open_issues: last ? last.issues : [] }
})
return { core: { builder: coreB, gfx: coreG, integration: integ }, summary }
