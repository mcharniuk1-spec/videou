// HUD lane shared kit: DOT panel, kicker, rules, text fitting, card motion. No randomness, no Date.
import React from 'react';
import {C, F} from '../tokens';
import {Dot} from '../Dot';
import {fitSize, textWidth} from '../../measure';
import type {ItemTime} from '../timing';

/** Cards sit on the DOT margin: x 72..1008. */
export const CARD_X = 72;
export const CARD_W = 936;
export const CARD_PAD = 38;

export const PANEL_BORDER = '1.5px solid rgba(244,241,234,0.10)';
export const PANEL_SHADOW = '0 18px 44px rgba(0,0,0,0.30)'; // plain dark drop shadow, no glow

/** Ink panel, 86 % opacity, radius 24, thin hairline border. */
export const Panel: React.FC<{style?: React.CSSProperties; children?: React.ReactNode; radius?: number}> = ({style, children, radius = 24}) => (
  <div
    style={{
      background: C.inkPanel,
      borderRadius: radius,
      border: PANEL_BORDER,
      boxShadow: PANEL_SHADOW,
      boxSizing: 'border-box',
      position: 'relative',
      overflow: 'hidden',
      ...style,
    }}
  >
    {children}
  </div>
);

/** Tracked micro label (Poppins SemiBold caps). */
export const Micro: React.FC<{children: React.ReactNode; size?: number; color?: string; weight?: number; spacing?: number; style?: React.CSSProperties}> = ({
  children,
  size = 24,
  color = C.muteDark,
  weight = 600,
  spacing = 0.18,
  style,
}) => (
  <div style={{fontFamily: F.poppins, fontWeight: weight, fontSize: size, letterSpacing: `${spacing}em`, textTransform: 'uppercase', color, lineHeight: 1.1, whiteSpace: 'nowrap', ...style}}>{children}</div>
);

/** Kicker: red dot + tracked label. */
export const Kicker: React.FC<{children: React.ReactNode; size?: number; color?: string}> = ({children, size = 24, color = C.ivory70}) => (
  <div style={{display: 'flex', alignItems: 'center', gap: 14}}>
    <Dot size={Math.round(size * 0.42)} />
    <Micro size={size} color={color} weight={600} spacing={0.2}>
      {children}
    </Micro>
  </div>
);

/** Thin rule that draws left to right. p 0..1. */
export const DrawRule: React.FC<{width: number; p: number; thickness?: number; color?: string; style?: React.CSSProperties}> = ({width, p, thickness = 2, color = C.ivory40, style}) => (
  <div style={{position: 'relative', width, height: thickness, ...style}}>
    <div style={{position: 'absolute', left: 0, top: 0, height: thickness, width: Math.round(width * p), background: color}} />
  </div>
);

/** Footer: hairline + source line (+ optional right text). */
export const Footer: React.FC<{children: React.ReactNode; right?: React.ReactNode; marginTop?: number}> = ({children, right, marginTop = 24}) => (
  <div style={{marginTop, paddingTop: 16, borderTop: `1.5px solid ${C.hairDark}`, display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 20}}>
    <Micro size={22} color={C.muteDark} weight={500} spacing={0.1} style={{textTransform: 'none'}}>
      {children}
    </Micro>
    {right ? (
      <Micro size={20} color={C.muteDark} weight={500} spacing={0.14}>
        {right}
      </Micro>
    ) : null}
  </div>
);

/** Standard card enter/exit: rise + fade (expo-out in, cubic-in out). No overshoot. */
export function cardMotion(tm: ItemTime, rise = 26): React.CSSProperties {
  return {opacity: tm.a, transform: `translateY(${(1 - tm.enter) * rise - tm.exit * 10}px)`};
}

/** Poppins ExtraBold fit: largest size <= max that fits maxW on one line. */
export const fitHero = (text: string, max: number, maxW: number, min = 40, weight = 800, trackEm = -0.02) => fitSize(text, F.poppins, weight, max, maxW, trackEm, min);
export {textWidth};

/** Parse "61 %", "€130M", "2.9", "4 draws" -> {pre, num, dec, post}; num=null if no number. */
export function parseNumeric(s: string): {pre: string; num: number | null; dec: number; post: string} {
  const m = /^([^0-9-]*)(-?\d+(?:\.\d+)?)(.*)$/.exec(s);
  if (!m) return {pre: s, num: null, dec: 0, post: ''};
  const dec = (m[2].split('.')[1] ?? '').length;
  return {pre: m[1], num: parseFloat(m[2]), dec, post: m[3]};
}

export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const smoothstep = (x: number) => {
  const t = x < 0 ? 0 : x > 1 ? 1 : x;
  return t * t * (3 - 2 * t);
};
