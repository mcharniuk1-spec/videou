import React, {useContext, useMemo} from 'react';
import {useCurrentFrame} from 'remotion';
import {clamp01, countUp, easeInOutCubic, easeOutCubic, easeOutExpo, seg} from '../anim';
import {fitSize, textWidth} from '../measure';
import {buildTrack} from '../track';
import {C, F, panelStyle, RIGHT_FREE_X, RIGHT_FREE_Y, SAFE} from '../theme';
import type {Club, SubjectTrack} from '../types';
import {Hairline, Label, useItemPhase} from './common';

export const TracksCtx = React.createContext<SubjectTrack[]>([]);

const ClubTab: React.FC<{club: Club}> = ({club}) => (
  <div
    style={{
      width: 9,
      height: 58,
      borderRadius: 4,
      background: club.color || C.gold,
      boxShadow: 'inset 0 0 0 1px rgba(244,239,230,0.22)',
      flexShrink: 0,
    }}
  />
);

const Code: React.FC<{children: React.ReactNode; align?: 'left' | 'right'; size?: number}> = ({children, align = 'left', size = 46}) => (
  <div style={{fontFamily: F.display, fontSize: size, color: C.ivory, letterSpacing: 1.5, textAlign: align, minWidth: 84, lineHeight: 1}}>{children}</div>
);

// ---------------------------------------------------------------- scorebug
export const Scorebug: React.FC<{
  home: Club;
  away: Club;
  score: [number, number];
  scoreFrom?: [number, number];
  clock?: string;
  clockFrom?: number;
  comp?: string;
  y?: number;
}> = ({home, away, score, scoreFrom, clock, clockFrom = 0, comp, y = 206}) => {
  const {frame, fps, inP, outP, a} = useItemPhase(0.5, 0.25);
  const cStart = Math.round(0.35 * fps);
  const cDur = Math.round(0.7 * fps);
  const cp = seg(frame, cStart, cDur);
  const from = scoreFrom ?? [0, 0];
  const h = Math.round(countUp(from[0], score[0], cp));
  const aw = Math.round(countUp(from[1], score[1], cp));
  let clockText = clock ?? '';
  const m = /^(\d+)(\+\d+)?'?$/.exec(clockText.trim());
  if (m) {
    const minute = Math.round(countUp(clockFrom, parseInt(m[1], 10), cp));
    clockText = `${minute}${m[2] ?? ''}'`;
  }
  const slide = (1 - inP) * 100;
  return (
    <div
      style={{
        position: 'absolute',
        left: SAFE.x0,
        top: y,
        transform: `translateX(calc(${-slide}% - ${(1 - inP) * 64 + outP * 40}px))`,
        opacity: a === 0 ? 0 : Math.min(1, a * 2.2),
      }}
    >
      <div style={{...panelStyle, height: 98, borderRadius: 22, display: 'flex', alignItems: 'center', padding: '0 26px', gap: 16, position: 'relative', overflow: 'hidden'}}>
        <div style={{position: 'absolute', left: 0, top: 0, width: Math.round(560 * easeOutExpo(seg(frame, 2, 14))), height: 2, background: C.gold, opacity: 0.85}} />
        <ClubTab club={home} />
        <Code>{home.code}</Code>
        <div style={{display: 'flex', alignItems: 'center', gap: 14, fontFamily: F.display, fontSize: 64, color: C.ivory, lineHeight: 1, minWidth: 150, justifyContent: 'center'}}>
          <span style={{minWidth: 40, textAlign: 'right'}}>{h}</span>
          <span style={{width: 18, height: 3, background: C.gold, display: 'block'}} />
          <span style={{minWidth: 40, textAlign: 'left'}}>{aw}</span>
        </div>
        <Code align="right">{away.code}</Code>
        <ClubTab club={away} />
        {clock ? (
          <>
            <div style={{width: 1, height: 56, background: C.hair, margin: '0 6px'}} />
            <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', minWidth: 84, gap: 3}}>
              {comp ? (
                <Label size={19} spacing={0.2} color={C.ivory55} weight={500}>
                  {comp}
                </Label>
              ) : null}
              <div style={{fontFamily: F.label, fontWeight: 700, fontSize: 42, color: C.gold, letterSpacing: 1.5, lineHeight: 1, fontVariantNumeric: 'tabular-nums'}}>{clockText}</div>
            </div>
          </>
        ) : null}
      </div>
    </div>
  );
};

