import React from 'react';
import {C} from './tokens';

export type DotProps = {
  /** diameter in px (the filled circle) */
  size: number;
  color?: string;
  /** optional thin ring around the dot: ring={{gap:10,width:2,opacity:0.9}} -> outer diameter size+2*(gap+width) */
  ring?: {gap?: number; width?: number; opacity?: number; color?: string} | boolean;
  /** absolute placement by CENTRE (px in the 1080x1920 frame). Omit for inline use. */
  at?: {x: number; y: number};
  opacity?: number;
  scale?: number;
  style?: React.CSSProperties;
};

/**
 * The canonical red dot: a perfect SVG circle (no glow, no shadow, no gradient), optional thin ring.
 * Use it everywhere a "dot" appears so size/colour never drift from the token.
 */
export const Dot: React.FC<DotProps> = ({size, color = C.dot, ring, at, opacity = 1, scale = 1, style}) => {
  const rg = ring === true ? {} : ring || null;
  const gap = rg ? rg.gap ?? Math.max(6, Math.round(size * 0.45)) : 0;
  const rw = rg ? rg.width ?? 2 : 0;
  const box = size + 2 * (gap + rw);
  const c = box / 2;
  const base: React.CSSProperties = {display: 'block', overflow: 'visible', opacity, transform: scale !== 1 ? `scale(${scale})` : undefined};
  const place: React.CSSProperties = at ? {position: 'absolute', left: at.x - c, top: at.y - c} : {};
  return (
    <svg width={box} height={box} viewBox={`0 0 ${box} ${box}`} style={{...base, ...place, ...style}} shapeRendering="geometricPrecision">
      {rg ? <circle cx={c} cy={c} r={size / 2 + gap + rw / 2} fill="none" stroke={rg.color ?? color} strokeWidth={rw} strokeOpacity={rg.opacity ?? 0.9} /> : null}
      <circle cx={c} cy={c} r={size / 2} fill={color} />
    </svg>
  );
};
