// TYPE lane: text measuring + hero layout (pure functions, no React). Needs loaded fonts (DotOverlay holds the render until ready).
// All geometry is in px of the 1080x1920 frame. Layouts are cached by their inputs, so calling per frame is cheap.
import {F} from '../tokens';
import type {DotMode} from '../types';

export const HERO_WEIGHT = 800;
export const LS_EM = -0.02; // hero letter spacing (em), applied per glyph
export const MAX_W = 936; // x 72..1008
export const HERO_MAX = 300; // v14 XL (Anton)
export const HERO_ONE_LINE_MIN = 190; // below this a spaced hero breaks to two lines
export const HERO_TWO_LINE = 160;
export const HERO_FLOOR = 56;
export const DOT_EM = 0.2; // red full stop / ball diameter in em

let ctx: CanvasRenderingContext2D | null = null;
const wcache = new Map<string, number>();
/** Raw canvas advance width of `text` (kerning on, no letter spacing). */
export function rawWidth(text: string, size: number, weight: number = HERO_WEIGHT, family: string = F.poppins): number {
  const key = `${weight}|${family}|${size}|${text}`;
  const hit = wcache.get(key);
  if (hit !== undefined) return hit;
  if (!ctx) ctx = document.createElement('canvas').getContext('2d');
  let w = text.length * size * 0.6;
  if (ctx) {
    ctx.font = `${weight} ${size}px ${family}`;
    w = ctx.measureText(text).width;
  }
  wcache.set(key, w);
  return w;
}

/** Width of a string with `ls` px added per glyph. */
export const strWidth = (text: string, size: number, ls = 0, weight = HERO_WEIGHT, family: string = F.poppins) =>
  rawWidth(text, size, weight, family) + ls * text.length;

export type Metrics = {cap: number; xh: number};
const mcache = new Map<number, Metrics>();
/** Cap height and x-height in em, measured from the loaded face. */
export function metrics(weight: number = HERO_WEIGHT): Metrics {
  const hit = mcache.get(weight);
  if (hit) return hit;
  let cap = 0.709;
  let xh = 0.561;
  if (!ctx) ctx = document.createElement('canvas').getContext('2d');
  if (ctx) {
    ctx.font = `${weight} 200px ${F.poppins}`;
    const h = ctx.measureText('H').actualBoundingBoxAscent / 200;
    const x = ctx.measureText('x').actualBoundingBoxAscent / 200;
    if (h > 0.5 && h < 0.95) cap = h;
    if (x > 0.4 && x < 0.9) xh = x;
  }
  const m = {cap, xh};
  mcache.set(weight, m);
  return m;
}

export type GlyphRole = 'text' | 'accent' | 'ball' | 'idot';
export type Glyph = {
  ch: string;
  x: number; // left of glyph within its line (px)
  adv: number; // advance (px)
  ci: number; // character index in the (stripped) hero string
  role: GlyphRole;
  ord: number; // 0-based order among non-space glyphs (entrance stagger)
  slot: number; // >=0: slot index inside the count-up number token, else -1
};
export type CountSpec = {from: number; to: number; token: string; decimals: number; grouped: boolean; right: number; line: number};
export type Line = {text: string; glyphs: Glyph[]; w: number};
export type HeroLayout = {
  size: number;
  lines: Line[];
  nOrd: number;
  cap: number; // em
  xh: number; // em
  lineStep: number; // px between baselines
  w: number; // widest line incl. the full stop slot (px)
  periodX: number; // centre x of the full stop relative to block left (0 if dot != period)
  periodD: number;
  count?: CountSpec;
  dotMode: DotMode;
  text: string;
};

export type HeroOpts = {maxW?: number; maxSize?: number; dot?: DotMode; accent?: string; count?: boolean | number; lines?: string[]; floor?: number};

const NUM_RE = /\d[\d,]*(?:\.\d+)?/;

function bestSplit(words: string[], size: number): [string, string] {
  let best = 1;
  let bestW = Infinity;
  for (let k = 1; k < words.length; k++) {
    const w = Math.max(rawWidth(words.slice(0, k).join(' '), size), rawWidth(words.slice(k).join(' '), size));
    if (w < bestW) {
      bestW = w;
      best = k;
    }
  }
  return [words.slice(0, best).join(' '), words.slice(best).join(' ')];
}

