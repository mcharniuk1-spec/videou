// v15 BLUR-TO-TYPE: the footage goes soft and dark, then BIG text resolves out of the blur ("transition INTO text").
// Footage blur itself is applied by v15/build15.py (ffmpeg gblur, sigma = props.blur) over [t, t+len] with the same in/out ramps,
// because an alpha overlay cannot blur what is under it. This component draws the dim veil + the type.
// props: {text: string (required, 1-4 words), kicker?: string, sub?: string, accent?: string (word drawn in the dot colour),
//         in_s?: 0.35, out_s?: 0.3, dim?: 0.5 (veil opacity 0..0.85), blur?: 26 (footage sigma, build15), y?: 760 (block centre),
//         max_size?: 250, align?: 'center'|'left'}
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {C, F} from '../tokens';
import {clamp01, cubicIn, cubicOut, expoOut} from '../anim';
import {rawWidth} from '../type/layout';
import type {ItemProps} from '../types';

export function fitLines(text: string, maxSize: number, maxW = 936, maxLines = 3): {lines: string[]; size: number} {
  const words = text.trim().split(/\s+/);
  let best = {lines: [text], size: 10};
  for (let n = 1; n <= Math.min(maxLines, words.length); n++) {
    // greedy balanced split into n lines
    const target = rawWidth(text, 100) / n;
    const lines: string[] = [];
    let cur: string[] = [];
    for (const w of words) {
      const next = [...cur, w].join(' ');
      if (cur.length && rawWidth(next, 100) > target * 1.12 && lines.length < n - 1) {
        lines.push(cur.join(' '));
        cur = [w];
      } else cur.push(w);
    }
    lines.push(cur.join(' '));
    const widest = Math.max(...lines.map((l) => rawWidth(l, 100)));
    const size = Math.min(maxSize, Math.floor((100 * maxW) / widest));
    if (size > best.size * 1.08) best = {lines, size};
  }
  return best;
}

export const BlurType: React.FC<ItemProps<any>> = ({item, frame, fps}) => {
  const p = item.props || {};
  const tl = frame / fps - item.t;
  const inS = p.in_s ?? 0.35;
  const outS = p.out_s ?? 0.3;
  const vin = cubicOut(clamp01(tl / inS));
  const vout = cubicIn(clamp01((tl - (item.len - outS)) / outS));
  const veil = Math.min(0.85, p.dim ?? 0.5) * vin * (1 - vout);
  const {lines, size} = fitLines(String(p.text ?? ''), p.max_size ?? 250);
  const step = size * 0.98;
  const cy = p.y ?? 760;
  const blockH = step * lines.length;
  const top = cy - blockH / 2;
  const left = p.align === 'left';
  const accent = String(p.accent ?? '').toLowerCase();
  // type: resolves from a 22 px blur + 1.18x scale into sharp 1.0x, words staggered 0.06 s, starting at 60 % of the veil ramp
  let wi = 0;
  const rows = lines.map((ln, li) => {
    const ws = ln.split(' ');
    return (
      <div key={li} style={{display: 'flex', justifyContent: left ? 'flex-start' : 'center', gap: size * 0.22, height: step, alignItems: 'flex-end'}}>
        {ws.map((w, k) => {
          const s0 = inS * 0.6 + 0.06 * wi++;
          const pr = expoOut(clamp01((tl - s0) / 0.32));
          const blur = (1 - pr) * 22 + vout * 14;
          const sc = 1 + (1 - pr) * 0.18 + vout * 0.06;
          const isAcc = accent && w.toLowerCase().replace(/[^\p{L}\p{N}]/gu, '') === accent.replace(/[^\p{L}\p{N}]/gu, '');
          return (
            <span key={k} style={{fontFamily: F.poppins, fontWeight: 800, fontSize: size, lineHeight: 1, color: isAcc ? C.dot : C.ivory, opacity: pr * (1 - vout),
              filter: `blur(${blur.toFixed(2)}px)`, transform: `scale(${sc.toFixed(4)})`, transformOrigin: '50% 70%', textShadow: '0 6px 40px rgba(0,0,0,0.55)', letterSpacing: -0.01 * size}}>
              {w.toUpperCase()}
            </span>
          );
        })}
      </div>
    );
  });
  const kp = cubicOut(clamp01((tl - inS * 0.4) / 0.3)) * (1 - vout);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{background: `rgba(7,7,7,${veil.toFixed(3)})`}} />
      {p.kicker ? (
        <div style={{position: 'absolute', top: top - 70, left: 72, right: 72, textAlign: left ? 'left' : 'center', fontFamily: F.poppins, fontWeight: 600, fontSize: 34,
          letterSpacing: 34 * 0.16, color: C.dot, opacity: kp}}>{String(p.kicker).toUpperCase()}</div>
      ) : null}
      <div style={{position: 'absolute', top, left: 72, right: 72}}>{rows}</div>
      {p.sub ? (
        <div style={{position: 'absolute', top: top + blockH + 34, left: 72, right: 72, textAlign: left ? 'left' : 'center', fontFamily: F.poppins, fontWeight: 500, fontSize: 32,
          color: C.ivory, opacity: kp * 0.9}}>{p.sub}</div>
      ) : null}
    </AbsoluteFill>
  );
};
