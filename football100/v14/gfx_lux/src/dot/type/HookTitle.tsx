// TYPE lane: hook_title = the frame-1 claim. Poppins ExtraBold, closes with the red full stop, optional status pill
// (CONFIRMED/OFFICIAL green, REPORTED amber, RUMOUR/MARKET red-dot outline) and a "source - date" sub.
// A hook that starts at t~0 is FULLY COMPOSED at frame 0 (pre-roll), because frame 1 is the Shorts thumbnail / loop frame.
import React from 'react';
import {C, F, STATUS_COLOR, ZONES} from '../tokens';
import {clamp01, cubicIn, cubicOut} from '../anim';
import type {ItemOf, ItemProps} from '../types';
import {HeroBlock, Scrim, blockGeom, type BlockSpec} from './HeroBlock';
import {avoidFace, layoutHero, strWidth} from './layout';

type Extra = {status?: string; sub?: string; source?: string; date?: string; scrim?: number};
const PRE_ROLL = 1.2;

export const Pill: React.FC<{status: string; x: number; y: number; op?: number}> = ({status, x, y, op = 1}) => {
  const col = STATUS_COLOR[status] ?? C.muteDark;
  const fs = 22;
  const ls = fs * 0.14;
  const tw = strWidth(status, fs, ls, 600);
  const h = 44;
  const w = tw + 2 * 20 + 10 + 12;
  return (
    <g style={{opacity: op}}>
      <rect x={x + 1} y={y + 1} width={w - 2} height={h - 2} rx={(h - 2) / 2} fill="none" stroke={col} strokeWidth={2} />
      <circle cx={x + 20 + 5} cy={y + h / 2} r={5} fill={col} />
      <text x={x + 20 + 10 + 12 - 2} y={y + h / 2 + fs * 0.35} fill={col} fontFamily={F.poppins} fontWeight={600} fontSize={fs} letterSpacing={ls}>
        {status}
      </text>
    </g>
  );
};
export const pillWidth = (status: string) => strWidth(status, 22, 22 * 0.14, 600) + 2 * 20 + 10 + 12;

export const HookTitle: React.FC<ItemProps<ItemOf<'hook_title'>>> = ({item, frame, fps}) => {
  const p = item.props as ItemOf<'hook_title'>['props'] & Extra;
  const rankMode = !!p.hero; // three-rank frame 1: kicker (small) + HERO (200 px) + sub, as in the references
  const lines = (p.lines && p.lines.length ? p.lines : (p.text ?? p.hero ?? '').split('\n')).map((s) => s.trim()).filter(Boolean);
  if (!lines.length) return null;
  const pre = item.t < 0.05 ? PRE_ROLL : 0;
  const tl = frame / fps - item.t + pre;
  const lenS = item.len + pre;
  const joined = lines.join(' ');
  const accentWord = p.hi && p.hi.length ? joined.split(/\s+/)[p.hi[0]] : undefined;
  // a lone long line breaks into two balanced lines
  let use = lines;
  if (lines.length === 1 && joined.split(/\s+/).length >= 4 && strWidth(joined, 84, -84 * 0.02) > 936) {
    const w = joined.split(/\s+/);
    let best = 1;
    let bw = Infinity;
    for (let k = 1; k < w.length; k++) {
      const m = Math.max(strWidth(w.slice(0, k).join(' '), 84, 0), strWidth(w.slice(k).join(' '), 84, 0));
      if (m < bw) {
        bw = m;
        best = k;
      }
    }
    use = [w.slice(0, best).join(' '), w.slice(best).join(' ')];
  }
  const ends = /[?!]$/.test(use[use.length - 1]);
  const layout = rankMode
    ? layoutHero(p.hero!, {maxSize: 220, floor: 120, dot: ends ? 'none' : 'period', accent: accentWord})
    : layoutHero(joined, {lines: use, maxSize: 120, floor: 56, dot: ends ? 'none' : 'period', accent: accentWord});
  const sub = p.sub ?? (p.source ? (p.date ? `${p.source} · ${p.date}` : p.source) : p.date);
  const spec: BlockSpec = {kicker: rankMode ? p.kicker : undefined, sub, rule: !!sub, echoes: 0};
  const g = blockGeom(layout, spec);
  const left = ZONES.marginX;
  const rowH = p.status || (p.kicker && !rankMode) ? 44 + 30 : 0;
  // face-avoid: the whole block (pill row + hero + sub) moves as one when it would cover the subject's face box
  const top0 = avoidFace(p.y ?? ZONES.heroUpper.y0, rowH + g.height, left, Math.max(g.width, 360), p.avoid);
  const top = top0 + rowH;
  const enter = cubicOut(clamp01(tl / 0.3));
  const exit = cubicIn(clamp01((tl - (lenS - 0.2)) / 0.2));
  const a = enter * (1 - exit);
  const pw = p.status ? pillWidth(p.status) : 0;
  return (
    <div style={{position: 'absolute', inset: 0}}>
      <Scrim y0={top0 - 150} y1={top + g.height + 170} a={a} k={typeof p.scrim === 'number' ? p.scrim : undefined} />
      {rowH ? (
        <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', left: 0, top: 0, overflow: 'visible', opacity: a, filter: 'drop-shadow(0px 3px 14px rgba(0,0,0,0.38))'}}>
          {p.status ? <Pill status={p.status} x={left} y={top0} /> : null}
          {p.kicker && !rankMode ? (
            <text x={left + (p.status ? pw + 22 : 0)} y={top0 + 44 / 2 + 34 * 0.35} fill="rgba(244,241,234,0.78)" fontFamily={F.poppins} fontWeight={500} fontSize={30}>
              {p.kicker}
            </text>
          ) : null}
        </svg>
      ) : null}
      <HeroBlock layout={layout} spec={spec} theme="ink" onFootage left={left} top={top} tl={tl} lenS={lenS} />
    </div>
  );
};
