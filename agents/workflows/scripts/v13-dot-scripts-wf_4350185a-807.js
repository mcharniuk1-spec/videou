export const meta = {
  name: 'v13-dot-scripts',
  description: 'Write + fact-check + validate 10 DOT-style quiz scripts (story JSON, facts.md, clip plan) for the v13 pack',
  phases: [{ title: 'Write', detail: 'research + script per story' }, { title: 'Review', detail: 'independent adversarial fact/craft review' }, { title: 'Fix', detail: 'apply review fixes, re-validate' }],
}

const ROOT = '<VIDEO_OPS>/research/football100'
const V13 = ROOT + '/v13'
const STORIES = [
  { id: 'p02', correct: 'A', music: 'dot-loner' },
  { id: 'p03', correct: 'B', music: 'dot-electro-dreams' },
  { id: 'p04', correct: 'C', music: 'dot-swish-swed' },
  { id: 'p05', correct: 'B', music: 'dot-digital-clouds' },
  { id: 't01', correct: 'C', music: 'dot-tech-house-vibes' },
  { id: 't02', correct: 'A', music: 'dot-brainiac' },
  { id: 't03', correct: 'B', music: 'dot-loner' },
  { id: 't04', correct: 'C', music: 'dot-tech-house-vibes' },
  { id: 't05', correct: 'A', music: 'dot-brainiac' },
  { id: 't06', correct: 'C', music: 'dot-swish-swed' },
]

const RESULT = {
  type: 'object',
  properties: {
    id: { type: 'string' }, story_path: { type: 'string' }, facts_path: { type: 'string' },
    validate_ok: { type: 'boolean' }, spoken_words: { type: 'number' }, est_duration_s: { type: 'number' },
    quiz_correct: { type: 'string' }, answer_text: { type: 'string' }, hook_line: { type: 'string' },
    clips_planned: { type: 'number' }, open_issues: { type: 'array', items: { type: 'string' } }, summary: { type: 'string' },
  },
  required: ['id', 'story_path', 'validate_ok', 'spoken_words', 'summary', 'open_issues'],
}
const REVIEW = {
  type: 'object',
  properties: {
    id: { type: 'string' },
    verdict: { type: 'string', enum: ['ship', 'fix', 'drop'] },
    issues: { type: 'array', items: { type: 'object', properties: { severity: { type: 'string', enum: ['high', 'med', 'low'] }, where: { type: 'string' }, problem: { type: 'string' }, fix: { type: 'string' } }, required: ['severity', 'problem', 'fix'] } },
    facts_checked: { type: 'number' }, facts_wrong: { type: 'number' },
  },
  required: ['id', 'verdict', 'issues'],
}

const COMMON = `
Project root: ${ROOT}. Today is 2026-12-06 (Europe/Sofia). Reply/report in English inside JSON. The channel is YouTube Shorts "About Football" (aboutfootball.uk). Rules from the owner (binding): interesting + provocative + explanatory storytelling, gives the characters' backstory, ends with a forecast, humour that stays informative (dry, never filler), latest news, odds/probabilities/rumours on very popular personalities, NO betting advice (say "market/odds snapshot per <source>, <date>"), every number dated and sourced, rumours labelled REPORTED/RUMOUR with the source named, picture must match the spoken words, no invented facts or quotes. Footage is uncleared third-party broadcast footage: never claim it is licensed.
Read these first (they are binding and complete): ${V13}/QUIZ_HOOK.md, ${V13}/DOT_STYLE.md, ${V13}/PLAYBOOK.md, ${V13}/STORY_CRAFT.md (incl. both 2026-12-06 UPDATE sections: 8-beat quiz arc and the text pipeline A-G), ${V13}/SCHEMA.md, ${V13}/gfx_dot/PROPS_DOT.md (sections 3-4 for hero_word, transition, quiz_card), ${V13}/stories/_example.json (old-style example; the new fields below are added by build13.py).
`

