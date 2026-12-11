import type {SubjectTrack, TrackPt} from './types';

export type TrackFn = (t: number) => TrackPt;
const cache = new Map<string, TrackFn | null>();

/**
 * Builds a smooth, deterministic path from a raw subject track:
 * linear resample on a 60 Hz grid, zero-phase gaussian smoothing (sigma seconds),
 * edge-normalised, then linear interpolation at query time. Clamps at both ends.
 */
export function buildTrack(st: SubjectTrack | undefined, sigma = 0.16): TrackFn | null {
  if (!st || !st.track || st.track.length === 0) return null;
  const key = st.id + '|' + st.track.length + '|' + sigma + '|' + st.track[0].t + '|' + st.track[st.track.length - 1].t;
  if (cache.has(key)) return cache.get(key)!;
  const pts = [...st.track].sort((a, b) => a.t - b.t);
  if (pts.length === 1) {
    const only = pts[0];
    const fn: TrackFn = () => only;
    cache.set(key, fn);
    return fn;
  }
  const dt = 1 / 60;
  const t0 = pts[0].t;
  const t1 = pts[pts.length - 1].t;
  const n = Math.max(2, Math.floor((t1 - t0) / dt) + 1);
  const raw: number[][] = [];
  let j = 0;
  for (let i = 0; i < n; i++) {
    const t = Math.min(t1, t0 + i * dt);
    while (j < pts.length - 2 && pts[j + 1].t < t) j++;
    const a = pts[j];
    const b = pts[j + 1];
    const u = b.t === a.t ? 0 : Math.max(0, Math.min(1, (t - a.t) / (b.t - a.t)));
    raw.push([a.cx + (b.cx - a.cx) * u, a.cy + (b.cy - a.cy) * u, a.w + (b.w - a.w) * u, a.h + (b.h - a.h) * u]);
  }
  const half = Math.max(1, Math.round((3 * sigma) / dt));
  const kernel: number[] = [];
  for (let k = -half; k <= half; k++) kernel.push(Math.exp(-0.5 * Math.pow((k * dt) / sigma, 2)));
  const sm: number[][] = raw.map((_, i) => {
    const acc = [0, 0, 0, 0];
    let ws = 0;
    for (let k = -half; k <= half; k++) {
      const idx = i + k;
      if (idx < 0 || idx >= n) continue;
      const wgt = kernel[k + half];
      ws += wgt;
      for (let c = 0; c < 4; c++) acc[c] += raw[idx][c] * wgt;
    }
    return acc.map((v) => v / ws);
  });
  const fn: TrackFn = (t: number) => {
    const x = (Math.max(t0, Math.min(t1, t)) - t0) / dt;
    const i = Math.min(n - 2, Math.floor(x));
    const u = x - i;
    const A = sm[i];
    const B = sm[i + 1];
    return {t, cx: A[0] + (B[0] - A[0]) * u, cy: A[1] + (B[1] - A[1]) * u, w: A[2] + (B[2] - A[2]) * u, h: A[3] + (B[3] - A[3]) * u};
  };
  cache.set(key, fn);
  return fn;
}
