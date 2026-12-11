#!/usr/bin/env node
// Validates a DotOverlay gfx.json against PROPS_DOT.md. Exit 1 on errors, prints warnings.
// Timing rules come from src/dot/timing.ts (single source of truth, imported via node type-stripping).
import fs from 'node:fs';
import {fileURLToPath} from 'node:url';
import path from 'node:path';

const here = path.dirname(fileURLToPath(import.meta.url));
const origEmit = process.emitWarning;
process.emitWarning = () => {}; // silence "reparsing as ES module" for the .ts import
const T = await import(path.join(here, 'src/dot/timing.ts'));
process.emitWarning = origEmit;

const file = process.argv[2];
if (!file) {
  console.error('usage: validate.mjs gfx.json');
  process.exit(2);
}
const errs = [];
const warns = [];
let g;
try {
  g = JSON.parse(fs.readFileSync(file, 'utf8'));
} catch (e) {
  console.error('ERROR cannot read/parse', file, e.message);
  process.exit(1);
}
const LEGACY = ['scorebug', 'goal_banner', 'player_tag', 'stat_row', 'prob_bars', 'rumour_card', 'transfer_card', 'rating_badge', 'lower_third', 'hook_title', 'source_card', 'end_card'];
const NEW = ['transition', 'hero_word', 'interlude', 'frame_furniture', 'ball_marker', 'quiz_card', 'spotlight', 'odometer', 'blur_type', 'word_slam', 'zoom_punch'];
const TYPES = [...LEGACY, ...NEW];
const STATUS = ['CONFIRMED', 'OFFICIAL', 'REPORTED', 'RUMOUR', 'MARKET'];
const KINDS = ['dot_wipe', 'hourglass', 'halftone', 'streak', 'card', 'whip', 'iris'];
const num = (x) => typeof x === 'number' && Number.isFinite(x);
const str = (x) => typeof x === 'string' && x.trim().length > 0;
const W = 1080, H = 1920;
const SUB = {y0: 1160, y1: 1420};
const CARD_BOTTOM_MAX = 1140;
const eps = 1e-6;

if (g.fps !== 30) errs.push('fps must be 30');
if (!num(g.duration) || g.duration <= 0) errs.push('duration must be a positive number (seconds)');
const dur = g.duration;
if (g.style !== undefined && g.style !== 'dot') errs.push(`style must be "dot" (got ${JSON.stringify(g.style)})`);
if (g.style === undefined) warns.push('top-level style:"dot" missing');
const captions = g.captions ?? [];
const rawItems = g.items ?? [];
const tracks = g.subject_tracks ?? [];
if (!Array.isArray(captions)) errs.push('captions must be an array');
if (!Array.isArray(rawItems)) errs.push('items must be an array');
if (g.header !== undefined) {
  if (typeof g.header !== 'object' || g.header === null) errs.push('header must be {left,right}');
  else for (const k of ['left', 'right']) if (g.header[k] !== undefined && !str(g.header[k])) errs.push(`header.${k} must be a non-empty string`);
}
if (g.beat_times !== undefined) {
  if (!Array.isArray(g.beat_times) || !g.beat_times.every(num)) errs.push('beat_times must be an array of numbers');
  else {
    if (g.beat_times.length !== 8) warns.push(`beat_times has ${g.beat_times.length} entries (expected 8)`);
    if (g.beat_times.some((v, i) => i > 0 && v <= g.beat_times[i - 1])) errs.push('beat_times must be strictly ascending');
    if (g.beat_times.some((v) => v < 0 || v > dur)) warns.push('beat_times outside [0,duration]');
  }
}
if (g.hide_subtitle_ranges !== undefined) {
  if (!Array.isArray(g.hide_subtitle_ranges) || !g.hide_subtitle_ranges.every((r) => Array.isArray(r) && r.length === 2 && num(r[0]) && num(r[1]) && r[1] > r[0])) errs.push('hide_subtitle_ranges must be [[t0,t1],...] with t1>t0');
}

// ---------------- captions ----------------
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

// ---------------- tracks ----------------
const trackIds = new Set(tracks.map((t) => t.id));
tracks.forEach((t, i) => {
  if (!t.id) errs.push(`subject_tracks[${i}]: id missing`);
  if (!Array.isArray(t.track) || t.track.length === 0) errs.push(`subject_tracks[${i}] (${t.id}): empty track`);
  else
    t.track.forEach((p, k) => {
      for (const key of ['t', 'cx', 'cy', 'w', 'h']) if (!num(p[key])) errs.push(`subject_tracks[${i}].track[${k}].${key} not numeric`);
    });
});

// normalise (transition top-level fields -> props) and warn when the non-canonical form is used
const items = rawItems.map((it) => {
  if (it && it.type === 'transition') {
    const top = ['kind', 'anchor', 'anchor_out', 'theme', 'mode', 'hold', 'seed', 'label', 'grid', 'fill', 'stay', 'covers_cut', 'end'].filter((k) => it[k] !== undefined && (it.props ?? {})[k] === undefined);
    if (top.length) warns.push(`transition@${it.t}: fields ${top.join(',')} found at item top level; canonical location is props (accepted anyway)`);
  }
  return it && typeof it === 'object' ? T.normalizeItem(it) : it;
});

