import React, {useMemo} from 'react';
import {C, F, RIGHT_FREE_X, RIGHT_FREE_Y, SAFE, ZONES, W as FW, H as FH} from '../tokens';
import {Dot} from '../Dot';
import {useItemTime} from '../useItemTime';
import {cubicOut, expoOut, progress} from '../anim';
import {buildTrack} from '../../track';
import type {ItemOf, ItemProps} from '../types';
import type {SubjectTrack} from '../../types';
import {Panel, lerp, smoothstep, textWidth} from './kit';
import {StatusPill, statusPillWidth} from './StatusPill';

/**
 * Y OFFSET RULE (BallMarker vs the quiz pill): the quiz pill occupies x 72..720, y 206..270 while the story runs.
 * A marker nameplate is NEVER allowed above MARKER_MIN_Y = pill bottom + 26 = 296 (override: props.min_y), so the plate
 * cannot collide with the pill (or the default scorebug position). When the player's head is so high that a plate
 * hanging above it would cross that line, the plate smoothly swings to the side of the ring (side mode).
 */
export const MARKER_MIN_Y = ZONES.pill.y + ZONES.pill.h + 26; // 296
export const PILL_CLEAR_Y = MARKER_MIN_Y + 22 + 12; // while a quiz pill is up the RING + DOT never go above this (pill bottom 270 + plate margin): 330
const RING_R = 22; // 44 px ring
const DOT_D = 14;

type MarkerSpec = {
  track: string;
  label: string;
  sublabel?: string;
  status?: string;
  chip?: string;
  ruleLen: number;
  minY: number;
  /** quiz pill windows [t0,t1) in s: ring + dot are clamped to y >= PILL_CLEAR_Y inside them (0.2 s ramp) */
  pill?: [number, number][];
};

const clamp = (v: number, a: number, b: number) => Math.max(a, Math.min(b, v));
/** 1 inside any range, linear ramps of `ramp` s just OUTSIDE the edges, 0 elsewhere */
const rampAround = (t: number, ranges: [number, number][], ramp: number) => {
  let k = 0;
  for (const [a, b] of ranges) k = Math.max(k, clamp(Math.min((t - (a - ramp)) / ramp, (b + ramp - t) / ramp), 0, 1));
  return k;
};

