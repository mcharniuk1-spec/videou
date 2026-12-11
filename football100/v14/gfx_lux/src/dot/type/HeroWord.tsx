// TYPE lane: hero_word. Kicker / HERO / sub over footage, upper third (left x=72, y 300..) or centred (y=720), on a 0-45 % scrim.
import React from 'react';
import {itemTime} from '../timing';
import {ZONES} from '../tokens';
import type {ItemOf, ItemProps} from '../types';
import {HeroBlock, Scrim, blockGeom, type BlockSpec} from './HeroBlock';
import {avoidFace, layoutHero} from './layout';
import {HeroSweep} from '../lux/HeroSweep';

/** Extra optional prop read from the JSON (not in types.ts yet): `count` = count the first number up (true, or the start value). */
type Extra = {count?: boolean | number; echoes?: number; scrim?: number; sweep?: any; neon?: any};

export const HeroWord: React.FC<ItemProps<ItemOf<'hero_word'>>> = ({item, frame, fps}) => {
  const p = item.props as ItemOf<'hero_word'>['props'] & Extra;
  const theme = p.theme ?? 'ink';
  const pos = p.pos ?? 'upper';
  const tm = itemTime(item, frame, fps, 0.3, 0.2);
  if (!p.hero) return null;
  // v15: the Anton XL hero (300 px) + 2 ghost echoes + sub reached y~1290 (into the subtitle band, sub collided with captions).
  // Fit the block above the subtitle band: drop echoes first, then shrink the hero (never below 160 px).
  const LIMIT = ZONES.subBand.y0 - 36;
  let maxSize = 300;
  let layout = layoutHero(p.hero, {dot: p.dot ?? 'period', accent: p.accent_word, count: p.count, maxSize});
  const spec: BlockSpec = {kicker: p.kicker, sub: p.sub, rule: !!p.sub, echoes: p.echoes ?? 2};
  let g = blockGeom(layout, spec);
  let left: number = ZONES.marginX;
  let top: number = ZONES.heroUpper.y0;
  const place = () => {
    left = ZONES.marginX;
    top = ZONES.heroUpper.y0;
    if (pos === 'center') {
      left = 540 - g.width / 2;
      top = ZONES.heroCenterY - g.height / 2;
    }
    top = avoidFace(top, g.height, left, g.width, p.avoid);
  };
  place();
  while (top + g.height > LIMIT && (spec.echoes > 0 || maxSize > 160)) {
    if (spec.echoes > 0) spec.echoes -= 1;
    else {
      maxSize -= 20;
      layout = layoutHero(p.hero, {dot: p.dot ?? 'period', accent: p.accent_word, count: p.count, maxSize});
    }
    g = blockGeom(layout, spec);
    place();
  }
  const tl = frame / fps - item.t;
  const scrimA = tm.a;
  return (
    <div style={{position: 'absolute', inset: 0}}>
      <Scrim y0={top - 150} y1={top + g.height + 170} a={scrimA} theme={theme} k={typeof p.scrim === 'number' ? p.scrim : undefined} />
      <HeroBlock layout={layout} spec={spec} theme={theme} onFootage left={left} top={top} tl={tl} lenS={item.len} />
      {p.sweep || p.neon ? <HeroSweep L={layout} g={g} left={left} top={top} tl={tl} lenS={item.len} sweep={p.sweep} neon={p.neon} id={`hs${Math.round(item.t * 1000)}`} /> : null}
    </div>
  );
};
