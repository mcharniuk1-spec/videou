// Deterministic easing + helpers. Every motion in DotOverlay is a pure function of the frame number.
export const clamp01 = (x: number) => (x < 0 ? 0 : x > 1 ? 1 : x);
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

export const cubicOut = (t: number) => 1 - Math.pow(1 - clamp01(t), 3);
export const cubicIn = (t: number) => Math.pow(clamp01(t), 3);
export const cubicInOut = (t: number) => {
  const x = clamp01(t);
  return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
};
export const expoOut = (t: number) => (t >= 1 ? 1 : t <= 0 ? 0 : 1 - Math.pow(2, -10 * t));
export const expoIn = (t: number) => (t >= 1 ? 1 : t <= 0 ? 0 : Math.pow(2, 10 * t - 10));
export const expoInOut = (t: number) => {
  const x = clamp01(t);
  if (x <= 0) return 0;
  if (x >= 1) return 1;
  return x < 0.5 ? Math.pow(2, 20 * x - 10) / 2 : (2 - Math.pow(2, -20 * x + 10)) / 2;
};

/**
 * Critically damped spring, 0 -> 1, NEVER overshoots (no jitter). p in 0..1 is time normalised to `settle`
 * (p=1 is within ~0.5 % of rest, then snapped to 1).
 */
export const springNoOvershoot = (p: number, stiffness = 9) => {
  const x = clamp01(p);
  if (x >= 1) return 1;
  const w = stiffness;
  return 1 - (1 + w * x) * Math.exp(-w * x);
};

/**
 * Drop-and-bounce-once for the dot: 0 (start, high) -> 1 (rest). Falls with ease-in, touches rest at p=0.62,
 * rebounds up by `h` (fraction of the total travel) once, settles at 1. Never goes below rest (no overshoot).
 */
export const dropBounce = (p: number, h = 0.16) => {
  const x = clamp01(p);
  const k = 0.62;
  if (x < k) return cubicIn(x / k);
  const u = (x - k) / (1 - k);
  return 1 - h * Math.sin(Math.PI * u);
};

/** i-th item delay (seconds) for a stagger of `step` seconds. */
export const stagger = (i: number, step: number) => i * step;

/** progress 0..1 of segment [t0, t0+len) at time/frame `frame` (same unit for all three). */
export const progress = (frame: number, t0: number, len: number) => clamp01((frame - t0) / Math.max(1e-9, len));

/** count-up value: from -> to with cubic-out over p (0..1). */
export const countUp = (from: number, to: number, p: number) => from + (to - from) * cubicOut(p);
export const fmtCount = (v: number, decimals = 0) => (decimals > 0 ? v.toFixed(decimals) : String(Math.round(v)));

/** Seeded PRNG (mulberry32). Same seed -> same sequence. NEVER use Math.random. */
export function mulberry32(seed: number) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
/** string -> 32-bit seed (FNV-1a). */
export function hashSeed(s: string) {
  let h = 2166136261 >>> 0;
  for (let i = 0; i < s.length; i++) {
    h ^= s.charCodeAt(i);
    h = Math.imul(h, 16777619) >>> 0;
  }
  return h >>> 0;
}

// ---- legacy names kept for code copied from v13/gfx ----
export const easeOutCubic = cubicOut;
export const easeInCubic = cubicIn;
export const easeOutExpo = expoOut;
export const easeInOutCubic = cubicInOut;
export const seg = (f: number, startF: number, durF: number) => progress(f, startF, durF);

export type Phase = {inP: number; outP: number; a: number; raw: number};
/** In/hold/out phase for an item. frame = local frame, lenF = item length in frames. inP expo-out, outP cubic-in. */
export function phase(frame: number, lenF: number, fps: number, inSec = 0.45, outSec = 0.25): Phase {
  const inF = Math.max(2, Math.min(inSec * fps, lenF * 0.45));
  const outF = Math.max(2, Math.min(outSec * fps, lenF * 0.35));
  const raw = clamp01(frame / inF);
  const inP = expoOut(raw);
  const outP = cubicIn((frame - (lenF - outF)) / outF);
  return {inP, outP, a: inP * (1 - outP), raw};
}
