// hourglass (reference B_04s0 / A_01s5). The WINDOW is hourglass-shaped (footage visible through it), the INK is the two side wedges
// (a bow-tie) that close in from left/right at the neck level, then the ceiling/floor close from top/bottom.
//   cover  : window closes to the hourglass, dwells with a red sand stream, then pinches to nothing = TOTAL cover (contract frames),
//            then reopens onto the new shot.
//   window : (quiz think-time, NO cut during the hold) closes to the hourglass, STAYS closed for the hold with the picture dimmed to 22 %
//            in the window (ink 78 %), sand stream + a rounded red mound growing in the lower bulb + a draining funnel in the upper bulb.
//            props.end "cover" (default): frame-exact around trF = round(t_reveal*30): 8-frame pinch, TOTAL ink on frames trF-3..trF (the
//            reveal shot cut sits on trF), ink 50 % on trF+1, gone from trF+2 (the reveal veil shows the settled answer underneath).
//            len = think_s + 0.25 (the item outlives the ink; nothing is drawn after trF+1). props.end "open": old
//            behaviour, the window opens onto the footage again (len = think_s + 0.6).
// Window geometry (contract for the quiz lane): neck (540,960), ceiling y=330, floor y=1590, bulb half-width 420 at ceiling/floor,
// neck half-width 6. The quiz draws numerals / option plates / pendulum ABOVE this layer (QuizTop), so they are not dimmed.
import React from 'react';
import {C} from '../tokens';
import {cubicIn, cubicInOut, cubicOut} from '../anim';
import type {ItemOf, ItemProps} from '../types';
import {HOURGLASS_WINDOW_PAD_S, REVEAL_INK_FADE_F, REVEAL_INK_PRE_F, REVEAL_PINCH_F} from '../timing';
import {CX, CY, H, W, clamp01, lerp, phases, rnd, sstep, themeFill} from './tcommon';

type Glass = {D: number; Wt: number; n: number};
const OPEN: Glass = {D: 1150, Wt: 820, n: 760};
const WINDOW_STATE: Glass = {D: 630, Wt: 420, n: 6};
const COVER_STATE: Glass = {D: 1000, Wt: 375, n: 6};
const SAND_DIM = 0.78; // ink over the footage inside the window (footage at 22 %): the sand is the only colour
const PILE_MAX = 96; // low symmetric dune (was 165, apex under the middle plate = bias towards B); apex y 1494 stays below the plates (bottom 1457)
const FUNNEL_H = 200;

const mix = (a: Glass, b: Glass, t: number): Glass => ({D: lerp(a.D, b.D, t), Wt: lerp(a.Wt, b.Wt, t), n: lerp(a.n, b.n, t)});

const poly = (g: Glass, s = 1) => {
  const pts: [number, number][] = [
    [CX - g.Wt * s, CY - g.D],
    [CX + g.Wt * s, CY - g.D],
    [CX + g.n * s, CY],
    [CX + g.Wt * s, CY + g.D],
    [CX - g.Wt * s, CY + g.D],
    [CX - g.n * s, CY],
  ];
  return pts;
};
const pathOf = (pts: [number, number][]) => 'M' + pts.map((p) => `${p[0].toFixed(2)} ${p[1].toFixed(2)}`).join('L') + 'Z';

/** closed-ness c (0 open .. 1 hourglass) and pinch scale s (1 .. 0) for a cover transition at local progress tA (0..1 toward the cover) */
function coverCurve(u: number): {c: number; s: number} {
  // u: 0 = open ... 1 = total cover
  if (u < 0.42) return {c: cubicOut(u / 0.42), s: 1};
  if (u < 0.72) return {c: 1, s: 1};
  return {c: 1, s: 1 - cubicIn((u - 0.72) / 0.28)};
}

