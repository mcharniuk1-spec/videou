// TYPE lane: the shared three-rank text block (kicker / HERO / sub + 2 px rule + ghost echoes + the red dot).
// Rendered as ONE svg so baselines are exact and per-glyph motion is cheap. Pure function of the local time `tl`.
import React from 'react';
import {C, F} from '../tokens';
import {clamp01, cubicIn, cubicInOut, cubicOut, countUp, dropBounce, expoOut} from '../anim';
import {fmtLike, HERO_WEIGHT, LS_EM, rawWidth, strWidth, type HeroLayout} from './layout';
import type {Theme} from '../types';

export const KICKER_SIZE = 34;
export const SUB_SIZE = 30;
export const RULE_W = 90;
export const EXIT_S = 0.2;
export const RISE_PX = 24;
export const RISE_S = 0.22;
export const ENTRANCE_MAX_S = 0.45; // letters + dot are in place within this budget (stagger shrinks for long words)
export const COUNT_S = 0.75; // count-up of a numeric hero (kept short: the settled number must be readable >= 2 s)
export const DROP_S = 0.22; // the red dot / ball falls in 0.22 s (touches at 0.14 s) and is settled by ~t+0.45 for words

/** `lead`: seconds the KICKER starts before the hero (the hero/dot/rule/sub clock is tl - lead): fills dead air without showing the hero early. */
export type BlockSpec = {kicker?: string; sub?: string; rule: boolean; echoes: number; lead?: number};

export type BlockGeom = {
  kickerBase: number;
  capTop: number;
  baselines: number[];
  ruleY: number; // rule / sub position once the echoes are gone (directly under the hero)
  subBase: number;
  ruleYLow: number; // rule / sub position WHILE the echoes are up (below the last echo): the sub never sits between the word and its echoes
  subBaseLow: number;
  echoBases: number[];
  height: number;
  width: number;
};

/** Vertical geometry of a block relative to its top edge (0 = top of the kicker, or cap top of the hero without kicker). */
export function blockGeom(L: HeroLayout, s: BlockSpec): BlockGeom {
  let y = 0;
  let kickerBase = 0;
  if (s.kicker) {
    kickerBase = y + KICKER_SIZE * 0.74;
    y += 44 + 22;
  }
  const capTop = y;
  const base0 = capTop + L.cap * L.size;
  const baselines = L.lines.map((_, i) => base0 + i * L.lineStep);
  const lastBase = baselines[baselines.length - 1];
  const ruleY = lastBase + Math.min(44, Math.max(30, 0.19 * L.size));
  const subBase = ruleY + 14 + SUB_SIZE * 0.78;
  let bottom = lastBase + 14;
  if (s.sub) bottom = subBase + 10;
  else if (s.rule) bottom = ruleY + 2;
  // ghost echoes sit DIRECTLY under the hero (as in ref B_10); the rule + sub sit below the last echo while they are up and slide up
  // under the hero once the echoes have faded (HeroBlock, subSlide)
  const echoBases: number[] = [];
  const echoTop0 = lastBase + 0.2 * L.size;
  for (let k = 0; k < s.echoes; k++) echoBases.push(echoTop0 + k * (L.cap + 0.14) * L.size + L.cap * L.size);
  const lastEcho = echoBases.length ? echoBases[echoBases.length - 1] : lastBase;
  const ruleYLow = s.echoes > 0 ? lastEcho + 34 : ruleY;
  const subBaseLow = ruleYLow + 14 + SUB_SIZE * 0.78;
  let height = bottom;
  if (s.echoes > 0) height = s.sub ? subBaseLow + 10 : s.rule ? ruleYLow + 2 : lastEcho;
  let width = L.w;
  if (s.kicker) width = Math.max(width, strWidth(s.kicker, KICKER_SIZE, 0, 500));
  if (s.sub) width = Math.max(width, strWidth(s.sub, SUB_SIZE, 0, 500));
  return {kickerBase, capTop, baselines, ruleY, subBase, ruleYLow, subBaseLow, echoBases, height, width};
}

