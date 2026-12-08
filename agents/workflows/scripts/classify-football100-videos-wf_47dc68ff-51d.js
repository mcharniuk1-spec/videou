export const meta = {
  name: 'classify-football100-videos',
  description: 'Two independent annotators classify 104 football Shorts scripts; adjudicate disagreements; cross-corpus QA',
  phases: [
    { title: 'Annotate', detail: '11 batches x 2 blind annotators write annot/A_NN.json and B_NN.json' },
    { title: 'Adjudicate', detail: 'resolve A/B disagreements per batch and merge to final/NN.json' },
    { title: 'QA', detail: 'cross-corpus consistency critic writes corrections' },
  ],
}

const H = '<VIDEO_OPS>/research/football100'
const R = H + '/report'
const BATCHES = []
for (let i = 0; i < 10; i++) {
  const nos = []
  for (let k = 1; k <= 10; k++) nos.push(i * 10 + k)
  BATCHES.push({ nn: String(i + 1).padStart(2, '0'), nos })
}
BATCHES.push({ nn: '11', nos: [901, 902, 903, 904] })

const ANNOT_SCHEMA = {
  type: 'object',
  properties: { file: { type: 'string' }, n: { type: 'integer' }, validator_output: { type: 'string' } },
  required: ['file', 'n', 'validator_output'],
}
const ADJ_SCHEMA = {
  type: 'object',
  properties: { batch: { type: 'string' }, disagreements: { type: 'integer' }, resolved: { type: 'integer' }, apply_output: { type: 'string' } },
  required: ['batch', 'disagreements', 'resolved', 'apply_output'],
}
const QA_SCHEMA = {
  type: 'object',
  properties: { corrections_file: { type: 'string' }, n_corrections: { type: 'integer' }, drift_findings: { type: 'array', items: { type: 'string' } }, notes_file: { type: 'string' } },
  required: ['corrections_file', 'n_corrections', 'drift_findings', 'notes_file'],
}

const COMMON = `You are annotating short English football Shorts (vertical videos, UK audience, comedian-style roast plus praise, ends with a CTA to aboutfootball.uk) so the owner can later compare VIEW PERFORMANCE across hook types, topics and story structures.
Project root: ${H}. Report folder: ${R}.
1) Run \`python3 ${R}/taxonomy.py\` once. It prints every allowed enum value with a definition, the score scales, the text limits and the record fields. Use ONLY those enum values (exact strings).
2) For each video number in your batch read ${R}/ctx/NNN.md (NNN zero-padded to 3 digits). It holds the voice-over lines, on-screen cards, the poster (cover) text, the facts used, and the author's own notes. You cannot watch the videos; judge the SCRIPT and the POSTER TEXT only. Do not invent facts or guess real view counts.
3) Fields per record (JSON object, keys exactly as in taxonomy.FIELDS): no, hook_type, hook_type_alt (second device in the first sentence, or "none"), hook_type_why (<=20 words, quote the key words), hook_basis, hook_basis_detail (<=25 words: the concrete fact/number/quote the hook is built on), story_summary (<=25 words), topic_primary, scope, subject_type, timeliness, uk_relevance, story_structure, twist_position, payoff_type, humour_type, humour_target, humour_intensity (0-3), dominant_emotion, comment_bait, cta_opener_type, then 1-5 integer scores: hook_strength, story_clarity, humour_quality, shareability, comment_potential, uk_fit, novelty, poster_title_sells_hook (does the poster headline plus bubble joke sell the reactions in the video), poster_joke_quality; virality_pred (1-10 integer, your PREDICTION of relative viral potential among UK football Shorts); poster_issue (<=25 words, "" if none), poster_change (<=25 words, concrete improvement or "keep"); risk_flags (non-empty list; use ["none"] alone if clean); changes (non-empty list of {priority P1|P2|P3, category from change_category, action <=20 words}; use [{"priority":"P3","category":"none","action":"-"}] only if truly nothing to improve).
4) Calibration: use the full scale. Across a batch of 10 the hook_strength, humour_quality and virality_pred values must NOT all be the same or all be 3. A flat or clichéd hook is a 2; a number-plus-twist or a strong curiosity gap is a 4-5. humour_intensity 0 means no joke at all. A hook_basis must name what the hook rests on, not how it sounds. "single_source" applies when n_sources is 1 or only one domain; "unverified_claim" applies to rumours, quotes and numbers the notes call unchecked; "over_length" only when chars exceed limit_chars; "betting_under18_appeal" only if the comic/cartoon style is strong; "overlap_other_video" only if you see a clearly duplicated story in the ctx notes (batch-mates can overlap, e.g. one club story in two videos). Mention concrete, actionable changes tied to what you read (e.g. the repeated CTA opener, a missing comment-bait line, a hook that buries the number).
5) Write the JSON list (one record per video, in your batch order) with the Write tool to the file named below, then run \`python3 ${R}/taxonomy.py validate <file> <comma-separated nos>\`. Fix and rewrite until it prints OK. Do not read any other file in ${R}/annot or ${R}/final (your annotation must be independent). Final reply: only the requested structured output.`