const MIN_FACT_CARD_S = 3.0; // prob_bars / source_card
const MIN_HERO_LEN_S = 2.4; // hero_word: 0.45 entrance + >= 2 s settled
const heroEst = (text, size) => text.length * 0.66 * size; // Poppins ExtraBold mixed-case/caps average advance
const MAXW = 936; // x 72..1008

items.forEach((it, i) => {
  const p = `items[${i}](${it?.type})`;
  if (!it || !TYPES.includes(it.type)) return errs.push(`${p}: unknown type`);
  if (!num(it.t) || !num(it.len) || it.len <= 0) return errs.push(`${p}: need numeric t and len>0`);
  if (it.t < 0 || it.t + it.len > dur + 0.05) warns.push(`${p}: outside [0,duration]`);
  const q = it.props ?? {};
  const need = (...keys) => keys.forEach((k) => (q[k] === undefined || q[k] === '' ? errs.push(`${p}: props.${k} required`) : null));
  switch (it.type) {
    // ----- legacy (re-skinned) -----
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
      else
        q.rows.forEach((r, k) => {
          if (!str(r?.label)) errs.push(`${p}: rows[${k}].label required`);
          if (!num(r?.value)) errs.push(`${p}: rows[${k}].value must be a number (percent)`);
          if (r?.sub !== undefined && !str(r.sub)) errs.push(`${p}: rows[${k}].sub must be a non-empty string (quoted price, e.g. "8/1")`);
          else if (typeof r?.sub === 'string' && r.sub.length > 12) warns.push(`${p}: rows[${k}].sub "${r.sub}" > 12 chars (drawn under the percentage)`);
        });
      if (q.variant !== undefined && !['hero', 'card'].includes(q.variant)) errs.push(`${p}: props.variant must be hero|card`);
      if (it.len < MIN_FACT_CARD_S) errs.push(`${p}: prob_bars len ${it.len}s < ${MIN_FACT_CARD_S} s (fact card: numbers must be settled and readable >= 2 s; 0.45 s entrance + 0.25 s exit)`);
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
      if (!(q.lines && q.lines.length) && !q.text && !q.hero) errs.push(`${p}: props.lines (<=2), props.text or props.hero (+kicker/sub three-rank frame 1) required`);
      if (q.lines && q.lines.length > 2) errs.push(`${p}: max 2 lines`);
      if (it.len > 2.2) warns.push(`${p}: long for a hook (${it.len}s)`);
      break;
    case 'source_card':
      need('author', 'text');
      if (it.len < MIN_FACT_CARD_S) errs.push(`${p}: source_card len ${it.len}s < ${MIN_FACT_CARD_S} s (the quote must stay readable >= 2 s once settled)`);
      break;
    case 'end_card':
      if (q.fade_out_s !== undefined) {
        if (!num(q.fade_out_s) || q.fade_out_s < 0.1 || q.fade_out_s > 1.0) errs.push(`${p}: props.fade_out_s must be a number 0.1-1.0 s (default ${T.END_FADE_DEFAULT_S})`);
        else if (q.fade_out_s > it.len * 0.6) warns.push(`${p}: fade_out_s ${q.fade_out_s}s > 60 % of len ${it.len}s (clamped)`);
      }
      if (num(dur) && Math.abs(it.t + it.len - dur) > 0.05) warns.push(`${p}: end_card should end on the last frame (t+len = ${(it.t + it.len).toFixed(3)} vs duration ${dur}); its fade reaches 0 on the earlier of the two`);
      break;

    // ----- new DOT items -----
    case 'transition': {
      if (!KINDS.includes(q.kind)) errs.push(`${p}: props.kind must be one of ${KINDS.join('|')}`);
      const mode = q.mode ?? 'cover';
      if (!['cover', 'window'].includes(mode)) errs.push(`${p}: props.mode must be cover|window`);
      if (q.theme !== undefined && !['ink', 'paper'].includes(q.theme)) errs.push(`${p}: props.theme must be ink|paper`);
      if (q.seed !== undefined && !num(q.seed)) errs.push(`${p}: props.seed must be a number`);
      for (const ak of ['anchor', 'anchor_out']) {
        const a = q[ak];
        if (a === undefined) continue;
        if (a && typeof a === 'object' && 'track' in a) {
          if (!trackIds.has(a.track)) errs.push(`${p}: props.${ak}.track "${a.track}" not in subject_tracks`);
        } else if (!(a && num(a.x) && num(a.y))) errs.push(`${p}: props.${ak} must be {x,y} or {track:id}`);
        else if (a.x < 0 || a.x > W || a.y < 0 || a.y > H) warns.push(`${p}: props.${ak} outside the frame`);
      }
      if (q.fill !== undefined && !['dot', 'theme'].includes(q.fill)) errs.push(`${p}: props.fill must be dot|theme`);
      if (q.end !== undefined && !['open', 'cover'].includes(q.end)) errs.push(`${p}: props.end must be open|cover`);
      if (q.kind === 'streak' && q.covers_cut !== false && q.theme === 'paper') warns.push(`${p}: streak slabs are always ink (a paper block on dark footage is a near-white flash); theme "paper" only applies with covers_cut:false`);
      if (mode === 'window') {
        if (q.kind !== 'hourglass') errs.push(`${p}: mode "window" is only defined for kind "hourglass"`);
        if (it.len < 1.2) errs.push(`${p}: window mode needs len >= 1.2 s (0.5 close + hold + 0.5 open)`);
      } else {
        if (q.hold !== undefined) {
          if (!num(q.hold)) errs.push(`${p}: props.hold must be a number`);
          else if (q.hold > T.COVER_MAX_S + eps) errs.push(`${p}: props.hold ${q.hold}s > ${T.COVER_MAX_S}s (covered window must be <= 0.2 s)`);
          else if (q.hold < T.COVER_MIN_S - eps) errs.push(`${p}: props.hold ${q.hold}s < ${(T.COVER_MIN_S).toFixed(3)}s (cover must span the cut frame +-1)`);
        }
        const cw = T.coveredWindow(it);
        if (cw && cw[1] - cw[0] > T.COVER_MAX_S + eps) errs.push(`${p}: covered window ${(cw[1] - cw[0]).toFixed(3)}s > 0.2 s`);
        if (q.kind === 'streak' && q.covers_cut !== false && it.len < 0.8) warns.push(`${p}: streak cover len ${it.len}s < 0.8 s (recommended 0.9: the demo measures about 7 closing frames with a peak change of about 16 % of the picture per frame; shorter reads as a flicker)`);
        if (it.len < 0.4 || it.len > 1.6) warns.push(`${p}: cover len ${it.len}s outside 0.4-1.6 s (typical: dot_wipe 0.6, hourglass 1.0, halftone 0.8, streak 0.6, card 0.5)`);
        const cutF = T.cutTimeOf(it) * 30;
        if (Math.abs(cutF - Math.round(cutF)) > 0.02) warns.push(`${p}: cut time ${T.cutTimeOf(it).toFixed(4)}s is not on a frame boundary (choose t,len so (t+len/2)*30 is an integer)`);
        const cut = T.cutTimeOf(it);
        if (cut < 0.5 || cut > dur - 0.5) warns.push(`${p}: cut at ${cut.toFixed(2)}s is within 0.5 s of the video start/end`);
      }
      break;
    }
    case 'odometer':
      need('from', 'to');
      if (!num(q.from) || !num(q.to)) errs.push(`${p}: props.from/to must be numbers`);
      break;
    case 'spotlight':
      for (const k of ['x', 'y']) if (q[k] !== undefined && (!num(q[k]) || q[k] < 0 || q[k] > 1)) errs.push(`${p}: props.${k} must be 0..1 (normalized)`);
      break;
    // ----- v15 LUX items (PROPS_LUX.md) -----
    case 'blur_type':
      need('text');
      if (typeof q.text === 'string' && q.text.trim().split(/\s+/).length > 6) warns.push(`${p}: blur_type text has > 6 words (big type reads at 1-4 words)`);
      if (q.blur !== undefined && (!num(q.blur) || q.blur < 0 || q.blur > 60)) errs.push(`${p}: props.blur must be 0..60 (footage gblur sigma)`);
      if (it.len < 1.0) warns.push(`${p}: blur_type len ${it.len}s < 1.0 s (the type needs ~0.6 s to resolve + reading time)`);
      break;
    case 'word_slam':
      if (!Array.isArray(q.words) || q.words.length < 1 || q.words.length > 4) errs.push(`${p}: props.words must have 1-4 entries`);
      if (q.at !== undefined && (!Array.isArray(q.at) || q.at.length !== (q.words ?? []).length || !q.at.every(num))) errs.push(`${p}: props.at must be numbers, one per word`);
      break;
    case 'zoom_punch':
      if (q.strength !== undefined && (!num(q.strength) || q.strength < 0 || q.strength > 0.25)) errs.push(`${p}: props.strength must be 0..0.25`);
      if (it.len > 0.8) warns.push(`${p}: zoom_punch len ${it.len}s > 0.8 s (a punch is a hit, 0.3-0.5 s)`);
      break;
    case 'hero_word': {
      need('hero');
      if (typeof q.hero === 'string' && q.hero.length) {
        const words = q.hero.trim().split(/\s+/);
        const longest = Math.max(...words.map((w) => w.length));
        if (heroEst(q.hero, 150) > MAXW && words.length < 2) errs.push(`${p}: hero "${q.hero}" (${q.hero.length} chars) cannot fit one line at 150 px and has no space to wrap`);
        if (heroEst('x'.repeat(longest), 120) > MAXW) errs.push(`${p}: longest hero word (${longest} chars) does not fit x 72..1008 even at 120 px`);
        if (q.hero.length > 9 && words.length === 1) warns.push(`${p}: hero ">9 chars" is shrunk below the 150 px target`);
        if (words.length > 3) warns.push(`${p}: hero should be ONE word or number (got ${words.length} words)`);
        const dm = q.dot ?? 'period';
        if (!/^(period|ampersand|none|letter:\d+)$/.test(dm)) errs.push(`${p}: props.dot must be period|ampersand|letter:<index>|none`);
        else if (dm.startsWith('letter:') && Number(dm.slice(7)) >= q.hero.length) errs.push(`${p}: dot ${dm} index out of range for hero "${q.hero}"`);
        else if (dm === 'ampersand' && !(q.hero.includes('&') || (q.accent_word && q.accent_word.includes('&')))) errs.push(`${p}: dot "ampersand" needs a "&" in hero or accent_word`);
      }
      if (q.kicker && q.kicker.trim().split(/\s+/).length > 3) warns.push(`${p}: kicker > 3 words`);
      if (q.pos !== undefined && !['upper', 'center'].includes(q.pos)) errs.push(`${p}: props.pos must be upper|center`);
      if (q.theme !== undefined && !['ink', 'paper'].includes(q.theme)) errs.push(`${p}: props.theme must be ink|paper`);
      if (it.len < MIN_HERO_LEN_S) errs.push(`${p}: len ${it.len}s < ${MIN_HERO_LEN_S} s (0.45 s entrance + >= 2 s settled hold for a fact; DOT_STYLE section 5)`);
      // layout estimate: upper block y 300 + kicker 44 + hero(1 or 2 lines) + rule/sub 96
      const lines = q.hero && heroEst(q.hero, 150) > MAXW ? 2 : 1;
      const size = lines === 2 ? 120 : 150;
      const y0 = q.pos === 'center' ? 720 - (44 + size * lines + 96) / 2 : 300;
      const bottom = y0 + 44 + size * 1.05 * lines + 96;
      if (bottom > CARD_BOTTOM_MAX) warns.push(`${p}: estimated bottom ${Math.round(bottom)} > ${CARD_BOTTOM_MAX} (collides with subtitle band)`);
      break;
    }
    case 'interlude': {
      need('hero');
      if (q.theme !== undefined && !['ink', 'paper'].includes(q.theme)) errs.push(`${p}: props.theme must be ink|paper`);
      if (q.dot !== undefined && !/^(period|ampersand|none|letter:\d+)$/.test(q.dot)) errs.push(`${p}: props.dot invalid`);
      if (q.enter !== undefined && !['wipe', 'cut'].includes(q.enter)) errs.push(`${p}: props.enter must be wipe|cut`);
      if (it.len < 1.2 || it.len > 2.8) warns.push(`${p}: interlude len ${it.len}s outside 1.2-2.8 s (DOT_STYLE 5)`);
      if (q.sub && it.len - 0.6 < 2.0 - eps) warns.push(`${p}: sub "${q.sub}" is fully visible only ${(it.len - 0.6).toFixed(2)} s (< 2.0 s hold for a source/fact; use len >= 2.6 or move the source into a longer card)`);
      break;
    }
    case 'frame_furniture': {
      const beats = q.beats ?? 8;
      if (!Number.isInteger(beats) || beats < 2 || beats > 12) errs.push(`${p}: props.beats must be an integer 2-12`);
      const bt = q.beat_times ?? g.beat_times;
      if (!bt) warns.push(`${p}: no beat_times (counter will stay at 01 / ${String(beats).padStart(2, '0')})`);
      else if (!Array.isArray(bt) || !bt.every(num) || bt.length !== beats) errs.push(`${p}: beat_times must be ${beats} numbers`);
      const hl = q.header_left ?? g.header?.left, hr = q.header_right ?? g.header?.right;
      if (!str(hl)) warns.push(`${p}: header_left missing (default "ABOUT FOOTBALL")`);
      if (!str(hr)) warns.push(`${p}: header_right missing ("{DD MMM YYYY} · {TOPIC}")`);
      if ((hl ?? '').length + (hr ?? '').length > 56) warns.push(`${p}: header too long, left+right overlap risk (${(hl ?? '').length + (hr ?? '').length} chars)`);
      if (num(dur) && (it.t > 0.5 || it.t + it.len < dur - 0.5)) warns.push(`${p}: should span the whole video`);
      break;
    }
    case 'ball_marker': {
      need('track', 'label');
      if (q.track && !trackIds.has(q.track)) errs.push(`${p}: track "${q.track}" not in subject_tracks`);
      else if (q.track) {
        const st = tracks.find((t) => t.id === q.track);
        const t1 = st.track[st.track.length - 1].t, t0 = st.track[0].t;
        if (it.t < t0 - 0.5 || it.t + it.len > t1 + 0.5) warns.push(`${p}: runs outside track range [${t0.toFixed(2)},${t1.toFixed(2)}]`);
      }
      if (q.status && !STATUS.includes(q.status)) errs.push(`${p}: status must be one of ${STATUS.join('/')}`);
      // ring + dot are clamped below the quiz pill by the component; warn when the head would sit on the pill (head y < 300 px)
      if (q.track && trackIds.has(q.track)) {
        const st = tracks.find((t) => t.id === q.track);
        const pills = T.quizPillRanges(items.filter((x) => x && x.type === 'quiz_card' && num(x.t) && num(x.len)));
        let hits = 0;
        for (const s of st.track) {
          if (s.t < it.t || s.t > it.t + it.len) continue;
          if (!pills.some(([a, b]) => s.t >= a && s.t < b)) continue;
          if ((s.cy - s.h / 2) * 1920 - 36 < 300) hits++;
        }
        if (hits) warns.push(`${p}: head y < 300 px for ${hits} track samples while the quiz pill / answer chip is up (ring + dot are clamped to y >= 330; more than 120 px off the head the marker fades out; pick another shot or move the marker)`);
      }
      break;
    }
    case 'quiz_card': {
      need('question', 'question_short', 'correct', 'answer_text', 'answer_source');
      const opts = q.options;
      if (!Array.isArray(opts) || opts.length !== 3) errs.push(`${p}: props.options must have exactly 3 entries`);
      else {
        opts.forEach((o, k) => {
          if (o.key !== 'ABC'[k]) errs.push(`${p}: options[${k}].key must be "${'ABC'[k]}"`);
          if (!str(o.text)) errs.push(`${p}: options[${k}].text missing`);
          else if (o.text.length > 18 || o.text.trim().split(/\s+/).length > 4) warns.push(`${p}: option ${o.key} "${o.text}" > 18 chars / 4 words`);
        });
      }
      if (q.correct && !['A', 'B', 'C'].includes(q.correct)) errs.push(`${p}: correct must be A, B or C`);
      if (typeof q.question === 'string' && q.question.trim().split(/\s+/).length > 6) warns.push(`${p}: question > 6 words`);
      if (typeof q.question_short === 'string' && q.question_short.length > 22) warns.push(`${p}: question_short > 22 chars`);
      if (typeof q.answer_source === 'string' && !/\d{4}/.test(q.answer_source)) warns.push(`${p}: answer_source should be dated ("Opta, 5 Dec 2026")`);
      if (q.answer_sub !== undefined) {
        if (!str(q.answer_sub)) errs.push(`${p}: props.answer_sub must be a non-empty string ("58.8 %", "39 games")`);
        else if (q.answer_sub.length > 28) warns.push(`${p}: answer_sub "${q.answer_sub}" > 28 chars (one line under the answer)`);
      }
      if (typeof q.question === 'string' && /[a-z]/.test(q.question) && q.question === q.question.toLowerCase()) warns.push(`${p}: question is all lower case; text is rendered verbatim (QUIZ_HOOK: ALL CAPS)`);
      const to = q.t_opt;
      if (!Array.isArray(to) || to.length !== 3 || !to.every(num)) errs.push(`${p}: props.t_opt must be 3 numbers (seconds after item.t when rows A/B/C appear)`);
      for (const k of ['t_pill', 't_think', 't_reveal']) if (!num(q[k])) errs.push(`${p}: props.${k} must be a number (seconds after item.t)`);
      if (Array.isArray(to) && to.length === 3 && to.every(num) && num(q.t_pill) && num(q.t_think) && num(q.t_reveal)) {
        const seq = [0, to[0], to[1], to[2], q.t_pill, q.t_think, q.t_reveal];
        const names = ['0', 't_opt[0]', 't_opt[1]', 't_opt[2]', 't_pill', 't_think', 't_reveal'];
        for (let k = 1; k < seq.length; k++) if (!(seq[k] > seq[k - 1])) errs.push(`${p}: times must be strictly ordered 0 < t_opt[0] < t_opt[1] < t_opt[2] < t_pill < t_think < t_reveal (${names[k - 1]}=${seq[k - 1]} !< ${names[k]}=${seq[k]})`);
        if (to[2] > 1.2 + eps) warns.push(`${p}: t_opt[2] ${to[2]}s: all three rows should be filled within 1.2 s of the card start (the rows are drawn empty from the entry)`);
        if (q.t_pill - to[2] < 2.2 - eps) warns.push(`${p}: rows A+B+C complete only ${(q.t_pill - to[2]).toFixed(2)} s before the pill (< 2.2 s hold)`);
        const think = q.think_s ?? T.THINK_DEFAULT_S;
        if (think < 2 || think > 3) warns.push(`${p}: think_s ${think} outside 2.0-3.0`);
        if (q.t_reveal - q.t_think < think - 0.05) errs.push(`${p}: t_reveal - t_think (${(q.t_reveal - q.t_think).toFixed(2)}s) < think_s (${think}s)`);
        if (q.t_reveal >= it.len) errs.push(`${p}: t_reveal ${q.t_reveal} must be < len ${it.len}`);
        else if (it.len - q.t_reveal < 2.0) warns.push(`${p}: only ${(it.len - q.t_reveal).toFixed(2)}s left after t_reveal (reveal needs ~3.5 s)`);
        const rl = q.reveal_large_s ?? T.REVEAL_LARGE_DEFAULT_S;
        if (q.reveal_large_s !== undefined && !num(q.reveal_large_s)) errs.push(`${p}: props.reveal_large_s must be a number (s)`);
        else if (rl < T.REVEAL_LARGE_MIN_S - eps) errs.push(`${p}: reveal_large_s ${rl} < ${T.REVEAL_LARGE_MIN_S} s (the settled answer must stay readable)`);
        else if (rl > 3.0 + eps) warns.push(`${p}: reveal_large_s ${rl} > 3.0 s (the veil dims the picture; default ${T.REVEAL_LARGE_DEFAULT_S})`);
        if (q.t_reveal + rl > it.len + eps) errs.push(`${p}: t_reveal + reveal_large_s (${(q.t_reveal + rl).toFixed(2)}s) > len ${it.len}`);
        // contract: the builder adds an hourglass WINDOW transition from t_think. end "cover" (default): len = (t_reveal - t_think) + 0.25, so it ends 0.25 s after
        // t_reveal (pinches to total ink at t_reveal, the reveal card is under it). end "open": ends t_think + think_s + 0.6.
        const a = it.t + q.t_think;
        const winAt = items.filter((x) => x && x.type === 'transition' && x.props?.mode === 'window' && x.props?.kind === 'hourglass' && Math.abs(x.t - a) <= 0.12);
        const bCover = it.t + q.t_reveal + T.HOURGLASS_WINDOW_PAD_S;
        const bOpen = it.t + q.t_think + think + 0.6;
        const win = winAt.find((x) => ((x.props?.end ?? 'cover') === 'open' ? Math.abs(x.t + x.len - bOpen) <= 0.12 : Math.abs(x.t + x.len - bCover) <= 0.12));
        if (!win) errs.push(`${p}: missing hourglass window transition {kind:"hourglass",mode:"window"} starting ${a.toFixed(2)} (t_think): end:"cover" (default) must end at ${bCover.toFixed(2)} (t_reveal + 0.25, len = t_reveal - t_think + 0.25); end:"open" at ${bOpen.toFixed(2)}`);
      }
      break;
    }
  }
});