export const ECHO_IN_S = 0.3; // each echo eases in over 0.3 s
export const ECHO_HOLD_S = 0.2;
export const ECHO_FADE_S = 0.3; // ... holds 0.2 s and is gone 0.8 s after it started (+0.09 s per echo)
export const SLIDE_S = 0.4; // the sub block slides up under the hero when the echoes are gone
export type HeroTimes = {d0: number; stg: number; tDot: number; countStart: number; countEnd: number; tEcho: number; tRule: number; tSub: number; tSlide: number};
export function heroTimes(L: HeroLayout): HeroTimes {
  const d0 = 0.06;
  const n = Math.max(1, L.nOrd);
  // 45 ms stagger, compressed so that d0 + (n-1)*stg + rise <= 0.45 s for long words
  const stg = n > 1 ? Math.min(0.045, (ENTRANCE_MAX_S - d0 - RISE_S) / (n - 1)) : 0;
  const lettersEnd = d0 + (n - 1) * stg + RISE_S;
  const countStart = 0.1;
  const countEnd = countStart + COUNT_S;
  // dot arrives last but lands inside the 0.45 s entrance: drop of DROP_S ends at lettersEnd (+0.02)
  const tDot = L.count ? countEnd - 0.15 : Math.max(0.12, lettersEnd - DROP_S + 0.02);
  const tEcho = L.count ? countEnd : Math.max(0.3, lettersEnd - 0.05);
  const tSub = Math.min(0.4, lettersEnd * 0.9);
  return {d0, stg, tDot, countStart, countEnd, tEcho, tRule: Math.min(0.3, lettersEnd * 0.7), tSub, tSlide: tEcho + ECHO_IN_S + ECHO_HOLD_S + 0.12};
}

export type Pal = {fg: string; mute: string; rule: string; echo2: string};
export function palette(theme: Theme, onFootage: boolean): Pal {
  if (theme === 'paper') return {fg: C.ink, mute: C.muteLight, rule: C.dot, echo2: 'rgba(7,7,7,0.5)'};
  return {fg: C.ivory, mute: onFootage ? C.ivory : C.muteDark, rule: C.dot, echo2: 'rgba(244,241,234,0.5)'};
}

export type HeroBlockProps = {
  layout: HeroLayout;
  spec: BlockSpec;
  theme: Theme;
  onFootage: boolean;
  left: number;
  top: number;
  tl: number; // local seconds since the content started
  lenS: number; // local second at which the exit has completed
  exitS?: number;
  count?: boolean;
};

