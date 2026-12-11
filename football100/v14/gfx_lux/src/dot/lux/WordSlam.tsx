// v15 KINETIC WORD SLAM: key phrase words hit the screen one by one (scale 2.4 -> 1 in 5 frames, motion blur), the stack shakes on
// each impact and a short flash marks the hit. Use on the 2-4 words the voice stresses (sync `at` to word times).
// props: {words: string[] (1-4, required), at?: number[] (seconds from item.t per word; default step_s apart), step_s?: 0.22,
//         y?: 820 (stack centre), max_size?: 230, accent?: number (index of the word in the dot colour, default last),
//         shake?: true, flash?: 0.35 (peak white flash opacity per hit, 0 = off), veil?: 0.35 (dark veil behind the stack)}
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {C, F} from '../tokens';
import {clamp01, cubicIn, cubicOut, expoOut} from '../anim';
import {rawWidth} from '../type/layout';
import type {ItemProps} from '../types';

const HIT_S = 5 / 30;

export const WordSlam: React.FC<ItemProps<any>> = ({item, frame, fps}) => {
  const p = item.props || {};
  const words: string[] = (p.words ?? []).map((w: string) => String(w).toUpperCase());
  if (!words.length) return null;
  const tl = frame / fps - item.t;
  const step = p.step_s ?? 0.22;
  const at: number[] = words.map((_, i) => (Array.isArray(p.at) && typeof p.at[i] === 'number' ? p.at[i] : i * step));
  const maxSize = p.max_size ?? 230;
  const sizes = words.map((w) => Math.min(maxSize, Math.floor((100 * 936) / Math.max(1, rawWidth(w, 100)))));
  const lineH = sizes.map((s) => s * 0.96);
  const total = lineH.reduce((a, b) => a + b, 0);
  const cy = p.y ?? 820;
  let y = cy - total / 2;
  const accent = p.accent ?? words.length - 1;
  const exit = cubicIn(clamp01((tl - (item.len - 0.22)) / 0.22));
  // shake: decaying deterministic jitter after the latest hit
  let shake = 0, sx = 0, sy = 0, flash = 0;
  for (let i = 0; i < words.length; i++) {
    const dt = tl - (at[i] + HIT_S);
    if (dt >= 0 && dt < 0.3) {
      const k = Math.exp(-dt * 16);
      shake = Math.max(shake, k);
      flash = Math.max(flash, (p.flash ?? 0.35) * Math.exp(-dt * 22));
    }
  }
  if (p.shake !== false && shake > 0.01) {
    const f = frame;
    sx = Math.sin(f * 2.7) * 14 * shake;
    sy = Math.cos(f * 3.9) * 10 * shake;
  }
  const veil = (p.veil ?? 0.35) * cubicOut(clamp01((tl + 0.05) / 0.2)) * (1 - exit);
  const rows = words.map((w, i) => {
    const s = sizes[i];
    const top = y;
    y += lineH[i];
    const pr = clamp01((tl - at[i]) / HIT_S);
    if (tl < at[i]) return null;
    const e = expoOut(pr);
    const sc = 2.4 - 1.4 * e;
    const blur = (1 - e) * 16;
    return (
      <div key={i} style={{position: 'absolute', top, left: 0, width: 1080, height: lineH[i], display: 'flex', justifyContent: 'center', alignItems: 'flex-end'}}>
        <span style={{fontFamily: F.poppins, fontWeight: 800, fontSize: s, lineHeight: 1, color: i === accent ? C.dot : C.ivory, opacity: Math.min(1, pr * 2.5) * (1 - exit),
          transform: `scale(${sc.toFixed(4)})`, filter: `blur(${blur.toFixed(2)}px)`, textShadow: '0 8px 36px rgba(0,0,0,0.6)', letterSpacing: -0.01 * s}}>{w}</span>
      </div>
    );
  });
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{background: `radial-gradient(ellipse 80% 45% at 50% ${(cy / 1920) * 100}%, rgba(7,7,7,${(veil * 1.4).toFixed(3)}) 0%, rgba(7,7,7,${veil.toFixed(3)}) 70%)`}} />
      <AbsoluteFill style={{transform: `translate(${sx.toFixed(2)}px, ${sy.toFixed(2)}px)`}}>{rows}</AbsoluteFill>
      {flash > 0.01 ? <AbsoluteFill style={{background: `rgba(255,255,255,${flash.toFixed(3)})`}} /> : null}
    </AbsoluteFill>
  );
};
