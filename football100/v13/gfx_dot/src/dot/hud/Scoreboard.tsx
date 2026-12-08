import React, {useMemo} from 'react';
import {C, F, ZONES} from '../tokens';
import {Dot} from '../Dot';
import {useItemTime} from '../useItemTime';
import {countUp, expoOut, cubicInOut, progress} from '../anim';
import type {ItemOf, ItemProps} from '../types';
import type {Club} from '../../types';
import {CARD_X, CARD_W, Micro, Panel, fitHero} from './kit';

const Code: React.FC<{club: Club; align?: 'left' | 'right'}> = ({club, align = 'left'}) => (
  <div style={{display: 'flex', flexDirection: 'column', alignItems: align === 'left' ? 'flex-start' : 'flex-end', gap: 7, minWidth: 92}}>
    <div style={{fontFamily: F.poppins, fontWeight: 700, fontSize: 42, letterSpacing: '0.04em', color: C.ivory, lineHeight: 1}}>{club.code}</div>
    {/* club colour: one small accent rule under the code */}
    <div style={{width: 30, height: 4, borderRadius: 2, background: club.color ?? C.ivory40}} />
  </div>
);

// ---------------------------------------------------------------- scorebug
export const Scorebug: React.FC<ItemProps<ItemOf<'scorebug'>>> = ({item, frame, fps}) => {
  const tm = useItemTime(item, 0.5, 0.25);
  const p = item.props;
  const y = p.y ?? ZONES.pill.y; // 206; the builder moves it to >= 290 while the quiz pill is up (validator warns)
  const cp = progress(tm.t, 0.35, 0.7);
  const from = p.scoreFrom ?? [0, 0];
  const h = Math.round(countUp(from[0], p.score[0], cp));
  const a = Math.round(countUp(from[1], p.score[1], cp));
  let clockText = p.clock ?? '';
  const m = /^(\d+)(\+\d+)?'?$/.exec(clockText.trim());
  if (m) {
    const minute = Math.round(countUp(p.clockFrom ?? 0, parseInt(m[1], 10), cp));
    clockText = `${minute}${m[2] ?? ''}'`;
  }
  const slide = (1 - tm.enter) * 90 + tm.exit * 40;
  const ruleP = expoOut(progress(tm.t, 0.05, 0.4));
  return (
    <div style={{position: 'absolute', left: CARD_X, top: y, opacity: Math.min(1, tm.a * 2.2), transform: `translateX(${-slide}px)`}}>
      <Panel style={{height: 96, display: 'flex', alignItems: 'center', padding: '0 30px', gap: 18}}>
        <div style={{position: 'absolute', left: 0, top: 0, height: 2, width: Math.round(560 * ruleP), background: C.ivory40}} />
        <Code club={p.home} />
        <div style={{display: 'flex', alignItems: 'center', gap: 16, fontFamily: F.poppins, fontWeight: 800, fontSize: 62, color: C.ivory, lineHeight: 1, minWidth: 150, justifyContent: 'center', fontVariantNumeric: 'tabular-nums'}}>
          <span style={{minWidth: 38, textAlign: 'right'}}>{h}</span>
          <span style={{width: 14, height: 3, background: C.ivory40, display: 'block', borderRadius: 2}} />
          <span style={{minWidth: 38, textAlign: 'left'}}>{a}</span>
        </div>
        <Code club={p.away} align="right" />
        {p.clock ? (
          <>
            <div style={{width: 1.5, height: 54, background: C.hairDark, margin: '0 8px'}} />
            <div style={{display: 'flex', flexDirection: 'column', alignItems: 'flex-start', justifyContent: 'center', minWidth: 96, gap: 6}}>
              {p.comp ? (
                <Micro size={18} color={C.muteDark} weight={600} spacing={0.2}>
                  {p.comp}
                </Micro>
              ) : null}
              <div style={{display: 'flex', alignItems: 'center', gap: 10}}>
                <div style={{fontFamily: F.poppins, fontWeight: 700, fontSize: 38, color: C.ivory, letterSpacing: '0.02em', lineHeight: 1, fontVariantNumeric: 'tabular-nums'}}>{clockText}</div>
                <Dot size={11} />
              </div>
            </div>
          </>
        ) : null}
      </Panel>
    </div>
  );
};