const roleA = `ROLE A: you are an editorial analyst. You care most about story shape, argument, accuracy and the quality of the humour.`
const roleB = `ROLE B: you are a short-form growth analyst (YouTube Shorts / Reels / TikTok). You care most about the first-second hook, retention, shareability, comment triggers and the poster as a scroll-stopper.`

const results = await pipeline(
  BATCHES,
  (b) => parallel([
    () => agent(`${roleA}\n${COMMON}\nYour batch: ${b.nn}. Video numbers: ${b.nos.join(', ')}.\nOutput file: ${R}/annot/A_${b.nn}.json`, { label: `A:${b.nn}`, phase: 'Annotate', schema: ANNOT_SCHEMA }),
    () => agent(`${roleB}\n${COMMON}\nYour batch: ${b.nn}. Video numbers: ${b.nos.join(', ')}.\nOutput file: ${R}/annot/B_${b.nn}.json`, { label: `B:${b.nn}`, phase: 'Annotate', schema: ANNOT_SCHEMA }),
  ]),
  async (pair, b) => {
    if (!pair || !pair[0] || !pair[1]) { log(`batch ${b.nn}: an annotator failed`); return { batch: b.nn, error: 'annotator failed' } }
    return await agent(`You are the adjudicator for batch ${b.nn} (video numbers ${b.nos.join(', ')}). Two blind annotators (A: editorial analyst, B: growth analyst) classified the same football Shorts scripts.
1) Run \`python3 ${R}/taxonomy.py\` to read the allowed values and definitions.
2) Run \`python3 ${R}/reconcile.py ${b.nn}\`. stdout is a JSON list of disagreements {no, field, A, B}.
3) For each disagreement read ${R}/ctx/NNN.md (3-digit number) and decide the value that best fits the taxonomy definition and the actual script text. For hook_type judge by the FIRST sentence only. For numeric fields give an integer between A and B when they differ by 2 or more, or a better-justified integer. For risk_flags give the final list (use ["none"] alone when clean). Do not touch fields that are not in the disagreement list.
4) Write ${R}/annot/ADJ_${b.nn}.json as {"<no>": {"<field>": <value>, ...}, ...} (skip the file if there are zero disagreements).
5) Run \`python3 ${R}/reconcile.py ${b.nn} --apply\`. If it prints validation errors, fix ADJ and rerun until it prints "merged". Reply with the structured result (batch, disagreements count, resolved count, apply_output).`, { label: `ADJ:${b.nn}`, phase: 'Adjudicate', schema: ADJ_SCHEMA })
  },
)
const ok = results.filter(r => r && !r.error)
log(`batches merged: ${ok.length}/${BATCHES.length}`)

const qa = await agent(`You are the cross-corpus QA critic for a classification of 104 football Shorts scripts (batches were labelled by different annotator pairs, so labels may drift between batches).
Project root: ${H}; report folder ${R}. Merged records are in ${R}/final/NN.json (NN=01..11) and agreement stats in ${R}/final/agreement_NN.json; per-video context is ${R}/ctx/NNN.md; code-computed features are in ${R}/features.json; definitions are printed by \`python3 ${R}/taxonomy.py\`.
Do this:
1) Print a compact table of all merged records (no, hook_type, hook_basis, topic_primary, story_structure, humour_type, virality_pred, hook_strength, annotator_agreement) with a short python script.
2) Look for (a) taxonomy drift: the same kind of hook or story labelled differently across batches; (b) score drift: batches with a clearly different mean hook_strength or virality_pred without a content reason; (c) hook_type that does not match the FIRST sentence in ctx; (d) risk_flags that contradict features.json (single_source needs news_n_domains==1 or small n_sources; over_length needs flag_over_char_limit true); (e) changes that are generic rather than specific. Read the ctx file of every record you want to correct. Also spot check at least 12 records end to end.
3) Write ${R}/final/CORRECTIONS.json as {"<no>": {"<field>": <new valid value>}} for only the fields you are confident about (values must be valid per taxonomy; risk_flags as a list; changes as a full replacement list of {priority,category,action} only if you are fixing it). Also write ${R}/final/QA_notes.md with what you found.
4) Validate your corrections: for each correction apply it on a copy of the merged record and run taxonomy.validate_record in python; fix any invalid ones before finishing.
Reply with the structured result.`, { label: 'QA critic', phase: 'QA', schema: QA_SCHEMA })

return { merged: ok, failed: results.filter(r => !r || r.error), qa }
