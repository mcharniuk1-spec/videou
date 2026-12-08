import React, {useMemo} from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {cubicOut} from '../anim';
import {fitSize, textWidth} from '../../measure';
import {C, F, ZONES} from '../tokens';
import type {Caption} from '../../types';
import {inRanges} from '../timing';

export const SUB_MAX_W = 840; // centred on x=540 -> right edge <= 960 (Shorts buttons: x>960 empty when y>1000)
const SUB_MAX_SIZE = 108;
const SUB_MIN_SIZE = 64;
const LS = 0.028; // em

/** Splits words into <=2 balanced lines; returns lines of word indices + font size. */
function layout(words: string[]): {lines: number[][]; size: number} {
  const font = (s: number) => `400 ${s}px ${F.impact}`;
  const width = (ws: string[], s: number) => textWidth(ws.join(' '), font(s), s * LS);
  const all = words.map((_, i) => i);
  if (words.length < 2 || width(words, SUB_MAX_SIZE) <= SUB_MAX_W) {
    return {lines: [all], size: fitSize(words.join(' '), F.impact, 400, SUB_MAX_SIZE, SUB_MAX_W, LS, SUB_MIN_SIZE)};
  }
  let best = 1;
  let bestW = Infinity;
  for (let k = 1; k < words.length; k++) {
    const w = Math.max(width(words.slice(0, k), SUB_MAX_SIZE), width(words.slice(k), SUB_MAX_SIZE));
    if (w < bestW) {
      bestW = w;
      best = k;
    }
  }
  const l1 = words.slice(0, best).join(' ');
  const l2 = words.slice(best).join(' ');
  const size = Math.min(
    96,
    fitSize(l1, F.impact, 400, SUB_MAX_SIZE, SUB_MAX_W, LS, SUB_MIN_SIZE),
    fitSize(l2, F.impact, 400, SUB_MAX_SIZE, SUB_MAX_W, LS, SUB_MIN_SIZE),
  );
  return {lines: [all.slice(0, best), all.slice(best)], size};
}

const Card: React.FC<{cap: Caption; f: number; hiMode: 'yellow' | 'white'}> = ({cap, f, hiMode}) => {
  const words = useMemo(() => cap.text.toUpperCase().trim().split(/\s+/), [cap.text]);
  const {lines, size} = useMemo(() => layout(words), [words]);
  const hi = new Set(hiMode === 'white' ? [] : cap.hi ?? []);
  const scale = 1 + 0.06 * (1 - cubicOut(f / 3));
  const opacity = Math.min(1, 0.4 + 0.3 * f);
  // black outline 6-8 px OUTSIDE the glyph: text-stroke is centred on the edge, so the stroke width is twice the visible outline
  const outline = Math.min(8, Math.max(6, Math.round(size * 0.07)));
  const stroke = outline * 2;
  return (
    <div
      style={{
        position: 'absolute',
        left: 0,
        top: ZONES.subBand.y0,
        width: 1080,
        height: ZONES.subBand.y1 - ZONES.subBand.y0,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
      }}
    >
      <div
        style={{
          transform: `scale(${scale})`,
          opacity,
          textAlign: 'center',
          filter: 'drop-shadow(0px 6px 12px rgba(0,0,0,0.45))',
          fontFamily: F.impact,
          fontWeight: 400,
          fontSize: size,
          lineHeight: 1.06,
          letterSpacing: `${LS}em`,
          textTransform: 'uppercase',
          color: '#FFFFFF',
          WebkitTextStroke: `${stroke}px #000000`,
          paintOrder: 'stroke fill',
          strokeLinejoin: 'round',
          strokeLinecap: 'round',
          whiteSpace: 'nowrap',
        }}
      >
        {lines.map((idxs, li) => (
          <div key={li}>
            {idxs.map((wi, k) => (
              <React.Fragment key={wi}>
                {k > 0 ? ' ' : ''}
                <span style={hi.has(wi) ? {color: C.subHi} : undefined}>{words[wi]}</span>
              </React.Fragment>
            ))}
          </div>
        ))}
      </div>
    </div>
  );
};

/** Impact subtitles (owner rule v13 #1: plain white, black outline, ALL CAPS, no glow; the highlighted number/name is pale yellow #FFE14D per the same rule, or plain white with `hi="white"`). `hidden` = ranges in seconds where they are suppressed (interludes, quiz phases). */
export const Subtitles: React.FC<{captions: Caption[]; hidden?: [number, number][]; hi?: 'yellow' | 'white'}> = ({captions, hidden = [], hi = 'yellow'}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  if (hidden.length && inRanges(frame / fps, hidden)) return null;
  let active: Caption | null = null;
  let start = 0;
  for (const c of captions) {
    const s = Math.round(c.t0 * fps);
    const e = Math.max(s + 1, Math.round(c.t1 * fps));
    if (frame >= s && frame < e) {
      // latest-started caption wins on overlap
      if (!active || s >= start) {
        active = c;
        start = s;
      }
    }
  }
  if (!active) return null;
  return <Card cap={active} f={frame - start} hiMode={hi} />;
};
