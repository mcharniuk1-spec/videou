// v15 ZOOM-PUNCH FLASH on a music hit: white flash + dot-colour shock ring + edge darkening pulse. The footage zoom itself
// (scale 1 -> 1+strength, decays over decay_s) is applied by v15/build15.py at the same t, since the overlay cannot scale the base.
// props: {strength?: 0.08 (footage zoom, build15), decay_s?: 0.28, flash?: 0.6 (peak opacity), color?: 'white'|'dot', ring?: true,
//         x?: 540, y?: 900 (ring centre)}    len: 0.3-0.5 s, t = the hit time (snap to a beat)
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {C} from '../tokens';
import {clamp01, expoOut} from '../anim';
import type {ItemProps} from '../types';

export const ZoomPunch: React.FC<ItemProps<any>> = ({item, frame, fps}) => {
  const p = item.props || {};
  const tl = frame / fps - item.t;
  if (tl < 0) return null;
  const fl = (p.flash ?? 0.6) * Math.exp(-tl * 18);
  const col = p.color === 'dot' ? '255,86,32' : '255,255,255';
  const rp = expoOut(clamp01(tl / Math.max(0.2, item.len)));
  const ringA = (1 - rp) * 0.9;
  const R = 60 + rp * 1100;
  const vig = 0.55 * Math.exp(-tl * 7);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 50%, rgba(0,0,0,0) 45%, rgba(0,0,0,${vig.toFixed(3)}) 100%)`}} />
      {fl > 0.01 ? <AbsoluteFill style={{background: `rgba(${col},${fl.toFixed(3)})`}} /> : null}
      {p.ring !== false && ringA > 0.02 ? (
        <svg width={1080} height={1920} style={{position: 'absolute', inset: 0}}>
          <circle cx={p.x ?? 540} cy={p.y ?? 900} r={R} fill="none" stroke={C.dot} strokeWidth={10 + 30 * (1 - rp)} opacity={ringA} />
        </svg>
      ) : null}
    </AbsoluteFill>
  );
};