/** largest size <= max such that width(text+extra) <= maxW (width scales linearly with size) */
function fit(text: string, max: number, maxW: number, extraEm = 0): number {
  const w = strWidth(text, max, LS_EM * max) + extraEm * max;
  if (w <= maxW) return max;
  return Math.max(10, Math.floor((max * maxW) / w));
}

const cache = new Map<string, HeroLayout>();

/**
 * Hero layout: ONE line at the largest size 150..220 that fits x 72..1008 (width incl. the full stop); if that
 * would be < 150 px and the hero has a space, two balanced lines at 120 px (shrunk further only if still too wide);
 * a single long word shrinks to fit (floor 56 px; the validator rejects heroes that cannot fit at 120 px).
 */
export function layoutHero(hero: string, o: HeroOpts = {}): HeroLayout {
  const dot: DotMode = o.dot ?? 'period';
  const maxW = o.maxW ?? MAX_W;
  const key = JSON.stringify([hero, maxW, o.maxSize, dot, o.accent, o.count, o.lines, o.floor]);
  const hit = cache.get(key);
  if (hit) return hit;

  const forced = (o.lines ?? []).map((l) => l.trim()).filter(Boolean);
  if (forced.length) forced[forced.length - 1] = forced[forced.length - 1].replace(/\.+$/, '');
  let text = forced.length ? forced.join(' ') : hero.trim().replace(/\.+$/, '');
  const accent = o.accent?.trim();
  if (accent && !text.toLowerCase().includes(accent.toLowerCase())) text += ' ' + accent;
  const words = text.split(/\s+/);
  const maxSize = o.maxSize ?? HERO_MAX;
  const periodEm = dot === 'period' ? 0.3 : 0; // advance of the full stop slot

  const s1 = fit(text, maxSize, maxW, periodEm);
  let lineTexts: string[];
  let size: number;
  if (forced.length) {
    lineTexts = forced;
    size = Math.max(o.floor ?? HERO_FLOOR, Math.min(...forced.map((l, i) => fit(l, maxSize, maxW, i === forced.length - 1 ? periodEm : 0))));
  } else if (s1 >= HERO_ONE_LINE_MIN || words.length < 2) {
    lineTexts = [text];
    size = Math.max(HERO_FLOOR, s1);
  } else {
    const [a, b] = bestSplit(words, HERO_TWO_LINE);
    lineTexts = [a, b];
    size = Math.max(HERO_FLOOR, Math.min(HERO_TWO_LINE, fit(a, HERO_TWO_LINE, maxW), fit(b, HERO_TWO_LINE, maxW, periodEm)));
  }

  const ls = LS_EM * size;
  const m = metrics();

  // global character indices of each line start inside `text`
  let search = 0;
  const lineStart: number[] = lineTexts.map((lt) => {
    const at = text.indexOf(lt, search);
    search = at + lt.length;
    return at;
  });

  // accent word range(s) in `text`
  const accentRanges: [number, number][] = [];
  if (accent) {
    const lo = text.toLowerCase();
    const a = accent.toLowerCase();
    let from = 0;
    for (;;) {
      const at = lo.indexOf(a, from);
      if (at < 0) break;
      accentRanges.push([at, at + a.length]);
      from = at + a.length;
    }
  }
  const letterIdx = dot.startsWith('letter:') ? Number(dot.slice(7)) : -1;

  // count-up token (first numeric token), only when requested
  let count: CountSpec | undefined;
  let tokenAt = -1;
  if (o.count !== undefined && o.count !== false) {
    const mm = NUM_RE.exec(text);
    if (mm) {
      tokenAt = mm.index;
      const token = mm[0];
      const to = Number(token.replace(/,/g, ''));
      const decimals = token.includes('.') ? token.split('.')[1].length : 0;
      count = {from: typeof o.count === 'number' ? o.count : 0, to, token, decimals, grouped: token.includes(','), right: 0, line: 0};
    }
  }

  let ord = 0;
  const lines: Line[] = lineTexts.map((lt, li) => {
    const base = lineStart[li];
    const glyphs: Glyph[] = [];
    const roleOf = (ci: number, ch: string): GlyphRole => {
      if (dot === 'ampersand' && ch === '&') return 'accent';
      if (accentRanges.some(([a, b]) => ci >= a && ci < b)) return 'accent';
      if (ci === letterIdx) {
        if (/[oO0]/.test(ch)) return 'ball';
        if (/[ij]/.test(ch)) return 'idot';
        return 'accent';
      }
      return 'text';
    };
    const push = (ch: string, x: number, adv: number, ci: number, slot = -1) => {
      if (ch === ' ') return;
      glyphs.push({ch, x, adv, ci, role: roleOf(ci, ch), ord: ord++, slot});
    };
    const place = (seg: string, x0: number, segBase: number) => {
      for (let k = 0; k < seg.length; k++) {
        const x = x0 + rawWidth(seg.slice(0, k + 1), size) - rawWidth(seg[k], size) + ls * k;
        push(seg[k], x, rawWidth(seg[k], size) + ls, segBase + k);
      }
      return x0 + strWidth(seg, size, ls);
    };
    const tokenInLine = count && tokenAt >= base && tokenAt < base + lt.length;
    let w: number;
    if (tokenInLine && count) {
      const s = tokenAt - base;
      const e = s + count.token.length;
      const pre = lt.slice(0, s);
      const num = lt.slice(s, e);
      const suf = lt.slice(e);
      let x = place(pre, 0, base);
      // the number is laid out at its NATURAL (kerned) width, so the finished hero has normal spacing; while counting,
      // HeroBlock right-anchors the shorter counted string at count.right
      const numStart = glyphs.length;
      x = place(num, x, base + s);
      for (let k = 0; k < num.length; k++) glyphs[numStart + k].slot = k;
      count.right = x;
      count.line = li;
      w = place(suf, x, base + e);
    } else {
      w = place(lt, 0, base);
    }
    return {text: lt, glyphs, w};
  });

  const last = lines[lines.length - 1];
  const periodD = DOT_EM * size;
  const periodX = dot === 'period' ? last.w + 0.125 * size : 0;
  const widest = Math.max(...lines.map((l, i) => (dot === 'period' && i === lines.length - 1 ? periodX + periodD / 2 : l.w)));
  const out: HeroLayout = {size, lines, nOrd: ord, cap: m.cap, xh: m.xh, lineStep: size * 1.0, w: widest, periodX, periodD, count, dotMode: dot, text};
  cache.set(key, out);
  return out;
}