// ------------------------------------------------------------- goal banner
export const GoalBanner: React.FC<{
  scorer: string;
  minute?: string;
  assist?: string;
  home?: Club;
  away?: Club;
  score?: [number, number];
  label?: string;
  y?: number;
}> = ({scorer, minute, assist, home, away, score, label = 'GOAL', y = 330}) => {
  const {frame, fps, lenF, outP} = useItemPhase();
  const wipe = easeInOutCubic(seg(frame, 4, 0.42 * fps));
  const txt = easeOutExpo(seg(frame, 9, 0.45 * fps));
  const outF = Math.max(2, Math.round(0.25 * fps));
  const wipeOut = easeInOutCubic(seg(frame, lenF - outF, outF));
  const name = scorer.toUpperCase();
  const size = useMemo(() => fitSize(name, F.display, 400, 92, 520, 0.01, 40), [name]);
  const clipRight = (1 - wipe) * 100;
  const clipLeft = wipeOut * 100;
  const W = SAFE.x1 - SAFE.x0;
  return (
    <div style={{position: 'absolute', left: SAFE.x0, top: y, width: W}}>
      <div style={{position: 'absolute', left: Math.round(W * wipeOut), top: 0, width: Math.round(W * easeOutExpo(seg(frame, 0, 0.28 * fps)) * (1 - wipeOut)), height: 2, background: C.gold, zIndex: 2}} />
      <div style={{clipPath: `inset(0 ${clipRight}% 0 ${clipLeft}%)`}}>
        <div style={{...panelStyle, height: 190, display: 'flex', alignItems: 'center', padding: '0 34px', gap: 28, position: 'relative', overflow: 'hidden'}}>
          <div style={{opacity: txt, transform: `translateY(${(1 - txt) * 16}px)`, width: 170, display: 'flex', flexDirection: 'column', alignItems: 'flex-start', gap: 6}}>
            <Label size={30} spacing={0.32} color={C.gold}>
              {label}
            </Label>
            {minute ? <div style={{fontFamily: F.display, fontSize: 98, color: C.ivory, lineHeight: 0.95}}>{minute}</div> : null}
          </div>
          <div style={{width: 2, height: 118, background: C.hair, flexShrink: 0}} />
          <div style={{flex: 1, minWidth: 0, opacity: txt, transform: `translateY(${(1 - txt) * 18}px)`, display: 'flex', flexDirection: 'column', gap: 10}}>
            <div style={{fontFamily: F.display, fontSize: size, color: C.ivory, lineHeight: 1, letterSpacing: '0.01em', whiteSpace: 'nowrap'}}>{name}</div>
            {assist ? (
              <Label size={32} spacing={0.14} color={C.ivory70} weight={500}>
                Assist <span style={{color: C.gold}}>·</span> {assist}
              </Label>
            ) : null}
          </div>
          {score && home && away ? (
            <div style={{opacity: txt, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 6, flexShrink: 0}}>
              <div style={{fontFamily: F.display, fontSize: 80, color: C.ivory, lineHeight: 0.95, display: 'flex', gap: 12, alignItems: 'center'}}>
                <span>{score[0]}</span>
                <span style={{width: 16, height: 3, background: C.gold}} />
                <span>{score[1]}</span>
              </div>
              <Label size={24} spacing={0.2} color={C.ivory70} weight={500}>
                {home.code} · {away.code}
              </Label>
            </div>
          ) : null}
        </div>
      </div>
    </div>
  );
};

