import React, {useMemo} from 'react';
import {countUp, easeOutExpo, seg} from '../anim';
import {fitSize} from '../measure';
import {C, F, panelStyle, SAFE} from '../theme';
import type {Club} from '../types';
import {cardMotion, Crest, Hairline, Label, StatusPill, useItemPhase} from './common';

const CARD_W = SAFE.x1 - SAFE.x0; // 984

const Shell: React.FC<{y: number; width?: number; children: React.ReactNode; padding?: string; x?: number}> = ({y, width = CARD_W, children, padding = '30px 38px 28px', x = SAFE.x0}) => {
  const {frame, fps, inP, outP} = useItemPhase();
  const lineP = easeOutExpo(seg(frame, 0, 0.36 * fps));
  return (
    <div style={{position: 'absolute', left: x, top: y, width, ...cardMotion(inP, outP)}}>
      <div style={{...panelStyle, padding, position: 'relative', overflow: 'hidden'}}>
        <div style={{position: 'absolute', left: 0, top: 0, width: Math.round(width * lineP), height: 2, background: C.gold}} />
        {children}
      </div>
    </div>
  );
};

const Footer: React.FC<{children: React.ReactNode; right?: React.ReactNode}> = ({children, right}) => (
  <div style={{marginTop: 22, paddingTop: 16, borderTop: `1px solid ${C.hair}`, display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 20}}>
    <Label size={24} spacing={0.14} color={C.ivory70} weight={500}>
      {children}
    </Label>
    {right ? (
      <Label size={20} spacing={0.14} color={C.ivory55} weight={500}>
        {right}
      </Label>
    ) : null}
  </div>
);

// --------------------------------------------------------------- stat row
type Stat = {value: number | string; label: string; prefix?: string; suffix?: string; decimals?: number};

const StatCell: React.FC<{s: Stat; i: number; n: number; frame: number; fps: number}> = ({s, i, n, frame, fps}) => {
  const start = Math.round((0.18 + i * 0.1) * fps);
  const cp = seg(frame, start, 0.8 * fps);
  const appear = easeOutExpo(seg(frame, start - 3, 0.4 * fps));
  const isNum = typeof s.value === 'number' || /^-?\d+(\.\d+)?$/.test(String(s.value));
  const target = isNum ? Number(s.value) : 0;
  const dec = s.decimals ?? (isNum ? (String(s.value).split('.')[1] ?? '').length : 0);
  const shown = isNum ? countUp(0, target, cp).toFixed(dec) : String(s.value);
  const full = `${s.prefix ?? ''}${isNum ? Number(target).toFixed(dec) : s.value}${s.suffix ?? ''}`;
  const maxW = Math.floor((CARD_W - 76) / n) - 36;
  const size = useMemo(() => fitSize(full, F.display, 400, n <= 2 ? 150 : n === 3 ? 128 : 104, maxW, 0.01, 48), [full, n, maxW]);
  return (
    <div style={{flex: 1, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 10, opacity: appear, transform: `translateY(${(1 - appear) * 20}px)`, borderLeft: i > 0 ? `1px solid ${C.hair}` : 'none'}}>
      <div style={{fontFamily: F.display, fontSize: size, color: C.ivory, lineHeight: 1, letterSpacing: '0.01em', whiteSpace: 'nowrap', fontVariantNumeric: 'tabular-nums', display: 'flex', alignItems: 'baseline'}}>
        {s.prefix ? <span style={{fontSize: size * 0.55, color: C.gold, marginRight: 4}}>{s.prefix}</span> : null}
        <span>{shown}</span>
        {s.suffix ? <span style={{fontSize: size * 0.55, color: C.gold, marginLeft: 4}}>{s.suffix}</span> : null}
      </div>
      <div style={{width: 46, height: 2, background: C.gold}} />
      <Label size={28} spacing={0.16} color={C.ivory70} weight={500} style={{textAlign: 'center', whiteSpace: 'normal', maxWidth: maxW + 30}}>
        {s.label}
      </Label>
    </div>
  );
};

export const StatRow: React.FC<{title?: string; items: Stat[]; source?: string; y?: number}> = ({title, items, source, y = 330}) => {
  const {frame, fps} = useItemPhase();
  const its = items.slice(0, 4);
  return (
    <Shell y={y}>
      {title ? (
        <div style={{marginBottom: 22}}>
          <Label size={30} spacing={0.24} color={C.gold}>
            {title}
          </Label>
        </div>
      ) : null}
      <div style={{display: 'flex', alignItems: 'flex-start', paddingTop: 6}}>
        {its.map((s, i) => (
          <StatCell key={i} s={s} i={i} n={its.length} frame={frame} fps={fps} />
        ))}
      </div>
      {source ? <Footer>{source}</Footer> : null}
    </Shell>
  );
};