export const HeroBlock: React.FC<HeroBlockProps> = ({layout: L, spec, theme, onFootage, left, top, tl: tl0, lenS, exitS = EXIT_S}) => {
  const lead = spec.lead ?? 0;
  const tl = tl0 - lead; // hero / dot / rule / sub clock; the kicker runs on tl0
  const g = blockGeom(L, spec);
  const T = heroTimes(L);
  const pal = palette(theme, onFootage);
  const exit = cubicIn(clamp01((tl0 - (lenS - exitS)) / exitS));
  const alpha = 1 - exit;
  const lift = -12 * exit;
  const size = L.size;
  const font = {fontFamily: F.poppins, fontWeight: HERO_WEIGHT, fontSize: size} as const;

  // count-up string
  let counted: string | null = null;
  if (L.count) {
    const pc = clamp01((tl - T.countStart) / COUNT_S);
    counted = fmtLike(countUp(L.count.from, L.count.to, pc), L.count);
  }
  const tokenLen = L.count ? L.count.token.length : 0;

  const els: React.ReactNode[] = [];

  // kicker
  if (spec.kicker) {
    const kp = cubicOut(clamp01(tl0 / 0.3));
    els.push(
      <text key="k" x={0} y={g.kickerBase + (1 - kp) * 14} fill={pal.mute} style={{opacity: kp}} fontFamily={F.poppins} fontWeight={500} fontSize={KICKER_SIZE}>
        {spec.kicker}
      </text>,
    );
  }

  // hero glyphs
  const dDot = size * 0.2;
  L.lines.forEach((line, li) => {
    const base = g.baselines[li];
    line.glyphs.forEach((gl) => {
      const s = T.d0 + gl.ord * T.stg;
      const p = clamp01((tl - s) / RISE_S);
      if (tl < s) return;
      const rise = (1 - expoOut(p)) * RISE_PX;
      const op = cubicOut(clamp01((tl - s) / 0.16));
      let ch = gl.ch;
      let show = true;
      let gx = gl.x;
      if (counted !== null && gl.slot >= 0) {
        // counting: the counted string (natural kerned spacing) is right-anchored at the number's final right edge
        const off = tokenLen - counted.length;
        const idx = gl.slot - off;
        if (idx < 0) show = false;
        else {
          ch = counted[idx] ?? ch;
          const lsx = LS_EM * size;
          gx = L.count!.right - strWidth(counted, size, lsx) + (rawWidth(counted.slice(0, idx + 1), size) - rawWidth(counted[idx], size)) + lsx * idx;
        }
      }
      const fill = gl.role === 'accent' ? C.dot : pal.fg;
      if (gl.role === 'ball') {
        const dropP = clamp01((tl - T.tDot) / DROP_S);
        const isLower = /[a-z]/.test(gl.ch);
        const d = (isLower ? L.xh : L.cap) * size * 1.02;
        const cx = gx + (gl.adv - LS_EM * size) / 2;
        const fall = 0.5 * size + 30;
        // while counting, the real digit stays until the ball lands
        if (counted !== null && show && tl < T.tDot + 0.1) {
          els.push(
            <text key={`g${li}_${gl.ci}`} x={gx} y={base + rise} fill={fill} {...font} style={{opacity: op * (1 - clamp01((tl - T.tDot) / 0.1))}}>
              {ch}
            </text>,
          );
        }
        if (tl >= T.tDot) {
          els.push(<circle key={`b${li}_${gl.ci}`} cx={cx} cy={base - d / 2 - (1 - dropBounce(dropP)) * fall} r={d / 2} fill={C.dot} shapeRendering="geometricPrecision" />);
        }
        return;
      }
      if (!show) return;
      if (gl.role === 'idot') {
        els.push(
          <text key={`g${li}_${gl.ci}`} x={gx} y={base + rise} fill={fill} {...font} style={{opacity: op}}>
            {'ı'}
          </text>,
        );
        if (tl >= T.tDot) {
          const dropP = clamp01((tl - T.tDot) / DROP_S);
          const d = 0.19 * size;
          const cx = gx + (gl.adv - LS_EM * size) / 2;
          const cy = base - (L.xh + 0.05) * size - d / 2;
          els.push(<circle key={`i${li}_${gl.ci}`} cx={cx} cy={cy - (1 - dropBounce(dropP)) * (0.4 * size + 20)} r={d / 2} fill={C.dot} shapeRendering="geometricPrecision" />);
        }
        return;
      }
      els.push(
        <text key={`g${li}_${gl.ci}`} x={gx} y={base + rise} fill={fill} {...font} style={{opacity: op}}>
          {ch}
        </text>,
      );
    });
  });

  // the red full stop
  if (L.dotMode === 'period' && tl >= T.tDot) {
    const last = g.baselines[g.baselines.length - 1];
    const dropP = clamp01((tl - T.tDot) / DROP_S);
    const fall = 0.45 * size + 30;
    els.push(<circle key="period" cx={L.periodX} cy={last - dDot / 2 - (1 - dropBounce(dropP)) * fall} r={dDot / 2} fill={C.dot} shapeRendering="geometricPrecision" />);
  }

  // rule + sub (below the last echo while the echoes are up, then slide up under the hero)
  const slide = spec.echoes > 0 ? cubicInOut(clamp01((tl - T.tSlide) / SLIDE_S)) : 1;
  const ruleYc = spec.echoes > 0 ? g.ruleYLow + (g.ruleY - g.ruleYLow) * slide : g.ruleY;
  const subBaseC = spec.echoes > 0 ? g.subBaseLow + (g.subBase - g.subBaseLow) * slide : g.subBase;
  if (spec.rule) {
    const rp = expoOut(clamp01((tl - T.tRule) / 0.3));
    if (rp > 0) els.push(<rect key="rule" x={0} y={ruleYc} width={RULE_W * rp} height={2} fill={pal.rule} />);
  }
  if (spec.sub) {
    const sp = cubicOut(clamp01((tl - T.tSub) / 0.3));
    if (sp > 0)
      els.push(
        <text key="sub" x={0} y={subBaseC + (1 - sp) * 10} fill={pal.mute} style={{opacity: sp}} fontFamily={F.poppins} fontWeight={500} fontSize={SUB_SIZE}>
          {spec.sub}
        </text>,
      );
  }

  // ghost echoes of the LAST line (outlined, fading downwards)
  if (spec.echoes > 0) {
    const lastLine = L.lines[L.lines.length - 1];
    const fromBase = g.baselines[g.baselines.length - 1];
    for (let k = 0; k < spec.echoes; k++) {
      const s = T.tEcho + k * 0.09;
      const pe = clamp01((tl - s) / ECHO_IN_S);
      const fade = clamp01((tl - (s + ECHO_IN_S + ECHO_HOLD_S)) / ECHO_FADE_S);
      if (pe <= 0 || fade >= 1) continue;
      // echoes start 34 px above their final position (transparent, at the hero baseline) and settle DIRECTLY under the hero; the sub sits below them
      const y = g.echoBases[k] - (1 - expoOut(pe)) * 34;
      const target = k === 0 ? 0.85 : 0.4;
      const stroke = k === 0 ? C.dot : pal.echo2;
      els.push(
        <g key={`e${k}`} style={{opacity: target * cubicOut(pe) * (1 - cubicInOut(fade))}}>
          {lastLine.glyphs.map((gl) => {
            let ch = gl.ch;
            if (counted !== null && gl.slot >= 0) ch = L.count!.token[gl.slot] ?? ch; // echoes show the final value
            if (gl.role === 'idot') ch = 'ı';
            return (
              <text key={gl.ci} x={gl.x} y={y} fill="none" stroke={stroke} strokeWidth={3} strokeLinejoin="round" {...font}>
                {ch}
              </text>
            );
          })}
        </g>,
      );
    }
  }

  return (
    <svg
      width={1080}
      height={1920}
      viewBox="0 0 1080 1920"
      style={{position: 'absolute', left: 0, top: 0, overflow: 'visible', opacity: alpha, filter: onFootage ? 'drop-shadow(0px 2px 10px rgba(0,0,0,0.55))' : undefined}}
    >
      <g transform={`translate(${left} ${top + lift})`}>{els}</g>
    </svg>
  );
};

/** soft vertical scrim (0 -> a -> a -> 0) behind a block over footage */
export const SCRIM_INK = 0.62; // 0-45 % in DOT_STYLE section 5; raised to 58 %, then 62 % (+ full-ivory sub) after the REPORTED contrast measurement (sub on a bright sky: p90 4.46, worst 3.98 at 58 % / 0.92 ivory)
export const Scrim: React.FC<{y0: number; y1: number; a: number; theme?: Theme; k?: number}> = ({y0, y1, a, theme = 'ink', k: kIn}) => {
  const col = theme === 'paper' ? '237,237,237' : '7,7,7';
  const k = kIn ?? (theme === 'paper' ? 0.82 : SCRIM_INK);
  if (a <= 0.002) return null;
  const al = (k * a).toFixed(3);
  return (
    <div
      style={{
        position: 'absolute',
        left: 0,
        top: y0,
        width: 1080,
        height: y1 - y0,
        background: `linear-gradient(to bottom, rgba(${col},0) 0%, rgba(${col},${al}) 30%, rgba(${col},${al}) 70%, rgba(${col},0) 100%)`,
      }}
    />
  );
};
