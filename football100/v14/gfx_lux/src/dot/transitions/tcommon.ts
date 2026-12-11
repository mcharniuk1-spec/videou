// Shared helpers of the TRANSITIONS lane (B3). Pure functions of the frame number: no Math.random, no Date.
import {buildTrack} from '../../track';
import type {Anchor, ItemOf, TransitionProps} from '../types';
import type {SubjectTrack} from '../../types';
import {coverFrames, cutTimeOf, isWindow} from '../timing';
import {C} from '../tokens';

export const W = 1080;
export const H = 1920;
export const CX = 540;
export const CY = 960;

export type TItem = ItemOf<'transition'>;
export const clamp01 = (x: number) => (x < 0 ? 0 : x > 1 ? 1 : x);
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
/** smoothstep 0..1 */
export const sstep = (x: number) => {
  const t = clamp01(x);
  return t * t * (3 - 2 * t);
};

/** Cover (theme) colour of a transition. */
export const themeFill = (p: TransitionProps) => (p.theme === 'paper' ? C.paper : C.ink);
/** Colour that reads on the theme fill (rules, text). */
export const themeInk = (p: TransitionProps) => (p.theme === 'paper' ? C.ink : C.ivory);

/**
 * Frame bookkeeping for a transition item. All numbers are in GLOBAL frames.
 *  startF  first frame the item is mounted (float, item.t*fps)
 *  endF    first frame after the item (float)
 *  lastF   last mounted frame (endF - 1): every animation reaches its end state HERE
 *  coverFrom/coverTo  [from,to) frames of TOTAL cover (cover kinds), from timing.coverFrames (contract)
 */
export type Phases = {
  f: number;
  startF: number;
  endF: number;
  lastF: number;
  cutF: number;
  coverFrom: number;
  coverTo: number;
  covered: boolean;
  /** 0..1 progress from item start to coverFrom (phase A), 0 before the item */
  tA: number;
  /** 0..1 progress from coverTo to the last frame (phase C) */
  tC: number;
  window: boolean;
};

export function phases(item: TItem, frame: number, fps: number): Phases {
  const startF = item.t * fps;
  const endF = (item.t + item.len) * fps;
  const lastF = endF - 1;
  const win = isWindow(item as any);
  const cf = coverFrames(item as any, fps);
  const cutF = Math.round(cutTimeOf(item) * fps);
  let coverFrom = cutF;
  let coverTo = cutF;
  if (cf) {
    coverFrom = cf[0];
    coverTo = cf[1];
  }
  const covered = !win && frame >= coverFrom && frame < coverTo;
  const tA = clamp01((frame - startF) / Math.max(1, coverFrom - startF));
  const tC = clamp01((frame - coverTo) / Math.max(1, lastF - coverTo));
  return {f: frame, startF, endF, lastF, cutF, coverFrom, coverTo, covered, tA, tC, window: win};
}

/** Pixel position of an anchor at time tSec. `{track}` = head point of the smoothed subject track (same formula as ball_marker). */
export function anchorPx(a: Anchor | undefined, tSec: number, tracks: SubjectTrack[], fallback = {x: CX, y: CY}): {x: number; y: number} {
  if (!a) return fallback;
  if ('track' in a) {
    const st = tracks.find((s) => s.id === a.track);
    const fn = buildTrack(st, 0.16);
    if (!fn) return fallback;
    const p = fn(tSec);
    const x = Math.max(0, Math.min(W, p.cx * W));
    const y = Math.max(0, Math.min(H, (p.cy - p.h / 2) * H - 36));
    return {x, y};
  }
  return {x: a.x, y: a.y};
}

/** distance from (x,y) to the farthest frame corner */
export const maxCorner = (x: number, y: number) => Math.max(Math.hypot(x, y), Math.hypot(W - x, y), Math.hypot(x, H - y), Math.hypot(W - x, H - y));

/**
 * Ease-in-expo with exponent k, normalised so g(0)=0, g(1)=1. k=9 gives a doubling of the radius every 1/9 of the time:
 * smooth enough to read on 7 frames (a raw 2^(10t-10) jumps x2 per frame in the last frames).
 */
export const expoInK = (t: number, k = 9) => {
  const x = clamp01(t);
  const lo = Math.pow(2, -k);
  return (Math.pow(2, k * (x - 1)) - lo) / (1 - lo);
};

/** Full-frame opaque rect in the cover colour (alpha 255 on every pixel). */
export const fullRect = (fill: string, key = 'full') => ({key, fill});

/** Deterministic per-index random in [0,1): independent streams, no shared state. */
export function rnd(seed: number, i: number, salt = 0): number {
  let a = (Math.imul((seed | 0) + 0x9e3779b9, 0x85ebca6b) ^ Math.imul(i + 1, 0xc2b2ae35) ^ Math.imul(salt + 7, 0x27d4eb2f)) >>> 0;
  a = (a + 0x6d2b79f5) >>> 0;
  let t = a;
  t = Math.imul(t ^ (t >>> 15), t | 1);
  t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
}
