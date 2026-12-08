// TYPE lane: source_card = small dark panel with source + date (+ the quoted text). Ink 86 %, radius 24, no logos
// (initials avatar), a 2 px dot rule draws down the left edge. Default y=330, x=72 .. 1008, bottom kept above y 1140.
import React from 'react';
import {C, F} from '../tokens';
import {clamp01, cubicIn, cubicOut, expoOut} from '../anim';
import {itemTime} from '../timing';
import type {ItemOf, ItemProps} from '../types';
import {wrapText} from './layout';

const PAD = 36;
const W = 876; // x 72..948: never reaches the right free zone (x>960, y>1000)
const TXT = 36;
const initials = (s: string) =>
  s
    .replace(/^@/, '')
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((w) => w[0].toUpperCase())
    .join('');

export const SourceCard: React.FC<ItemProps<ItemOf<'source_card'>>> = ({item, frame, fps}) => {
  const p = item.props;
  const tm = itemTime(item, frame, fps, 0.45, 0.25);
  const t = tm.t;
  const y = p.y ?? 330;
  const innerW = W - 2 * PAD - 8;
  const lines = wrapText(`“${p.text.trim()}”`, TXT, innerW, 500, 4);
  const LINE = 50;
  const headH = 28;
  const authorH = 64;
  const gap1 = 26;
  const gap2 = 26;
  const h = PAD + headH + gap1 + authorH + gap2 + lines.length * LINE + (p.date ? 14 + 0 : 0) + PAD - 6;
  const reveal = expoOut(clamp01(t / 0.45));
  const exit = cubicIn(clamp01((t - (item.len - 0.25)) / 0.25));
  const fade = (d: number) => cubicOut(clamp01((t - d) / 0.3));
  const label = (p.label ?? 'Source').toUpperCase();
  const ls = 22 * 0.18;
  return (
    <div style={{position: 'absolute', left: 72, top: y, width: W, height: h, opacity: 1 - exit, transform: `translateY(${-10 * exit}px)`}}>
      <div style={{position: 'absolute', inset: 0, clipPath: `inset(0 ${(1 - reveal) * 100}% 0 0 round 24px)`}}>
        <div style={{position: 'absolute', inset: 0, background: C.inkPanel, borderRadius: 24}} />
        <div style={{position: 'absolute', left: 0, top: 0, width: 2, height: h * expoOut(clamp01((t - 0.1) / 0.4)), background: C.dot}} />
      </div>
      <div style={{position: 'absolute', left: PAD + 8, top: PAD, right: PAD, height: headH, display: 'flex', alignItems: 'center', justifyContent: 'space-between', opacity: fade(0.15)}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 12}}>
          <span style={{width: 10, height: 10, borderRadius: 5, background: C.dot}} />
          <span style={{fontFamily: F.poppins, fontWeight: 500, fontSize: 22, letterSpacing: ls, color: C.muteDark}}>{label}</span>
        </div>
        {p.date ? <span style={{fontFamily: F.poppins, fontWeight: 500, fontSize: 22, letterSpacing: ls, color: C.muteDark, marginRight: -ls}}>{p.date.toUpperCase()}</span> : null}
      </div>
      <div style={{position: 'absolute', left: PAD + 8, top: PAD + headH + gap1, height: authorH, display: 'flex', alignItems: 'center', gap: 18, opacity: fade(0.22)}}>
        <div style={{width: 56, height: 56, borderRadius: 28, border: `2px solid ${C.ivory40}`, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: F.poppins, fontWeight: 600, fontSize: 24, color: C.ivory}}>
          {initials(p.author)}
        </div>
        <div style={{display: 'flex', flexDirection: 'column', justifyContent: 'center'}}>
          <span style={{fontFamily: F.poppins, fontWeight: 600, fontSize: 30, lineHeight: '36px', color: C.ivory}}>{p.author}</span>
          {p.handle ? <span style={{fontFamily: F.poppins, fontWeight: 500, fontSize: 22, lineHeight: '26px', color: C.muteDark}}>{p.handle}</span> : null}
        </div>
      </div>
      <div style={{position: 'absolute', left: PAD + 8, top: PAD + headH + gap1 + authorH + gap2, width: innerW, opacity: fade(0.3), transform: `translateY(${(1 - fade(0.3)) * 10}px)`}}>
        {lines.map((l, i) => (
          <div key={i} style={{fontFamily: F.poppins, fontWeight: 500, fontSize: TXT, lineHeight: `${LINE}px`, color: C.ivory, whiteSpace: 'nowrap'}}>
            {l}
          </div>
        ))}
      </div>
    </div>
  );
};
