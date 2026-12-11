// v15 WHIP: a whip-pan into the next shot. Speed streaks (ivory + dot colour) accelerate across the frame in `dir`, an ink smear
// slab covers the cut (TOTAL cover for the contract frames, timing.coverFrames), then the streaks leave on the other side.
// The FOOTAGE motion blur (directional avgblur ramping up to the cut and down after it) is added by v15/build15.py.
// props: {kind:'whip', dir?: 'left'|'right' (default 'left' = picture moves left), seed?: number, theme?: 'ink'}    typical len 0.5 s (16 frames)
import React from 'react';
import {C} from '../tokens';
import type {ItemProps, ItemOf} from '../types';
import {H, W, clamp01, phases, rnd} from './tcommon';

export const Whip: React.FC<ItemProps<ItemOf<'transition'>>> = ({item, frame, fps}) => {
  const p: any = item.props;
  const ph = phases(item, frame, fps);
  const sgn = p.dir === 'right' ? 1 : -1;
  if (ph.covered) return <svg width={W} height={H} style={{position: 'absolute', inset: 0}}><rect width={W} height={H} fill={C.ink} /></svg>;
  const before = frame < ph.coverFrom;
  const k = before ? Math.pow(ph.tA, 2.2) : 1 - Math.pow(ph.tC, 0.6); // intensity 0..1 peaking at the cut
  const seed = p.seed ?? 7;
  const lines: React.ReactNode[] = [];
  const N = 46;
  for (let i = 0; i < N; i++) {
    const y = rnd(seed, i, 1) * H;
    const len = (0.25 + rnd(seed, i, 2) * 0.9) * W * (0.3 + k);
    const th = 2 + rnd(seed, i, 3) * 10 * (0.4 + k);
    const speed = 0.6 + rnd(seed, i, 4);
    const prog = before ? ph.tA : 1 + ph.tC;
    let x = ((rnd(seed, i, 5) + prog * speed * 1.4) % 1.6) * W - 0.3 * W;
    if (sgn < 0) x = W - x - len;
    const col = i % 7 === 0 ? C.dot : C.ivory;
    lines.push(<rect key={i} x={x} y={y} width={len} height={th} rx={th / 2} fill={col} opacity={clamp01(k * (0.35 + 0.5 * rnd(seed, i, 6)))} />);
  }
  // ink smear slab entering before the cut / leaving after it
  const slabW = W * 1.4;
  const xCover = (W - slabW) / 2;
  const xStart = sgn < 0 ? W : -slabW;
  const xEnd = sgn < 0 ? -slabW : W;
  const sx = before ? xStart + (xCover - xStart) * Math.pow(ph.tA, 3) : xCover + (xEnd - xCover) * Math.pow(ph.tC, 0.5);
  return (
    <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>
      <defs>
        <linearGradient id={`whip${item.t}`} x1="0" y1="0" x2="1" y2="0">
          <stop offset={0} stopColor={C.ink} stopOpacity={sgn < 0 ? 0 : 1} /><stop offset={0.3} stopColor={C.ink} stopOpacity={1} />
          <stop offset={0.7} stopColor={C.ink} stopOpacity={1} /><stop offset={1} stopColor={C.ink} stopOpacity={sgn < 0 ? 1 : 0} />
        </linearGradient>
      </defs>
      <rect x={sx} y={0} width={slabW} height={H} fill={`url(#whip${item.t})`} />
      {lines}
    </svg>
  );
};
