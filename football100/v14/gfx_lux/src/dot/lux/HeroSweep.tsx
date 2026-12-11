// v15 LIGHT-SWEEP / NEON IGNITE on the hero_word (hero_word props `sweep` and `neon`).
//  sweep: true | {delay_s?: 0.6, dur_s?: 0.55, width?: 0.22}  - a bright diagonal band crosses the hero glyphs once (clipped to the glyphs)
//  neon:  true | {color?: '#FF5620', flicker_s?: 0.45}          - the hero ignites like a neon tube: 3 flicker pulses, then a steady glow
import React from 'react';
import {C, F} from '../tokens';
import {clamp01, cubicInOut} from '../anim';
import {HERO_WEIGHT, type HeroLayout} from '../type/layout';
import type {BlockGeom} from '../type/HeroBlock';

export const HeroSweep: React.FC<{L: HeroLayout; g: BlockGeom; left: number; top: number; tl: number; lenS: number; sweep?: any; neon?: any; id: string}> = ({L, g, left, top, tl, lenS, sweep, neon, id}) => {
  if (!sweep && !neon) return null;
  const sw = typeof sweep === 'object' ? sweep : {};
  const ne = typeof neon === 'object' ? neon : {};
  const exit = clamp01((tl - (lenS - 0.25)) / 0.25);
  const glyphs: React.ReactNode[] = [];
  L.lines.forEach((line, li) =>
    line.glyphs.forEach((gl) => {
      if (gl.role === 'ball' || gl.ch === ' ') return;
      glyphs.push(<text key={`${li}_${gl.ci}`} x={gl.x} y={g.baselines[li]} fontFamily={F.poppins} fontWeight={HERO_WEIGHT} fontSize={L.size}>{gl.role === 'idot' ? 'ı' : gl.ch}</text>);
    }),
  );
  const w = Math.max(L.w, 200);
  const h = g.baselines[g.baselines.length - 1] + 0.1 * L.size;
  const els: React.ReactNode[] = [];
  if (neon) {
    const col = ne.color ?? C.dot;
    const fk = ne.flicker_s ?? 0.45;
    // 3 flicker pulses then steady: deterministic on/off pattern
    const ph = tl / fk;
    let on = 1;
    if (ph < 1) on = [1, 0.15, 0.9, 0.1, 1, 0.35, 1][Math.min(6, Math.floor(ph * 7))];
    const glow = on * (1 - exit) * (0.75 + 0.08 * Math.sin(tl * 9));
    els.push(
      <g key="neon" opacity={glow} filter={`url(#${id}n)`} fill="none" stroke={col} strokeWidth={Math.max(3, L.size * 0.018)}>{glyphs}</g>,
    );
  }
  if (sweep) {
    const d0 = sw.delay_s ?? 0.6;
    const ds = sw.dur_s ?? 0.55;
    const pr = cubicInOut(clamp01((tl - d0) / ds));
    if (pr > 0 && pr < 1) {
      const bw = (sw.width ?? 0.22) * w;
      const x = -bw + pr * (w + 2 * bw);
      els.push(
        <g key="sweep" clipPath={`url(#${id}c)`}>
          <rect x={x - bw} y={-50} width={bw * 2} height={h + 100} fill={`url(#${id}g)`} transform={`skewX(-18)`} />
        </g>,
      );
    }
  }
  return (
    <svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
      <defs>
        <clipPath id={`${id}c`}>{glyphs}</clipPath>
        <linearGradient id={`${id}g`} x1="0" y1="0" x2="1" y2="0">
          <stop offset={0} stopColor="#fff" stopOpacity={0} /><stop offset={0.5} stopColor="#fff" stopOpacity={0.95} /><stop offset={1} stopColor="#fff" stopOpacity={0} />
        </linearGradient>
        <filter id={`${id}n`} x="-20%" y="-40%" width="140%" height="180%">
          <feGaussianBlur stdDeviation={L.size * 0.05} result="b1" />
          <feGaussianBlur in="SourceGraphic" stdDeviation={L.size * 0.012} result="b2" />
          <feMerge><feMergeNode in="b1" /><feMergeNode in="b1" /><feMergeNode in="b2" /></feMerge>
        </filter>
      </defs>
      <g transform={`translate(${left}, ${top})`}>{els}</g>
    </svg>
  );
};
