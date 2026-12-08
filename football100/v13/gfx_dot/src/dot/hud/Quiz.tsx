import React, {useMemo} from 'react';
import {C, F, ZONES, W as FW, H as FH} from '../tokens';
import {Dot} from '../Dot';
import {useItemTime} from '../useItemTime';
import {THINK_DEFAULT_S, REVEAL_LARGE_DEFAULT_S, REVEAL_EXIT_S, REVEAL_INK_PRE_F} from '../timing';
import {clamp01, cubicIn, cubicInOut, cubicOut, expoOut, progress} from '../anim';
import type {ItemOf, ItemProps} from '../types';
import {Micro, lerp, parseNumeric, smoothstep, textWidth} from './kit';
import {fitSize} from '../../measure';
import {HeroBlock, blockGeom, type BlockSpec} from '../type/HeroBlock';
import {layoutHero} from '../type/layout';

/**
 * QuizCard (DOT), two components that share one timeline:
 *  QuizCard (layer `quiz`, UNDER the transition layer): scrim, ask panel, pill, and the REVEAL CARD (full-bleed ink interlude with the
 *            answer as a 220 px Poppins ExtraBold hero + red full stop + dated source; wipes out after reveal_large_s into a compact chip).
 *  QuizTop  (layer `quiztop`, ABOVE the transition layer): think-time pieces that must NOT be dimmed by the hourglass window:
 *            option plates A/B/C (letter chip + value), pendulum dot, numerals 3-2-1 (ivory, 270 px), and in the reveal the ball that
 *            lands on the correct plate (plate fills with the dot colour + check, the others fall to 35 %).
 *
 * Phases (local seconds t = time - item.t):
 *  ASK    [0, t_pill)        NO panel (round 2): 60 % ink scrim, kicker, question as a hero block (Poppins ExtraBold 100-124 px, <=2 lines, red ?),
 *                            three large rows (hollow circle + letter + 60 px option text + hairline) ALL drawn empty at entry so the 3-choice
 *                            structure reads in one glance; each value fills on its trigger word t_opt[k]
 *  PILL   [t_pill, t_think)  panel morphs to the pill "Q . short . A B C" at x72 y206-270, 70 % opacity
 *  THINK  [t_think, t_reveal) hourglass window (transition, end:"cover") + QuizTop pieces; the window pinches to total ink at t_reveal
 *  REVEAL [t_reveal, +reveal_large_s) FIX ROUND: a 65 % ink VEIL over the live footage (not an opaque card) with the SETTLED answer block
 *                            (kicker = question_short verbatim, HERO "B · 61 %." , sub = answer_sub or answer_source, optional source micro
 *                            line). It is under the window's total ink until trF and readable from trF+1 (50 % ink) / trF+2. Plates in QuizTop;
 *                            ball lands on the correct plate; then veil + hero + plates fade out together over REVEAL_EXIT_S (0.4 s) and
 *                            the compact chip "B · 61 %." (dot fill) sits at the pill position until the end of the item.
 * The correct letter is read only from t_reveal on. Nothing before that depends on it (no data attribute, no pixel).
 * Text is rendered VERBATIM (no case transform) for question, question_short, options, answer_text, answer_sub, answer_source.
 * Option text: ONE uniform font size for all three options, the largest that fits every option (ask rows, think plates, reveal fill).
 * Think plates: "row" layout (3 plates side by side) when the uniform size is >= PLATE_ROW_MIN px, else "stack" layout (3 full-width rows).
 */