// -------------------------------------------------------------- prob bars
type Row = {label: string; value: number; display?: string; color?: string; sub?: string};

export const ProbBars: React.FC<{title?: string; rows: Row[]; source: string; date: string; disclaimer?: string | false; y?: number}> = ({
  title,
  rows,
  source,
  date,
  disclaimer = 'Not betting advice',
  y = 330,
}) => {
  const {frame, fps} = useItemPhase();
  const rs = rows.slice(0, 5);
  const maxV = Math.max(...rs.map((r) => r.value));
  const BAR_W = CARD_W - 76;
  return (
    <Shell y={y}>
      {title ? (
        <div style={{marginBottom: 20}}>
          <Label size={30} spacing={0.24} color={C.gold}>
            {title}
          </Label>
        </div>
      ) : null}
      <div style={{display: 'flex', flexDirection: 'column', gap: 24}}>
        {rs.map((r, i) => {
          const start = Math.round((0.16 + i * 0.1) * fps);
          const p = easeOutExpo(seg(frame, start, 0.7 * fps));
          const appear = easeOutExpo(seg(frame, start - 3, 0.35 * fps));
          const pct = /^\d+(\.\d+)?%$/.test(r.display ?? '') || r.display === undefined;
          const disp = pct ? `${countUp(0, r.display ? parseFloat(r.display) : r.value, seg(frame, start, 0.8 * fps)).toFixed(r.display && r.display.includes('.') ? 1 : 0)}%` : r.display!;
          const leader = r.value === maxV;
          const fill = r.color || (leader ? C.gold : 'rgba(244,239,230,0.72)');
          return (
            <div key={i} style={{opacity: appear, transform: `translateY(${(1 - appear) * 16}px)`}}>
              <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', marginBottom: 10}}>
                <div style={{display: 'flex', alignItems: 'baseline', gap: 14}}>
                  <Label size={38} spacing={0.1} color={C.ivory} weight={600}>
                    {r.label}
                  </Label>
                  {r.sub ? (
                    <Label size={24} spacing={0.12} color={C.ivory55} weight={500}>
                      {r.sub}
                    </Label>
                  ) : null}
                </div>
                <div style={{fontFamily: F.display, fontSize: 58, color: leader ? C.gold : C.ivory, lineHeight: 1, fontVariantNumeric: 'tabular-nums'}}>{disp}</div>
              </div>
              <div style={{position: 'relative', height: 14, width: BAR_W, borderRadius: 7, background: 'rgba(244,239,230,0.10)', overflow: 'hidden'}}>
                <div style={{position: 'absolute', left: 0, top: 0, height: 14, width: Math.round((BAR_W * Math.max(0, Math.min(100, r.value)) * p) / 100), borderRadius: 7, background: fill}} />
              </div>
            </div>
          );
        })}
      </div>
      <Footer right={disclaimer === false ? undefined : disclaimer}>
        Snapshot per {source}, {date}
      </Footer>
    </Shell>
  );
};

// ---------------------------------------------------------- transfer card
const Arrow: React.FC<{p: number}> = ({p}) => {
  const L = 150;
  return (
    <svg width={L + 20} height={36} viewBox={`0 0 ${L + 20} 36`}>
      <line x1={2} y1={18} x2={2 + L * p} y2={18} stroke={C.gold} strokeWidth={3} strokeLinecap="butt" />
      <path d={`M ${L - 12} 6 L ${L + 6} 18 L ${L - 12} 30`} fill="none" stroke={C.gold} strokeWidth={3} strokeLinecap="round" strokeLinejoin="round" opacity={p > 0.92 ? 1 : 0} />
    </svg>
  );
};

