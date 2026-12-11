// streak (references B_09s0 rgb glitch, B_27s0 IDEA smear): thin horizontal rules sweep across with a motion-blur tail (stretched
// gradients, no CSS blur), a short label (props.label) smears sideways with an RGB split (3 offset copies red/ivory, cyan only with
// props.fringe) for ~7 frames, a red rule lights up under it. COVER (default covers_cut:true, DOT_STYLE section 4: the cut happens under
// full coverage): 10 FULL-WIDTH horizontal ink bands sweep in from alternating sides, each with a long soft motion-blur leading edge
// (420 px gradient, no tiles, no hard rectangles), close to TOTAL cover on the contract frames, then leave in the same direction with a
// soft trailing edge. Recommended len 0.9 s (measured on the demo: about 7 closing frames, peak about 16 % of the picture per frame; 19 % by the 50 %-coverage metric). covers_cut:false = the partial
// "label on a hard cut" variant.
import React from 'react';
import {C, F} from '../tokens';
import {cubicIn, cubicInOut, cubicOut, expoOut} from '../anim';
import {fitSize} from '../../measure';
import type {ItemOf, ItemProps} from '../types';
import {CX, H, W, clamp01, lerp, phases, rnd, sstep, themeFill, themeInk} from './tcommon';

const CYAN = '#2BD4FF'; // RGB-split fringe, OPT-IN only (props.fringe:true): not a palette colour
const N_RULES = 10;
const N_BANDS = 10;
const BAND_EDGE = 420; // px of soft motion-blur edge