// ---- geometry (px, 1080x1920)
const PX = 60;
const PY = 360;
const PW = 960;
const PH = 574;
const PAD = 40;
const ROW_TOP0 = 272; // rel to panel top
const ROW_H = 84;
const ROW_STEP = 94;
const ROW_W = PW - 2 * PAD; // 880
const CIRCLE_D = 56;
const BLOCK_TOP = 78; // question / answer block (rel)
const BLOCK_H = 170;
const PILL_X = ZONES.pill.x; // 72
const PILL_Y = ZONES.pill.y; // 206
const PILL_H = ZONES.pill.h; // 64
const PILL_MAXW = ZONES.pill.maxW; // 648
const PIVOT = {x: 540, y: 960}; // the neck of the hourglass window
// option plates (think + reveal), drawn above the window ink (QuizTop). Two layouts, chosen per quiz by the uniform option font size:
//  row   : 3 plates 270 x 124 side by side, centres x 255 / 540 / 825, y 1395 (x 120..958: right edge < 960 = Shorts button zone)
//  stack : 3 full-width rows 760 x 76 (x 160..920), centres y 1262 / 1350 / 1438 (y 1224..1476), for long options (CALVERT-LEWIN · 8)
const PLATE_ROW = {w: 270, h: 124, y: 1395, dx: 285, chip: 60, textMax: 48};
const PLATE_STACK = {w: 760, h: 76, x: 160, y0: 1262, dy: 88, chip: 54, textMax: 46};
const PLATE_ROW_MIN = 34; // below this uniform size the plates switch to the stack layout
const PLATE_PAD_L = 14;
const PLATE_GAP = 14; // chip -> text
const PLATE_PAD_R = 16;
type PlateBox = {x: number; y: number; w: number; h: number; chip: number; chipC: {x: number; y: number}; textX: number; textW: number};
type PlateLayout = {mode: 'row' | 'stack'; size: number; boxes: PlateBox[]; rope: number};
const rowBox = (k: number): PlateBox => {
  const {w, h, y, dx, chip} = PLATE_ROW;
  const x = 540 + (k - 1) * dx - w / 2;
  return {x, y: y - h / 2, w, h, chip, chipC: {x: x + PLATE_PAD_L + chip / 2, y}, textX: PLATE_PAD_L + chip + PLATE_GAP, textW: w - PLATE_PAD_L - chip - PLATE_GAP - PLATE_PAD_R};
};
const stackBox = (k: number): PlateBox => {
  const {w, h, x, y0, dy, chip} = PLATE_STACK;
  const cy = y0 + k * dy;
  return {x, y: cy - h / 2, w, h, chip, chipC: {x: x + PLATE_PAD_L + chip / 2, y: cy}, textX: PLATE_PAD_L + chip + 22, textW: w - PLATE_PAD_L - chip - 22 - 24};
};
/** Largest size <= max (>= min) at which EVERY text fits maxW (measured with the loaded face; letter spacing in em). */
export function uniformFit(texts: string[], weight: number, max: number, maxW: number, min: number, lsEm = 0): number {
  let size = max;
  const fits = (sz: number) => texts.every((tx) => textWidth(tx, `${weight} ${sz}px ${F.poppins}`, lsEm * sz) <= maxW);
  while (size > min && !fits(size)) size -= 1;
  return size;
}
function plateLayout(texts: string[]): PlateLayout {
  const rb = rowBox(0);
  const rowSize = uniformFit(texts, 700, PLATE_ROW.textMax, rb.textW, 12);
  if (rowSize >= PLATE_ROW_MIN) return {mode: 'row', size: rowSize, boxes: [0, 1, 2].map(rowBox), rope: 330};
  const sb = stackBox(0);
  return {mode: 'stack', size: uniformFit(texts, 700, PLATE_STACK.textMax, sb.textW, 14), boxes: [0, 1, 2].map(stackBox), rope: 236};
}
// Pendulum: pivot at the neck, rope 330 px (row) / 236 px (stack: the bob stays above the top row, y <= 1211). Swing 54 deg, decaying to
// 40 %; the swing phase is anchored so the bob is at an EXTREME when the climb starts, then the rope retracts (0.5 s) while the dot shrinks
// to a 5 px grain that rests IN THE NECK (540, 960) from t_reveal - 0.1 s: the rest point is the neutral centre, never above an option.
const THETA0 = (54 * Math.PI) / 180;
const NUM = {x: 540, y: 575, size: 270}; // 3 - 2 - 1 numerals (ivory 100 %), centre of the upper bulb

const MORPH = 0.55;
const CARD_OUT = REVEAL_EXIT_S; // reveal veil + hero + plates fade out together (0.4 s; was a 0.1 s-looking clip wipe)
const VEIL_A = 0.65; // reveal veil: ink 65 % over the live footage (G9)
// ask layout (hero-style, x 72, no panel)
const ASK_X = 72;
const ASK_W = 936;
const ASK_ROW_W = 880; // rows (their hairlines) end at x 952: nothing in the right-hand zone x>960, y>1000 (zone_check.py)
const ASK_KICKER_Y = 330;
const ASK_Q_TOP = 392;
const ASK_ROW_H = 112;
const ASK_ROW_STEP = 120;
const ASK_CIRCLE = 76;
const ASK_OPT_SIZE = 60;
const ASK_SCRIM_A = 0.62;
const PILL_ALPHA = 0.86; // DOT_STYLE: panels at 86 % ink

const KEYS = ['A', 'B', 'C'] as const;