// -------------------------------------------------------------- player tag
export const PlayerTag: React.FC<{
  track: string;
  name: string;
  number?: string | number;
  pos?: string;
  rating?: {value: string | number; source: string};
  lift?: number;
}> = ({track: trackId, name, number, pos, rating, lift = 70}) => {
  const {frame, fps, t0, inP, outP, a} = useItemPhase(0.4, 0.22);
  const tracks = useContext(TracksCtx);
  const st = tracks.find((s) => s.id === trackId);
  const fn = useMemo(() => buildTrack(st, 0.16), [st]);
  const nm = name.toUpperCase();
  const dims = useMemo(() => {
    const nameW = textWidth(nm, `600 36px ${F.label}`, 36 * 0.07);
    const numW = number !== undefined && number !== '' ? textWidth(String(number), `400 34px ${F.display}`, 0) + 26 : 0;
    const posW = pos ? textWidth(pos.toUpperCase(), `600 22px ${F.label}`, 22 * 0.16) + 14 : 0;
    const ratW = rating ? textWidth(String(rating.value), `400 30px ${F.display}`, 0) + 28 + 10 : 0;
    const w = Math.round(26 + numW + nameW + posW + ratW + 26 + (numW ? 12 : 0) + (posW ? 12 : 0) + (ratW ? 12 : 0));
    return {w, nameW, numW, posW, ratW};
  }, [nm, number, pos, rating]);
  if (!fn) return null;
  const tAbs = t0 + frame / fps;
  const p = fn(tAbs);
  const px = p.cx * 1080;
  const headY = (p.cy - p.h / 2) * 1920 - 10;
  const capH = 66;
  const lineLen = Math.round(lift * easeOutExpo(seg(frame, 0, 0.3 * fps)));
  const capTopRaw = headY - lineLen - capH;
  const capTop = Math.max(SAFE.y0, Math.min(SAFE.y1 - capH, capTopRaw));
  const capBottom = capTop + capH;
  const maxRight = capBottom > RIGHT_FREE_Y ? RIGHT_FREE_X : SAFE.x1;
  const left = Math.max(SAFE.x0, Math.min(maxRight - dims.w, px - dims.w / 2));
  const lineX = Math.max(left + 30, Math.min(left + dims.w - 30, px));
  const lineTop = capBottom;
  const lineH = Math.max(0, headY - capBottom);
  const capIn = easeOutExpo(seg(frame, 5, 0.3 * fps));
  return (
    <div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1920, opacity: a === 0 ? 0 : Math.min(1, a * 2.5)}}>
      {/* leader line */}
      <div style={{position: 'absolute', left: 0, top: 0, transform: `translate(${(lineX - 1).toFixed(2)}px, ${lineTop.toFixed(2)}px)`, width: 2, height: Math.max(0, lineH), background: C.ivory, opacity: 0.9, boxShadow: '0 0 0 1px rgba(0,0,0,0.18)'}} />
      <div style={{position: 'absolute', left: 0, top: 0, transform: `translate(${(lineX - 6).toFixed(2)}px, ${(headY - 6).toFixed(2)}px)`, width: 12, height: 12, borderRadius: '50%', border: `2px solid ${C.ivory}`, boxSizing: 'border-box', background: 'rgba(11,12,15,0.55)', opacity: inP}} />
      {/* capsule */}
      <div
        style={{
          position: 'absolute',
          left: 0,
          top: 0,
          width: dims.w,
          height: capH,
          borderRadius: capH / 2,
          background: 'rgba(15,16,20,0.88)',
          border: '1px solid rgba(244,239,230,0.22)',
          boxShadow: '0 10px 28px rgba(0,0,0,0.40)',
          boxSizing: 'border-box',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          gap: 12,
          padding: '0 26px',
          opacity: capIn,
          transform: `translate(${left.toFixed(2)}px, ${capTop.toFixed(2)}px) scale(${0.94 + 0.06 * capIn})`,
          transformOrigin: `${(lineX - left).toFixed(1)}px 100%`,
        }}
      >
        {number !== undefined && number !== '' ? (
          <div style={{fontFamily: F.display, fontSize: 34, color: C.gold, lineHeight: 1, paddingRight: 12, borderRight: `1px solid ${C.hair}`}}>{number}</div>
        ) : null}
        <div style={{fontFamily: F.label, fontWeight: 600, fontSize: 36, letterSpacing: '0.07em', color: C.ivory, lineHeight: 1, whiteSpace: 'nowrap'}}>{nm}</div>
        {pos ? (
          <div style={{fontFamily: F.label, fontWeight: 600, fontSize: 22, letterSpacing: '0.16em', color: C.ivory55, lineHeight: 1, whiteSpace: 'nowrap'}}>{pos.toUpperCase()}</div>
        ) : null}
        {rating ? (
          <div style={{fontFamily: F.display, fontSize: 30, color: '#0B0C0F', background: C.gold, borderRadius: 14, padding: '5px 12px 4px', lineHeight: 1, minWidth: 28, textAlign: 'center'}}>{rating.value}</div>
        ) : null}
      </div>
      {rating ? (
        <div style={{position: 'absolute', left: 0, top: 0, transform: `translate(${(left + dims.w - 150).toFixed(2)}px, ${(capBottom + 8).toFixed(2)}px)`, width: 130, textAlign: 'right', opacity: capIn}}>
          <Label size={18} spacing={0.2} color={C.ivory70} weight={500} style={{textShadow: '0 1px 4px rgba(0,0,0,0.8)'}}>
            {rating.source}
          </Label>
        </div>
      ) : null}
    </div>
  );
};

