import React, {createContext, useContext} from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {Phase, phase} from '../anim';
import {C, F, STATUS_COLOR} from '../theme';
import type {Club} from '../types';

export type ItemCtxValue = {t0: number; lenF: number; fps: number};
export const ItemCtx = createContext<ItemCtxValue>({t0: 0, lenF: 30, fps: 30});

/** Local frame, length and standard in/out phase of the current item. */
export function useItemPhase(inSec = 0.45, outSec = 0.25): Phase & {frame: number; lenF: number; fps: number; t0: number} {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const ctx = useContext(ItemCtx);
  const p = phase(frame, ctx.lenF, fps, inSec, outSec);
  return {...p, frame, lenF: ctx.lenF, fps, t0: ctx.t0};
}

/** A crisp horizontal hairline that draws in; width is pixel-snapped. */
export const Hairline: React.FC<{
  width: number;
  p: number;
  thickness?: number;
  color?: string;
  fromCenter?: boolean;
  style?: React.CSSProperties;
}> = ({width, p, thickness = 2, color = C.gold, fromCenter = false, style}) => {
  const w = Math.round(width * p);
  return (
    <div style={{width, height: thickness, position: 'relative', ...style}}>
      <div
        style={{
          position: 'absolute',
          top: 0,
          height: thickness,
          width: w,
          left: fromCenter ? Math.round((width - w) / 2) : 0,
          background: color,
        }}
      />
    </div>
  );
};

export const StatusPill: React.FC<{status: string; size?: number; opacity?: number}> = ({status, size = 30, opacity = 1}) => {
  const col = STATUS_COLOR[status] ?? C.amber;
  return (
    <div
      style={{
        display: 'inline-flex',
        alignItems: 'center',
        gap: Math.round(size * 0.3),
        height: Math.round(size * 1.45),
        padding: `0 ${Math.round(size * 0.65)}px`,
        borderRadius: 999,
        background: col,
        color: '#0B0C0F',
        fontFamily: F.label,
        fontWeight: 700,
        fontSize: size,
        letterSpacing: size * 0.14,
        textTransform: 'uppercase',
        opacity,
        whiteSpace: 'nowrap',
      }}
    >
      <span style={{width: Math.round(size * 0.28), height: Math.round(size * 0.28), borderRadius: '50%', background: '#0B0C0F', opacity: 0.75}} />
      {status}
    </div>
  );
};

/** Generic club crest (no real logos): club colour ring + code. */
export const Crest: React.FC<{club: Club; size?: number}> = ({club, size = 88}) => {
  const col = club.color || C.gold;
  return (
    <div
      style={{
        width: size,
        height: size,
        borderRadius: '50%',
        background: C.charcoal,
        border: `${Math.max(3, Math.round(size * 0.05))}px solid ${col}`,
        boxSizing: 'border-box',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        fontFamily: F.display,
        fontSize: Math.round(size * 0.34),
        color: C.ivory,
        letterSpacing: 1,
        flexShrink: 0,
      }}
    >
      {club.code}
    </div>
  );
};

export const Label: React.FC<{children: React.ReactNode; size?: number; color?: string; spacing?: number; weight?: number; style?: React.CSSProperties}> = ({
  children,
  size = 28,
  color = C.gold,
  spacing = 0.18,
  weight = 600,
  style,
}) => (
  <div
    style={{
      fontFamily: F.label,
      fontWeight: weight,
      fontSize: size,
      letterSpacing: size * spacing,
      textTransform: 'uppercase',
      color,
      lineHeight: 1.1,
      whiteSpace: 'nowrap',
      ...style,
    }}
  >
    {children}
  </div>
);

/** Standard card enter/exit motion: rise + fade (expo-out in, cubic-in out). */
export function cardMotion(inP: number, outP: number, rise = 26) {
  return {
    opacity: inP * (1 - outP),
    transform: `translateY(${(1 - inP) * rise - outP * 10}px)`,
  } as React.CSSProperties;
}