/** Formats a counting value like the final token (decimals, thousands commas). */
export function fmtLike(v: number, c: CountSpec): string {
  let s = v.toFixed(c.decimals);
  if (c.grouped) {
    const [i, d] = s.split('.');
    s = i.replace(/\B(?=(\d{3})+(?!\d))/g, ',') + (d ? '.' + d : '');
  }
  return s;
}

/** Greedy word wrap into lines no wider than maxW at the given font. Returns at most `maxLines` lines (last one is cut with an ellipsis). */
export function wrapText(text: string, size: number, maxW: number, weight: number, maxLines = 99, ls = 0): string[] {
  const words = text.trim().split(/\s+/);
  const lines: string[] = [];
  let cur = '';
  for (const w of words) {
    const t = cur ? cur + ' ' + w : w;
    if (strWidth(t, size, ls, weight) <= maxW || !cur) cur = t;
    else {
      lines.push(cur);
      cur = w;
    }
  }
  if (cur) lines.push(cur);
  if (lines.length > maxLines) {
    const keep = lines.slice(0, maxLines);
    let l = keep[maxLines - 1];
    while (l.length > 1 && strWidth(l + '…', size, ls, weight) > maxW) l = l.slice(0, -1);
    keep[maxLines - 1] = l.trimEnd() + '…';
    return keep;
  }
  return lines;
}

/**
 * Face-avoid placement: moves a block (top, height) vertically so it keeps `margin` px away from the `avoid` box.
 * Prefers moving DOWN below the face (if the block still ends above `maxBottom`), else UP above it (if it stays below `minTop`),
 * else leaves it. Only moves when the block rectangle actually intersects the (margin-inflated) box horizontally and vertically.
 */
export function avoidFace(top: number, height: number, left: number, width: number, avoid: {x: number; y: number; w: number; h: number} | undefined, margin = 40, minTop = 190, maxBottom = 1140): number {
  if (!avoid) return top;
  const hit = left < avoid.x + avoid.w + margin && left + width > avoid.x - margin && top < avoid.y + avoid.h + margin && top + height > avoid.y - margin;
  if (!hit) return top;
  const below = avoid.y + avoid.h + margin;
  if (below + height <= maxBottom) return below;
  const above = avoid.y - margin - height;
  if (above >= minTop) return above;
  return top;
}
