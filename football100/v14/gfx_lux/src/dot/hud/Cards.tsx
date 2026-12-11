import React, {useMemo} from 'react';
import {C, F} from '../tokens';
import {Dot} from '../Dot';
import {useItemTime} from '../useItemTime';
import {countUp, expoOut, progress, clamp01} from '../anim';
import type {ItemOf, ItemProps} from '../types';
import type {Club} from '../../types';
import {CARD_X, CARD_W, CARD_PAD, DrawRule, Footer, Kicker, Micro, Panel, cardMotion, fitHero} from './kit';
import {StatusPill} from './StatusPill';
import {HeroBlock, Scrim, blockGeom, type BlockSpec} from '../type/HeroBlock';
import {layoutHero} from '../type/layout';

const INNER_W = CARD_W - 2 * CARD_PAD;

/** Card shell: ink panel + thin ivory rule that draws across the top edge + rise/fade motion. */
const Shell: React.FC<{item: {t: number; len: number}; y: number; children: React.ReactNode; tm: ReturnType<typeof useItemTime>}> = ({y, children, tm}) => (
  <div style={{position: 'absolute', left: CARD_X, top: y, width: CARD_W, ...cardMotion(tm)}}>
    <Panel style={{padding: `${CARD_PAD - 6}px ${CARD_PAD}px ${CARD_PAD - 8}px`}}>
      <div style={{position: 'absolute', left: 0, top: 0, width: Math.round(CARD_W * expoOut(progress(tm.t, 0, 0.36))), height: 2, background: C.ivory40}} />
      {children}
    </Panel>
  </div>
);

// --------------------------------------------------------------- stat row
type Stat = {value: number | string; label: string; prefix?: string; suffix?: string; decimals?: number};

// G6 (fix round): a multi-row card NEVER counts: every cell appears at its FINAL value (slide + fade, 0.1 s stagger). A count-up passed
// through wrong values (CALVERT-LEWIN 7 / ISAK 6 on a screenshot-able frame). Count-ups stay only for single hero numbers.
const StatCell: React.FC<{s: Stat; i: number; n: number; t: number}> = ({s, i, n, t}) => {
  const start = 0.18 + i * 0.1;
  const appear = expoOut(progress(t, start - 0.1, 0.4));
  const isNum = typeof s.value === 'number' || /^-?\d+(\.\d+)?$/.test(String(s.value));
  const target = isNum ? Number(s.value) : 0;
  const dec = s.decimals ?? (isNum ? (String(s.value).split('.')[1] ?? '').length : 0);
  const shown = isNum ? target.toFixed(dec) : String(s.value);
  const full = `${s.prefix ?? ''}${isNum ? Number(target).toFixed(dec) : s.value}${s.suffix ?? ''}`;
  const maxW = Math.floor(INNER_W / n) - 40;
  const size = useMemo(() => fitHero(full, n <= 2 ? 150 : n === 3 ? 120 : 96, maxW, 44), [full, n, maxW]);
  return (
    <div style={{flex: 1, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 12, opacity: appear, transform: `translateY(${(1 - appear) * 20}px)`, borderLeft: i > 0 ? `1.5px solid ${C.hairDark}` : 'none'}}>
      <div style={{fontFamily: F.poppins, fontWeight: 800, fontSize: size, color: C.ivory, lineHeight: 1.05, letterSpacing: '-0.02em', whiteSpace: 'nowrap', fontVariantNumeric: 'tabular-nums', display: 'flex', alignItems: 'baseline'}}>
        {s.prefix ? <span style={{fontSize: size * 0.5, color: C.dot, marginRight: 4}}>{s.prefix}</span> : null}
        <span>{shown}</span>
        {s.suffix ? <span style={{fontSize: size * 0.5, color: C.dot, marginLeft: 4}}>{s.suffix}</span> : null}
      </div>
      <Micro size={24} color={C.muteDark} weight={500} spacing={0.16} style={{textAlign: 'center', whiteSpace: 'normal', maxWidth: maxW + 24}}>
        {s.label}
      </Micro>
    </div>
  );
};

