import React, {useMemo} from 'react';
import {C, F, ZONES, W as FW, H as FH} from '../tokens';
import {Dot} from '../Dot';
import {useItemTime} from '../useItemTime';
import {THINK_DEFAULT_S, REVEAL_LARGE_DEFAULT_S} from '../timing';
import {clamp01, cubicIn, cubicInOut, cubicOut, expoOut, progress} from '../anim';
import type {ItemOf, ItemProps} from '../types';
import {Micro, lerp, parseNumeric, smoothstep, textWidth} from './kit';
import {fitSize} from '../../measure';
import {Backdrop} from '../type/Interlude';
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
 *  REVEAL [t_reveal, +reveal_large_s) the reveal card; plates in QuizTop; ball lands on the correct plate; then card wipes out and
 *                            the compact chip "B . 61 %." (dot fill) sits at the pill position until the end of the item.
 * The correct letter is read only from t_reveal on. Nothing before that depends on it (no data attribute, no pixel).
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
// option plates (think + reveal), drawn above the window ink: 236 x 124 px, centres x 262 / 540 / 818, y 1395 (inside the safe zone,
// right edge 936 < 960). They sit on the ink wedges / floor of the window, so the sand thread never crosses them (no thread any more).
const PLATE_W = 236;
const PLATE_H = 124;
const PLATE_Y = 1395;
const PLATE_DX = 278;
const PLATE_CHIP = 64;
const plateX = (k: number) => 540 + (k - 1) * PLATE_DX; // centre x
// Pendulum: pivot at the neck, rope 330 px. A 54 deg swing reaches x 540 +- 267 (over the A and C plates), decaying; in the last 0.5 s
// before the reveal the rope retracts and the dot climbs into the neck (rest = the neck, NOT above a plate: no hint towards B).
const PEND_L = 330;
const THETA0 = (54 * Math.PI) / 180;
const NUM = {x: 540, y: 575, size: 270}; // 3 - 2 - 1 numerals (ivory 100 %), centre of the upper bulb