const SCHEMA_NEW = `
STORY FILE (v13/stories/<id>.json) = SCHEMA.md plus these DOT/quiz fields (build13.py already supports them; run \`python3 ${V13}/build13.py ${V13}/stories/<id>.json --validate\` until it prints "valid" with no ERROR lines; read warnings and fix those that matter):
- "topic": short ALL-CAPS topic for the header (e.g. "RELEGATION RACE").
- "voice": {"name":"bm_george","speed":1.0}. "music": {"track":"<dot track slug, given below>","start_s":<bar-aligned start from ${V13}/music/DOT_MUSIC.md table>,"level":0}. "style":{"renderer":"dot","drift":0.03}.
- "status": {"tag":"CONFIRMED|OFFICIAL|REPORTED|RUMOUR|MARKET","color":"#hex"} (pill colours: green #2ECC71, amber #FFAA1E, RUMOUR/MARKET red #FF5620 per DOT tokens), "news_date" = date of the newest fact (<= 7 days old), "title","hook" (ALL CAPS claim for frame 1 closing with a full stop).
- "quiz": per QUIZ_HOOK.md section 3 (type, question<=6 words ALL CAPS, question_short<=22 chars, options A/B/C each <=18 chars/<=4 words, correct (GIVEN below), answer_text, answer_source dated+named, trigger_words {"card","A","B","C"} = words from the quiz_q line text, think_s 2.5). The reveal must be a dated, sourced, verifiable number/name/outcome; distractors plausible and sourced where possible; do NOT speak or show the answer before the reveal line (build13 warns if the answer text appears in an earlier vo).
- "lines": 12-18 lines. Every line: "role" (claim|quiz_q|story|lock_in|think|reveal|closer), "beat" (1..8; the 8 beats of STORY_CRAFT UPDATE 2: 1 hook+question, 2 who/backstory, 3 expectation, 4 twist, 5 why, 6 context/odds, 7 forecast, 8 lock-in/think/reveal/closer — use exactly beats 1..8), "vo" (empty string ONLY for the single think line which has "hold_s": 2.5), "shots":[{"clip":"NN", "dur_s":?, "anchor":"goal|strike|...", "into":"cut|dissolve"...}] (clip ids are numeric strings, 2 digits; EVERY line including think needs >=1 shot; think line: one long slow shot or a freeze of the hero frame), optional "items":[HUD items per SCHEMA/PROPS_DOT: ball_marker, scorebug, stat_row, prob_bars, rumour_card, transfer_card, lower_third ... with at_word timing], optional "hero":{"kicker"<=3 words,"word" (ONE word/number),"sub","dot":"period|ampersand|letter:<i>|none","trigger_word":"<spoken word in that line>","len":2.2,"pos":"upper"}, optional "transition_in":{"kind":"dot_wipe|hourglass|halftone|streak|card","anchor":{"track":"clip:NN"} or {"x":..,"y":..},"theme":"ink|paper","label":"for streak"} (use at beat boundaries only, first line none, >= 3.5 s apart, meaning per DOT_STYLE section 4), "hi":["words"], "sfx": only if essential (max 2 in the whole story, names: kick post net cheer swell applause chant groan steps ding whoosh bass thud; the reveal line should carry "ding" at its first word, gain -6).
- Word budget: 115-135 spoken words total, sentences <= 18 words, short punchy storytelling; ~2.6-2.8 words/s; target 48-56 s total (think pause 2.5 s included, build13 reports est length after voice; estimate = words/2.7 + 2.5 + pauses).
- "sources":[{"claim","url","name","date","show"}] — every number/claim in the script traced to a real fetched URL with a date; show:true on the 1-2 most important. "footage_credits":[...] naming the channel + upload date + moment ids used.
- "publish": {"title" (<=70 chars, subject name first, provocative, no clickbait lies), "description" (hook in the first 125 chars; then 2-3 dated facts with sources; the true disclosure lines "Footage: <channels>, used for commentary/news reporting; narration is AI-generated (synthetic voice); odds are bookmaker/market snapshots, not advice."; music credit line if licence requires; <=3 hashtags), "tags":[<=12], "pinned_comment": (the quiz answer prompt: "Did you pick <letter>? ..."), "category":"Sports"}.
- "clips_plan": [{"clip":"NN","moment":"mXX" (from v13/work/<id>/moments.json; ONLY moments verified to show what the line says), "in_s","out_s" (within that raw file), "subject_t","subject_box" (x,y,w,h normalised, from peek.py on the raw moment: run \`python3 ${V13}/tools/peek.py --src <raw mp4> --t <s> --out ${V13}/work/<id>/peek/<name>.png\` and LOOK at the PNG), "event_t","event_kind","zoom_punch","slowmo":"ta:tb:rate" or null,"blur":1.0,"why":"what in the picture matches which spoken words"}] — the production lane will run prep_clip.py from this plan, so be exact and conservative (a tiny player in a wide shot is soft; prefer close/medium shots; avoid occlusions; never put a name caption on an unverified player).
`

