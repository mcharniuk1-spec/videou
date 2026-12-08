// TYPE lane: interlude = full-bleed OPAQUE ink / paper card that replaces the picture (quiz question, key number, end).
// enter "wipe": a 2 px dot rule draws across (0.2 s) then the panel opens from it (0.25 s, opaque from t+0.45);
// enter "cut": opaque from the first frame (follows a `card` transition). Exit: reverse wipe 0.3 s (opaque until t+len-0.3).
// PAPER theme (fix round G5): no clip wipe (dark footage -> paper in 4 frames read as a white flash, luma 55 -> 215). Instead a DOT-GROW:
// a 26 px dot pops at the centre, then the paper disc grows from it (area eased with smoothstep over 0.41 s, >= 12 frames, a 5 px dot-colour
// ring on its edge), opaque from t+0.45; exit = the same disc shrinking back to the dot over PAPER_EXIT_S (0.45 s, opaque until t+len-0.45).
import React from 'react';
import {C, ZONES} from '../tokens';
import {clamp01, cubicInOut, expoOut} from '../anim';
import {INTERLUDE_ENTER_S, INTERLUDE_EXIT_S, PAPER_EXIT_S} from '../timing';
import type {ItemOf, ItemProps} from '../types';
import {HeroBlock, blockGeom, type BlockSpec} from './HeroBlock';
import {layoutHero} from './layout';

const GRAIN =
  "data:image/svg+xml;utf8," +
  encodeURIComponent(
    "<svg xmlns='http://www.w3.org/2000/svg' width='540' height='960'><filter id='n' x='0' y='0' width='100%' height='100%'><feTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='2' seed='11' stitchTiles='stitch'/><feColorMatrix type='saturate' values='0'/></filter><rect width='100%' height='100%' filter='url(#n)'/></svg>",
  );

export const Backdrop: React.FC<{theme: 'ink' | 'paper'}> = ({theme}) =>
  theme === 'paper' ? (
    <>
      <div style={{position: 'absolute', inset: 0, background: `linear-gradient(to bottom, ${C.paperEdge} 0%, ${C.paper} 24%, ${C.paper} 76%, ${C.paperEdge} 100%)`}} />
      <div style={{position: 'absolute', inset: 0, backgroundImage: `url("${GRAIN}")`, backgroundSize: '1080px 1920px', opacity: 0.04, mixBlendMode: 'multiply'}} />
    </>
  ) : (
    <>
      <div style={{position: 'absolute', inset: 0, background: C.ink}} />
      <div
        style={{
          position: 'absolute',
          inset: 0,
          backgroundImage: 'radial-gradient(circle, rgba(244,241,234,0.10) 1.6px, rgba(244,241,234,0) 1.9px)',
          backgroundSize: '36px 36px',
          backgroundPosition: '18px 18px',
        }}
      />
      <div style={{position: 'absolute', inset: 0, backgroundImage: `url("${GRAIN}")`, backgroundSize: '1080px 1920px', opacity: 0.025, mixBlendMode: 'screen'}} />
    </>
  );

type Extra = {count?: boolean | number; echoes?: number};
const sm = (x: number) => {
  const u = clamp01(x);
  return u * u * (3 - 2 * u);
};

export const Interlude: React.FC<ItemProps<ItemOf<'interlude'>>> = ({item, frame, fps}) => {
  const p = item.props as ItemOf<'interlude'>['props'] & Extra;
  const theme = p.theme ?? 'ink';
  const cut = (p.enter ?? 'wipe') === 'cut';
  const t = frame / fps - item.t;
  const len = item.len;

  // panel openness 0..1: enter wipe, exit reverse wipe
  let open: number;
  let ruleW = 1; // fraction of the frame width the rule spans
  let ruleOp = 0;
  if (cut) {
    open = 1;
  } else if (t < 0.2) {
    open = 0;
    ruleW = expoOut(clamp01(t / 0.2));
    ruleOp = 1;
  } else {
    open = expoOut(clamp01((t - 0.2) / (INTERLUDE_ENTER_S - 0.2)));
    ruleOp = 1 - open;
  }
  const te = t - (len - INTERLUDE_EXIT_S);
  if (te > 0) {
    const q = clamp01(te / INTERLUDE_EXIT_S);
    // collapse to the rule in the first 2/3, then the rule retracts
    open = Math.min(open, 1 - cubicInOut(clamp01(q / 0.67)));
    if (q > 0.67) {
      ruleOp = 1;
      ruleW = 1 - cubicInOut((q - 0.67) / 0.33);
    } else ruleOp = Math.max(ruleOp, cubicInOut(q / 0.67));
  }
  const inset = (1 - open) * 50;

  // paper: dot-grow / dot-shrink (area fraction e 0..1)
  const paperGrow = theme === 'paper';
  const R = Math.hypot(540, 960) + 6;
  let e = 1;
  if (paperGrow) {
    const ein = cut ? 1 : sm((t - 0.04) / (INTERLUDE_ENTER_S - 0.04));
    const eout = 1 - sm((t - (len - PAPER_EXIT_S)) / PAPER_EXIT_S);
    e = Math.min(ein, eout);
  }
  const rDisc = R * Math.sqrt(e);
  const dotPop = paperGrow ? Math.min(cut ? 0 : clamp01(t / 0.06), clamp01((len - t - 1 / 30) / 0.06)) : 0;

  const layout = layoutHero(p.hero, {dot: p.dot ?? 'period', accent: p.accent_word, count: p.count});
  const rule = p.rule ?? !!p.sub;
  const spec: BlockSpec = {kicker: p.kicker, sub: p.sub, rule, echoes: p.echoes ?? 0};
  const g = blockGeom(layout, spec);
  const left = 540 - g.width / 2;
  const top = ZONES.heroCenterY - g.height / 2;
  const t0c = cut ? 0.03 : 0.3; // content starts inside the opening panel
  const tc = t - t0c;

  if (paperGrow)
    return (
      <div style={{position: 'absolute', inset: 0}}>
        {e > 0.0005 ? (
          <div style={{position: 'absolute', inset: 0, clipPath: e >= 0.9999 ? undefined : `circle(${rDisc.toFixed(2)}px at 540px 960px)`}}>
            <Backdrop theme={theme} />
            <HeroBlock layout={layout} spec={spec} theme={theme} onFootage={false} left={left} top={top} tl={tc} lenS={len - 0.1 - t0c} exitS={0.2} />
          </div>
        ) : null}
        {e > 0.0005 && e < 0.9999 ? (
          <svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0}}>
            <circle cx={540} cy={960} r={rDisc} fill="none" stroke={C.dot} strokeWidth={5} opacity={Math.min(1, (1 - e) * 4)} />
          </svg>
        ) : null}
        {dotPop > 0 && e < 0.02 ? (
          <svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0}}>
            <circle cx={540} cy={960} r={13 * dotPop} fill={C.dot} />
          </svg>
        ) : null}
      </div>
    );

  return (
    <div style={{position: 'absolute', inset: 0}}>
      {open > 0.001 ? (
        <div style={{position: 'absolute', inset: 0, clipPath: `inset(${inset}% 0% ${inset}% 0%)`}}>
          <Backdrop theme={theme} />
          <HeroBlock layout={layout} spec={spec} theme={theme} onFootage={false} left={left} top={top} tl={tc} lenS={len - 0.1 - t0c} exitS={0.2} />
        </div>
      ) : null}
      {ruleOp > 0.001 ? <div style={{position: 'absolute', left: 0, top: 959, width: 1080 * ruleW, height: 2, background: C.dot, opacity: ruleOp}} /> : null}
    </div>
  );
};
