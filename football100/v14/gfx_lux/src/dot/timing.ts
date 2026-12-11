// Pure timing functions. NO runtime imports: validate.mjs / cuts.mjs import this file directly (node type-stripping),
// so keep it erasable-syntax TypeScript only (no enums, no namespaces).
import type {DotItem} from './types';

export const FPS = 30;
export const COVER_DEFAULT_S = 0.1; // 3 frames of TOTAL cover around the cut
export const COVER_MIN_S = 2 / 30;
export const COVER_MAX_S = 0.2;
export const MIN_TRANSITION_GAP_S = 4.0; // error below (never two covers within 4 s)
export const COVER_COMFORT_GAP_S = 6.0; // warning below (about one cover per 6 s)
export const MIN_ANY_TRANSITION_GAP_S = 3.5; // error: any two transitions (covers AND the think window) closer than this
export const PAPER_THINK_GUARD_S = 3.0; // error: a paper interlude / paper cover within this many seconds before a think window
export const MIN_HERO_GAP_S = 2.5;
export const THINK_DEFAULT_S = 2.5;
export const HOURGLASS_WINDOW_PAD_S = 0.25; // builder: window len = think_s + 0.25 (ends 0.25 s after t_reveal, under the reveal card)
export const REVEAL_LARGE_DEFAULT_S = 2.0; // fix round: 2.0 s (was 3.0; the opaque card removed the picture for 2.8 s)
export const REVEAL_LARGE_MIN_S = 1.5; // validator error below (the card is now a 65 % veil over live footage, readable from t_reveal + 0.07)
export const REVEAL_EXIT_S = 0.4; // reveal veil + hero + ghost plates fade out together over 0.4 s after t_reveal + reveal_large_s
/** Reveal pinch (hourglass window end:"cover"), in FRAMES around trF = round(t_reveal*fps): the window pinches over REVEAL_PINCH_F frames,
 *  is TOTAL ink for frames trF-REVEAL_INK_PRE_F .. trF (4 frames = 0.133 s; the builder's reveal shot cut sits on trF), then the ink fades
 *  out over REVEAL_INK_FADE_F frames (trF+1 = 50 %, trF+2 = 0) onto the reveal veil whose hero is already settled. */
export const REVEAL_PINCH_F = 8;
export const REVEAL_INK_PRE_F = 3;
export const REVEAL_INK_FADE_F = 2;
export const END_FADE_DEFAULT_S = 0.45; // end_card props.fade_out_s default: fully transparent on the last frame (loop echo)
export const PAPER_EXIT_S = 0.45; // paper interlude: dot-grow enter 0.45 s and dot-shrink exit 0.45 s (>= 13 frames, no white flash)
export const INTERLUDE_ENTER_S = 0.45; // rule draws 0.2 + panel wipe 0.25
export const INTERLUDE_EXIT_S = 0.3;

type AnyItem = {type: string; t: number; len: number; props?: any} & Record<string, any>;

/** Frame range [from, to) a component is mounted for. */
export function itemFrames(item: {t: number; len: number}, fps: number = FPS) {
  const from = Math.round(item.t * fps);
  const len = Math.max(2, Math.round(item.len * fps));
  return {from, len, to: from + len};
}

/**
 * Tolerant reader: canonical transition fields live in `props`; if a builder wrote them at item top level
 * (`{type:"transition",kind,anchor,...}`) they are merged into props. Returns a NEW object, never mutates.
 */
const TR_KEYS = ['kind', 'anchor', 'anchor_out', 'theme', 'mode', 'hold', 'seed', 'label', 'grid', 'fill', 'stay', 'covers_cut', 'end'];
export function normalizeItem<T extends AnyItem>(item: T): T {
  if (item.type !== 'transition') return {...item, props: {...(item.props ?? {})}};
  const props: Record<string, any> = {...(item.props ?? {})};
  for (const k of TR_KEYS) if (props[k] === undefined && item[k] !== undefined) props[k] = item[k];
  return {...item, props};
}

export const isWindow = (tr: AnyItem) => (tr.props?.mode ?? tr.mode) === 'window';

/** Time (s) at which the builder must place the shot cut under a cover transition. */
export function cutTimeOf(tr: {t: number; len: number}) {
  return tr.t + tr.len * 0.5;
}

/** Seconds of TOTAL cover (alpha 255 everywhere) centred on the cut. 0 for window mode. */
export function coverSeconds(tr: AnyItem) {
  if (isWindow(tr)) return 0;
  const h = tr.props?.hold ?? tr.hold;
  const v = typeof h === 'number' && Number.isFinite(h) ? h : COVER_DEFAULT_S;
  return Math.min(COVER_MAX_S, Math.max(COVER_MIN_S, v));
}