export const StatRow: React.FC<ItemProps<ItemOf<'stat_row'>>> = ({item}) => {
  const tm = useItemTime(item);
  const p = item.props;
  const its = p.items.slice(0, 4);
  return (
    <Shell item={item} y={p.y ?? 330} tm={tm}>
      {p.title ? (
        <div style={{marginBottom: 24}}>
          <Kicker>{p.title}</Kicker>
        </div>
      ) : null}
      <div style={{display: 'flex', alignItems: 'flex-start', paddingTop: 4}}>
        {its.map((s, i) => (
          <StatCell key={i} s={s} i={i} n={its.length} t={tm.t} />
        ))}
      </div>
      {p.source ? <Footer>{p.source}</Footer> : null}
    </Shell>
  );
};

// -------------------------------------------------------------- prob bars
/**
 * Default variant "hero": the FIRST row (rows[0], G7: rows are drawn in the given order, never re-sorted) is the hero number (150 px
 * ExtraBold, red full stop); its optional `sub` (quoted price, "1/3") is the hero sub, otherwise the dated source. Then one thin bar per row
 * (rows[0] in the dot colour) with the other rows' label, final percentage (no count-up, G6) and optional `sub` right-aligned under the
 * percentage. Everything sits on an INK PANEL (86 %, x 48..956, so its right edge stays left of the Shorts button zone x > 960) for
 * legibility on footage. Footer: "<source> · <date>" (when rows[0].sub took the hero sub) and the disclaimer. `variant:"card"` = old panel.
 */
const HERO_X = 72;
const HERO_PANEL = {x: 48, w: 908, pad: 24}; // x 48..956
const INNER_W_HERO = HERO_PANEL.w - 2 * HERO_PANEL.pad; // 860: x 72..932
const ProbHero: React.FC<ItemProps<ItemOf<'prob_bars'>>> = ({item, frame, fps}) => {
  const tm = useItemTime(item, 0.3, 0.2);
  const p = item.props;
  const rs = p.rows.slice(0, 5);
  const L = rs[0];
  const heroTxt = (L.display ?? `${L.value} %`).replace(/\.+$/, '');
  const layout = useMemo(() => layoutHero(heroTxt, {dot: 'period', maxSize: 150, maxW: INNER_W_HERO}), [heroTxt]);
  const kicker = `${p.title ?? 'Odds'} · ${L.label}`;
  const srcLine = `${p.source} · ${p.date}`;
  const sub = L.sub ? L.sub : srcLine;
  const spec: BlockSpec = useMemo(() => ({kicker, sub, rule: true, echoes: 0}), [kicker, sub]);
  const g = blockGeom(layout, spec);
  const top = p.y ?? 330;
  const tl = frame / fps - item.t;
  const barsTop = top + g.height + 40;
  const others = rs.slice(1);
  const shadow = '0 2px 12px rgba(0,0,0,0.55)';
  const rowH = (r: {sub?: string}) => 34 + 52 + 12 + 3 + (r.sub ? 34 : 0);
  const footH = (L.sub ? 30 + 29 : 0) + (p.disclaimer === false ? 0 : (L.sub ? 12 : 30) + 25);
  const contentBottom = barsTop + 6 + others.reduce((acc, r) => acc + rowH(r), 0) + footH;
  const panelTop = top - 30;
  const panelH = contentBottom - panelTop + 26;
  const bar = (frac: number, color: string, h: number, delay: number) => {
    const w = Math.round(INNER_W_HERO * clamp01(frac) * expoOut(progress(tm.t, delay, 0.75)));
    return (
      <div style={{position: 'relative', height: h, width: INNER_W_HERO, background: 'rgba(244,241,234,0.14)'}}>
        <div style={{position: 'absolute', left: 0, top: 0, height: h, width: w, background: color}} />
      </div>
    );
  };
  const micro: React.CSSProperties = {fontFamily: F.poppins, fontWeight: 500, fontSize: 22, letterSpacing: '0.14em', textTransform: 'uppercase', color: C.ivory70, textShadow: shadow, lineHeight: 1.15};
  return (
    <div style={{position: 'absolute', inset: 0}}>
      <div style={{position: 'absolute', left: HERO_PANEL.x, top: panelTop + (1 - tm.enter) * 16, width: HERO_PANEL.w, height: panelH, borderRadius: 24, background: C.inkPanel, border: '1.5px solid rgba(244,241,234,0.10)', boxSizing: 'border-box', opacity: tm.a}} />
      <HeroBlock layout={layout} spec={spec} theme="ink" onFootage left={HERO_X} top={top} tl={tl} lenS={item.len} />
      <div style={{position: 'absolute', left: HERO_X, top: barsTop, width: INNER_W_HERO, opacity: tm.a}}>
        {bar(L.value / 100, C.dot, 6, 0.35)}
        {others.map((r, i) => {
          const start = 0.5 + i * 0.12;
          const a = expoOut(progress(tm.t, start - 0.1, 0.35));
          return (
            <div key={i} style={{marginTop: 34, opacity: a, transform: `translateY(${(1 - a) * 12}px)`}}>
              <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: 12}}>
                <div style={{fontFamily: F.poppins, fontWeight: 600, fontSize: 34, color: C.ivory, letterSpacing: '0.04em', textTransform: 'uppercase', textShadow: shadow, paddingTop: 10}}>{r.label}</div>
                <div style={{display: 'flex', flexDirection: 'column', alignItems: 'flex-end', gap: 8}}>
                  <div style={{fontFamily: F.poppins, fontWeight: 800, fontSize: 52, color: C.ivory, lineHeight: 1, letterSpacing: '-0.02em', fontVariantNumeric: 'tabular-nums', textShadow: shadow}}>{r.display ?? `${r.value} %`}</div>
                  {r.sub ? <div style={{fontFamily: F.poppins, fontWeight: 600, fontSize: 26, color: C.ivory70, lineHeight: 1, letterSpacing: '0.02em', textShadow: shadow}}>{r.sub}</div> : null}
                </div>
              </div>
              {bar(r.value / 100, 'rgba(244,241,234,0.62)', 3, start)}
            </div>
          );
        })}
        {L.sub ? <div style={{...micro, marginTop: 30, textTransform: 'none', letterSpacing: '0.04em', fontSize: 24}}>{srcLine}</div> : null}
        {p.disclaimer === false ? null : <div style={{...micro, marginTop: L.sub ? 12 : 30}}>{p.disclaimer ?? 'Not betting advice'}</div>}
      </div>
    </div>
  );
};

