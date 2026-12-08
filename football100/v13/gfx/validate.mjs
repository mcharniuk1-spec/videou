#!/usr/bin/env node
// Validates a gfx.json against the contract in PROPS.md. Exit 1 on errors, prints warnings.
import fs from 'node:fs';

const file = process.argv[2];
if (!file) {
  console.error('usage: validate.mjs gfx.json');
  process.exit(2);
}
const errs = [];
const warns = [];
let g;
try {
  const raw = fs.readFileSync(file, 'utf8');
  g = JSON.parse(raw);
} catch (e) {
  console.error('ERROR cannot read/parse', file, e.message);
  process.exit(1);
}
const TYPES = ['scorebug', 'goal_banner', 'player_tag', 'stat_row', 'prob_bars', 'rumour_card', 'transfer_card', 'rating_badge', 'lower_third', 'hook_title', 'source_card', 'end_card'];
const STATUS = ['CONFIRMED', 'OFFICIAL', 'REPORTED', 'RUMOUR', 'MARKET'];
const num = (x) => typeof x === 'number' && Number.isFinite(x);
if (g.fps !== 30) errs.push('fps must be 30');
if (!num(g.duration) || g.duration <= 0) errs.push('duration must be a positive number (seconds)');
const dur = g.duration;
const captions = g.captions ?? [];
const items = g.items ?? [];
const tracks = g.subject_tracks ?? [];
if (!Array.isArray(captions)) errs.push('captions must be an array');
if (!Array.isArray(items)) errs.push('items must be an array');
captions.forEach((c, i) => {
  const p = `captions[${i}]`;
  if (!num(c.t0) || !num(c.t1) || c.t1 <= c.t0) errs.push(`${p}: need numeric t0 < t1`);
  if (typeof c.text !== 'string' || !c.text.trim()) errs.push(`${p}: text missing`);
  else {
    const words = c.text.trim().split(/\s+/);
    if (words.length > 6) warns.push(`${p}: ${words.length} words (target 2-4)`);
    if (c.text.length > 34) warns.push(`${p}: ${c.text.length} chars, will wrap to 2 lines / shrink`);
    if (c.hi && c.hi.some((k) => !Number.isInteger(k) || k < 0 || k >= words.length)) errs.push(`${p}: hi index out of range`);
  }
  if (num(c.t1) && num(dur) && c.t1 > dur + 0.05) warns.push(`${p}: ends after duration`);
});
const trackIds = new Set(tracks.map((t) => t.id));
tracks.forEach((t, i) => {
  if (!t.id) errs.push(`subject_tracks[${i}]: id missing`);
  if (!Array.isArray(t.track) || t.track.length === 0) errs.push(`subject_tracks[${i}] (${t.id}): empty track`);
  else
    t.track.forEach((p, k) => {
      for (const key of ['t', 'cx', 'cy', 'w', 'h']) if (!num(p[key])) errs.push(`subject_tracks[${i}].track[${k}].${key} not numeric`);
    });
});
items.forEach((it, i) => {
  const p = `items[${i}](${it.type})`;
  if (!TYPES.includes(it.type)) return errs.push(`${p}: unknown type`);
  if (!num(it.t) || !num(it.len) || it.len <= 0) return errs.push(`${p}: need numeric t and len>0`);
  if (it.t < 0 || it.t + it.len > dur + 0.05) warns.push(`${p}: outside [0,duration]`);
  const q = it.props ?? {};
  const need = (...keys) => keys.forEach((k) => (q[k] === undefined || q[k] === '' ? errs.push(`${p}: props.${k} required`) : null));
  switch (it.type) {
    case 'scorebug':
      need('home', 'away', 'score');
      break;
    case 'goal_banner':
      need('scorer');
      break;
    case 'player_tag':
      need('track', 'name');
      if (q.track && !trackIds.has(q.track)) errs.push(`${p}: track "${q.track}" not in subject_tracks`);
      else if (q.track) {
        const st = tracks.find((t) => t.id === q.track);
        const t1 = st.track[st.track.length - 1].t, t0 = st.track[0].t;
        if (it.t < t0 - 0.5 || it.t > t1 + 0.5) warns.push(`${p}: starts outside track range [${t0.toFixed(2)},${t1.toFixed(2)}]`);
      }
      if (q.rating && !q.rating.source) errs.push(`${p}: rating needs rating.source (ratings only when sourced)`);
      break;
    case 'stat_row':
      if (!Array.isArray(q.items) || q.items.length < 2 || q.items.length > 4) errs.push(`${p}: props.items must have 2-4 entries`);
      if (!q.source) warns.push(`${p}: no props.source (every number needs a dated, named source)`);
      break;
    case 'prob_bars':
      need('source', 'date');
      if (!Array.isArray(q.rows) || q.rows.length < 2) errs.push(`${p}: props.rows needs >= 2 rows`);
      break;
    case 'rumour_card':
    case 'transfer_card':
      need('status', 'player', 'source');
      if (q.status && !STATUS.includes(q.status)) errs.push(`${p}: status must be one of ${STATUS.join('/')}`);
      break;
    case 'rating_badge':
      need('value', 'source');
      break;
    case 'lower_third':
      need('name');
      break;
    case 'hook_title':
      if (!(q.lines && q.lines.length) && !q.text) errs.push(`${p}: props.lines (<=2) or props.text required`);
      if (q.lines && q.lines.length > 2) errs.push(`${p}: max 2 lines`);
      if (it.len > 2.2) warns.push(`${p}: long for a hook (${it.len}s)`);
      break;
    case 'source_card':
      need('author', 'text');
      break;
    case 'end_card':
      break;
  }
});
// layout sanity: estimated card bottoms must stay above the subtitle band (y 1160)
const H_EST = {
  stat_row: () => 370,
  prob_bars: (q) => 100 + 110 * Math.min(5, (q.rows ?? []).length) + (q.title ? 50 : 0),
  transfer_card: (q) => 330 + (q.headline ? 60 : 0),
  rumour_card: (q) => 330 + (q.headline ? 60 : 0),
  source_card: () => 360,
  goal_banner: () => 190,
};
items.forEach((it, i) => {
  const est = H_EST[it.type];
  if (!est) return;
  const y = it.props?.y ?? 330;
  if (y + est(it.props ?? {}) > 1140) warns.push(`items[${i}](${it.type}): estimated bottom ${y + est(it.props ?? {})} > 1140 (collides with subtitle band y 1160-1420)`);
});
warns.forEach((w) => console.warn('WARN', w));
errs.forEach((e) => console.error('ERROR', e));
console.log(`validate: ${captions.length} captions, ${items.length} items, ${tracks.length} tracks, duration ${dur}s -> ${errs.length} errors, ${warns.length} warnings`);
process.exit(errs.length ? 1 : 0);
