// dot_wipe: a 26 px dot pops at the anchor, grows (ease-in-expo) into a GIANT SOLID #FF5620 CIRCLE (fill:"dot", default, ref B_16s0 /
// B_24s0) that covers the frame, TOTAL cover for the contract frames, then the disc shrinks around anchor_out back to a 26 px dot that
// stays (hand-over to the marker). fill:"theme" = the older ink/paper disc with a dot-colour ring.
import React from 'react';
import {C} from '../tokens';
import {expoOut} from '../anim';
import type {ItemProps, ItemOf} from '../types';
import {H, W, anchorPx, clamp01, expoInK, maxCorner, phases, themeFill} from './tcommon';

const DOT_R = 13; // 26 px dot
const RING = 26; // red ring thickness at the circle edge
const POP_F = 3; // frames of the pop

export const DotWipe: React.FC<ItemProps<ItemOf<'transition'>>> = ({item, frame, fps, tracks}) => {
  const p = item.props;
  const ph = phases(item, frame, fps);
  const solid = p.fill !== 'theme'; // default: the red dot is the protagonist, it grows into the circle
  const fill = solid ? C.dot : themeFill(p);
  const tSec = frame / fps;

  if (ph.covered) {
    return (
      <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
        <rect width={W} height={H} fill={fill} />
      </svg>
    );
  }

  let cx: number;
  let cy: number;
  let R: number;
  if (frame < ph.coverFrom) {
    // phase A: pop, then grow
    const a = anchorPx(p.anchor, tSec, tracks);
    cx = a.x;
    cy = a.y;
    const rMax = maxCorner(cx, cy) + RING + 2;
    const popF = Math.max(1, Math.min(POP_F, Math.floor((ph.coverFrom - ph.startF) / 3)));
    const fl = frame - ph.startF;
    if (fl < popF) {
      R = DOT_R * expoOut(clamp01((fl + 1) / popF)); // first frame already visible (1/popF of the pop)
    } else {
      const g = clamp01((frame - (ph.startF + popF)) / Math.max(1, ph.coverFrom - (ph.startF + popF)));
      R = DOT_R + (rMax - DOT_R) * expoInK(g);
    }
  } else {
    // phase C: disc around anchor_out shrinks to the 26 px dot, then the dot stays
    const ao = anchorPx(p.anchor_out ?? p.anchor, tSec, tracks);
    cx = ao.x;
    cy = ao.y;
    const rMax = maxCorner(cx, cy) + RING + 2;
    const remain = Math.max(1, ph.lastF - ph.coverTo);
    const stayWanted = Math.round((((p as any).stay as number | undefined) ?? 0.3) * fps);
    const stayF = Math.max(0, Math.min(stayWanted, Math.floor(remain * 0.45)));
    const shrinkF = Math.max(1, remain - stayF);
    const g = clamp01((frame - ph.coverTo) / shrinkF); // 0 -> 1
    R = DOT_R + (rMax - DOT_R) * Math.pow(1 - g, 2.4); // iris closes toward the marker: edge visible for ~4 frames
    if (g >= 1) R = DOT_R;
  }

  const rIn = Math.max(0, R - RING);
  return (
    <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}} shapeRendering="geometricPrecision">
      <circle cx={cx} cy={cy} r={R} fill={C.dot} />
      {!solid && rIn > 0.5 ? <circle cx={cx} cy={cy} r={rIn} fill={fill} /> : null}
    </svg>
  );
};