export const ProbBars: React.FC<ItemProps<ItemOf<'prob_bars'>>> = (props) => {
  if ((props.item.props as any).variant !== 'card') return <ProbHero {...props} />;
  return <ProbCard {...props} />;
};

const ProbCard: React.FC<ItemProps<ItemOf<'prob_bars'>>> = ({item}) => {
  const tm = useItemTime(item);
  const p = item.props;
  const rs = p.rows.slice(0, 5);
  const maxV = Math.max(...rs.map((r) => r.value));
  const disclaimer = p.disclaimer === undefined ? 'Not betting advice' : p.disclaimer;
  return (
    <Shell item={item} y={p.y ?? 330} tm={tm}>
      {p.title ? (
        <div style={{marginBottom: 22}}>
          <Kicker>{p.title}</Kicker>
        </div>
      ) : null}
      <div style={{display: 'flex', flexDirection: 'column', gap: 24}}>
        {rs.map((r, i) => {
          const start = 0.16 + i * 0.1;
          const fillP = expoOut(progress(tm.t, start, 0.75));
          const appear = expoOut(progress(tm.t, start - 0.1, 0.35));
          // NO count-up through numbers (a bar value passing through a quiz option, e.g. 61 %, would spoil the reveal): the bar wipes in
          // and the FINAL number cross-fades in (0.3 s).
          const disp = r.display ?? `${r.value} %`;
          const numA = expoOut(progress(tm.t, start + 0.1, 0.3));
          const leader = r.value === maxV;
          const fill = r.color ?? (leader ? C.dot : 'rgba(244,241,234,0.30)');
          return (
            <div key={i} style={{opacity: appear, transform: `translateY(${(1 - appear) * 16}px)`}}>
              <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', marginBottom: 10}}>
                <div style={{display: 'flex', alignItems: 'baseline', gap: 14}}>
                  <div style={{fontFamily: F.poppins, fontWeight: 600, fontSize: 36, color: C.ivory, letterSpacing: '0.04em', textTransform: 'uppercase', lineHeight: 1.1}}>{r.label}</div>
                  {r.sub ? (
                    <Micro size={24} color={C.muteDark} weight={500} spacing={0.1}>
                      {r.sub}
                    </Micro>
                  ) : null}
                </div>
                <div style={{fontFamily: F.poppins, fontWeight: 800, fontSize: 56, color: C.ivory, lineHeight: 1, fontVariantNumeric: 'tabular-nums', letterSpacing: '-0.02em', opacity: numA}}>{disp}</div>
              </div>
              <div style={{position: 'relative', height: 12, width: INNER_W, borderRadius: 6, background: 'rgba(244,241,234,0.08)', overflow: 'hidden'}}>
                <div style={{position: 'absolute', left: 0, top: 0, height: 12, width: Math.round((INNER_W * clamp01(r.value / 100) * fillP)), borderRadius: 6, background: fill}} />
              </div>
            </div>
          );
        })}
      </div>
      <Footer right={disclaimer === false ? undefined : disclaimer}>
        Snapshot per {p.source}, {p.date}
      </Footer>
    </Shell>
  );
};