export const Hourglass: React.FC<ItemProps<ItemOf<'transition'>>> = ({item, frame, fps}) => {
  const p = item.props;
  const ph = phases(item, frame, fps);
  const fill = themeFill(p);
  const seed = typeof p.seed === 'number' ? p.seed : 1;
  const windowMode = ph.window;
  const tl = (frame - ph.startF) / fps; // seconds since item start (stream clock)

  if (ph.covered) {
    return (
      <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
        <rect width={W} height={H} fill={fill} />
      </svg>
    );
  }

  // ---- closing state ----
  let c = 0; // 0 open .. 1 hourglass
  let s = 1; // pinch scale (cover only)
  let sandOn = 0; // stream visibility 0..1
  let fillA = 0; // window-mode sand amount 0..1
  let inkAlpha = 1; // window end:'cover': the ink fades out on trF+1 .. trF+2
  const endCover = windowMode && (p as any).end !== 'open';
  if (windowMode) {
    const closeF = Math.max(2, Math.min(Math.round(0.5 * fps), Math.floor((ph.endF - ph.startF) * 0.3)));
    const fl = frame - ph.startF;
    const toEnd = ph.lastF - frame;
    const cIn = cubicInOut(clamp01((fl + 1) / closeF));
    const cOut = endCover ? 1 : cubicInOut(clamp01(toEnd / closeF));
    c = Math.min(cIn, cOut);
    sandOn = sstep((c - 0.7) / 0.3);
    const flowStart = closeF * 0.6;
    if (endCover) {
      // FIX ROUND (G1): frame-exact reveal pinch around trF = round(t_reveal*fps) (DotOverlay injects the quiz's t_reveal as __reveal):
      //   pinch over REVEAL_PINCH_F frames (cubic-in), TOTAL ink on frames trF-3 .. trF (0.133 s, the reveal shot cut sits on trF),
      //   trF+1 ink 50 %, trF+2 gone: the reveal veil underneath already shows the settled answer -> legible at t_reveal + 0.067 s.
      const revT = typeof (p as any).__reveal === 'number' ? (p as any).__reveal : item.t + item.len - HOURGLASS_WINDOW_PAD_S;
      const trF = Math.round(revT * fps);
      const inkFrom = trF - REVEAL_INK_PRE_F;
      const pinchFrom = inkFrom - REVEAL_PINCH_F;
      if (frame >= trF + REVEAL_INK_FADE_F) return null;
      s = 1 - cubicIn(clamp01((frame - pinchFrom) / REVEAL_PINCH_F));
      inkAlpha = frame <= trF ? 1 : clamp01(1 - (frame - trF) / REVEAL_INK_FADE_F);
      sandOn *= sstep(s * 2);
      const flowEnd = pinchFrom - ph.startF;
      fillA = clamp01((fl - flowStart) / Math.max(1, flowEnd - flowStart));
    } else {
      const flowEnd = ph.lastF - ph.startF - closeF;
      fillA = clamp01((fl - flowStart) / Math.max(1, flowEnd - flowStart));
    }
  } else if (frame < ph.coverFrom) {
    const cv = coverCurve(ph.tA);
    c = cv.c;
    s = cv.s;
    sandOn = sstep((c - 0.25) / 0.5) * sstep(s * 2);
  } else {
    const cv = coverCurve(1 - ph.tC); // mirrored
    c = cv.c;
    s = cv.s;
    sandOn = sstep((c - 0.25) / 0.5) * sstep(s * 2);
  }

  const target = windowMode ? WINDOW_STATE : COVER_STATE;
  const g = mix(OPEN, target, c);
  const pts = poly(g, s);
  const ink = `M0 0H${W}V${H}H0Z ` + pathOf(pts);
  const dim = windowMode ? SAND_DIM * sstep(c) * (endCover ? inkAlpha : 1) : 0;
  const yFloor = CY + WINDOW_STATE.D;
  const yPeak = yFloor - PILE_MAX * fillA;
  const clipId = 'hg-glass';

  // ---- sand stream ----
  const dashes: React.ReactNode[] = [];
  if (sandOn > 0.01) {
    if (windowMode) {
      const T = 0.62;
      const M = 10;
      for (let i = 0; i < M; i++) {
        const ph0 = (i + rnd(seed, i, 1) * 0.6) / M;
        const age = (((tl / T + ph0) % 1) + 1) % 1 * T;
        const v0 = 140;
        const gr = 2300;
        const y = CY + v0 * age + 0.5 * gr * age * age;
        const v = v0 + gr * age;
        const L = 6 + v * 0.012;
        if (y - L > yPeak + 2) continue;
        const x = CX + (rnd(seed, i, 2) - 0.5) * 7;
        dashes.push(<rect key={i} x={x - 1.5} y={y - L} width={3} height={L} rx={1.5} fill={C.dot} opacity={sandOn} />);
      }
    } else {
      const N = 44;
      const Hs = H + 120;
      for (let i = 0; i < N; i++) {
        const v = 1500 + rnd(seed, i, 3) * 1200;
        const ph0 = rnd(seed, i, 4) * Hs;
        const y = ((((ph0 + v * tl) % Hs) + Hs) % Hs) - 60;
        const L = 10 + v * 0.009;
        const spread = 3 + 0.018 * Math.abs(y - CY);
        const x = CX + (rnd(seed, i, 5) * 2 - 1) * spread;
        const w = 4 + rnd(seed, i, 6) * 2;
        dashes.push(<rect key={i} x={x - w / 2} y={y - L} width={w} height={L} rx={w / 2} fill={C.dot} opacity={sandOn * (0.55 + 0.45 * rnd(seed, i, 7))} />);
      }
    }
  }

  // ---- window-mode sand bodies ----
  let sand: React.ReactNode = null;
  if (windowMode && sandOn > 0.01) {
    // ROUNDED mound (bell profile, soft apex), not a flat-edged triangle
    const hh = PILE_MAX * fillA;
    const Wb = 300 + 1.4 * hh; // wide enough to sit evenly under all three plates
    const mound: [number, number][] = [[CX - Wb, yFloor + 30]];
    const NS = 36;
    for (let k = 0; k <= NS; k++) {
      const x = -Wb + (2 * Wb * k) / NS;
      const u = Math.max(0, 1 - (x / Wb) * (x / Wb));
      mound.push([CX + x, yFloor - hh * Math.pow(u, 1.35)]);
    }
    mound.push([CX + Wb, yFloor + 30]);
    // funnel (upper bulb): drains from FUNNEL_H to nothing, concave surface
    const hs = FUNNEL_H * (1 - fillA);
    const yS = CY - 6 - hs;
    const fun: [number, number][] = [];
    const FW = 460;
    for (let k = 0; k <= 24; k++) {
      const x = -FW + (2 * FW * k) / 24;
      const u = 1 - (x / FW) * (x / FW);
      fun.push([CX + x, yS + 20 * Math.min(1, hs / 40) * u]);
    }
    fun.push([CX + FW, CY + 2], [CX - FW, CY + 2]);
    sand = (
      <g clipPath={`url(#${clipId})`} opacity={sandOn}>
        {fillA > 0.003 ? <path d={pathOf(mound)} fill={C.dot} /> : null}
        {hs > 1 ? <path d={pathOf(fun)} fill={C.dot} /> : null}
      </g>
    );
  }

  return (
    <svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}} shapeRendering="geometricPrecision">
      <defs>
        <clipPath id={clipId}>
          <path d={pathOf(pts)} />
        </clipPath>
      </defs>
      {dim > 0.001 ? <path d={pathOf(pts)} fill={C.ink} opacity={dim} /> : null}
      {sand}
      <path d={ink} fill={fill} fillRule="evenodd" opacity={inkAlpha} />
      {dashes}
      {!windowMode && sandOn > 0.01 ? <circle cx={CX} cy={CY} r={9} fill={C.dot} opacity={sandOn} /> : null}
    </svg>
  );
};

