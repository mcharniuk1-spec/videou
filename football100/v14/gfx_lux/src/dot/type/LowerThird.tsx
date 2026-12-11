// TYPE lane: lower_third = archive tag (ref A_07s5): BIG year (Poppins ExtraBold) + grey project name, drawn in with a thin rule.
// props.name "2019 - AJAX" / "2019 · Ajax" is split into year + project; or give props.year + props.project. Any other name:
// the name is the big line and props.role is the grey line (e.g. "Kylian Mbappe" / "Real Madrid - Forward").
import React from 'react';
import {C, F} from '../tokens';
import {clamp01, cubicIn, cubicOut, expoOut} from '../anim';
import {itemTime} from '../timing';
import type {ItemOf, ItemProps} from '../types';
import {strWidth, metrics} from './layout';
import {RISE_PX, RISE_S} from './HeroBlock';

type Extra = {year?: string; project?: string};
const ARCHIVE = /^\s*(\d{4}(?:\s*[-–/]\s*\d{2,4})?)\s*[·\-–—|:]\s*(.+?)\s*$/;
const BIG_MAX = 880;

export const LowerThird: React.FC<ItemProps<ItemOf<'lower_third'>>> = ({item, frame, fps}) => {
  const p = item.props as ItemOf<'lower_third'>['props'] & Extra;
  const tm = itemTime(item, frame, fps, 0.45, 0.25);
  const t = tm.t;
  let big = p.name;
  let grey = p.role ?? '';
  let archive = false;
  if (p.year) {
    big = String(p.year);
    grey = p.project ?? p.name;
    archive = true;
  } else {
    const m = ARCHIVE.exec(p.name);
    if (m) {
      big = m[1].replace(/\s+/g, '');
      grey = m[2];
      archive = true;
    }
  }
  const y0 = p.y ?? 1000;
  const left = 72;
  const cap = metrics().cap;
  let bigSize = archive ? 76 : 64;
  while (bigSize > 40 && strWidth(big, bigSize, -bigSize * 0.02) > BIG_MAX) bigSize -= 2;
  const ls = -bigSize * 0.02;
  const bigW = strWidth(big, bigSize, ls);
  const GREY = 30;
  const inline = archive && bigW + 28 + strWidth(grey, GREY, 0, 500) <= BIG_MAX;
  const ruleY = y0 + 6;
  const bigBase = ruleY + 26 + cap * bigSize;
  const greyBase = inline ? bigBase : bigBase + 18 + GREY * 0.9;
  const greyX = inline ? left + bigW + 28 : left;
  const roleExtra = archive && p.role && !p.year && !p.project ? p.role : '';
  const extraBase = greyBase + 14 + 24 * 0.9;
  const bottom = (roleExtra ? extraBase : greyBase) + 12;

  const ruleP = expoOut(clamp01(t / 0.45));
  const ruleW = Math.max(bigW + (inline ? 28 + strWidth(grey, GREY, 0, 500) : 0), 240);
  const chars = [...big];
  const n = chars.length;
  const stg = n > 1 ? Math.min(0.045, 0.17 / (n - 1)) : 0;
  const exit = cubicIn(clamp01((t - (item.len - 0.25)) / 0.25));
  const greyP = cubicOut(clamp01((t - 0.3) / 0.3));
  const a = 1 - exit;
  const scrimA = Math.min(1, cubicOut(clamp01(t / 0.4))) * a;
  const bigFont = {fontFamily: F.poppins, fontWeight: 800, fontSize: bigSize} as const;
  // glyph x via prefix widths (keeps kerning)
  const xs = chars.map((_, k) => strWidth(big.slice(0, k + 1), bigSize, 0) - strWidth(chars[k], bigSize, 0) + ls * k);
  return (
    <div style={{position: 'absolute', inset: 0}}>
      <div
        style={{
          position: 'absolute',
          left: 0,
          top: y0 - 40,
          width: 1000,
          height: bottom - y0 + 70,
          opacity: scrimA,
          background: 'linear-gradient(to right, rgba(7,7,7,0.45) 0%, rgba(7,7,7,0.45) 62%, rgba(7,7,7,0) 100%)',
          WebkitMaskImage: 'linear-gradient(to bottom, transparent 0%, #000 22%, #000 78%, transparent 100%)',
          maskImage: 'linear-gradient(to bottom, transparent 0%, #000 22%, #000 78%, transparent 100%)',
        }}
      />
      <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', left: 0, top: 0, overflow: 'visible', opacity: a, transform: `translateY(${-8 * exit}px)`, filter: 'drop-shadow(0px 3px 12px rgba(0,0,0,0.38))'}}>
        <rect x={left} y={ruleY} width={ruleW * ruleP} height={1.5} fill="rgba(244,241,234,0.45)" />
        <rect x={left} y={ruleY} width={Math.min(90, 90 * ruleP)} height={2} fill={C.dot} />
        {chars.map((ch, k) => {
          const s = 0.12 + k * stg;
          const pr = clamp01((t - s) / RISE_S);
          if (t < s || ch === ' ') return null;
          return (
            <text key={k} x={left + xs[k]} y={bigBase + (1 - expoOut(pr)) * (RISE_PX * 0.6)} fill={C.ivory} style={{opacity: cubicOut(clamp01((t - s) / 0.16))}} {...bigFont}>
              {ch}
            </text>
          );
        })}
        {grey ? (
          <text x={greyX} y={greyBase + (1 - greyP) * 10} fill="rgba(244,241,234,0.72)" style={{opacity: greyP}} fontFamily={F.poppins} fontWeight={500} fontSize={GREY}>
            {grey}
          </text>
        ) : null}
        {roleExtra ? (
          <text x={left} y={extraBase + (1 - greyP) * 10} fill="rgba(244,241,234,0.72)" style={{opacity: greyP}} fontFamily={F.poppins} fontWeight={500} fontSize={24}>
            {roleExtra}
          </text>
        ) : null}
      </svg>
    </div>
  );
};