phase('Write')
const results = await pipeline(
  STORIES,
  (st) => agent(`You are the SCRIPT lane for v13 story ${st.id}.
${COMMON}
Your inputs: ${V13}/research/R1.json or R2.json (entry with id "${st.id}": angle, facts with sources, personalities), ${V13}/work/${st.id}/FOOTAGE_NOTES.md and moments.json (verified moving footage; raw clips in ${V13}/work/${st.id}/raw/), prior-lessons in ${V13}/PLAYBOOK.md.
Constants for this story: quiz.correct MUST be "${st.correct}" (the correct letter is assigned across the batch; put the true answer on that letter and order distractors accordingly); music.track MUST be "${st.music}".
Do this:
1. Re-verify the key facts with WebSearch/WebFetch NOW (today is 2026-12-06): the headline numbers, the odds/probability snapshot, the latest result, and the exact quiz answer. If something changed since the research JSON (new match result, new odds), use the newer dated number and say so. Add EXTRA sourced background per featured character (career-defining facts, previous club history, relevant records) so the story explains who they are and why this matters — 3-6 vivid, checkable details. Reject any fact you cannot source.
2. Write ${V13}/work/${st.id}/facts.md: a table of every fact used (claim | value | source name | URL | date | how verified) + the quiz answer with its source + list of facts REJECTED and why + the forecast statement and its basis (a forecast = market/model snapshot or a clearly-labelled hypothesis, never certainty or betting advice).
3. Design the hook: claim 0-2.2 s combined with the quiz question (QUIZ_HOOK sections 1-2, 5) — provocative, specific, a name + a number — then the 8-beat story, the 'Lock in your answer.' line, the silent think line, the reveal, the closer. Apply the text pipeline: pick the hero word per beat (one per >= 2.5 s), kickers (where the dry humour lives, <= 3 words), subs from facts (source·date), the dot grammar, a transition per beat boundary with its meaning, timing from trigger words.
4. Write ${V13}/stories/${st.id}.json, then validate with build13 --validate and fix every ERROR. Also write ${V13}/work/${st.id}/script_notes.md: the beat table (beat | seconds est | vo | picture | hero/kicker/sub | transition), what each shot proves, and the forecast.
5. Self-check: read the vo aloud as prose — would a football fan keep watching? Is the answer given away early? Is every sentence true as written? Does each shot exist in moments.json and show what is said (open the FOOTAGE_NOTES verdict; look at contact sheets in work/${st.id}/cand/ or peek PNGs when unsure)?
${SCHEMA_NEW}
Return the structured result (validate_ok true only if build13 --validate printed valid with zero ERROR lines).`, { label: `script:${st.id}`, phase: 'Write', schema: RESULT }),
  (w, st) => agent(`You are an independent ADVERSARIAL REVIEWER of the v13 script ${st.id}. Do not trust the writer. Default to finding problems.
${COMMON}
Files: ${V13}/stories/${st.id}.json, ${V13}/work/${st.id}/facts.md, script_notes.md, FOOTAGE_NOTES.md, moments.json.
Check and report as issues (severity high = must fix before production; med = should fix; low = nit):
(a) FACTS: re-verify every number, date, name, score, odds figure and the quiz answer yourself with WebSearch/WebFetch against the cited source; mark wrong/stale/unsourced ones. Rumours stated as facts. Any betting advice. Forecast claimed as certainty.
(b) QUIZ: fair (answerable from clues in the story), answer not given away before the reveal, correct letter == "${st.correct}" and the same letter spoken in the reveal vo and set in quiz.correct, options plausible/distinct/short, ≤6-word question, the hook claim stands alone.
(c) CRAFT: 115-135 words, 8 beats 1..8 each used, sentences short, dry humour informative not filler, character backstory present, ends with a forecast before the lock-in, closer is a real question (no 'comment YES'/'follow for more'), hero words one per ≥2.5 s and extractable, kickers ≤3 words, transitions at beat boundaries only ≥3.5 s apart, no first-line transition.
(d) PICTURE=WORDS: for each shot/clip in clips_plan check the cited moment in moments.json/FOOTAGE_NOTES actually shows what the line says (look at the PNG sheets in work/${st.id}/cand/ or extract frames with ffmpeg and Read them). Flag any line whose footage is a stand-in; flag name captions on unverified players.
(e) validation: run \`python3 ${V13}/build13.py ${V13}/stories/${st.id}.json --validate\` and report ERRORs/warnings.
Return verdict ship|fix|drop and the issue list with concrete fixes.`, { label: `review:${st.id}`, phase: 'Review', schema: REVIEW }),
  (rv, st, i) => {
    if (!rv || rv.verdict === 'ship' || !rv.issues.some(x => x.severity !== 'low')) return { id: st.id, review: rv, fixed: false }
    return agent(`You are the FIX lane for v13 story ${st.id}. An independent reviewer found these issues (JSON):
${JSON.stringify(rv.issues, null, 1)}
${COMMON}
Open ${V13}/stories/${st.id}.json, facts.md, script_notes.md. Fix every high and med issue (verify claims yourself before changing them; keep what the reviewer got wrong and say so). Keep quiz.correct "${st.correct}". Update facts.md, script_notes.md and sources accordingly. Re-run \`python3 ${V13}/build13.py ${V13}/stories/${st.id}.json --validate\` until valid. If the facts do not support a strong story, say so in open_issues.
${SCHEMA_NEW}
Return the structured result.`, { label: `fix:${st.id}`, phase: 'Fix', schema: RESULT }).then(fx => ({ id: st.id, review: rv, fixed: true, fix: fx }))
  },
)
return results
