// card: a thin dot-colour rule draws across the frame, the panel opens from the rule (theme colour, full-bleed) and is TOTALLY opaque
// from coverStart = min(0.25 s, len/2 - hold/2) to coverEnd = max(len - 0.25 s, len/2 + hold/2); then the panel collapses back onto the rule and
// the rule erases (so with len=0.5 the item hands over to an interlude {enter:"cut"} lying UNDER it, same theme colour, seamless).
// The text is NOT drawn here (Interlude lane): the transition layer is on top, so for long len (hold > 0) use len<=0.8 and let the
// interlude carry the card, or accept an empty card.
import React from 'react';
import {C} from '../tokens';
import {cubicInOut, cubicOut, expoOut} from '../anim';
import type {ItemOf, ItemProps} from '../types';
import {CY, H, W, anchorPx, clamp01, phases, themeFill} from './tcommon';
import {coverSeconds} from '../timing';

const FEATHER = 150; // px of soft edge on the opening panel

export const CardTransition: React.FC<ItemProps<ItemOf<'transition'>>> = ({item, frame, fps, tracks}) => {
  const p = item.props;
  const ph = phases(item, frame, fps);
  const fill = themeFill(p);
  const lenF = item.len * fps;
  const holdF = Math.round(coverSeconds(item as any) * fps);
  const coverStart = ph.startF + Math.min(0.25 * fps, lenF / 2 - holdF / 2);
  const coverEnd = ph.startF + Math.max(lenF - 0.25 * fps, lenF / 2 + holdF / 2);
  const y = anchorPx(p.anchor, frame / fps, tracks, {x: 540, y: CY}).y;

  // total cover: contract frames AND the whole hold between coverStart and coverEnd
  if (ph.covered || (frame >= coverStart && frame < coverEnd)) {
    return (
      <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
        <rect width={W} height={H} fill={fill} />
      </svg>
    );
  }

  const preF = Math.max(2, coverStart - ph.startF);
  // the rule draws in the first ~2 frames, the panel then opens over the REMAINING frames (>= 5 at len 0.6) with a feathered edge:
  // a paper panel over dark footage is never a 2-frame white pop (measured 3 % -> 57 % -> 98 % before this change)
  const ruleF = Math.max(2, Math.min(preF * 0.3, 2.5));
  let rule0 = 0; // rule visible x range [rule0, rule1] / 1
  let rule1 = 0;
  let open = 0; // panel half-height fraction 0..1
  if (frame < coverStart) {
    const fl = frame - ph.startF;
    rule1 = expoOut(clamp01((fl + 1) / ruleF));
    open = cubicInOut(clamp01((fl - ruleF + 1) / Math.max(1, preF - ruleF)));
  } else {
    // reverse after the hold: panel collapses onto the rule, rule erases left -> right
    const postF = Math.max(2, ph.lastF - coverEnd + 1);
    const fl = frame - coverEnd;
    const collapse = clamp01(fl / (postF * 0.42));
    open = 1 - cubicInOut(collapse);
    rule1 = 1;
    rule0 = cubicOut(clamp01((fl - postF * 0.42) / (postF * 0.58)));
  }

  const half = (H / 2 + 2) * open; // panel opens from the rule line outwards (vertical)
  const top = y - half;
  const bot = y + half;
  const span = Math.max(1, bot - top);
  const fo = Math.min(0.5, FEATHER / span); // feathered top/bottom edge (fraction of the panel height) while it is opening
  return (
    <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}} shapeRendering="geometricPrecision">
      <defs>
        <linearGradient id="card-feather" gradientUnits="userSpaceOnUse" x1="0" y1={top} x2="0" y2={bot}>
          <stop offset="0" stopColor={fill} stopOpacity={open >= 0.999 ? 1 : 0} />
          <stop offset={fo} stopColor={fill} stopOpacity={1} />
          <stop offset={1 - fo} stopColor={fill} stopOpacity={1} />
          <stop offset="1" stopColor={fill} stopOpacity={open >= 0.999 ? 1 : 0} />
        </linearGradient>
      </defs>
      {open > 0.001 ? <rect x={0} y={Math.max(-2, top)} width={W} height={Math.min(H + 4, bot) - Math.max(-2, top)} fill="url(#card-feather)" /> : null}
      <rect x={W * rule0} y={y - 1} width={Math.max(0, W * (rule1 - rule0))} height={2} fill={C.dot} />
    </svg>
  );
};