// ---------------- cross-item rules ----------------
const by = (type) => items.filter((x) => x && x.type === type && num(x.t) && num(x.len));
const quizzes = by('quiz_card');
if (quizzes.length > 1) errs.push(`quiz_card: ${quizzes.length} items, at most 1 per video`);
const furn = by('frame_furniture');
if (furn.length > 1) errs.push(`frame_furniture: ${furn.length} items, exactly one per video`);
if (furn.length === 0 && (g.header || g.beat_times)) warns.push('top-level header/beat_times given but no frame_furniture item (nothing will draw them)');
if (quizzes.length === 1 && by('end_card').length === 0) warns.push('quiz video without end_card (spec: end_card last 1.2 s)');

// transitions: >= 3.5 s apart (cover), covered <= 0.2 s (checked per item), window must not hide a cover
const covers = by('transition').filter((x) => !T.isWindow(x)).sort((a, b) => T.cutTimeOf(a) - T.cutTimeOf(b));
for (let k = 1; k < covers.length; k++) {
  const gap = T.cutTimeOf(covers[k]) - T.cutTimeOf(covers[k - 1]);
  if (gap < T.MIN_TRANSITION_GAP_S - eps) errs.push(`transitions: cuts at ${T.cutTimeOf(covers[k - 1]).toFixed(2)}s and ${T.cutTimeOf(covers[k]).toFixed(2)}s are ${gap.toFixed(2)}s apart (< ${T.MIN_TRANSITION_GAP_S} s: never two covers within 4 s)`);
  else if (gap < T.COVER_COMFORT_GAP_S - eps) warns.push(`transitions: cuts at ${T.cutTimeOf(covers[k - 1]).toFixed(2)}s and ${T.cutTimeOf(covers[k]).toFixed(2)}s are ${gap.toFixed(2)}s apart (builder rule: about one cover per 6 s; a denser rhythm hides footage)`);
}
const wins = by('transition').filter((x) => T.isWindow(x));
// ANY two transitions (covers AND the think window) closer than 3.5 s: error (round 2: cut at 25.2 s -> window at 27.2 s was 2.0 s)
for (const w of wins)
  for (const c of covers) {
    const cut = T.cutTimeOf(c);
    const gapBefore = w.t - cut; // cover before the window
    const gapAfter = cut - (w.t + w.len); // cover after the window
    for (const gap of [gapBefore, gapAfter])
      if (gap > -eps && gap < T.MIN_ANY_TRANSITION_GAP_S - eps) errs.push(`transitions: cover cut ${cut.toFixed(2)}s and the think window ${w.t}-${(w.t + w.len).toFixed(2)}s are ${gap.toFixed(2)}s apart (< ${T.MIN_ANY_TRANSITION_GAP_S} s: a quiz tail needs live footage before the hourglass)`);
  }
