export const meta = {
  name: 'football100-v12-factcheck',
  description: 'Independently fact-check each of 10 v12 Shorts scripts against current web sources before publishing',
  phases: [{ title: 'Check', detail: 'one skeptical fact-checker per video' }, { title: 'Recheck', detail: 'second independent pass on any disputed claim' }],
}
const NAMES = ['m012','y101','a105','h075','k029','r181','b182','m183','r184','e185']
const SCHEMA = { type: 'object', properties: {
  video: { type: 'string' },
  claims: { type: 'array', items: { type: 'object', properties: {
    claim: { type: 'string' }, verdict: { type: 'string', enum: ['confirmed','contradicted','unverifiable','partly'] },
    evidence: { type: 'string' }, suggested_fix: { type: 'string' } }, required: ['claim','verdict','evidence'] } },
  overall: { type: 'string' } }, required: ['video','claims','overall'] }
const DIR = '<VIDEO_OPS>/research/football100'
phase('Check')
const results = await pipeline(NAMES,
  n => agent(`You are a skeptical football fact-checker. Today is 2026-12-05. Read ${DIR}/v12/stories.py and locate the spec with name="${n}" (the S(...) call). Extract every checkable factual claim the narration (vo/show/gfx fields) makes: dates, scores, scorers, minutes, league positions/points, odds/probabilities (with their stated source and date, e.g. Kalshi/Polymarket/bet365/Opta/StatsUltra), injuries, quotes, contract facts, career goal tallies. Also read ${DIR}/v12/research/news_dossier_20261205.json for what the claims were based on, but do NOT trust it: verify each against live web search (WebSearch, WebFetch) from reputable sources (BBC, Sky, ESPN, club sites, Opta Analyst, Kalshi/Polymarket pages, Transfermarkt, WhoScored). Odds are snapshots: judge them as 'confirmed' if the cited source/date plausibly showed that value, 'unverifiable' if you cannot find it. Report each claim with verdict and a concrete suggested_fix if contradicted. Do not edit any files.`,
    { label: 'check:' + n, phase: 'Check', schema: SCHEMA }),
  (r, n) => {
    const bad = (r && r.claims || []).filter(c => c.verdict === 'contradicted' || c.verdict === 'partly')
    if (!bad.length) return r
    return agent(`Second, independent check. Video ${n} (see ${DIR}/v12/stories.py spec name="${n}"). A first checker disputed these claims:\n${JSON.stringify(bad, null, 1)}\nVerify each yourself with fresh web searches from different sources than the first checker likely used. Return the same schema containing ONLY these claims, with your own verdict, evidence and a precise corrected wording. Read-only.`,
      { label: 'recheck:' + n, phase: 'Recheck', schema: SCHEMA }).then(r2 => ({ first: r, second: r2 }))
  })
return results