// ---------------------------------------------------------- transfer card
const Crest: React.FC<{club: Club; size?: number}> = ({club, size = 84}) => (
  <div
    style={{
      width: size,
      height: size,
      borderRadius: '50%',
      border: `3px solid ${club.color ?? C.ivory40}`,
      boxSizing: 'border-box',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      fontFamily: F.poppins,
      fontWeight: 700,
      fontSize: Math.round(size * 0.32),
      letterSpacing: '0.04em',
      color: C.ivory,
      flexShrink: 0,
    }}
  >
    {club.code}
  </div>
);

/** Thin rule that draws, a red dot rides its head. */
const Arrow: React.FC<{p: number}> = ({p}) => {
  const L = 150;
  return (
    <div style={{position: 'relative', width: L + 14, height: 20}}>
      <div style={{position: 'absolute', left: 0, top: 9, height: 2, width: Math.round(L * p), background: C.ivory40}} />
      <Dot size={14} at={{x: 7 + Math.round(L * p), y: 10}} opacity={p > 0.02 ? 1 : 0} />
    </div>
  );
};

const TransferLike: React.FC<ItemProps<ItemOf<'rumour_card'> | ItemOf<'transfer_card'>>> = ({item}) => {
  const tm = useItemTime(item);
  const p = item.props;
  const kicker = p.kicker ?? (item.type === 'rumour_card' ? 'Transfer rumour' : 'Transfer news');
  const nm = p.player.toUpperCase();
  const size = useMemo(() => fitHero(nm, 96, INNER_W, 44), [nm]);
  const arrowP = expoOut(progress(tm.t, 0.33, 0.5));
  const pillIn = expoOut(progress(tm.t, 0.13, 0.35));
  const feeIn = expoOut(progress(tm.t, 0.47, 0.45));
  return (
    <Shell item={item} y={p.y ?? 330} tm={tm}>
      <div style={{display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 24}}>
        <div style={{opacity: pillIn, transform: `translateX(${(1 - pillIn) * -14}px)`}}>
          <StatusPill status={p.status} />
        </div>
        <Micro size={22} color={C.muteDark} weight={600} spacing={0.2}>
          {kicker}
        </Micro>
      </div>
      <div style={{fontFamily: F.poppins, fontWeight: 800, fontSize: size, color: C.ivory, lineHeight: 1.05, letterSpacing: '-0.02em', whiteSpace: 'nowrap'}}>
        {nm}
        <span style={{color: C.dot}}>.</span>
      </div>
      {p.headline ? <div style={{fontFamily: F.poppins, fontWeight: 500, fontSize: 32, lineHeight: 1.3, color: C.ivory70, marginTop: 14, maxWidth: INNER_W}}>{p.headline}</div> : null}
      {p.from || p.to || p.fee ? (
        <div style={{display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginTop: 26}}>
          <div style={{display: 'flex', alignItems: 'center', gap: 14, opacity: feeIn}}>
            {p.from ? <Crest club={p.from} /> : null}
            {p.from && p.to ? <Arrow p={arrowP} /> : null}
            {p.to ? <Crest club={p.to} /> : null}
          </div>
          {p.fee ? (
            <div style={{display: 'flex', flexDirection: 'column', alignItems: 'flex-end', gap: 6, opacity: feeIn, transform: `translateY(${(1 - feeIn) * 14}px)`}}>
              <Micro size={22} color={C.muteDark} weight={600} spacing={0.2}>
                {p.feeLabel ?? 'Fee'}
              </Micro>
              <div style={{fontFamily: F.poppins, fontWeight: 800, fontSize: 72, color: C.ivory, lineHeight: 1, whiteSpace: 'nowrap', letterSpacing: '-0.02em'}}>{p.fee}</div>
            </div>
          ) : null}
        </div>
      ) : null}
      <Footer>
        Source · {p.source}
        {p.date ? ` · ${p.date}` : ''}
      </Footer>
    </Shell>
  );
};
export const RumourCard: React.FC<ItemProps<ItemOf<'rumour_card'>>> = (props) => <TransferLike {...(props as any)} />;
export const TransferCard: React.FC<ItemProps<ItemOf<'transfer_card'>>> = (props) => <TransferLike {...(props as any)} />;