// a PAPER interlude / paper card must not sit within 3 s before a think window (paper -> hourglass = 1.6 s of white then black, luma +120 in 0.2 s)
for (const w of wins)
  for (const it of items) {
    if (!it || !num(it.t) || !num(it.len)) continue;
    const isPaper = (it.type === 'interlude' && (it.props?.theme ?? 'ink') === 'paper') || (it.type === 'transition' && it.props?.kind === 'card' && it.props?.theme === 'paper');
    if (!isPaper) continue;
    const gap = w.t - (it.t + it.len);
    if (gap > -eps && gap < T.PAPER_THINK_GUARD_S - eps) errs.push(`${it.type}@${it.t}: paper scene ends ${gap.toFixed(2)}s before the think window (< ${T.PAPER_THINK_GUARD_S} s)`);
  }
{
  const paperI = by('interlude').filter((x) => (x.props?.theme ?? 'ink') === 'paper');
  if (paperI.length > 1) warns.push(`interlude: ${paperI.length} paper interludes (at most one per video, only after bright shots)`);
}
for (const w of wins)
  for (const c of covers) {
    const cw = T.coveredWindow(c);
    if (cw && cw[1] > w.t && cw[0] < w.t + w.len) warns.push(`transition window ${w.t}-${(w.t + w.len).toFixed(2)}s overlaps the cover transition cut at ${T.cutTimeOf(c).toFixed(2)}s`);
  }
