// TYPE lane: end_card = DOT end card (refs B_33s5, A_30s0): ABOUT FOOTBALL + red full stop, tagline, aboutfootball.uk,
// on ink with a faint dot grid. <= 1.2 s: in 0.25 / hold / out 0.25. The out is the FIRST-FRAME ECHO: the panel dissolves to
// the footage underneath, and the builder must put the frame-1 crop (hook shot) there so the Short loops (props.echo=false disables).
import React from 'react';
import {useVideoConfig} from 'remotion';
import {C, F} from '../tokens';
import {END_FADE_DEFAULT_S} from '../timing';
import {clamp01, cubicInOut, cubicOut} from '../anim';
import type {ItemOf, ItemProps} from '../types';
import {HeroBlock, blockGeom, heroTimes, type BlockSpec} from './HeroBlock';
import {layoutHero, strWidth} from './layout';
import {Backdrop} from './Interlude';

type Extra = {echo?: boolean; url?: string; sub2?: string; fade_out_s?: number};

export const EndCard: React.FC<ItemProps<ItemOf<'end_card'>>> = ({item, frame, fps}) => {
  const p = item.props as ItemOf<'end_card'>['props'] & Extra;
  const t = frame / fps - item.t;
  const len = item.len;
  const title = (p.title ?? 'ABOUT FOOTBALL').trim();
  const tagline = p.sub ?? 'More football stories.';
  const url = p.url ?? 'aboutfootball.uk';
  const echo = p.echo !== false;
  const tw = title.split(/\s+/);
  const tlines = tw.length > 1 ? [tw[0], tw.slice(1).join(' ')] : [title];
  const layout = layoutHero(title, {lines: tlines, maxSize: 150, floor: 64, dot: 'period'});
  const spec: BlockSpec = {sub: tagline, rule: true, echoes: 0};
  const g = blockGeom(layout, spec);
  const left = 72;
  const sub2 = p.sub2 ? p.sub2.replace(/\.+$/, '') : '';
  const urlGap = sub2 ? 190 : 86;
  const top = 860 - (g.subBase + urlGap) / 2 - g.capTop / 2;
  const inP = cubicOut(clamp01(t / 0.25));
  // G10: the dissolve (props.fade_out_s, default 0.45 s) ENDS on the last frame: alpha 0 there, so the last video frame is exactly the
  // loop-echo footage (the builder freezes the frame-0 picture under it). The last frame is the earlier of the item's last frame and the
  // composition's last frame (frame-exact, no sub-frame rounding left over).
  const {durationInFrames} = useVideoConfig();
  const OUT_S = Math.max(0.1, Math.min(len * 0.6, typeof p.fade_out_s === 'number' && Number.isFinite(p.fade_out_s) ? p.fade_out_s : END_FADE_DEFAULT_S));
  const itemLastF = Math.ceil((item.t + len) * fps - 1e-6) - 1;
  const lastF = Math.min(durationInFrames - 1, itemLastF);
  const lastT = lastF / fps - item.t;
  const outP = echo ? cubicInOut(clamp01((t - (lastT - OUT_S)) / OUT_S)) : 0;
  const panel = inP * (1 - outP);
  const tl = t; // content starts with the panel
  const T = heroTimes(layout);
  const up = cubicOut(clamp01((tl - Math.min(0.35, T.tSub + 0.1)) / 0.3));
  const urlY = top + g.subBase + urlGap;
  return (
    <div style={{position: 'absolute', inset: 0}}>
      <div style={{position: 'absolute', inset: 0, opacity: panel}}>
        <Backdrop theme="ink" />
        {/* faint halftone: dots grow toward the bottom-right corner (ref A_30s0 halftone) */}
        <div
          style={{
            position: 'absolute',
            inset: 0,
            backgroundImage: 'radial-gradient(circle, rgba(244,241,234,0.16) 7px, rgba(244,241,234,0) 7.6px)',
            backgroundSize: '28px 28px',
            WebkitMaskImage: 'radial-gradient(ellipse 85% 55% at 100% 100%, rgba(0,0,0,1) 0%, rgba(0,0,0,0) 100%)',
            maskImage: 'radial-gradient(ellipse 85% 55% at 100% 100%, rgba(0,0,0,1) 0%, rgba(0,0,0,0) 100%)',
          }}
        />
      </div>
      <HeroBlock layout={layout} spec={spec} theme="ink" onFootage={false} left={left} top={top} tl={tl} lenS={echo ? lastT : len} exitS={echo ? OUT_S : 0.2} />
      {up > 0 ? (
        <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{position: 'absolute', left: 0, top: 0, overflow: 'visible', opacity: 1 - (echo ? outP : cubicInOut(clamp01((t - (len - 0.2)) / 0.2)))}}>
          {sub2 ? (
            <g style={{opacity: up}}>
              <rect x={left} y={urlY - 128} width={(1008 - left) * up} height={1.5} fill={C.ivory} fillOpacity={0.4} />
              <text x={left} y={urlY - 56} fill={C.ivory} fontFamily={F.poppins} fontWeight={800} fontSize={52} letterSpacing={-1}>
                {sub2}
              </text>
              <circle cx={left + strWidth(sub2, 52, -1, 800) + 11} cy={urlY - 56 - 6} r={6.5} fill={C.dot} />
            </g>
          ) : null}
          <text x={left} y={urlY + (1 - up) * 10} fill={C.ivory} style={{opacity: up}} fontFamily={F.poppins} fontWeight={600} fontSize={34} letterSpacing={0.5}>
            {url}
          </text>
        </svg>
      ) : null}
    </div>
  );
};