const MarkerView: React.FC<{item: {t: number; len: number}; frame: number; fps: number; tracks: SubjectTrack[]; spec: MarkerSpec}> = ({item, frame, fps, tracks, spec}) => {
  const tm = useItemTime(item, 0.35, 0.25);
  const st = tracks.find((s) => s.id === spec.track);
  const fn = useMemo(() => buildTrack(st, 0.16), [st]);
  const dims = useMemo(() => {
    const labelW = textWidth(spec.label, `600 34px ${F.poppins}`, 0);
    const subW = spec.sublabel ? textWidth(spec.sublabel.toUpperCase(), `500 22px ${F.poppins}`, 22 * 0.1) : 0;
    const textW = Math.max(labelW, subW);
    const pillW = spec.status ? statusPillWidth(spec.status, 18) : 0;
    const chipW = spec.chip ? textWidth(spec.chip, `800 28px ${F.poppins}`, 0) + 26 : 0;
    const w = Math.ceil(2 * 22 + textW + (pillW ? 18 + pillW : 0) + (chipW ? 16 + chipW : 0));
    const h = spec.sublabel ? 100 : 66;
    return {w, h, chipW, pillW};
  }, [spec.label, spec.sublabel, spec.status, spec.chip]);
  if (!fn) return null;

  const t = frame / fps;
  const pt = fn(t);
  // ring + dot at the head of the tracked player, clamped inside the safe zone
  const dotX = clamp(pt.cx * FW, SAFE.x0 + RING_R + 4, SAFE.x1 - RING_R - 4);
  // G8: while the quiz pill / answer chip occupies the pill zone (DotOverlay injects quizPillRanges as __pill) the ring + dot are clamped
  // to y >= PILL_CLEAR_Y (330: ring top 308 >= 296) and the plate to y >= 296. The clamp is FULL for the whole range (the 0.2 s ramp lies
  // OUTSIDE it, before the start and after the end); if the clamp moves the ring > 120 px off the head the marker fades out instead of
  // floating in mid-air.
  const pillW = spec.pill && spec.pill.length ? rampAround(t, spec.pill, 0.2) : 0;
  const headY = (pt.cy - pt.h / 2) * FH - 36;
  const dotY = clamp(headY, lerp(SAFE.y0 + RING_R + 10, PILL_CLEAR_Y, pillW), SAFE.y1 - RING_R);
  const hideK = pillW * smoothstep((dotY - headY - 120) / 60);
  const {w: pw, h: ph} = dims;
  const minY = spec.minY;

  // ---- above mode: plate hangs on a rule above the head
  const botA = dotY - RING_R - spec.ruleLen;
  const topA = botA - ph;
  const maxRA = botA > RIGHT_FREE_Y ? RIGHT_FREE_X : SAFE.x1;
  const leftA = clamp(dotX - pw / 2, SAFE.x0, Math.max(SAFE.x0, maxRA - pw));
  const anchorA = {x: clamp(dotX, leftA + 26, leftA + pw - 26), y: botA};
  // ---- side mode: plate to the right (or left) of the ring at head height
  const topS = clamp(dotY - ph / 2, minY, SAFE.y1 - ph);
  const maxRS = topS + ph > RIGHT_FREE_Y ? RIGHT_FREE_X : SAFE.x1;
  const gap = RING_R + 44;
  const leftR = dotX + gap;
  const leftL = Math.max(SAFE.x0, dotX - gap - pw);
  const sideFlip = smoothstep((leftR + pw - maxRS) / 80);
  const leftS = lerp(leftR, leftL, sideFlip);
  const anchorS = {x: lerp(leftR, leftL + pw, sideFlip), y: topS + ph / 2};
  // blend above -> side when the plate would cross minY
  const s = smoothstep((minY - topA) / 60);
  let plateLeft = lerp(leftA, leftS, s);
  let plateTop = lerp(topA, topS, s);
  plateTop = Math.max(minY, Math.min(SAFE.y1 - ph, plateTop));
  plateLeft = clamp(plateLeft, SAFE.x0, (plateTop + ph > RIGHT_FREE_Y ? RIGHT_FREE_X : SAFE.x1) - pw);
  const anchor = {x: lerp(anchorA.x, anchorS.x, s), y: lerp(anchorA.y, anchorS.y, s)};
  const ax = clamp(anchor.x, plateLeft, plateLeft + pw);
  const ay = clamp(anchor.y, plateTop, plateTop + ph);

  // ---- enter: dot pops (26 px, like dot_wipe start) -> ring expands -> rule draws -> plate fades in
  const popT = tm.t;
  const dotScale = popT < 0.1 ? 1.86 * expoOut(popT / 0.1) : 1.86 + (1 - 1.86) * cubicOut((popT - 0.1) / 0.2);
  const ringP = expoOut(progress(tm.t, 0.1, 0.25));
  const ruleP = expoOut(progress(tm.t, 0.14, 0.2));
  const plateP = expoOut(progress(tm.t, 0.2, 0.25));
  const out = (1 - tm.exit) * (1 - hideK); // exit 0.25 s cubic-in

  // rule from the ring edge to the plate anchor
  const dx = ax - dotX;
  const dy = ay - dotY;
  const len = Math.max(1, Math.hypot(dx, dy));
  const ux = dx / len;
  const uy = dy / len;
  const sx = dotX + ux * RING_R;
  const sy = dotY + uy * RING_R;
  const ex = sx + (ax - sx) * ruleP;
  const ey = sy + (ay - sy) * ruleP;
  const rising = s < 0.5 ? 10 : 0;

  return (
    <div style={{position: 'absolute', inset: 0, opacity: out}}>
      <svg width={FW} height={FH} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}} shapeRendering="geometricPrecision">
        <line x1={sx} y1={sy} x2={ex} y2={ey} stroke={C.ivory} strokeOpacity={0.55} strokeWidth={2} />
        <circle cx={dotX} cy={dotY} r={RING_R - 1} fill="none" stroke={C.ivory} strokeOpacity={0.85 * ringP} strokeWidth={2} transform={`translate(${dotX} ${dotY}) scale(${0.35 + 0.65 * ringP}) translate(${-dotX} ${-dotY})`} />
      </svg>
      <Dot size={DOT_D} at={{x: dotX, y: dotY}} scale={dotScale} />
      <div style={{position: 'absolute', left: plateLeft, top: plateTop, width: pw, height: ph, opacity: plateP, transform: `translateY(${(1 - plateP) * rising}px)`}}>
        <Panel radius={18} style={{width: pw, height: ph, display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '0 22px', gap: 16, boxShadow: '0 10px 28px rgba(0,0,0,0.30)'}}>
          <div style={{display: 'flex', flexDirection: 'column', gap: 7, minWidth: 0}}>
            <div style={{fontFamily: F.poppins, fontWeight: 600, fontSize: 34, color: C.ivory, lineHeight: 1.15, whiteSpace: 'nowrap', letterSpacing: '0'}}>{spec.label}</div>
            {spec.sublabel ? (
              <div style={{fontFamily: F.poppins, fontWeight: 500, fontSize: 22, color: C.muteDark, letterSpacing: '0.1em', textTransform: 'uppercase', lineHeight: 1.1, whiteSpace: 'nowrap'}}>{spec.sublabel}</div>
            ) : null}
          </div>
          <div style={{display: 'flex', alignItems: 'center', gap: 16}}>
            {spec.chip ? (
              <div style={{fontFamily: F.poppins, fontWeight: 800, fontSize: 28, color: C.ink, background: C.ivory, borderRadius: 12, padding: '5px 13px', lineHeight: 1.1}}>{spec.chip}</div>
            ) : null}
            {spec.status ? <StatusPill status={spec.status} size={18} /> : null}
          </div>
        </Panel>
      </div>
    </div>
  );
};

/** ball_marker: ring + red dot at the head of the tracked subject, nameplate hanging from it on a 2 px rule. */
export const BallMarker: React.FC<ItemProps<ItemOf<'ball_marker'>>> = ({item, frame, fps, tracks}) => {
  const p = item.props as ItemOf<'ball_marker'>['props'] & {min_y?: number};
  return <MarkerView item={item} frame={frame} fps={fps} tracks={tracks} spec={{track: p.track, label: p.label, sublabel: p.sublabel, status: p.status, ruleLen: 56, minY: p.min_y ?? MARKER_MIN_Y, pill: (p as any).__pill}} />;
};

/** Legacy player_tag, same look as ball_marker (no gold). Rating needs a source (printed in the plate). */
export const PlayerTag: React.FC<ItemProps<ItemOf<'player_tag'>>> = ({item, frame, fps, tracks}) => {
  const p = item.props;
  const sub = [p.pos, p.number !== undefined && p.number !== '' ? String(p.number) : undefined, p.rating?.source].filter(Boolean).join(' · ');
  return (
    <MarkerView
      item={item}
      frame={frame}
      fps={fps}
      tracks={tracks}
      spec={{track: p.track, label: p.name, sublabel: sub || undefined, chip: p.rating?.source ? String(p.rating.value) : undefined, ruleLen: Math.max(24, (p.lift ?? 70) - 14), minY: MARKER_MIN_Y}}
    />
  );
};
