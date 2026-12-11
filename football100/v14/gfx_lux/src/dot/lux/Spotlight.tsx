// v14 S2 SPOTLIGHT MONO: darkened frame with one neon ember ring "spotlight" on the subject (x,y normalized).
// props: {x?:number=0.5, y?:number=0.42, r?:number=230 px, label?:string, close?:boolean (ring tightens over the item), pulse?:boolean}
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {C, F} from '../tokens';
import {clamp01, cubicOut, cubicIn} from '../anim';
import type {ItemProps} from '../types';

export const Spotlight: React.FC<ItemProps<any>> = ({item, frame, fps}) => {
  const p = item.props || {};
  const tl = frame / fps - item.t;
  const enter = cubicOut(clamp01(tl / 0.35));
  const exit = cubicIn(clamp01((tl - (item.len - 0.3)) / 0.3));
  const a = enter * (1 - exit);
  const cx = (p.x ?? 0.5) * 1080, cy = (p.y ?? 0.42) * 1920;
  const r0 = p.r ?? 230;
  const prog = clamp01(tl / Math.max(0.5, item.len));
  const r = p.close ? r0 * (1.35 - 0.35 * cubicOut(prog)) : r0 * (1.25 - 0.25 * enter);
  const breathe = p.pulse ? 1 + 0.025 * Math.sin(tl * Math.PI * 2 * 0.8) : 1;
  const rr = r * breathe;
  const id = `sp${item.t.toFixed(2).replace('.', '_')}`;
  return (
    <AbsoluteFill style={{opacity: a}}>
      <svg width={1080} height={1920} viewBox="0 0 1080 1920">
        <defs>
          <radialGradient id={`${id}g`} cx={cx} cy={cy} r={rr * 2.6} gradientUnits="userSpaceOnUse">
            <stop offset={0} stopColor="#000" stopOpacity={0} />
            <stop offset={rr / (rr * 2.6)} stopColor="#000" stopOpacity={0.05} />
            <stop offset={0.62} stopColor="#000" stopOpacity={0.72} />
            <stop offset={1} stopColor="#000" stopOpacity={0.86} />
          </radialGradient>
          <filter id={`${id}f`} x="-50%" y="-50%" width="200%" height="200%">
            <feGaussianBlur stdDeviation={18} result="b1" />
            <feGaussianBlur in="SourceGraphic" stdDeviation={5} result="b2" />
            <feMerge><feMergeNode in="b1" /><feMergeNode in="b2" /><feMergeNode in="SourceGraphic" /></feMerge>
          </filter>
        </defs>
        <rect x={0} y={0} width={1080} height={1920} fill={`url(#${id}g)`} />
        <circle cx={cx} cy={cy} r={rr} fill="none" stroke={C.dot} strokeWidth={4} filter={`url(#${id}f)`} />
        <circle cx={cx + rr * Math.cos(-0.7)} cy={cy + rr * Math.sin(-0.7)} r={11} fill={C.dot} />
        {p.label ? (
          <text x={cx} y={cy + rr + 74} textAnchor="middle" fill={C.ivory} fontFamily={F.poppins} fontWeight={600} fontSize={34} letterSpacing={34 * 0.14}>
            {String(p.label).toUpperCase()}
          </text>
        ) : null}
      </svg>
    </AbsoluteFill>
  );
};
