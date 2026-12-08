// TYPE lane: hero_word. Kicker / HERO / sub over footage, upper third (left x=72, y 300..) or centred (y=720), on a 0-45 % scrim.
import React from 'react';
import {itemTime} from '../timing';
import {ZONES} from '../tokens';
import type {ItemOf, ItemProps} from '../types';
import {HeroBlock, Scrim, blockGeom, type BlockSpec} from './HeroBlock';
import {avoidFace, layoutHero} from './layout';

/** Extra optional prop read from the JSON (not in types.ts yet): `count` = count the first number up (true, or the start value). */
type Extra = {count?: boolean | number; echoes?: number; scrim?: number};

export const HeroWord: React.FC<ItemProps<ItemOf<'hero_word'>>> = ({item, frame, fps}) => {
  const p = item.props as ItemOf<'hero_word'>['props'] & Extra;
  const theme = p.theme ?? 'ink';
  const pos = p.pos ?? 'upper';
  const tm = itemTime(item, frame, fps, 0.3, 0.2);
  if (!p.hero) return null;
  const layout = layoutHero(p.hero, {dot: p.dot ?? 'period', accent: p.accent_word, count: p.count});
  const spec: BlockSpec = {kicker: p.kicker, sub: p.sub, rule: !!p.sub, echoes: p.echoes ?? 2};
  const g = blockGeom(layout, spec);
  let left: number = ZONES.marginX;
  let top: number = ZONES.heroUpper.y0;
  if (pos === 'center') {
    left = 540 - g.width / 2;
    top = ZONES.heroCenterY - g.height / 2;
  }
  top = avoidFace(top, g.height, left, g.width, p.avoid);
  const tl = frame / fps - item.t;
  const scrimA = tm.a;
  return (
    <div style={{position: 'absolute', inset: 0}}>
      <Scrim y0={top - 150} y1={top + g.height + 170} a={scrimA} theme={theme} k={typeof p.scrim === 'number' ? p.scrim : undefined} />
      <HeroBlock layout={layout} spec={spec} theme={theme} onFootage left={left} top={top} tl={tl} lenS={item.len} />
    </div>
  );
};