/** [start,end) seconds where the overlay is opaque over the whole frame. null for window mode. */
export function coveredWindow(tr: AnyItem): [number, number] | null {
  if (isWindow(tr)) return null;
  const c = cutTimeOf(tr);
  const h = coverSeconds(tr) / 2;
  return [c - h, c + h];
}

/** Frame range [from, to) (global frames) of total cover; always contains cutFrame-1 .. cutFrame. */
export function coverFrames(tr: AnyItem, fps: number = FPS): [number, number] | null {
  if (isWindow(tr)) return null;
  const cutF = Math.round(cutTimeOf(tr) * fps);
  const n = Math.max(2, Math.round(coverSeconds(tr) * fps));
  const from = cutF - Math.floor(n / 2);
  return [from, from + n];
}

/** Absolute (video-timeline) seconds of the quiz phases. */
export function quizTimes(q: AnyItem) {
  const p = q.props ?? {};
  const think = p.think_s ?? THINK_DEFAULT_S;
  const t = q.t;
  return {
    enter: t,
    opt: ((p.t_opt ?? []) as number[]).map((x) => t + x),
    pill: t + (p.t_pill ?? 0),
    think: t + (p.t_think ?? 0),
    thinkEnd: t + (p.t_think ?? 0) + think,
    reveal: t + (p.t_reveal ?? 0),
    revealLargeEnd: t + (p.t_reveal ?? 0) + (p.reveal_large_s ?? REVEAL_LARGE_DEFAULT_S),
    end: t + q.len,
    think_s: think,
  };
}

/** Seconds range during which an interlude is fully opaque (a shot cut may sit anywhere inside). */
export function interludeOpaque(it: AnyItem): [number, number] {
  const cutIn = (it.props?.enter ?? 'wipe') === 'cut'; // 'cut' = opaque from the first frame (follows a card transition)
  const paper = (it.props?.theme ?? 'ink') === 'paper';
  return [it.t + (cutIn ? 0 : INTERLUDE_ENTER_S), it.t + it.len - (paper ? PAPER_EXIT_S : INTERLUDE_EXIT_S)];
}

/**
 * Time ranges (s) where the Impact subtitles must be hidden: builder-supplied ranges + every interlude +
 * quiz phases ask [t, t_pill), think [t_think, t_reveal), reveal-large [t_reveal, t_reveal+reveal_large_s).
 */
export function subtitleHiddenRanges(items: AnyItem[], extra: [number, number][] = []): [number, number][] {
  const r: [number, number][] = [...extra];
  for (const it of items) {
    if (it.type === 'interlude') r.push([it.t, it.t + it.len]);
    if (it.type === 'quiz_card') {
      const q = quizTimes(it);
      r.push([q.enter, q.pill]);
      r.push([q.think, q.reveal]);
      r.push([q.reveal, q.revealLargeEnd + REVEAL_EXIT_S]); // stays hidden while the reveal veil fades out
    }
  }
  return mergeRanges(r);
}

/**
 * Ranges (s) where the quiz occupies the pill zone (x 72..720, y 206..270): the pill [t_pill, t_think + 0.2) and the compact answer chip
 * [t_reveal + reveal_large_s + 0.2, end). ball_marker keeps its ring + dot + plate below y 296 there (DotOverlay injects them as __pill).
 */
export function quizPillRanges(items: AnyItem[]): [number, number][] {
  const r: [number, number][] = [];
  for (const it of items) {
    if (it.type !== 'quiz_card') continue;
    const q = quizTimes(it);
    r.push([q.pill, q.think + 0.2]);
    r.push([q.revealLargeEnd + 0.2, q.end]);
  }
  return mergeRanges(r);
}

/**
 * Ranges (s) where header/counter fade out: quiz ask, quiz think+reveal, end card, window hourglass.
 * NOT interludes: in reference B the header and counter stay on every light/dark scene (they are redrawn in mute-on-ink / mute-on-paper
 * colours above the interlude, see interludeMix).
 */
export function furnitureHiddenRanges(items: AnyItem[]): [number, number][] {
  const r: [number, number][] = [];
  for (const it of items) {
    // +1 s past the end card: visibleFactor ramps BOTH edges, so a range ending on the last frame faded the header back in (ghosted
    // header/counter on the loop-echo frame, QA p05)
    if (it.type === 'end_card') r.push([it.t, it.t + it.len + 1]);
    if (it.type === 'quiz_card') {
      const q = quizTimes(it);
      r.push([q.enter, q.pill]);
      r.push([q.think, q.end]);
    }
    if (it.type === 'transition' && isWindow(it)) r.push([it.t, it.t + it.len]);
  }
  return mergeRanges(r);
}

/**
 * How opaque an interlude panel is at time t, per theme: {ink, paper} each 0..1 (0.12 s ramps at the opaque-range edges). Used to colour the
 * persistent header / counter (mute-on-ink #8E8E8E, mute-on-paper #6B6B6B) and to drop the footage scrim while a panel is up.
 */