type Rect = {x: number; y: number; w: number; h: number; r: number};
const lerpRect = (a: Rect, b: Rect, m: number): Rect => ({x: lerp(a.x, b.x, m), y: lerp(a.y, b.y, m), w: lerp(a.w, b.w, m), h: lerp(a.h, b.h, m), r: lerp(a.r, b.r, m)});
const ASK: Rect = {x: PX, y: PY, w: PW, h: PH, r: 24};

const warned = new Set<string>();
const warnOnce = (k: string, msg: string) => {
  if (!warned.has(k)) {
    warned.add(k);
    // eslint-disable-next-line no-console
    console.error(msg);
  }
};

// ---- text helpers
const wrapLines = (text: string, size: number, maxW: number): string[] => {
  const words = text.split(/\s+/).filter(Boolean);
  const font = `800 ${size}px ${F.poppins}`;
  const lines: string[] = [];
  let cur = '';
  for (const w of words) {
    const tryL = cur ? `${cur} ${w}` : w;
    if (textWidth(tryL, font, -0.02 * size) <= maxW || !cur) cur = tryL;
    else {
      lines.push(cur);
      cur = w;
    }
  }
  if (cur) lines.push(cur);
  return lines;
};
const layoutQuestion = (text: string) => {
  const sizes = [124, 116, 108, 100, 92, 84, 76, 68];
  for (const s of sizes) {
    const l = wrapLines(text, s, ASK_W);
    if (l.length <= 2) return {size: s, lines: l};
  }
  for (const s of [76, 68, 60, 56, 52, 48]) {
    const l = wrapLines(text, s, ASK_W);
    if (l.length <= 3) return {size: s, lines: l};
  }
  return {size: 44, lines: wrapLines(text, 44, ASK_W).slice(0, 3)};
};

const Check: React.FC<{p: number; size?: number; color?: string}> = ({p, size = 56, color = C.ivory}) => {
  const L = 52;
  return (
    <svg width={size} height={size} viewBox="0 0 56 56" style={{display: 'block'}}>
      <path d="M 15 29 L 25 39 L 42 18" fill="none" stroke={color} strokeWidth={5} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={L} strokeDashoffset={L * (1 - clamp01(p))} />
    </svg>
  );
};

/** 0..1: 1 inside any range, 0.12 s linear ramps at the edges */
const inRangesSoft = (t: number, ranges: [number, number][]) => {
  let k = 0;
  for (const [a, b] of ranges) k = Math.max(k, clamp01(Math.min((t - (a - 0.12)) / 0.12, (b + 0.12 - t) / 0.12)));
  return k;
};

const mixColor = (fill: number) => {
  // ink panel rgba(7,7,7,.86) -> dot rgba(255,86,32,1)
  const a = lerp(0.86, 1, fill);
  return `rgba(${Math.round(lerp(7, 255, fill))},${Math.round(lerp(7, 86, fill))},${Math.round(lerp(7, 32, fill))},${a.toFixed(3)})`;
};


// ---- shared timeline (local seconds) -------------------------------------------------------------------------------
const qtimes = (item: ItemOf<'quiz_card'>, frame: number, fps: number) => {
  const q = item.props;
  const t = frame / fps - item.t;
  const rl = q.reveal_large_s ?? REVEAL_LARGE_DEFAULT_S;
  return {q, t, tp: q.t_pill, tt: q.t_think, tr: q.t_reveal, think: q.think_s ?? THINK_DEFAULT_S, rl, tc: q.t_reveal + rl, topt: q.t_opt};
};