// ------------------------------------------------------------- goal banner
export const GoalBanner: React.FC<ItemProps<ItemOf<'goal_banner'>>> = ({item}) => {
  const tm = useItemTime(item, 0.45, 0.25);
  const p = item.props;
  const y = p.y ?? 330;
  const wipe = cubicInOut(progress(tm.t, 0.05, 0.42));
  const txt = expoOut(progress(tm.t, 0.3, 0.45));
  const wipeOut = cubicInOut(progress(tm.t, item.len - 0.25, 0.25));
  const name = p.scorer.toUpperCase();
  const label = p.label ?? 'GOAL';
  const hasScore = !!(p.score && p.home && p.away);
  const nameMaxW = CARD_W - 76 - 190 - (hasScore ? 190 : 0) - 60;
  const size = useMemo(() => fitHero(name, 86, nameMaxW, 38, 800, 0.0), [name, nameMaxW]);
  const clipRight = (1 - wipe) * 100;
  const clipLeft = wipeOut * 100;
  const ruleP = expoOut(progress(tm.t, 0, 0.3));
  return (
    <div style={{position: 'absolute', left: CARD_X, top: y, width: CARD_W}}>
      <div style={{clipPath: `inset(0 ${clipRight}% 0 ${clipLeft}%)`}}>
        <Panel style={{height: 184, display: 'flex', alignItems: 'center', padding: '0 38px', gap: 30}}>
          <div style={{position: 'absolute', left: 0, top: 0, height: 2, width: Math.round(CARD_W * ruleP), background: C.ivory40}} />
          <div style={{width: 160, display: 'flex', flexDirection: 'column', alignItems: 'flex-start', gap: 8, opacity: txt, transform: `translateY(${(1 - txt) * 16}px)`}}>
            <div style={{display: 'flex', alignItems: 'center', gap: 12}}>
              <Dot size={12} />
              <Micro size={26} color={C.ivory} weight={700} spacing={0.22}>
                {label}
              </Micro>
            </div>
            {p.minute ? <div style={{fontFamily: F.poppins, fontWeight: 800, fontSize: 84, color: C.ivory, lineHeight: 0.95, letterSpacing: '-0.02em'}}>{p.minute}</div> : null}
          </div>
          <div style={{width: 1.5, height: 112, background: C.hairDark, flexShrink: 0}} />
          <div style={{flex: 1, minWidth: 0, opacity: txt, transform: `translateY(${(1 - txt) * 18}px)`, display: 'flex', flexDirection: 'column', gap: 12}}>
            <div style={{fontFamily: F.poppins, fontWeight: 800, fontSize: size, color: C.ivory, lineHeight: 1, letterSpacing: '-0.01em', whiteSpace: 'nowrap'}}>
              {name}
              <span style={{color: C.dot}}>.</span>
            </div>
            {p.assist ? (
              <Micro size={26} color={C.muteDark} weight={500} spacing={0.08} style={{textTransform: 'none'}}>
                Assist · {p.assist}
              </Micro>
            ) : null}
          </div>
          {hasScore ? (
            <div style={{opacity: txt, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 8, flexShrink: 0}}>
              <div style={{fontFamily: F.poppins, fontWeight: 800, fontSize: 70, color: C.ivory, lineHeight: 0.95, display: 'flex', gap: 12, alignItems: 'center', fontVariantNumeric: 'tabular-nums'}}>
                <span>{p.score![0]}</span>
                <span style={{width: 14, height: 3, background: C.ivory40, borderRadius: 2}} />
                <span>{p.score![1]}</span>
              </div>
              <Micro size={22} color={C.muteDark} weight={600} spacing={0.2}>
                {p.home!.code} · {p.away!.code}
              </Micro>
            </div>
          ) : null}
        </Panel>
      </div>
    </div>
  );
};