// a counted-up number must not pass through a quiz option / answer value before the reveal (it would spoil or confuse the question)
if (quizzes.length === 1) {
  const qz = quizzes[0];
  const nums = [...(qz.props?.options ?? []).map((o) => o.text), qz.props?.answer_text].map((x) => parseFloat(String(x ?? '').replace(/,/g, ''))).filter((x) => Number.isFinite(x) && x > 0);
  const tReveal = qz.t + (qz.props?.t_reveal ?? 0);
  for (const it of [...by('hero_word'), ...by('interlude')]) {
    const c = it.props?.count;
    if (c === undefined || c === false || it.t >= tReveal) continue;
    const m = /\d[\d,]*(?:\.\d+)?/.exec(String(it.props?.hero ?? ''));
    if (!m) continue;
    const to = parseFloat(m[0].replace(/,/g, '')), from = typeof c === 'number' ? c : 0;
    const hit = nums.find((v) => v > Math.min(from, to) && v < Math.max(from, to));
    if (hit !== undefined) errs.push(`${it.type}@${it.t}: counts ${from}..${to} through the quiz value ${hit} before the reveal (the answer would flash by)`);
  }
}
// hero_word at most one per 2.5 s (start-to-start)
const heroes = by('hero_word').sort((a, b) => a.t - b.t);
for (let k = 1; k < heroes.length; k++) {
  const gap = heroes[k].t - heroes[k - 1].t;
  if (gap < T.MIN_HERO_GAP_S - eps) errs.push(`hero_word: starts at ${heroes[k - 1].t}s and ${heroes[k].t}s are ${gap.toFixed(2)}s apart (< ${T.MIN_HERO_GAP_S} s, at most one per 2.5 s)`);
}
// hero_word inside an interlude / quiz big phases, or colliding with a cut
for (const h of heroes) {
  for (const i of by('interlude')) if (h.t < i.t + i.len && h.t + h.len > i.t) warns.push(`hero_word@${h.t} overlaps interlude@${i.t} (the interlude is the text)`);
  for (const c of covers) {
    const cut = T.cutTimeOf(c);
    if (cut > h.t && cut < h.t + h.len) warns.push(`hero_word@${h.t}-${(h.t + h.len).toFixed(2)} spans the cut at ${cut.toFixed(2)}s (a hero should not be cut mid-hold; start it after the cut)`);
  }
}
// interlude enter:"cut" must sit exactly on the cut of a card transition (otherwise the card pops in with no cover)
for (const i of by('interlude')) {
  const cutIn = (i.props?.enter ?? 'wipe') === 'cut';
  const near = covers.some((c) => c.props?.kind === 'card' && Math.abs(T.cutTimeOf(c) - i.t) <= 0.07);
  if (cutIn && !near) warns.push(`interlude@${i.t}: enter "cut" without a card transition whose cut is at ${i.t}s (+-2 frames)`);
  if (!cutIn && covers.some((c) => c.props?.kind === 'card' && Math.abs(T.cutTimeOf(c) - i.t) <= 0.07)) warns.push(`interlude@${i.t}: follows a card transition, use enter:"cut" (otherwise it wipes in a second time)`);
}
// interludes must not overlap each other
const inters = by('interlude').sort((a, b) => a.t - b.t);
for (let k = 1; k < inters.length; k++) if (inters[k].t < inters[k - 1].t + inters[k - 1].len) errs.push(`interlude@${inters[k].t} overlaps interlude@${inters[k - 1].t}`);
// quiz pill zone (y 206-270 during the story): scorebug at its default y collides
for (const q of quizzes) {
  const qp = q.props ?? {};
  if (!num(qp.t_pill) || !num(qp.t_think)) continue;
  const a = q.t + qp.t_pill, b = q.t + qp.t_think;
  for (const s of by('scorebug')) {
    const y = s.props?.y ?? 206;
    if (y < 290 && s.t < b && s.t + s.len > a) warns.push(`scorebug@${s.t} (y=${y}) overlaps the quiz pill zone y 206-270; set props.y >= 290 or move it`);
  }
}
// G11: a hero (hero_word / hook_title, incl. the ghost echoes that reach y ~960) must not share the screen with a card or a lower third
const CARDS = ['stat_row', 'prob_bars', 'rumour_card', 'transfer_card', 'source_card', 'goal_banner', 'rating_badge', 'lower_third'];
{
  const heroLike = [...by('hero_word'), ...by('hook_title')];
  const cardLike = items.filter((x) => x && CARDS.includes(x.type) && num(x.t) && num(x.len));
  for (const h of heroLike)
    for (const c of cardLike) {
      const ov = Math.min(h.t + h.len, c.t + c.len) - Math.max(h.t, c.t);
      if (ov > 1 / 30 + eps) warns.push(`${h.type}@${h.t} overlaps ${c.type}@${c.t} for ${ov.toFixed(2)} s (hero block + echoes reach y ~960 and collide with the card; one text card at a time: shift one of them)`);
    }
}
// G11: a lower third must not sit on the quiz rows during the ask phase (rows A-C end at about y 1066 for a 2-line question)
for (const qz of quizzes) {
  const qp = qz.props ?? {};
  if (!num(qp.t_pill)) continue;
  const a = qz.t, b = qz.t + qp.t_pill + 0.35;
  const qText = String(qp.question ?? '');
  const qLines = Math.min(2, Math.max(1, Math.ceil((qText.length * 0.68 * 124) / 936)));
  const qSize = qLines === 2 && qText.length * 0.68 * 124 > 2 * 936 ? 100 : 124;
  const rowsTop = 392 + qLines * qSize * 1.04 + 56;
  const rowsBottom = rowsTop + 2 * 120 + 112;
  for (const l of by('lower_third')) {
    if (!(l.t < b && l.t + l.len > a)) continue;
    const y0 = l.props?.y ?? 1000, y1 = y0 + 150;
    if (y0 < rowsBottom + 20 && y1 > rowsTop) warns.push(`lower_third@${l.t} (y ${y0}-${y1}) overlaps the quiz rows region (y ~${Math.round(rowsTop)}-${Math.round(rowsBottom)}) during the ask ${a.toFixed(2)}-${b.toFixed(2)} s; move it after the pill or set props.y >= ${Math.round(rowsBottom + 30)}`);
  }
}
// captions duplicating a hero word / hidden by derived ranges
const hidden = T.subtitleHiddenRanges(items.filter((x) => x && num(x.t) && num(x.len)), g.hide_subtitle_ranges ?? []);
let suppressed = 0;
captions.forEach((c, i) => {
  if (!num(c.t0) || !num(c.t1)) return;
  if (hidden.some(([a, b]) => c.t0 >= a - eps && c.t1 <= b + eps)) suppressed++;
  for (const h of heroes) {
    const hw = String(h.props?.hero ?? '').toUpperCase().replace(/[^A-Z0-9%]/g, '');
    if (hw && c.t0 < h.t + h.len && c.t1 > h.t && String(c.text).toUpperCase().replace(/[^A-Z0-9% ]/g, ' ').split(/\s+/).includes(hw))
      warns.push(`captions[${i}] "${c.text}" repeats hero_word "${h.props.hero}" while it is on screen (suppress the subtitle for that word)`);
  }
});

