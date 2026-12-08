import React from 'react';
import {C, F, W} from './tokens';
import {Dot} from './Dot';
import {fontReport} from '../fonts';
import {useItemTime} from './useItemTime';
import type {DotItem} from './types';

/** Tracked micro-label style (header / counter / kickers). */
export const microStyle = (size = 22, color: string = C.muteDark, opacity = 0.7): React.CSSProperties => ({
  fontFamily: F.poppins,
  fontWeight: 500,
  fontSize: size,
  letterSpacing: '0.18em',
  textTransform: 'uppercase',
  color,
  opacity,
  whiteSpace: 'nowrap',
});

/**
 * Placeholder drawn by a STUB component ONLY when item.props.__debug is truthy; otherwise stubs render null,
 * so an unfinished component can never leak a placeholder into a real video.
 */
export const DebugStub: React.FC<{item: DotItem; name: string; y?: number}> = ({item, name, y = 640}) => {
  const p: any = item.props ?? {};
  const tm = useItemTime(item);
  if (!p.__debug) return null;
  const fr = fontReport();
  return (
    <div style={{position: 'absolute', left: 72, top: y, width: W - 144, opacity: tm.a}}>
      <div style={{...microStyle(24, C.muteDark, 1)}}>
        {name} · stub · {tm.t.toFixed(2)}s
      </div>
      <div style={{display: 'flex', alignItems: 'flex-end', gap: 6, marginTop: 8}}>
        <span style={{fontFamily: F.poppins, fontWeight: 800, fontSize: 170, lineHeight: 1, color: C.ivory, letterSpacing: '-0.02em'}}>{String(p.hero ?? p.kind ?? name).slice(0, 9)}</span>
        <div style={{paddingBottom: 26}}>
          <Dot size={34} />
        </div>
      </div>
      <div style={{fontFamily: F.poppins, fontWeight: 400, fontSize: 30, color: C.ivory70}}>Poppins 400 / </div>
      <div style={{fontFamily: F.poppins, fontWeight: 600, fontSize: 30, color: C.ivory}}>Poppins 600 / fonts ok={String(fr.ok)} · faces loaded {fr.faces.filter((f) => f.status === 'loaded').length}/{fr.faces.length}</div>
    </div>
  );
};
