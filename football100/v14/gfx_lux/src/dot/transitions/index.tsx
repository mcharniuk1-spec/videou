// TRANSITIONS lane (B3). Dispatcher for the five kinds of DOT_STYLE section 4 (see TRANSITIONS.md).
// CONTRACT (PROPS_DOT.md): the cover is TOTAL (alpha 255 on every pixel) for frames coverFrames(item) (timing.ts), centred on
// cutTimeOf(item) = t + len*0.5. Exceptions documented in TRANSITIONS.md: hourglass mode:"window" (no cut) and streak (partial by default).
// Deterministic from the frame number only (no Math.random, no Date).
import React from 'react';
import {DebugStub} from '../common';
import type {ItemOf, ItemProps} from '../types';
import {DotWipe} from './DotWipe';
import {Hourglass} from './Hourglass';
import {Halftone} from './Halftone';
import {Streak} from './Streak';
import {CardTransition} from './CardTransition';
import {Whip} from './Whip';
import {Iris} from './Iris';

export const Transition: React.FC<ItemProps<ItemOf<'transition'>>> = (props) => {
  const {item} = props;
  if ((item.props as any).__debug) return <DebugStub item={item} name="transition" />;
  switch (item.props.kind) {
    case 'dot_wipe':
      return <DotWipe {...props} />;
    case 'hourglass':
      return <Hourglass {...props} />;
    case 'halftone':
      return <Halftone {...props} />;
    case 'streak':
      return <Streak {...props} />;
    case 'card':
      return <CardTransition {...props} />;
    case 'whip':
      return <Whip {...props} />;
    case 'iris':
      return <Iris {...props} />;
    default:
      return null;
  }
};