export function interludeMix(items: AnyItem[], t: number): {ink: number; paper: number} {
  const out = {ink: 0, paper: 0};
  const ramp = 0.12;
  for (const it of items) {
    if (it.type !== 'interlude') continue;
    const [a, b] = interludeOpaque(it);
    const k = Math.max(0, Math.min(1, Math.min((t - (a - ramp)) / ramp, (b + ramp - t) / ramp)));
    if (k <= 0) continue;
    const th = (it.props?.theme ?? 'ink') === 'paper' ? 'paper' : 'ink';
    out[th] = Math.max(out[th], k);
  }
  return out;
}

/** Ranges (s) where a PAPER interlude (or paper `card` transition) is opaque: the quiz pill goes solid ink there. */
export function paperRanges(items: AnyItem[]): [number, number][] {
  const r: [number, number][] = [];
  for (const it of items) {
    if (it.type === 'interlude' && (it.props?.theme ?? 'ink') === 'paper') r.push(interludeOpaque(it));
    if (it.type === 'transition') {
      const n = normalizeItem(it);
      if (n.props.kind === 'card' && n.props.theme === 'paper') r.push([it.t, it.t + it.len]);
    }
  }
  return mergeRanges(r);
}

/** Ranges (s) while a hero_word / hook_title card is up: the header micro-labels are muted to 55 % there (one text card at a time). */
export function heroRanges(items: AnyItem[]): [number, number][] {
  return mergeRanges(items.filter((i) => i.type === 'hero_word' || i.type === 'hook_title').map((i) => [i.t, i.t + i.len] as [number, number]));
}

export function mergeRanges(r: [number, number][]): [number, number][] {
  const s = r.filter((x) => x[1] > x[0]).sort((a, b) => a[0] - b[0]);
  const out: [number, number][] = [];
  for (const x of s) {
    const last = out[out.length - 1];
    if (last && x[0] <= last[1] + 1e-6) last[1] = Math.max(last[1], x[1]);
    else out.push([x[0], x[1]]);
  }
  return out;
}

export const inRanges = (t: number, ranges: [number, number][]) => ranges.some(([a, b]) => t >= a - 1e-6 && t < b - 1e-6);

/** 0..1 fade multiplier (1 = visible) with `ramp` seconds linear ramps at range edges. */
export function visibleFactor(t: number, ranges: [number, number][], ramp = 0.2) {
  let v = 1;
  for (const [a, b] of ranges) {
    const into = Math.min((t - a) / ramp, (b - t) / ramp);
    if (into > 0) v = Math.min(v, 1 - Math.min(1, into));
  }
  return v;
}

/** 1-based chapter index (1..beats) for time t given beat start times. */
export function beatIndex(t: number, beatTimes: number[] | undefined, beats = 8) {
  if (!beatTimes || beatTimes.length === 0) return 1;
  let n = 0;
  for (const bt of beatTimes) if (t + 1e-6 >= bt) n++;
  return Math.max(1, Math.min(beats, n));
}

export type ItemTime = {
  t: number; // local seconds since item start (may be <0 or >len outside the window)
  f: number; // local frame (float)
  lenS: number;
  p: number; // 0..1 progress over len
  enter: number; // expo-out 0..1 over enterSec
  exit: number; // cubic-in 0..1 over exitSec (0 while holding)
  a: number; // visibility = enter*(1-exit)
};
const c01 = (x: number) => (x < 0 ? 0 : x > 1 ? 1 : x);
/** Pure core of the useItemTime hook. */
export function itemTime(item: {t: number; len: number}, frame: number, fps: number = FPS, enterSec = 0.45, exitSec = 0.25): ItemTime {
  const t = frame / fps - item.t;
  const e = Math.max(1 / fps, Math.min(enterSec, item.len * 0.45));
  const x = Math.max(1 / fps, Math.min(exitSec, item.len * 0.35));
  const en = c01(t / e);
  const enter = en >= 1 ? 1 : en <= 0 ? 0 : 1 - Math.pow(2, -10 * en);
  const ex = c01((t - (item.len - x)) / x);
  const exit = ex * ex * ex;
  return {t, f: t * fps, lenS: item.len, p: c01(t / item.len), enter, exit, a: enter * (1 - exit)};
}

/** All cover-transition cut times, sorted: [{t, kind, cutFrame, covered:[a,b]}]. */
export function cutList(items: AnyItem[], fps: number = FPS) {
  return items
    .filter((i) => i.type === 'transition')
    .map(normalizeItem)
    .filter((i) => !isWindow(i))
    .map((i) => ({
      item_t: i.t,
      len: i.len,
      kind: i.props.kind,
      cut: cutTimeOf(i),
      cut_frame: Math.round(cutTimeOf(i) * fps),
      covered: coveredWindow(i),
      covered_frames: coverFrames(i, fps),
    }))
    .sort((a, b) => a.cut - b.cut);
}
