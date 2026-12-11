// halftone (references B_24s0, A_25s5): a dot-matrix mask (grid 36 px). Pure theme-colour dots swell radially from the anchor until they
// merge into solid cover at the cut (TOTAL cover on the contract frames), then recede from anchor_out in the new shot.
// Footage is visible through the gaps while the dots are partial. Archive / backstory meaning.
import React from 'react';
import type {ItemOf, ItemProps} from '../types';
import {H, W, anchorPx, maxCorner, phases, sstep, themeFill} from './tcommon';

const BAND = 0.5; // softness of the sweep front (fraction of the normalised distance)
const HT_POW = 1.6;

export const Halftone: React.FC<ItemProps<ItemOf<'transition'>>> = ({item, frame, fps, tracks}) => {
  const p = item.props;
  const ph = phases(item, frame, fps);
  const fill = themeFill(p);
  const grid = typeof p.grid === 'number' && p.grid >= 12 ? p.grid : 36;
  const rMax = grid * 0.75; // > grid*sqrt(2)/2 -> neighbouring dots overlap, no gaps in the solid state
  const tSec = frame / fps;

  if (ph.covered) {
    return (
      <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
        <rect width={W} height={H} fill={fill} />
      </svg>
    );
  }

  const inPhase = frame < ph.coverFrom;
  const a = inPhase ? anchorPx(p.anchor, tSec, tracks) : anchorPx(p.anchor_out ?? p.anchor, tSec, tracks);
  const dMax = maxCorner(a.x, a.y);
  // sweep front position 0 .. 1+BAND; ease so dots start slowly and the field closes fast at the end
  // exponent 1.6 (was 1.25): with the 3-frame total cover the picture is >= 90 % dark for 6 frames (0.2 s, DOT_STYLE section 4) instead of 8
  // (measured by simulating the dot field, see TRANSITIONS.md); the footage stays visible through the dots for ~5 frames
  const u = inPhase ? Math.pow(ph.tA, HT_POW) : 1 - Math.pow(1 - ph.tC, HT_POW);
  const front = u * (1 + BAND);

  const nx = Math.ceil(W / grid) + 1;
  const ny = Math.ceil(H / grid) + 1;
  const dots: React.ReactNode[] = [];
  for (let j = 0; j < ny; j++) {
    const y = j * grid + grid / 2;
    for (let i = 0; i < nx; i++) {
      const x = i * grid + grid / 2;
      const d = Math.hypot(x - a.x, y - a.y) / dMax;
      const k = sstep((front - d) / BAND);
      const r = inPhase ? rMax * k : rMax * (1 - k);
      if (r < 0.35) continue;
      dots.push(<circle key={j * nx + i} cx={x} cy={y} r={r} />);
    }
  }
  return (
    <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}} shapeRendering="geometricPrecision">
      <g fill={fill}>{dots}</g>
    </svg>
  );
};

