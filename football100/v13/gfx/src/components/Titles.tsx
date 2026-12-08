import React, {useMemo} from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {easeOutExpo, seg} from '../anim';
import {fitSize} from '../measure';
import {C, F} from '../theme';
import {Hairline, Label, useItemPhase} from './common';

export const Watermark: React.FC = () => (
  <div style={{position: 'absolute', left: 56, top: 150, display: 'flex', alignItems: 'center', gap: 14, opacity: 0.4}}>
    <div style={{width: 30, height: 2, background: C.gold}} />
    <div
      style={{
        fontFamily: F.label,
        fontWeight: 600,
        fontSize: 26,
        letterSpacing: 6,
        color: C.ivory,
        textShadow: '0 1px 5px rgba(0,0,0,0.65)',
        whiteSpace: 'nowrap',
      }}
    >
      ABOUT FOOTBALL
    </div>
  </div>
);

const stroked = (size: number): React.CSSProperties => ({
  fontFamily: F.impact,
  fontWeight: 400,
  fontSize: size,
  lineHeight: 1.04,
  letterSpacing: '0.028em',
  textTransform: 'uppercase',
  color: '#FFFFFF',
  WebkitTextStroke: `${Math.max(12, Math.round(size * 0.1))}px #000000`,
  paintOrder: 'stroke fill',
  strokeLinejoin: 'round',
  whiteSpace: 'nowrap',
});

export const HookTitle: React.FC<{lines?: string[]; text?: string; kicker?: string; hi?: number[]; y?: number}> = ({lines, text, kicker, hi, y = 360}) => {
  const {frame, inP, outP, fps} = useItemPhase(0.4, 0.2);
  const L = useMemo(() => (lines && lines.length ? lines : (text ?? '').split('\n')).slice(0, 2).map((s) => s.toUpperCase().trim()), [lines, text]);
  const size = useMemo(() => Math.min(...L.map((s) => fitSize(s, F.impact, 400, 124, 940, 0.028, 60))), [L]);
  const hiSet = new Set(hi ?? []);
  let wi = -1;
  const lineP = easeOutExpo(seg(frame, 0, 0.32 * fps));
  const vis = 1 - outP;
  return (
    <div style={{position: 'absolute', left: 0, top: y, width: 1080, display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: vis}}>
      {kicker ? (
        <div style={{opacity: easeOutExpo(seg(frame, 2, 8)), marginBottom: 14}}>
          <Label size={30} spacing={0.3} color={C.gold}>
            {kicker}
          </Label>
        </div>
      ) : null}
      <Hairline width={520} p={lineP} fromCenter />
      <div style={{height: 26}} />
      <div style={{filter: 'drop-shadow(0px 8px 12px rgba(0,0,0,0.5))', display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
        {L.map((ln, i) => {
          const p = easeOutExpo(seg(frame, 3 + i * 4, 0.4 * fps));
          return (
            <div key={i} style={{...stroked(size), opacity: p, transform: `translateY(${(1 - p) * 34}px)`}}>
              {ln.split(/\s+/).map((w, k) => {
                wi++;
                return (
                  <React.Fragment key={k}>
                    {k > 0 ? ' ' : ''}
                    <span style={hiSet.has(wi) ? {color: C.paleYellow} : undefined}>{w}</span>
                  </React.Fragment>
                );
              })}
            </div>
          );
        })}
      </div>
      <div style={{height: 26}} />
      <Hairline width={520} p={lineP} fromCenter />
    </div>
  );
};

export const EndCard: React.FC<{title?: string; sub?: string}> = ({title = 'ABOUTFOOTBALL.UK', sub = 'More football stories'}) => {
  const {frame, fps, lenF} = useItemPhase();
  const fade = easeOutExpo(seg(frame, 0, 0.35 * fps));
  const tIn = easeOutExpo(seg(frame, 5, 0.45 * fps));
  const lineP = easeOutExpo(seg(frame, 8, 0.4 * fps));
  const sIn = easeOutExpo(seg(frame, 12, 0.4 * fps));
  const size = fitSize(title.toUpperCase(), F.impact, 400, 112, 900, 0.02, 50);
  const outF = Math.max(2, Math.round(0.2 * fps));
  const out = seg(frame, lenF - outF, outF);
  const vis = fade * (1 - out);
  return (
    <>
      <div
        style={{
          position: 'absolute',
          inset: 0,
          opacity: vis,
          background: 'radial-gradient(ellipse 85% 70% at 50% 46%, rgba(11,12,15,0.62) 0%, rgba(11,12,15,0.78) 55%, rgba(11,12,15,0.90) 100%)',
        }}
      />
      <div
        style={{
          position: 'absolute',
          left: 0,
          top: 740,
          width: 1080,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          opacity: 1 - out,
        }}
      >
        <div
          style={{
            fontFamily: F.impact,
            fontSize: size,
            letterSpacing: '0.02em',
            color: C.ivory,
            textShadow: '0 6px 18px rgba(0,0,0,0.55)',
            opacity: tIn,
            transform: `translateY(${(1 - tIn) * 30}px)`,
            whiteSpace: 'nowrap',
          }}
        >
          {title.toUpperCase()}
        </div>
        <div style={{height: 30}} />
        <Hairline width={380} p={lineP} fromCenter />
        <div style={{height: 28}} />
        <div style={{opacity: sIn, transform: `translateY(${(1 - sIn) * 14}px)`}}>
          <Label size={38} spacing={0.3} color={C.ivory70} weight={500}>
            {sub}
          </Label>
        </div>
      </div>
    </>
  );
};