// ------------------------------------------------------------- lower third
export const LowerThird: React.FC<{name: string; role?: string; y?: number}> = ({name, role, y = 1000}) => {
  const {frame, fps, lenF, outP} = useItemPhase();
  const wipe = easeInOutCubic(seg(frame, 2, 0.4 * fps));
  const txt = easeOutExpo(seg(frame, 8, 0.4 * fps));
  const outF = Math.max(2, Math.round(0.25 * fps));
  const wipeOut = easeInOutCubic(seg(frame, lenF - outF, outF));
  const nm = name.toUpperCase();
  const nameSize = fitSize(nm, F.display, 400, 62, 640, 0.01, 34);
  return (
    <div style={{position: 'absolute', left: SAFE.x0, top: y, maxWidth: 800}}>
      <div style={{clipPath: `inset(0 ${(1 - wipe) * 100}% 0 ${wipeOut * 100}%)`, display: 'inline-flex'}}>
        <div style={{...panelStyle, borderRadius: 18, display: 'flex', alignItems: 'stretch', overflow: 'hidden'}}>
          <div style={{width: 5, background: C.gold}} />
          <div style={{padding: '16px 34px 16px 26px', display: 'flex', flexDirection: 'column', gap: 8, opacity: txt, transform: `translateX(${(1 - txt) * -18}px)`}}>
            <div style={{fontFamily: F.display, fontSize: nameSize, color: C.ivory, lineHeight: 1, letterSpacing: '0.01em', whiteSpace: 'nowrap'}}>{nm}</div>
            {role ? (
              <Label size={28} spacing={0.2} color={C.gold}>
                {role}
              </Label>
            ) : null}
          </div>
        </div>
      </div>
    </div>
  );
};

// ------------------------------------------------------------ rating badge
export const RatingBadge: React.FC<{value: string | number; source: string; date?: string; label?: string; x?: number; y?: number}> = ({
  value,
  source,
  date,
  label = 'Match rating',
  x = SAFE.x0,
  y = 860,
}) => {
  const {frame, fps, inP, outP, a} = useItemPhase();
  const cp = seg(frame, 3, 0.6 * fps);
  const num = typeof value === 'number' ? value : parseFloat(String(value));
  const isNum = Number.isFinite(num);
  const dec = isNum ? (String(value).split('.')[1] ?? '').length : 0;
  const shown = isNum ? (num * easeOutCubic(cp)).toFixed(dec) : String(value);
  const ringP = easeOutExpo(seg(frame, 2, 0.5 * fps));
  const R = 66;
  const circ = 2 * Math.PI * (R - 3);
  return (
    <div style={{position: 'absolute', left: x, top: y, opacity: a === 0 ? 0 : Math.min(1, a * 2.2), transform: `translateY(${(1 - inP) * 22 - outP * 8}px)`}}>
      <div style={{...panelStyle, borderRadius: 26, display: 'flex', alignItems: 'center', gap: 20, padding: '18px 30px 18px 18px'}}>
        <div style={{position: 'relative', width: R * 2, height: R * 2}}>
          <svg width={R * 2} height={R * 2} style={{position: 'absolute', inset: 0}}>
            <circle cx={R} cy={R} r={R - 3} fill="rgba(11,12,15,0.55)" stroke="rgba(244,239,230,0.14)" strokeWidth={2} />
            <circle cx={R} cy={R} r={R - 3} fill="none" stroke={C.gold} strokeWidth={4} strokeLinecap="round" strokeDasharray={`${circ * ringP * clamp01(isNum ? num / 10 : 1)} ${circ}`} transform={`rotate(-90 ${R} ${R})`} />
          </svg>
          <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: F.display, fontSize: 64, color: C.ivory, lineHeight: 1, paddingTop: 4}}>{shown}</div>
        </div>
        <div style={{display: 'flex', flexDirection: 'column', gap: 8}}>
          <Label size={30} spacing={0.2} color={C.gold}>
            {label}
          </Label>
          <Label size={24} spacing={0.16} color={C.ivory70} weight={500}>
            {source}
            {date ? ` · ${date}` : ''}
          </Label>
        </div>
      </div>
    </div>
  );
};
