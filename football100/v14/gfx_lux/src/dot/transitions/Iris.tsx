// v15 IRIS / SPOTLIGHT CLOSE: an ink aperture closes on the anchor (circle with a dot-colour rim + a 26 px dot left at the centre),
// TOTAL cover at the cut, then opens around anchor_out. stay:true keeps the frame closed after the cut (iris-out ending: put it so the
// cover reaches the last frame, or before the end card).
// props: {kind:'iris', anchor?: {x,y}|{track}, anchor_out?: {x,y}|{track}, stay?: boolean, rim?: true}    typical len 0.8 s (24 frames)
import React from 'react';
import {C} from '../tokens';
import type {ItemProps, ItemOf} from '../types';
import {H, W, anchorPx, maxCorner, phases} from './tcommon';

export const Iris: React.FC<ItemProps<ItemOf<'transition'>>> = ({item, frame, fps, tracks}) => {
  const p: any = item.props;
  const ph = phases(item, frame, fps);
  const tSec = frame / fps;
  if (ph.covered || (p.stay && frame >= ph.coverFrom)) return <svg width={W} height={H} style={{position: 'absolute', inset: 0}}><rect width={W} height={H} fill={C.ink} /></svg>;
  const before = frame < ph.coverFrom;
  const a = anchorPx(before ? p.anchor : p.anchor_out ?? p.anchor, tSec, tracks);
  const Rmax = maxCorner(a.x, a.y) + 4;
  // close: ease-in (slow start, snaps shut); open: ease-out
  const r = before ? Rmax * (1 - Math.pow(ph.tA, 2.4)) : Rmax * (1 - Math.pow(1 - ph.tC, 2.4));
  const id = `iris${item.t}`.replace('.', '_');
  return (
    <svg width={W} height={H} style={{position: 'absolute', inset: 0}}>
      <defs>
        <mask id={id}><rect width={W} height={H} fill="#fff" /><circle cx={a.x} cy={a.y} r={Math.max(0, r)} fill="#000" /></mask>
      </defs>
      <rect width={W} height={H} fill={C.ink} mask={`url(#${id})`} />
      {p.rim !== false && r > 2 ? <circle cx={a.x} cy={a.y} r={r} fill="none" stroke={C.dot} strokeWidth={Math.min(14, 4 + r * 0.02)} /> : null}
      {r < 60 ? <circle cx={a.x} cy={a.y} r={13} fill={C.dot} /> : null}
    </svg>
  );
};
