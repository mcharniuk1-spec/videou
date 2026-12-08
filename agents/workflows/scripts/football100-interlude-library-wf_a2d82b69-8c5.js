export const meta = {
  name: 'football100-interlude-library',
  description: 'Build the Remotion interlude library (themes, rig, templates, comic engine, validator, renderer) and QA it on video 016',
  phases: [
    { title: 'Core library', detail: 'themes, rig, props, boards, transitions, 5 non-comic templates, renderer, validator' },
    { title: 'Comic engine', detail: 'backgrounds, beat interpreter, comic validation + docs, video 016 comics' },
    { title: 'QA', detail: 'independent visual + contract review of video 016 output' },
    { title: 'Fix', detail: 'resolve QA defects, finalise DSL.md' },
  ],
}
const H = '<VIDEO_OPS>/research/football100'
const SPEC = `${H}/v2/SPEC_INTERLUDES.md`

phase('Core library')
const a = await agent(
`You are building the first half of a Remotion animation library for a 100-video football Shorts project.
Read ${SPEC} completely and follow it exactly. Working directory for code: ${H}/v2/remotion (already npm-installed, Remotion 4.0.290).
Also read ${H}/codex/v2/plan/016.md and ${H}/scripts/016.json, and LOOK at the Codex reference frames (Read tool on PNGs) listed in the spec.

YOUR SCOPE (agent A of two; agent B follows you and builds the comic engine on top of your code, so your code structure and naming must be clean and documented):
1. Theme system with all 9 style themes (palette, skin/hair/shirt sets, line weight, texture overlay, motion personality, fonts).
2. Parametric SVG character rig used by everything: roles from the spec, poses (idle, kick, run, celebrate, shrug, point, sit, cry, shock, think, hold, fall, dance, sleep, wave, shush, facepalm), emotes (neutral, happy, shock, angry-cheeky, smug, sweat, sleepy, cry, love, dizzy), blink, breathing, lip flap, squash/stretch, pose blending by time, flip, scale, hand-held props. Export a clean API (e.g. <Actor role pose emote x y scale flip t/>) that the comic engine will reuse unchanged.
3. Prop/icon library (every prop and icon named in the spec, 45+), drawn as flat vector with the theme outline.
4. Text boards (sign, neon, stamp, typed, ticket, scoreboard), speech bubbles, lower-third strips, tickers, number counters, poll bars, sfx bursts. Auto-fit text so it never overflows.
5. Transition library (>= 12 IN/OUT transitions, 0.25 s each) and the shared Interlude composition: Root.tsx registers composition id "Interlude" with inputProps {no, style, seqId, type, content, frames24, index}; calculateMetadata sets durationInFrames=round(frames24/24*30), fps 30, 1080x1920. Add a placeholder for type COMIC that agent B will fill (render an obvious TODO card).
6. Templates for HOOK, NEWS, INTERVIEW, PROVOC, STATS following the briefs in plan/016.md (and the generic briefs in the spec), with rich animation.
7. render.mjs (spec section 4.2), validate.py (non-comic checks now, with a clearly separated COMIC hook for agent B), the non-comic part of DSL.md, tools/contact.py.
8. Author ${H}/v2/content/016.json (non-comic sequences only for now, comic entries as the TODO placeholder {"type":"COMIC","todo":true}) and render them to ${H}/v2/seq/016/ ; build the contact sheet and review full-size frames yourself; iterate until each template meets the quality bar. Also test one other style label by rendering a throwaway content file for any other video whose style differs (e.g. look up plan.json for a CUTOUT-PAPER or INK-COMIC video) into ${H}/v2/review/_styletest/ to prove the themes differ visibly.
Keep notes on what you built in ${H}/v2/remotion/NOTES.md (architecture, file map, how to add a prop/pose/background/transition).
Return a short summary: file map, vocabulary sizes, render timing, known weaknesses.`,
  { label: 'lib-core', phase: 'Core library' })