// the same number (e.g. a year) in two text layers at once (lower_third / hero / interlude / sub vs a caption): one text card at a time
{
  const layers = [];
  for (const it of items) {
    if (!it || !num(it.t) || !num(it.len)) continue;
    const q = it.props ?? {};
    const texts = it.type === 'lower_third' ? [q.name, q.role] : it.type === 'hero_word' || it.type === 'interlude' ? [q.hero, q.sub, q.kicker] : it.type === 'hook_title' ? [q.hero, q.sub] : [];
    if (texts.length) layers.push({kind: `${it.type}@${it.t}`, t0: it.t, t1: it.t + it.len, text: texts.filter(Boolean).join(' ')});
  }
  captions.forEach((c, i) => layers.push({kind: `captions[${i}]`, t0: c.t0, t1: c.t1, text: String(c.text ?? '')}));
  const numTokens = (s) => new Set((String(s).match(/\d[\d.,]*/g) ?? []).map((x) => x.replace(/[.,]+$/, '')).filter((x) => x.replace(/\D/g, '').length >= 2));
  for (let a = 0; a < layers.length; a++)
    for (let b = a + 1; b < layers.length; b++) {
      const A = layers[a], B = layers[b];
      if (!(A.t0 < B.t1 && B.t0 < A.t1)) continue;
      const ta = numTokens(A.text);
      for (const tkn of numTokens(B.text)) if (ta.has(tkn)) warns.push(`"${tkn}" appears in ${A.kind} and ${B.kind} at the same time (one text card per 2.5 s: fold it into one layer)`);
    }
}