export const Streak: React.FC<ItemProps<ItemOf<'transition'>>> = ({item, frame, fps}) => {
  const p: any = item.props;
  const ph = phases(item, frame, fps);
  const total = p.covers_cut !== false;
  // slabs are always ink (a paper block on dark footage is a near-white flash); only the partial variant may use paper
  const fill = total ? C.ink : themeFill(p);
  const ink = total ? C.ivory : themeInk(p);
  const seed = typeof p.seed === 'number' ? p.seed : 1;
  const label: string = typeof p.label === 'string' ? p.label : '';
  const fl = frame - ph.startF; // local frame
  const lenF = Math.max(4, ph.lastF - ph.startF);
  const cutL = ph.cutF - ph.startF; // local cut frame (centre)

  // ---- total cover option: slabs ----
  const forceCover = total && ph.covered; // contract frames: a full ink rect under everything (alpha 255), rules + label still drawn on top

  // soft dim of the footage so the label reads (max 0.45, smooth ramps, no flash)
  const dimIn = sstep(fl / Math.max(2, cutL * 0.8));
  const dimOut = sstep((lenF - fl) / Math.max(2, (lenF - cutL) * 0.8));
  const dim = (total ? 0.3 : 0.45) * Math.min(dimIn, dimOut);

  // ---- rules ----
  const rules: React.ReactNode[] = [];
  for (let i = 0; i < N_RULES; i++) {
    const y = 300 + rnd(seed, i, 11) * 1000;
    const dir = rnd(seed, i, 12) < 0.7 ? 1 : -1;
    const L = 520 + rnd(seed, i, 13) * 520; // streak length (tail)
    const delay = rnd(seed, i, 14) * lenF * 0.28;
    const dur = lenF * (0.5 + rnd(seed, i, 15) * 0.22);
    const u = clamp01((fl - delay) / dur);
    if (u <= 0 || u >= 1) continue;
    const e = cubicInOut(u);
    const head = dir > 0 ? lerp(-60, W + L * 0.6, e) : lerp(W + 60, -L * 0.6, e);
    const x0 = dir > 0 ? head - L : head;
    const act = i === 0; // the "red rule lights up": rule 0 is the dot colour, 2 px
    const thick = act ? 2 : 1.5;
    const col = act ? C.dot : ink;
    const op = act ? 0.95 : 0.6;
    const gid = `sk${i}`;
    // gradient: transparent tail -> full at the head
    rules.push(
      <g key={i}>
        <defs>
          <linearGradient id={gid} x1={dir > 0 ? 0 : 1} y1="0" x2={dir > 0 ? 1 : 0} y2="0">
            <stop offset="0" stopColor={col} stopOpacity={0} />
            <stop offset="0.8" stopColor={col} stopOpacity={op * 0.55} />
            <stop offset="0.97" stopColor={col} stopOpacity={op} />
            <stop offset="1" stopColor={col} stopOpacity={op} />
          </linearGradient>
        </defs>
        <rect x={x0} y={y - thick / 2} width={L} height={thick} fill={`url(#${gid})`} />
        {/* tight duplicate = the sharp core of the head */}
        <rect x={dir > 0 ? head - L * 0.12 : head} y={y - thick / 2} width={L * 0.12} height={thick} fill={col} opacity={op} />
      </g>,
    );
  }

  // ---- label smear + RGB split ----
  let labelEl: React.ReactNode = null;
  let redRule: React.ReactNode = null;
  if (label) {
    const size = fitSize(label, F.poppins, 800, 230, 900, 0);
    const y = 880;
    const inF = 7;
    const outF = 7;
    const holdHalf = 2;
    const tIn = clamp01((fl - (cutL - inF - holdHalf)) / inF);
    const tOut = clamp01((fl - (cutL + holdHalf)) / outF);
    const visible = fl >= cutL - inF - holdHalf && fl <= cutL + holdHalf + outF;
    if (visible) {
      const eIn = cubicOut(tIn); // slower than expo: the smear stays readable for ~6 frames
      const eOut = cubicIn(tOut);
      const off = (1 - eIn) * -360 + eOut * 380; // slides in from the left, leaves to the right
      const smear = (1 - eIn) + eOut; // 0 = sharp
      const sx = 1 + smear * 2.2; // stretch
      const split = 3 + 20 * smear; // RGB offset px
      const a = Math.min(sstep(tIn * 1.6), 1 - sstep(tOut * 1.2));
      const cyanOn = p.fringe === true && tOut <= 0 && tIn * inF <= 3 ? 1 : 0; // opt-in: the cyan fringe lives for 3 frames only
      const K = 6; // sideways duplicates (motion blur)
      const layer = (col: string, dx: number, alpha: number, key: string) => {
        const copies: React.ReactNode[] = [];
        for (let k = 0; k < K; k++) {
          const sh = (k / (K - 1) - 0.5) * smear * 120;
          copies.push(
            <text
              key={k}
              x={CX + off + dx + sh}
              y={y}
              textAnchor="middle"
              fontFamily={F.poppins}
              fontWeight={800}
              fontSize={size}
              fill={col}
              opacity={(alpha * a) / Math.sqrt(K) / (0.5 + 0.5 * (1 - smear)) }
              transform={`translate(${CX + off + dx + sh} 0) scale(${sx} 1) translate(${-(CX + off + dx + sh)} 0)`}
            >
              {label}
            </text>,
          );
        }
        return <g key={key}>{copies}</g>;
      };
      labelEl = (
        <g>
          {layer(C.dot, -split, 0.75, 'r')}
          {cyanOn ? layer(CYAN, split, 0.6, 'c') : null}
          {layer(ink, 0, 1, 'i')}
        </g>
      );
      // red rule lights up under the label
      const rd = expoOut(clamp01((fl - (cutL - 6)) / 7)); // draws left -> right
      const ro = cubicOut(clamp01((fl - (cutL + 3)) / 6)); // then erases left -> right
      redRule = <rect x={CX - 280 + 560 * ro} y={y + size * 0.2} width={Math.max(0, 560 * (rd - ro))} height={3} fill={C.dot} />;
    }
  }

  // ---- total cover option: full-width bands with soft motion-blur edges ----
  const slabs: React.ReactNode[] = [];
  const defs: React.ReactNode[] = [];
  if (total && !forceCover) {
    const n = N_BANDS;
    const hh = H / n;
    const inPhase = frame < ph.coverFrom;
    const spanF = Math.max(2, inPhase ? ph.coverFrom - ph.startF : ph.lastF - ph.coverTo + 1);
    const fl2 = inPhase ? frame - ph.startF : frame - ph.coverTo + 1;
    for (let i = 0; i < n; i++) {
      const dir = i % 2 === 0 ? 1 : -1;
      const delay = rnd(seed, i, 31) * spanF * 0.3; // staggered starts, all bands arrive at the cover frames
      const u = clamp01((fl2 - delay) / Math.max(1, spanF - delay));
      const e = sstep(u);
      const y0 = i * hh - 0.5;
      const gid = `sb${i}`;
      const flip = dir < 0 ? `translate(${W} 0) scale(-1 1)` : undefined;
      if (inPhase) {
        const xs = lerp(-BAND_EDGE, W, e); // solid ink [0, xs], soft leading edge [xs, xs + BAND_EDGE]
        if (e <= 0) continue;
        defs.push(
          <linearGradient key={gid} id={gid} gradientUnits="userSpaceOnUse" x1={xs} y1="0" x2={xs + BAND_EDGE} y2="0">
            <stop offset="0" stopColor={C.ink} stopOpacity={1} />
            <stop offset="0.35" stopColor={C.ink} stopOpacity={0.55} />
            <stop offset="1" stopColor={C.ink} stopOpacity={0} />
          </linearGradient>,
        );
        slabs.push(
          <g key={i} transform={flip}>
            {xs > 0 ? <rect x={0} y={y0} width={Math.min(W, xs) + 0.5} height={hh + 1} fill={C.ink} /> : null}
            <rect x={Math.max(0, xs)} y={y0} width={BAND_EDGE + Math.min(0, xs)} height={hh + 1} fill={`url(#${gid})`} />
          </g>,
        );
      } else {
        const xt = lerp(0, W + BAND_EDGE, e); // solid ink [xt, W], soft trailing edge [xt - BAND_EDGE, xt]
        if (e >= 1) continue;
        defs.push(
          <linearGradient key={gid} id={gid} gradientUnits="userSpaceOnUse" x1={xt - BAND_EDGE} y1="0" x2={xt} y2="0">
            <stop offset="0" stopColor={C.ink} stopOpacity={0} />
            <stop offset="0.65" stopColor={C.ink} stopOpacity={0.55} />
            <stop offset="1" stopColor={C.ink} stopOpacity={1} />
          </linearGradient>,
        );
        slabs.push(
          <g key={i} transform={flip}>
            {xt < W ? <rect x={xt - 0.5} y={y0} width={W - xt + 1} height={hh + 1} fill={C.ink} /> : null}
            <rect x={Math.max(-BAND_EDGE, xt - BAND_EDGE)} y={y0} width={Math.min(BAND_EDGE, xt + BAND_EDGE)} height={hh + 1} fill={`url(#${gid})`} />
          </g>,
        );
      }
    }
  }

  return (
    <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}} shapeRendering="geometricPrecision">
      <defs>{defs}</defs>
      <rect width={W} height={H} fill={fill} opacity={forceCover ? 1 : total ? 0 : dim} />
      {slabs}
      {rules}
      {redRule}
      {labelEl}
    </svg>
  );
};