export const TransferCard: React.FC<{
  status: string;
  player: string;
  from?: Club;
  to?: Club;
  fee?: string;
  feeLabel?: string;
  headline?: string;
  source: string;
  date?: string;
  kicker?: string;
  y?: number;
}> = ({status, player, from, to, fee, feeLabel = 'Fee', headline, source, date, kicker, y = 330}) => {
  const {frame, fps} = useItemPhase();
  const nm = player.toUpperCase();
  const size = useMemo(() => fitSize(nm, F.display, 400, 104, CARD_W - 76, 0.01, 44), [nm]);
  const arrowP = easeOutExpo(seg(frame, 10, 0.5 * fps));
  const pillIn = easeOutExpo(seg(frame, 4, 0.35 * fps));
  const feeIn = easeOutExpo(seg(frame, 14, 0.45 * fps));
  return (
    <Shell y={y}>
      <div style={{display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 22}}>
        <div style={{opacity: pillIn, transform: `translateX(${(1 - pillIn) * -14}px)`}}>
          <StatusPill status={status} />
        </div>
        {kicker ? (
          <Label size={26} spacing={0.22} color={C.ivory70} weight={500}>
            {kicker}
          </Label>
        ) : null}
      </div>
      <div style={{fontFamily: F.display, fontSize: size, color: C.ivory, lineHeight: 1, letterSpacing: '0.01em', whiteSpace: 'nowrap'}}>{nm}</div>
      {headline ? (
        <div style={{fontFamily: F.body, fontWeight: 500, fontSize: 34, lineHeight: 1.28, color: C.ivory70, marginTop: 14, maxWidth: CARD_W - 76}}>{headline}</div>
      ) : null}
      {from || to || fee ? (
        <div style={{display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginTop: 26}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 14, opacity: feeIn}}>
            {from ? <Crest club={from} /> : null}
            {from && to ? <Arrow p={arrowP} /> : null}
            {to ? <Crest club={to} /> : null}
          </div>
          {fee ? (
            <div style={{display: 'flex', flexDirection: 'column', alignItems: 'flex-end', gap: 6, opacity: feeIn, transform: `translateY(${(1 - feeIn) * 14}px)`}}>
              <Label size={24} spacing={0.22} color={C.ivory55} weight={500}>
                {feeLabel}
              </Label>
              <div style={{fontFamily: F.display, fontSize: 76, color: C.gold, lineHeight: 1, whiteSpace: 'nowrap'}}>{fee}</div>
            </div>
          ) : null}
        </div>
      ) : null}
      <Footer>
        Source <span style={{color: C.gold}}>·</span> {source}
        {date ? ` · ${date}` : ''}
      </Footer>
    </Shell>
  );
};

// ------------------------------------------------------------ source card
export const SourceCard: React.FC<{author: string; handle?: string; text: string; date?: string; label?: string; y?: number}> = ({author, handle, text, date, label = 'Source', y = 330}) => {
  const {frame, fps} = useItemPhase();
  const initials = author
    .split(/\s+/)
    .map((w) => w[0])
    .slice(0, 2)
    .join('')
    .toUpperCase();
  const tIn = easeOutExpo(seg(frame, 6, 0.45 * fps));
  const len = text.length;
  const fs = len > 170 ? 34 : len > 110 ? 38 : 44;
  return (
    <Shell y={y}>
      <div style={{display: 'flex', alignItems: 'center', gap: 20, marginBottom: 22}}>
        <div style={{width: 76, height: 76, borderRadius: '50%', background: C.charcoal, border: `2px solid ${C.gold}`, boxSizing: 'border-box', display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: F.display, fontSize: 30, color: C.gold, letterSpacing: 1}}>{initials}</div>
        <div style={{display: 'flex', flexDirection: 'column', gap: 6, flex: 1}}>
          <div style={{fontFamily: F.label, fontWeight: 700, fontSize: 38, color: C.ivory, letterSpacing: '0.04em', lineHeight: 1, textTransform: 'uppercase'}}>{author}</div>
          {handle ? <div style={{fontFamily: F.body, fontWeight: 500, fontSize: 24, color: C.ivory55, lineHeight: 1}}>{handle}</div> : null}
        </div>
        <Label size={24} spacing={0.24} color={C.gold}>
          {label}
        </Label>
      </div>
      <div style={{display: 'flex', gap: 22, opacity: tIn, transform: `translateY(${(1 - tIn) * 16}px)`}}>
        <div style={{width: 4, background: C.gold, borderRadius: 2, flexShrink: 0}} />
        <div style={{fontFamily: F.body, fontWeight: 500, fontSize: fs, lineHeight: 1.3, color: C.ivory, letterSpacing: '-0.005em'}}>{text}</div>
      </div>
      {date ? <Footer>{date}</Footer> : null}
    </Shell>
  );
};
