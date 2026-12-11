// v14 S3 ODOMETER: chrome mechanical counter (rolling digit drums) + progress rail to a target.
// props: {from:number, to:number, back?:number (roll to `to`, then snap back to this value: "denied"), target?:number=1000,
//         kicker?:string, sub?:string, y?:number=360, roll_s?:number=1.1}
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {C, F} from '../tokens';
import {clamp01, cubicOut, cubicIn, cubicInOut} from '../anim';
import type {ItemProps} from '../types';

const CHROME = '#D9DEE5';
const DW = 168, DH = 236, GAP = 14;

function valueAt(tl: number, p: any): number {
  const roll = p.roll_s ?? 1.1;
  const v1 = cubicInOut(clamp01((tl - 0.25) / roll));
  let v = p.from + (p.to - p.from) * v1;
  if (p.back !== undefined) {
    const tb = 0.25 + roll + 0.55; // hold, then snap back
    const k = cubicOut(clamp01((tl - tb) / 0.32));
    v = v + (p.back - p.to) * k;
  }
  return v;
}

const Drum: React.FC<{pos: number; x: number; y: number; denied: boolean}> = ({pos, x, y, denied}) => {
  // pos: continuous digit value (0..10), rendered as a vertical strip
  const base = Math.floor(pos);
  const frac = pos - base;
  const ds = [base - 1, base, base + 1, base + 2].map((d) => ((d % 10) + 10) % 10);
  return (
    <g>
      <defs>
        <clipPath id={`clip${x}`}><rect x={x} y={y} width={DW} height={DH} rx={18} /></clipPath>
        <linearGradient id={`face${x}`} x1="0" y1={y} x2="0" y2={y + DH} gradientUnits="userSpaceOnUse">
          <stop offset={0} stopColor="#0b0c0e" /><stop offset={0.18} stopColor="#2a2d33" /><stop offset={0.5} stopColor="#3a3e45" />
          <stop offset={0.82} stopColor="#2a2d33" /><stop offset={1} stopColor="#0b0c0e" />
        </linearGradient>
        <linearGradient id={`chrome${x}`} x1="0" y1="0" x2="0" y2="1">
          <stop offset={0} stopColor="#ffffff" /><stop offset={0.45} stopColor={CHROME} /><stop offset={0.55} stopColor="#9aa1ab" /><stop offset={1} stopColor="#eef1f5" />
        </linearGradient>
      </defs>
      <rect x={x} y={y} width={DW} height={DH} rx={18} fill={`url(#face${x})`} stroke={denied ? C.dot : 'rgba(217,222,229,0.55)'} strokeWidth={3} />
      <g clipPath={`url(#clip${x})`}>
        {ds.map((d, i) => (
          <text key={i} x={x + DW / 2} y={y + DH / 2 + 74 + (i - 1 - frac) * DH} textAnchor="middle" fill={`url(#chrome${x})`}
            fontFamily={F.poppins} fontWeight={800} fontSize={210}>{d}</text>
        ))}
        <rect x={x} y={y} width={DW} height={DH * 0.22} fill="rgba(0,0,0,0.45)" />
        <rect x={x} y={y + DH * 0.78} width={DW} height={DH * 0.22} fill="rgba(0,0,0,0.45)" />
      </g>
      <line x1={x + 6} y1={y + DH / 2} x2={x + DW - 6} y2={y + DH / 2} stroke="rgba(0,0,0,0.35)" strokeWidth={2} />
    </g>
  );
};

export const Odometer: React.FC<ItemProps<any>> = ({item, frame, fps}) => {
  const p = item.props || {};
  const tl = frame / fps - item.t;
  const enter = cubicOut(clamp01(tl / 0.3));
  const exit = cubicIn(clamp01((tl - (item.len - 0.25)) / 0.25));
  const a = enter * (1 - exit);
  const v = valueAt(tl, p);
  const target = p.target ?? 1000;
  const nd = Math.max(String(Math.round(Math.max(p.from, p.to, p.back ?? 0))).length, p.min_digits ?? 2);
  const totalW = nd * DW + (nd - 1) * GAP;
  const x0 = (1080 - totalW) / 2;
  const y = p.y ?? 380;
  const drums: React.ReactNode[] = [];
  for (let i = 0; i < nd; i++) {
    const place = Math.pow(10, nd - 1 - i);
    // continuous digit with carry: lower drums spin, higher drums only move during the carry of the last unit
    const q = v / place;
    let pos = Math.floor(q) % 10;
    if (place === 1) pos = ((v % 10) + 10) % 10;
    else {
      const under = v % place; const lastUnit = place - 1;
      pos = (Math.floor(q) % 10) + (under > lastUnit ? under - lastUnit : 0);
    }
    const shown = Math.round(v);
    drums.push(<Drum key={i} pos={pos} x={x0 + i * (DW + GAP)} y={y} denied={p.back !== undefined && tl > 0.25 + (p.roll_s ?? 1.1) + 0.55 && shown === p.back} />);
  }
  const railW = 860, railX = 110, railY = y + DH + 96;
  const fill = clamp01(v / target);
  const minPct = p.rail_from !== undefined ? p.rail_from / target : 0.9;
  const fillVis = clamp01((fill - minPct) / (1 - minPct));
  return (
    <AbsoluteFill style={{opacity: a, transform: `translateY(${(1 - enter) * 18}px)`}}>
      <svg width={1080} height={1920} viewBox="0 0 1080 1920">
        {p.kicker ? <text x={x0} y={y - 34} fill={C.ivory} fontFamily={F.poppins} fontWeight={500} fontSize={36}>{p.kicker}</text> : null}
        <rect x={x0 - 22} y={y - 18} width={totalW + 44} height={DH + 36} rx={28} fill="rgba(7,7,7,0.78)" stroke="rgba(217,222,229,0.35)" strokeWidth={2} />
        {drums}
        <rect x={railX} y={railY} width={railW} height={14} rx={7} fill="rgba(244,241,234,0.18)" />
        <rect x={railX} y={railY} width={railW * fillVis} height={14} rx={7} fill={CHROME} />
        <circle cx={railX + railW * fillVis} cy={railY + 7} r={15} fill={C.dot} />
        <text x={railX} y={railY + 62} fill={C.ivory} fontFamily={F.poppins} fontWeight={600} fontSize={30} letterSpacing={30 * 0.1}>{Math.round(v)}</text>
        <text x={railX + railW} y={railY + 62} textAnchor="end" fill={C.ivory} fontFamily={F.poppins} fontWeight={600} fontSize={30} letterSpacing={30 * 0.1}>{target}</text>
        {p.sub ? <text x={x0} y={railY + 118} fill="rgba(244,241,234,0.75)" fontFamily={F.poppins} fontWeight={500} fontSize={28}>{p.sub}</text> : null}
      </svg>
    </AbsoluteFill>
  );
};
