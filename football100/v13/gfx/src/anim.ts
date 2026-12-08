export const clamp01 = (x: number) => (x < 0 ? 0 : x > 1 ? 1 : x);
export const easeOutCubic = (t: number) => 1 - Math.pow(1 - clamp01(t), 3);
export const easeInCubic = (t: number) => Math.pow(clamp01(t), 3);
export const easeOutExpo = (t: number) => (t >= 1 ? 1 : t <= 0 ? 0 : 1 - Math.pow(2, -10 * t));
export const easeInOutCubic = (t: number) => {
  const x = clamp01(t);
  return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
};
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

/** Progress 0..1 of a segment [startF, startF+durF) at frame f. */
export const seg = (f: number, startF: number, durF: number) => clamp01((f - startF) / Math.max(1, durF));

export type Phase = {inP: number; outP: number; a: number; raw: number};
/**
 * Standard in/hold/out phase for an item. `frame` is local (0..lenFrames).
 * inP: expo-out 0..1, outP: cubic-in 0..1 (0 while holding), a = visibility 0..1.
 */
export function phase(frame: number, lenF: number, fps: number, inSec = 0.45, outSec = 0.25): Phase {
  const inF = Math.max(2, Math.min(inSec * fps, lenF * 0.45));
  const outF = Math.max(2, Math.min(outSec * fps, lenF * 0.35));
  const raw = clamp01(frame / inF);
  const inP = easeOutExpo(raw);
  const outP = easeInCubic((frame - (lenF - outF)) / outF);
  return {inP, outP, a: inP * (1 - outP), raw};
}

export const countUp = (from: number, to: number, p: number) => from + (to - from) * easeOutCubic(p);