export const QuizCard: React.FC<ItemProps<ItemOf<'quiz_card'>>> = ({item, frame, fps}) => {
  const tm = useItemTime(item, 0.45, 0.25);
  const {q, t, tp, tt, tr, tc, topt} = qtimes(item, frame, fps);
  const tAbs = frame / fps;
  const paperR: [number, number][] = ((item.props as any).__paper ?? []) as [number, number][];

  // ---- guards (letter must be A/B/C; exactly 3 options A,B,C). Logged once; never highlights a wrong row.
  const correctIdx = KEYS.indexOf(q.correct as any);
  const correctOk = correctIdx >= 0;
  const optsOk = Array.isArray(q.options) && q.options.length === 3 && q.options.every((o, k) => o.key === KEYS[k]);
  if (!correctOk) warnOnce(`correct:${String(q.correct)}`, `[QuizCard] INVALID correct="${String(q.correct)}" (must be A, B or C): reveal highlight disabled`);
  if (!optsOk) warnOnce('opts', '[QuizCard] options must be exactly 3 entries with keys A, B, C');
  const phase = t < tp ? 'ask' : t < tt ? 'pill' : t < tr ? 'think' : 'reveal';
  const revealed = t >= tr;

  // verbatim (G3): the question is written in ALL CAPS by the script contract (QUIZ_HOOK section 3); no case transform here
  const question = useMemo(() => layoutQuestion(q.question.trim()), [q.question]);
  // ONE uniform size for the three rows (G2): the largest that fits every option
  const optSize = useMemo(() => uniformFit((q.options ?? []).map((o) => o.text), 600, ASK_OPT_SIZE, ASK_ROW_W - ASK_CIRCLE - 36 - 8, 24, 0.01), [q.options]);
  const pillText = useMemo(() => {
    const full = `Q · ${q.question_short} · A B C`;
    const size = fitSize(full, F.poppins, 600, 26, PILL_MAXW - 64, 0.06, 16);
    const w = Math.min(PILL_MAXW, Math.ceil(textWidth(full, `600 ${size}px ${F.poppins}`, size * 0.06)) + 64);
    return {size, w};
  }, [q.question_short]);
  const answerSub = ((q as any).answer_sub ?? '') as string;
  const ans = useMemo(() => {
    // reveal veil: question_short VERBATIM as the kicker (G3: no sentence-case; 'CITY UCL WINS V BARCA?' stays as written), "B · 61 %." as
    // the hero, answer_sub (if any) as the sub with the dated source on a micro line below, else answer_source as the sub
    const full = `${q.correct} · ${q.answer_text.replace(/\.+$/, '')}`;
    // ONE line whenever it fits at >= 64 px (a 2-line split left the letter alone: "B ·" / "CALVERT-LEWIN · 8."); else the standard split
    const one = layoutHero(full, {dot: 'period', maxSize: 220, lines: [full], floor: 10});
    const layout = one.size >= 64 ? one : layoutHero(full, {dot: 'period', maxSize: 220});
    const spec: BlockSpec = {kicker: q.question_short.trim(), sub: answerSub ? answerSub : q.answer_source, rule: true, echoes: 0};
    const g = blockGeom(layout, spec);
    const srcLine = answerSub ? q.answer_source : '';
    const srcSize = srcLine ? fitSize(srcLine, F.poppins, 500, 26, 936, 0, 16) : 0;
    const width = Math.max(g.width, srcLine ? textWidth(srcLine, `500 ${srcSize}px ${F.poppins}`) : 0);
    const height = g.height + (srcLine ? 16 + srcSize * 1.2 : 0);
    const left = Math.max(72, 540 - width / 2);
    return {layout, spec, g, left, top: 690 - height / 2, srcLine, srcSize};
  }, [q.answer_text, q.answer_source, q.correct, q.question_short, answerSub]);
  const chipText = useMemo(() => {
    const txt = `${q.correct} · ${q.answer_text.replace(/\.+$/, '')}.`;
    const size = fitSize(txt, F.poppins, 700, 28, PILL_MAXW - 100, 0.02, 16);
    const w = Math.min(PILL_MAXW, Math.ceil(textWidth(txt, `700 ${size}px ${F.poppins}`, size * 0.02)) + 64 + 36);
    return {txt, size, w};
  }, [q.correct, q.answer_text]);

  const PILL: Rect = {x: PILL_X, y: PILL_Y, w: pillText.w, h: PILL_H, r: 32};
  const CHIP: Rect = {x: PILL_X, y: PILL_Y, w: chipText.w, h: PILL_H, r: 32};

  // ---- ask scrim (replaces the glass panel) / pill
  const enterP = tm.enter;
  const askFade = t < tp ? 1 : t < tp + 0.3 ? 1 - cubicIn(progress(t, tp, 0.3)) : 0;
  const askLift = t < tp ? 0 : -30 * cubicInOut(progress(t, tp, 0.3));
  const scrimA = ASK_SCRIM_A * enterP * (t < tp ? 1 : 1 - cubicInOut(progress(t, tp, 0.4)));

  // pill: rises 120 px into place while the ask content fades; solid ink (no shadow) over paper scenes
  let pillA = 0;
  let pillY = PILL.y;
  if (t >= tp && t < tt) {
    const m = cubicInOut(progress(t, tp + 0.1, MORPH));
    pillA = m;
    pillY = PILL.y + (1 - m) * 120;
  } else if (t >= tt && t < tr) {
    pillA = 1 - cubicIn(progress(t, tt, 0.2));
  }
  const paperK = inRangesSoft(tAbs, paperR);
  const pillBg = `rgba(7,7,7,${(PILL_ALPHA + (1 - PILL_ALPHA) * paperK).toFixed(3)})`;
  const pillContentA = t < tp || t >= tr ? 0 : progress(t, tp + 0.25, 0.25);

  // ---- ask: kicker, question (hero style, rise 24 px + 60 ms stagger), rows
  const qLineH = question.size * 1.04;
  let wi = 0;
  const kickerEl = (
    <div style={{position: 'absolute', left: ASK_X, top: ASK_KICKER_Y, display: 'flex', alignItems: 'center', gap: 14, opacity: expoOut(progress(t, 0.04, 0.3))}}>
      <Dot size={12} />
      <Micro size={26} color={C.ivory70} weight={600} spacing={0.2}>
        Guess before the end
      </Micro>
    </div>
  );
  const questionEl = (
    <div style={{position: 'absolute', left: ASK_X, top: ASK_Q_TOP, width: ASK_W}}>
      {question.lines.map((ln, li) => (
        <div key={li} style={{display: 'flex', flexWrap: 'nowrap', fontFamily: F.poppins, fontWeight: 800, fontSize: question.size, lineHeight: `${qLineH}px`, letterSpacing: '-0.02em', color: C.ivory, whiteSpace: 'pre', textShadow: '0 2px 12px rgba(0,0,0,0.45)'}}>
          {ln.split(' ').map((w, k, arr) => {
            const idx = wi++;
            const a = expoOut(progress(t, 0.06 + idx * 0.06, 0.35));
            const last = li === question.lines.length - 1 && k === arr.length - 1 && w.endsWith('?');
            return (
              <span key={k} style={{display: 'inline-block', opacity: a, transform: `translateY(${(1 - a) * 24}px)`, marginRight: k < arr.length - 1 ? '0.26em' : 0}}>
                {last ? (
                  <>
                    {w.slice(0, -1)}
                    <span style={{color: C.dot}}>?</span>
                  </>
                ) : (
                  w
                )}
              </span>
            );
          })}
        </div>
      ))}
    </div>
  );
  const rowsTop = ASK_Q_TOP + question.lines.length * qLineH + 56;
  const rowEl = (k: number) => {
    const o = q.options?.[k];
    if (!o) return null;
    // the empty slot (hollow circle + letter + hairline) is on screen from the card entry; the value fills on its trigger word
    const slot = expoOut(progress(t, 0.12 + k * 0.08, 0.3));
    const fillP = expoOut(progress(t, topt[k], 0.3));
    const top = rowsTop + k * ASK_ROW_STEP;
    return (
      <div key={k} style={{position: 'absolute', left: ASK_X, top, width: ASK_ROW_W, height: ASK_ROW_H, opacity: slot}}>
        <div style={{position: 'absolute', left: 0, bottom: 0, height: 1.5, width: ASK_ROW_W * slot, background: C.ivory40}} />
        <div style={{position: 'absolute', left: 0, top: (ASK_ROW_H - ASK_CIRCLE) / 2 - 2, width: ASK_CIRCLE, height: ASK_CIRCLE, borderRadius: '50%', boxSizing: 'border-box', border: `3px solid ${C.ivory70}`, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: F.poppins, fontWeight: 700, fontSize: 34, color: C.ivory}}>{o.key}</div>
        <div style={{position: 'absolute', left: ASK_CIRCLE + 36, top: -2, height: ASK_ROW_H, display: 'flex', alignItems: 'center', fontFamily: F.poppins, fontWeight: 600, fontSize: optSize, letterSpacing: '0.01em', whiteSpace: 'nowrap', color: C.ivory, opacity: fillP, transform: `translateY(${(1 - fillP) * 18}px)`, textShadow: '0 2px 12px rgba(0,0,0,0.45)'}}>{o.text}</div>
      </div>
    );
  };

  // ---- reveal VEIL (G1/G9): 65 % ink over the live footage, under the window's total ink from trF-3; the answer block is mounted only from
  // t_reveal and is drawn SETTLED (no letter rise), so it is legible as soon as the ink lifts (trF+1 at 50 %, trF+2 clear)
  const fpsL = fps;
  const veilOn = t >= tr - (REVEAL_INK_PRE_F + 1) / fpsL && t < tc + CARD_OUT;
  const veilOut = t < tc ? 1 : 1 - cubicInOut(progress(t, tc, CARD_OUT));
  const heroOn = t >= tr - 1e-6 && t < tc + CARD_OUT;
  const chipA = progress(t, tc + 0.2, 0.25);
  const outA = 1 - tm.exit;
  const askOn = t < tp + 0.35 && optsOk;
  return (
    <div
      style={{position: 'absolute', inset: 0, opacity: outA}}
      data-quiz-phase={phase}
      data-quiz-guard={correctOk && optsOk ? 'ok' : !correctOk ? 'bad-correct' : 'bad-options'}
      {...(revealed && correctOk ? {'data-quiz-correct': q.correct} : {})}
    >
      {scrimA > 0.002 ? (
        <div
          style={{
            position: 'absolute',
            left: 0,
            top: 250,
            width: 1080,
            height: 960,
            background: `linear-gradient(to bottom, rgba(7,7,7,0) 0%, rgba(7,7,7,${scrimA.toFixed(3)}) 14%, rgba(7,7,7,${scrimA.toFixed(3)}) 86%, rgba(7,7,7,0) 100%)`,
          }}
        />
      ) : null}

      {askOn && askFade > 0.001 ? (
        <div style={{position: 'absolute', inset: 0, opacity: askFade, transform: `translateY(${askLift}px)`}}>
          {kickerEl}
          {questionEl}
          {[0, 1, 2].map(rowEl)}
        </div>
      ) : null}

      {pillA > 0.001 ? (
        <div style={{position: 'absolute', left: PILL.x, top: pillY, width: PILL.w, height: PILL.h, opacity: pillA}}>
          <div style={{position: 'absolute', inset: 0, borderRadius: PILL.r, background: pillBg, border: paperK > 0.5 ? 'none' : '1.5px solid rgba(244,241,234,0.10)', boxSizing: 'border-box', overflow: 'hidden'}}>
            {pillContentA > 0 ? (
              <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', opacity: pillContentA}}>
                <div style={{fontFamily: F.poppins, fontWeight: 600, fontSize: pillText.size, letterSpacing: '0.06em', color: C.ivory, whiteSpace: 'nowrap'}}>
                  <span style={{color: C.dot, fontWeight: 700}}>Q</span>
                  <span style={{color: C.muteDark}}> · </span>
                  {q.question_short}
                  <span style={{color: C.muteDark}}> · </span>
                  <span style={{color: C.ivory70}}>A B C</span>
                </div>
              </div>
            ) : null}
          </div>
        </div>
      ) : null}

      {/* reveal veil + settled answer block (fades out with the plates over CARD_OUT) */}
      {veilOn && veilOut > 0.001 ? (
        <div style={{position: 'absolute', inset: 0, opacity: veilOut}}>
          <div style={{position: 'absolute', inset: 0, background: `rgba(7,7,7,${VEIL_A})`}} />
          {/* +15 % band behind the text block (feathered) for contrast on bright footage */}
          <div style={{position: 'absolute', left: 0, top: ans.top - 160, width: 1080, height: ans.g.height + 320 + (ans.srcLine ? 60 : 0), background: 'linear-gradient(to bottom, rgba(7,7,7,0) 0%, rgba(7,7,7,0.45) 25%, rgba(7,7,7,0.45) 75%, rgba(7,7,7,0) 100%)'}} />
          {heroOn ? (
            <div style={{position: 'absolute', inset: 0, transform: `translateY(${t >= tc ? -14 * cubicInOut(progress(t, tc, CARD_OUT)) : 0}px)`}}>
              <HeroBlock layout={ans.layout} spec={ans.spec} theme="ink" onFootage left={ans.left} top={ans.top} tl={10} lenS={999} />
              {ans.srcLine ? (
                <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', left: 0, top: 0, overflow: 'visible', filter: 'drop-shadow(0px 2px 8px rgba(0,0,0,0.6))'}}>
                  <text x={ans.left} y={ans.top + ans.g.height + 16 + ans.srcSize * 0.9} fill={C.ivory70} fontFamily={F.poppins} fontWeight={500} fontSize={ans.srcSize}>
                    {ans.srcLine}
                  </text>
                </svg>
              ) : null}
            </div>
          ) : null}
        </div>
      ) : null}

      {/* compact answer chip at the pill position (opaque dot fill) after the card has wiped out */}
      {chipA > 0.001 ? (
        <div style={{position: 'absolute', left: CHIP.x, top: CHIP.y, width: CHIP.w, height: CHIP.h, borderRadius: CHIP.r, background: C.dot, opacity: chipA, transform: `translateY(${(1 - chipA) * -8}px)`, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 14}}>
          <div style={{width: 36, height: 36, borderRadius: '50%', background: C.ink, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
            <Check p={1} size={36} />
          </div>
          <div style={{fontFamily: F.poppins, fontWeight: 700, fontSize: chipText.size, letterSpacing: '0.02em', color: C.ink, whiteSpace: 'nowrap'}}>{chipText.txt}</div>
        </div>
      ) : null}
    </div>
  );
};

/**
 * QuizTop: think-time pieces + the reveal plates, drawn ABOVE the transition layer (the hourglass window dims everything below it).
 * Plates A/B/C (letter chip + value), pendulum dot, numerals 3-2-1 in ivory at 100 %, and the ball that lands on the correct plate.
 */
export const QuizTop: React.FC<ItemProps<ItemOf<'quiz_card'>>> = ({item, frame, fps}) => {
  const {q, t, tt, tr, tc} = qtimes(item, frame, fps);
  const correctIdx = KEYS.indexOf(q.correct as any);
  const correctOk = correctIdx >= 0;
  const optsOk = Array.isArray(q.options) && q.options.length === 3 && q.options.every((o, k) => o.key === KEYS[k]);
  // ONE uniform plate font size (G2), and the layout (row / stack) that it allows
  const pl = useMemo(() => plateLayout((q.options ?? []).map((o) => o.text)), [q.options]);
  if (!optsOk || t < tt || t >= tc + CARD_OUT + 0.05) return null;
  const out = t < tc ? 1 : 1 - cubicInOut(progress(t, tc, CARD_OUT)); // plates leave WITH the reveal veil (same curve, same 0.4 s)
  const revealed = t >= tr;

  // ---- pendulum (think only, G4). Swing decays to 40 %; phase anchored so the bob is at an extreme when the climb starts; the rope then
  // retracts over 0.5 s and the dot shrinks to a 5 px grain resting IN THE NECK from t_reveal - 0.1 s (the neutral centre, no option).
  const swingStart = tt + 0.5;
  const climbEnd = tr - REVEAL_INK_PRE_F / fps;
  const climbDur = 0.5;
  const climbStart = Math.max(swingStart + 0.3, climbEnd - climbDur);
  const P = 1.3;
  const Tc = climbStart - swingStart;
  const ts = Math.min(Math.max(0, t - swingStart), climbEnd - swingStart);
  const K = 0.7;
  const e1 = Math.exp(-K * Tc);
  const env = 0.4 + 0.6 * clamp01((Math.exp(-K * Math.min(ts, Tc)) - e1) / Math.max(1e-6, 1 - e1));
  const theta = THETA0 * env * Math.cos(((2 * Math.PI) / P) * (ts - Tc));
  const climb = cubicInOut(progress(t, climbStart, Math.max(0.05, climbEnd - climbStart)));
  const L = pl.rope * (1 - climb);
  const bobX = PIVOT.x - L * Math.sin(theta);
  const bobY = PIVOT.y + L * Math.cos(theta);
  const bobPop = cubicOut(progress(t, swingStart - 0.05, 0.25));
  const target = correctOk ? pl.boxes[correctIdx].chipC : PIVOT;
  const flight = correctOk ? cubicInOut(progress(t, tr + 0.3, 0.6)) : 0;
  const ballPos = {x: lerp(PIVOT.x, target.x, flight), y: lerp(PIVOT.y, target.y, flight)};
  const think_ = t < tr;
  const ballVisible = t >= swingStart - 0.05 && (correctOk ? t < tr + 1.0 : t < tr);
  const bx = think_ ? bobX : ballPos.x;
  const by = think_ ? bobY : ballPos.y;
  const ruleA = think_ && L > 4 ? 1 : 0;
  const thinkR = (15 - 10 * climb) * bobPop; // 15 px swinging -> 5 px grain in the neck
  const revealR = (t < tr + 0.7 ? 5 + 10 * cubicOut(progress(t, tr + 0.05, 0.2)) : 15 - 9 * progress(t, tr + 0.7, 0.3));
  const ballR = think_ ? thinkR : revealR;

  // ---- numerals 3-2-1 over the think window (ivory 100 %, above the ink)
  // 3 - 2 - 1 at think_s / 3 each (0.83 s for 2.5 s) from t_think, so the last numeral ends at t_reveal (QUIZ_HOOK section 4)
  const cd0 = tt;
  const seg = Math.max(0.3, (tr - cd0) / 3);
  const cdIdx = Math.floor((t - cd0) / seg);
  let cdEl: React.ReactNode = null;
  if (t >= cd0 && t < tr && cdIdx >= 0 && cdIdx <= 2) {
    const lt = t - cd0 - cdIdx * seg;
    const inA = expoOut(clamp01(lt / 0.16));
    const outA = 1 - cubicIn(clamp01((lt - (seg - 0.1)) / 0.1));
    cdEl = (
      <div style={{position: 'absolute', left: NUM.x - 270, top: NUM.y - NUM.size / 2, width: 540, height: NUM.size, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: F.poppins, fontWeight: 800, fontSize: NUM.size, lineHeight: 1, color: C.ivory, opacity: inA * outA, transform: `translateY(${(1 - inA) * 30}px)`, paddingTop: 14}}>
        {3 - cdIdx}
      </div>
    );
  }

  // ---- plates (uniform text size pl.size; row or stack layout)
  const radius = pl.mode === 'row' ? 26 : 22;
  const plates = KEYS.map((key, k) => {
    const o = q.options[k];
    const bx0 = pl.boxes[k];
    const a = expoOut(progress(t, tt + 0.3 + k * 0.08, 0.3));
    if (a <= 0.001) return null;
    const isC = revealed && correctOk && k === correctIdx;
    const dim = revealed && correctOk && !isC ? 1 - 0.65 * cubicOut(progress(t, tr + 0.7, 0.35)) : 1;
    const tFill = tr + 0.85;
    const showFill = isC && t >= tFill;
    const fr = isC ? 7 + (Math.hypot(bx0.w, bx0.h) + 20) * expoOut(progress(t, tFill, 0.45)) : 0;
    const pop = isC ? cubicOut(progress(t, tFill + 0.12, 0.25)) : 0;
    const chipLeft = PLATE_PAD_L;
    const circle: React.CSSProperties = {position: 'absolute', left: chipLeft, top: (bx0.h - bx0.chip) / 2, width: bx0.chip, height: bx0.chip, borderRadius: '50%', boxSizing: 'border-box'};
    const txt: React.CSSProperties = {position: 'absolute', left: bx0.textX, top: 0, width: bx0.textW, height: bx0.h, display: 'flex', alignItems: 'center', fontFamily: F.poppins, fontWeight: 700, fontSize: pl.size, lineHeight: 1, whiteSpace: 'nowrap'};
    return (
      <div key={key} style={{position: 'absolute', left: bx0.x, top: bx0.y + (1 - a) * 24, width: bx0.w, height: bx0.h, opacity: a * dim}}>
        <div style={{position: 'absolute', inset: 0, borderRadius: radius, background: 'rgba(7,7,7,0.94)', border: `1.5px solid ${C.ivory40}`, boxSizing: 'border-box'}} />
        <div style={{...circle, border: `2.5px solid ${C.ivory70}`, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: F.poppins, fontWeight: 700, fontSize: Math.round(bx0.chip * 0.5), color: C.ivory}}>{key}</div>
        <div style={{...txt, color: C.ivory}}>{o.text}</div>
        {showFill ? (
          <div style={{position: 'absolute', inset: 0, borderRadius: radius, background: C.dot, clipPath: `circle(${fr}px at ${chipLeft + bx0.chip / 2}px ${bx0.h / 2}px)`}}>
            <div style={{...txt, color: C.ink}}>{o.text}</div>
          </div>
        ) : null}
        {showFill ? (
          <div style={{...circle, background: C.ink, transform: `scale(${pop})`, opacity: pop > 0 ? 1 : 0}}>
            <Check p={progress(t, tFill + 0.25, 0.25)} size={bx0.chip} />
          </div>
        ) : null}
      </div>
    );
  });

  return (
    <div style={{position: 'absolute', inset: 0, opacity: out}} data-plate-mode={pl.mode} data-plate-size={pl.size}>
      {cdEl}
      {plates}
      {ballVisible ? (
        <svg width={FW} height={FH} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}} shapeRendering="geometricPrecision">
          {ruleA > 0 ? <line x1={PIVOT.x} y1={PIVOT.y} x2={bx} y2={by} stroke={C.ivory} strokeOpacity={0.45 * bobPop} strokeWidth={1.5} /> : null}
          <circle cx={bx} cy={by} r={Math.max(0, ballR)} fill={C.dot} />
        </svg>
      ) : null}
    </div>
  );
};