phase('Comic engine')
const b = await agent(
`You are agent B building the COMIC engine of a Remotion animation library for a 100-video football Shorts project.
Read ${SPEC}, then ${H}/v2/remotion/NOTES.md and the source under ${H}/v2/remotion/src (agent A already built themes, rig, props, boards, transitions, templates, render.mjs, validate.py, DSL.md part 1, tools/contact.py).
Also read ${H}/codex/v2/plan/016.md (comic stories + beat tables) and look at the Codex comic frames (anim/001/s03, s05, s07; anim/012..015 comics).
Agent A's summary, for context: ${JSON.stringify(a).slice(0, 3000)}

YOUR SCOPE:
1. At least 14 backgrounds (stadium, pitch, tunnel, dressing-room, studio, street, office, living-room, press-room, night-city, podium, bench-area, training, plain-colour) re-skinned by theme, with ambient motion (crowd wave, drifting clouds, flickering lights, scrolling stripes).
2. The COMIC component: interpret the beats DSL from the spec (phase timing, actor placement/pose/emote changes with smooth blends, prop anims: drop, slide-l, slide-r, bounce, shake, grow, shrink, spin, float, arc, pulse, pop, wobble, orbit; sfx bursts; bubbles; camera push/shake/pan/zoom-out; silent BEAT phase where only breathing/blink/prop drift move; punchline TWIST hold). Panel-style framing like the Codex comics is welcome. Make the story READABLE in 1.5-2.5 s at phone size: big characters, one clear gag, one clear twist.
3. Replace the COMIC placeholder, extend validate.py with strict COMIC checks (vocab, beat coverage, recurring prop, callback, text limits), finish DSL.md with a COMIC chapter (exact vocabularies, 3 worked examples in different styles, do/don't list, common mistakes), update NOTES.md.
4. Author the COMIC entries of ${H}/v2/content/016.json from the plan briefs, validate (python3 ${H}/v2/remotion/validate.py), render all of video 016 into ${H}/v2/seq/016/, run python3 ${H}/v2/tools/contact.py 016, and review full-size frames. Iterate until every comic reads clearly and looks consistent with the non-comic cards (same cast look, same palette).
5. Stress test the engine with a second content file (a throwaway, in ${H}/v2/review/_styletest/) for another video with a DIFFERENT style label, plus a deliberately odd comic (two actors, a moving prop, a bubble) to prove it does not crash.
Return a short summary: vocab sizes, timing, known weaknesses.`,
  { label: 'lib-comic', phase: 'Comic engine' })

phase('QA')
const qa = await agent(
`Independent QA reviewer (read-only for code: you may only write files under ${H}/v2/review/qa/). Review the freshly built interlude library output for video 016.
Inputs: ${SPEC}; ${H}/codex/v2/plan/016.md; ${H}/v2/content/016.json; the rendered clips ${H}/v2/seq/016/*.mp4; the docs ${H}/v2/remotion/DSL.md; the reference Codex frames under ${H}/anim/001..015.
Do ALL of these checks with real evidence:
(1) Contract: for every clip use ffprobe: 1080x1920, 30 fps, h264 yuv420p, no audio, duration == round(plan_frames/24*30) frames. Extract ALL frames of each clip to a temp dir under v2/review/qa/ (ffmpeg) and verify: no two neighbouring frames byte-identical, no black/blank frames, first/middle/last frames differ, top 12% and bottom 20% free of text (inspect crops).
(2) Visual: view full-size frames (Read tool on PNGs) at ~10 evenly spaced times for every clip. List concrete defects: clipped or overlapping text, text outside allowed list, tiny figures, empty middle, label over prop, off-screen elements, ugly colour, unreadable type, static stretches, broken character limbs, transitions that do not reveal/cover correctly, same transition on neighbours.
(3) Content rules in the spec: allowed text, no invented quotes, no betting/injury/etc., original characters only.
(4) Compare against the Codex frames: is it at least as good? Where is it weaker?
(5) Run python3 ${H}/v2/remotion/validate.py on the content and confirm it rejects 3 deliberately broken copies of the content (write them under v2/review/qa/).
Return structured findings with severity (blocker|major|minor), exact sequence id and frame/time, and a one-line fix suggestion each.`,
  { label: 'qa-016', phase: 'QA',
    schema: { type: 'object', properties: {
      verdict: { type: 'string', enum: ['pass', 'pass_with_fixes', 'fail'] },
      findings: { type: 'array', items: { type: 'object', properties: {
        severity: { type: 'string', enum: ['blocker', 'major', 'minor'] },
        seq: { type: 'string' }, where: { type: 'string' }, issue: { type: 'string' }, fix: { type: 'string' } },
        required: ['severity', 'seq', 'issue', 'fix'] } },
      summary: { type: 'string' } }, required: ['verdict', 'findings', 'summary'] } })

phase('Fix')
let fixed = null
if (qa && qa.findings && qa.findings.length) {
  fixed = await agent(
`You are the library maintainer. Fix every blocker and major finding below (and minors that are cheap) in the Remotion library at ${H}/v2/remotion and in ${H}/v2/content/016.json, re-render video 016 into ${H}/v2/seq/016/ and re-run contact.py 016, re-view full-size frames to confirm each fix, update DSL.md/NOTES.md if vocabulary or behaviour changed. Do not run codex/check_anim.py. Findings JSON:\n${JSON.stringify(qa.findings, null, 1)}\nReturn a summary listing each finding id/seq and how it was resolved, plus anything left unresolved.`,
    { label: 'lib-fix', phase: 'Fix' })
}
return { a, b, qa, fixed }