const MORPH = 0.55;
const CARD_OUT = 0.3; // reveal card wipe-out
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
const plateChip = (k: number) => ({x: plateX(k) - PLATE_W / 2 + 16 + PLATE_CHIP / 2, y: PLATE_Y});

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
const sentence = (t: string) => {
  const x = t.trim().toLowerCase();
  return x.charAt(0).toUpperCase() + x.slice(1);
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

  const question = useMemo(() => layoutQuestion(q.question.toUpperCase()), [q.question]);
  const optSizes = useMemo(
    () => (q.options ?? []).map((o) => fitSize(o.text, F.poppins, 600, ASK_OPT_SIZE, ASK_ROW_W - ASK_CIRCLE - 36 - 8, 0.01, 40)),
    [q.options],
  );
  const pillText = useMemo(() => {
    const full = `Q · ${q.question_short} · A B C`;
    const size = fitSize(full, F.poppins, 600, 26, PILL_MAXW - 64, 0.06, 16);
    const w = Math.min(PILL_MAXW, Math.ceil(textWidth(full, `600 ${size}px ${F.poppins}`, size * 0.06)) + 64);
    return {size, w};
  }, [q.question_short]);
  const ans = useMemo(() => {
    // reveal card: the QUESTION as the kicker (a viewer who joins late or loops still knows what the number is) and "B · 61 %." as the hero
    const full = `${q.correct} · ${q.answer_text.replace(/\.+$/, '')}`;
    const layout = layoutHero(full, {dot: 'period', maxSize: 220});
    const spec: BlockSpec = {kicker: sentence(q.question_short), sub: q.answer_source, rule: true, echoes: 0, lead: 0.2};
    const g = blockGeom(layout, spec);
    return {layout, spec, g, left: 540 - g.width / 2, top: 690 - g.height / 2};
  }, [q.answer_text, q.answer_source, q.correct, q.question_short]);
  const chipText = useMemo(() => {
    const txt = `${q.correct} · ${q.answer_text.replace(/\.+$/, '')}.`;
    const size = 28;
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
        <div style={{position: 'absolute', left: ASK_CIRCLE + 36, top: -2, height: ASK_ROW_H, display: 'flex', alignItems: 'center', fontFamily: F.poppins, fontWeight: 600, fontSize: optSizes[k], letterSpacing: '0.01em', whiteSpace: 'nowrap', color: C.ivory, opacity: fillP, transform: `translateY(${(1 - fillP) * 18}px)`, textShadow: '0 2px 12px rgba(0,0,0,0.45)'}}>{o.text}</div>
      </div>
    );
  };

  // ---- reveal card: full-bleed ink interlude (dot grid backdrop), opaque from t_reveal-0.05 (under the window pinch), wipes out at tc
  const cardOn = t >= tr - 0.2 && t < tc + CARD_OUT; // from tr-0.2 the card (kicker = the question only) sits under the pinching window; the hero starts at tr
  let open = 1;
  let ruleW = 0;
  let ruleOp = 0;
  if (t >= tc) {
    const qq = progress(t, tc, CARD_OUT);
    open = 1 - cubicInOut(clamp01(qq / 0.67));
    if (qq > 0.67) {
      ruleOp = 1;
      ruleW = 1 - cubicInOut((qq - 0.67) / 0.33);
    } else ruleOp = cubicInOut(qq / 0.67);
  }
  const inset = (1 - open) * 50;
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

      {/* reveal card */}
      {cardOn && open > 0.001 ? (
        <div style={{position: 'absolute', inset: 0, clipPath: `inset(${inset}% 0% ${inset}% 0%)`}}>
          <Backdrop theme="ink" />
          {cardOn ? <HeroBlock layout={ans.layout} spec={ans.spec} theme="ink" onFootage={false} left={ans.left} top={ans.top} tl={t - (tr - 0.2)} lenS={999} /> : null}
        </div>
      ) : null}
      {cardOn && ruleOp > 0.001 ? <div style={{position: 'absolute', left: 0, top: 959, width: 1080 * ruleW, height: 2, background: C.dot, opacity: ruleOp}} /> : null}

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
  const {q, t, tt, tr, think, tc} = qtimes(item, frame, fps);
  const correctIdx = KEYS.indexOf(q.correct as any);
  const correctOk = correctIdx >= 0;
  const optsOk = Array.isArray(q.options) && q.options.length === 3 && q.options.every((o, k) => o.key === KEYS[k]);
  const plateText = useMemo(
    () =>
      (q.options ?? []).map((o) => {
        const size = fitSize(o.text, F.poppins, 700, 48, PLATE_W - 16 - PLATE_CHIP - 14 - 14, 0, 14);   // min 26 -> 14: a long surname (CALVERT-LEWIN) overflowed the plate and its ink text vanished on the ink background after the reveal fill
        return size;
      }),
    [q.options],
  );
  if (!optsOk || t < tt || t >= tc + CARD_OUT + 0.05) return null;
  const out = 1 - progress(t, tc, CARD_OUT); // everything leaves with the reveal card
  const revealed = t >= tr;

  // ---- pendulum (think only). Rope retracts in the last 0.5 s, the dot climbs into the neck.
  const swingStart = tt + 0.5;
  const climbStart = tr - 0.5;
  const dur = Math.max(0.5, climbStart - swingStart);
  const ts = clamp01((t - swingStart) / dur) * dur;
  const K = 0.7;
  const e1 = Math.exp(-K * dur);
  // amplitude decays to 35 % only (not 0): the dot retracts along a swung rope, never straight above the middle plate
  const env = t < swingStart ? 1 : 0.35 + 0.65 * ((Math.exp(-K * ts) - e1) / (1 - e1));
  const theta = THETA0 * env * Math.cos(((2 * Math.PI) / 1.3) * ts);
  const L = PEND_L * (1 - cubicInOut(progress(t, climbStart, 0.42)));
  const bobX = PIVOT.x - L * Math.sin(theta);
  const bobY = PIVOT.y + L * Math.cos(theta);
  const bobPop = cubicOut(progress(t, swingStart - 0.05, 0.25));
  const target = correctOk ? plateChip(correctIdx) : PIVOT;
  const flight = correctOk ? cubicInOut(progress(t, tr + 0.3, 0.6)) : 0;
  const ballPos = {x: lerp(PIVOT.x, target.x, flight), y: lerp(PIVOT.y, target.y, flight)};
  const think_ = t < tr;
  const ballVisible = t >= swingStart - 0.05 && (correctOk ? t < tr + 1.0 : t < tr);
  const bx = think_ ? bobX : ballPos.x;
  const by = think_ ? bobY : ballPos.y;
  const ruleA = think_ && L > 4 ? 1 : 0;
  const ballR = (t < tr + 0.7 ? 15 : 15 - 9 * progress(t, tr + 0.7, 0.3)) * (think_ ? bobPop : cubicOut(progress(t, tr, 0.12)));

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

  // ---- plates
  const plates = KEYS.map((key, k) => {
    const o = q.options[k];
    const a = expoOut(progress(t, tt + 0.3 + k * 0.08, 0.3)) * out;
    if (a <= 0.001) return null;
    const isC = revealed && correctOk && k === correctIdx;
    const dim = revealed && correctOk && !isC ? 1 - 0.65 * cubicOut(progress(t, tr + 0.7, 0.35)) : 1;
    const tFill = tr + 0.85;
    const showFill = isC && t >= tFill;
    const fr = isC ? 7 + 460 * expoOut(progress(t, tFill, 0.45)) : 0;
    const pop = isC ? cubicOut(progress(t, tFill + 0.12, 0.25)) : 0;
    const chipLeft = 16;
    const circle: React.CSSProperties = {position: 'absolute', left: chipLeft, top: (PLATE_H - PLATE_CHIP) / 2, width: PLATE_CHIP, height: PLATE_CHIP, borderRadius: '50%', boxSizing: 'border-box'};
    const txt: React.CSSProperties = {position: 'absolute', left: chipLeft + PLATE_CHIP + 14, top: 0, height: PLATE_H, display: 'flex', alignItems: 'center', fontFamily: F.poppins, fontWeight: 700, fontSize: plateText[k], whiteSpace: 'nowrap'};
    return (
      <div key={key} style={{position: 'absolute', left: plateX(k) - PLATE_W / 2, top: PLATE_Y - PLATE_H / 2 + (1 - a) * 24, width: PLATE_W, height: PLATE_H, opacity: a * dim}}>
        <div style={{position: 'absolute', inset: 0, borderRadius: 26, background: 'rgba(7,7,7,0.94)', border: `1.5px solid ${C.ivory40}`, boxSizing: 'border-box'}} />
        <div style={{...circle, border: `2.5px solid ${C.ivory70}`, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: F.poppins, fontWeight: 700, fontSize: 30, color: C.ivory}}>{key}</div>
        <div style={{...txt, color: C.ivory}}>{o.text}</div>
        {showFill ? (
          <div style={{position: 'absolute', inset: 0, borderRadius: 26, background: C.dot, clipPath: `circle(${fr}px at ${chipLeft + PLATE_CHIP / 2}px ${PLATE_H / 2}px)`}}>
            <div style={{...txt, color: C.ink}}>{o.text}</div>
          </div>
        ) : null}
        {showFill ? (
          <div style={{...circle, background: C.ink, transform: `scale(${pop})`, opacity: pop > 0 ? 1 : 0}}>
            <Check p={progress(t, tFill + 0.25, 0.25)} size={PLATE_CHIP} />
          </div>
        ) : null}
      </div>
    );
  });

  return (
    <div style={{position: 'absolute', inset: 0, opacity: out}}>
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
