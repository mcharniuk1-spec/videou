// TYPE lane: frame_furniture = header micro-labels (y~160) + chapter counter "03 / 08 •" (y~1460) all video long.
// Visibility (hidden during quiz ask / think+reveal / end card / window hourglass) is applied by DotOverlay. It is NOT hidden on interludes
// (reference B keeps header + counter on every light and dark scene): the layer is drawn ABOVE the interlude layer and the label colours
// follow `ctx.mix` (footage = ivory 80 % + shadow, ink interlude = mute #8E8E8E, paper interlude = mute #6B6B6B).
// The chapter name sits on the counter line ("03 / 08 • PLAYER", x from 72): the right-bottom corner stays empty (Shorts button column).
import React from 'react';
import {C, F, ZONES} from '../tokens';
import {Dot} from '../Dot';
import {microStyle} from '../common';
import {beatIndex, itemTime} from '../timing';
import {clamp01, cubicInOut} from '../anim';
import {strWidth} from './layout';
import type {ItemOf, ItemProps} from '../types';

const SIZE = 22;
const LH = 30; // line box of a micro label
const pad = (n: number) => String(n).padStart(2, '0');
type Extra = {scrim?: boolean};

const mixRgba = (a: [number, number, number, number], b: [number, number, number, number], k: number) =>
  `rgba(${Math.round(a[0] + (b[0] - a[0]) * k)},${Math.round(a[1] + (b[1] - a[1]) * k)},${Math.round(a[2] + (b[2] - a[2]) * k)},${(a[3] + (b[3] - a[3]) * k).toFixed(3)})`;
const FOOTAGE: [number, number, number, number] = [244, 241, 234, 0.8];
const ON_INK: [number, number, number, number] = [142, 142, 142, 0.9]; // mute #8E8E8E
const ON_PAPER: [number, number, number, number] = [107, 107, 107, 0.92]; // mute #6B6B6B

export const FrameFurniture: React.FC<ItemProps<ItemOf<'frame_furniture'>>> = ({item, frame, fps, ctx}) => {
  const p = item.props as ItemOf<'frame_furniture'>['props'] & Extra;
  // frame 1 is the Shorts thumbnail / loop frame: a furniture item that starts at t~0 is fully visible from frame 0
  const tm = itemTime(item, frame, fps, 0.6, 0.4);
  const vis = item.t < 0.05 ? 1 - tm.exit : tm.a;
  const beats = p.beats ?? 8;
  const t = frame / fps;
  const idx = beatIndex(t, p.beat_times, beats);
  const bt = p.beat_times?.[idx - 1];
  const since = bt === undefined ? 1 : t - bt; // seconds since the current beat started
  const tick = cubicInOut(clamp01(since / 0.2));
  const rolling = idx > 1 && since >= 0 && since < 0.2; // number roll only between two different beats
  const prev = Math.max(1, idx - 1);
  const numW = strWidth('00', SIZE, SIZE * 0.18, 500);
  const ls = '0.18em';
  // legibility over footage: a lighter mute (ivory 80 %) + soft dark shadow instead of #8E8E8E at 70 % (measured unreadable on bright shots)
  const mix = ctx?.mix ?? {ink: 0, paper: 0};
  const panel = Math.max(mix.ink, mix.paper);
  const base = mix.paper > 0 ? mixRgba(FOOTAGE, ON_PAPER, mix.paper) : mixRgba(FOOTAGE, ON_INK, mix.ink);
  // a hero card on screen mutes the header (one text card at a time), never the counter
  const hdim = 1 - 0.45 * (ctx?.heroDim ?? 0);
  const micro = {...microStyle(SIZE, C.ivory, 1), color: base, opacity: 1, textShadow: panel > 0.5 ? 'none' : '0 1px 8px rgba(0,0,0,0.6)'};
  const part = ctx?.part;
  const scrim = p.scrim !== false && part !== 'text';
  const text = part !== 'scrim';
  // right-aligned chapter label (the beat name, as 'PORTFOLIO' in ref B): fades with the counter tick at each beat start
  const names = p.chapter_names;
  const chapter = names && names.length >= idx ? String(names[idx - 1] ?? '').toUpperCase() : '';
  const chapterA = idx > 1 && since >= 0 && since < 0.2 ? cubicInOut(since / 0.2) : 1;
  return (
    <div style={{position: 'absolute', inset: 0, opacity: vis}}>
      {scrim && panel < 0.999 ? (
        <div style={{position: 'absolute', inset: 0, opacity: 1 - panel}}>
          <div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 330, background: 'linear-gradient(to bottom, rgba(7,7,7,0.5) 0%, rgba(7,7,7,0.5) 38%, rgba(7,7,7,0) 100%)'}} />
          <div style={{position: 'absolute', left: 0, top: 1340, width: 1080, height: 580, background: 'linear-gradient(to bottom, rgba(7,7,7,0) 0%, rgba(7,7,7,0.42) 38%, rgba(7,7,7,0.42) 100%)'}} />
        </div>
      ) : null}
      {text ? (
        <>
      <div style={{position: 'absolute', left: ZONES.marginX, top: ZONES.headerY - LH / 2, lineHeight: `${LH}px`, ...micro, opacity: hdim}}>{p.header_left ?? 'ABOUT FOOTBALL'}</div>
      <div style={{position: 'absolute', right: ZONES.marginX, top: ZONES.headerY - LH / 2, lineHeight: `${LH}px`, marginRight: `-${ls}`, ...micro, opacity: hdim}}>{p.header_right ?? ''}</div>
      <div style={{position: 'absolute', left: ZONES.marginX, top: ZONES.footerY - LH / 2, display: 'flex', alignItems: 'center', height: LH}}>
        <span style={{position: 'relative', display: 'inline-block', width: numW, height: LH, overflow: 'hidden', lineHeight: `${LH}px`, ...micro}}>
          {rolling ? (
            <>
              <span style={{position: 'absolute', left: 0, top: -cubicInOut(since / 0.2) * LH}}>{pad(prev)}</span>
              <span style={{position: 'absolute', left: 0, top: (1 - cubicInOut(since / 0.2)) * LH}}>{pad(idx)}</span>
            </>
          ) : (
            <span style={{position: 'absolute', left: 0, top: 0}}>{pad(idx)}</span>
          )}
        </span>
        <span style={{lineHeight: `${LH}px`, marginLeft: 8, ...micro}}>{`/ ${pad(beats)}`}</span>
        <span style={{display: 'inline-flex', marginLeft: 14, transform: `translateX(${(1 - tick) * -10}px)`}}>
          <Dot size={9} />
        </span>
        {chapter ? <span style={{lineHeight: `${LH}px`, marginLeft: 16, ...micro, opacity: chapterA}}>{chapter}</span> : null}
      </div>
        </>
      ) : null}
    </div>
  );
};