// ------------------------------------------------------------ rating badge
export const RatingBadge: React.FC<ItemProps<ItemOf<'rating_badge'>>> = ({item}) => {
  const tm = useItemTime(item);
  const p = item.props;
  if (!p.source) return null; // never draw a rating without a source
  const cp = progress(tm.t, 0.1, 0.8);
  const num = parseFloat(String(p.value));
  const isNum = Number.isFinite(num);
  const dec = isNum ? (String(p.value).split('.')[1] ?? '').length : 0;
  const shown = isNum ? countUp(0, num, cp).toFixed(dec) : String(p.value);
  const ringP = expoOut(progress(tm.t, 0.07, 0.6));
  const R = 66;
  const circ = 2 * Math.PI * (R - 3);
  return (
    <div style={{position: 'absolute', left: p.x ?? CARD_X, top: p.y ?? 860, opacity: Math.min(1, tm.a * 2.2), transform: `translateY(${(1 - tm.enter) * 22 - tm.exit * 8}px)`}}>
      <Panel radius={28} style={{display: 'flex', alignItems: 'center', gap: 22, padding: '18px 34px 18px 18px'}}>
        <div style={{position: 'relative', width: R * 2, height: R * 2}}>
          <svg width={R * 2} height={R * 2} style={{position: 'absolute', inset: 0}}>
            <circle cx={R} cy={R} r={R - 3} fill="none" stroke="rgba(244,241,234,0.14)" strokeWidth={2} />
            <circle cx={R} cy={R} r={R - 3} fill="none" stroke={C.dot} strokeWidth={4} strokeLinecap="round" strokeDasharray={`${circ * ringP * clamp01(isNum ? num / 10 : 1)} ${circ}`} transform={`rotate(-90 ${R} ${R})`} />
          </svg>
          <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: F.poppins, fontWeight: 800, fontSize: 58, color: C.ivory, lineHeight: 1, letterSpacing: '-0.02em'}}>{shown}</div>
        </div>
        <div style={{display: 'flex', flexDirection: 'column', gap: 10}}>
          <Kicker size={26} color={C.ivory}>
            {p.label ?? 'Match rating'}
          </Kicker>
          <Micro size={22} color={C.muteDark} weight={500} spacing={0.12}>
            {p.source}
            {p.date ? ` · ${p.date}` : ''}
          </Micro>
        </div>
      </Panel>
    </div>
  );
};
