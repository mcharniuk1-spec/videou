import React from 'react';
import {C, F, STATUS_COLOR} from '../tokens';
import {textWidth} from '../../measure';

/** Status pill colours: the shared tokens.ts STATUS_COLOR (single map, same one HookTitle uses). */
export const PILL_COLOR: Record<string, string> = STATUS_COLOR;

/** Rendered width in px of a pill (for layout maths). */
export function statusPillWidth(status: string, size = 22): number {
  const tw = textWidth(status.toUpperCase(), `600 ${size}px ${F.poppins}`, size * 0.14);
  return Math.round(tw + size * 0.4 + size * 0.4 + size * 1.6 + 4);
}

/** Outline pill: thin ring in status colour, small dot, tracked caps. No fill, no glow. */
export const StatusPill: React.FC<{status: string; size?: number; solid?: boolean}> = ({status, size = 22, solid = false}) => {
  const col = PILL_COLOR[status] ?? C.muteDark;
  return (
    <span
      style={{
        display: 'inline-flex',
        alignItems: 'center',
        gap: size * 0.4,
        fontFamily: F.poppins,
        fontWeight: 600,
        fontSize: size,
        letterSpacing: '0.14em',
        textTransform: 'uppercase',
        color: solid ? C.ink : col,
        background: solid ? col : 'transparent',
        border: `2px solid ${col}`,
        borderRadius: size * 1.6,
        padding: `${size * 0.28}px ${size * 0.8}px`,
        lineHeight: 1,
        whiteSpace: 'nowrap',
        boxSizing: 'content-box',
      }}
    >
      <span style={{width: size * 0.42, height: size * 0.42, borderRadius: '50%', background: solid ? C.ink : col}} />
      {status}
    </span>
  );
};