// ---------------- safe-zone estimates (legacy cards) ----------------
const H_EST = {
  stat_row: () => 370,
  prob_bars: (q) => 100 + 110 * Math.min(5, (q.rows ?? []).length) + (q.title ? 50 : 0),
  transfer_card: (q) => 330 + (q.headline ? 60 : 0),
  rumour_card: (q) => 330 + (q.headline ? 60 : 0),
  source_card: () => 360,
  goal_banner: () => 190,
};
items.forEach((it, i) => {
  if (!it) return;
  const est = H_EST[it.type];
  if (est) {
    const y = it.props?.y ?? 330;
    if (y + est(it.props ?? {}) > CARD_BOTTOM_MAX) warns.push(`items[${i}](${it.type}): estimated bottom ${y + est(it.props ?? {})} > ${CARD_BOTTOM_MAX} (collides with subtitle band y ${SUB.y0}-${SUB.y1})`);
  }
  if (it.type !== 'spotlight' && typeof it.props?.y === 'number' && (it.props.y < 140 || it.props.y > 1500)) warns.push(`items[${i}](${it.type}): props.y ${it.props.y} outside safe zone y 140-1500`);
  if (it.type !== 'spotlight' && typeof it.props?.x === 'number' && (it.props.x < 48 || it.props.x > 1032)) warns.push(`items[${i}](${it.type}): props.x ${it.props.x} outside safe zone x 48-1032`);
});

warns.forEach((w) => console.warn('WARN', w));
errs.forEach((e) => console.error('ERROR', e));
const cnt = (t) => items.filter((x) => x && x.type === t).length;
console.log(`validate: ${captions.length} captions (${suppressed} inside hidden-subtitle ranges), ${items.length} items (${cnt('transition')} transitions, ${cnt('hero_word')} hero_word, ${cnt('interlude')} interludes, ${cnt('quiz_card')} quiz), ${tracks.length} tracks, duration ${dur}s -> ${errs.length} errors, ${warns.length} warnings`);
process.exit(errs.length ? 1 : 0);
