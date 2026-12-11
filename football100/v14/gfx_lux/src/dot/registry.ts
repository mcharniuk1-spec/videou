import type React from 'react';
import type {DotItem, DotItemType, ItemProps} from './types';
import {Transition} from './transitions';
import {HeroWord, Interlude, FrameFurniture, EndCard, HookTitle, LowerThird, SourceCard} from './type';
import {Spotlight} from './lux/Spotlight';
import {Odometer} from './lux/Odometer';
import {BlurType} from './lux/BlurType';
import {WordSlam} from './lux/WordSlam';
import {ZoomPunch} from './lux/ZoomPunch';
import {Scorebug, GoalBanner, BallMarker, StatRow, ProbBars, RumourCard, TransferCard, RatingBadge, QuizCard, PlayerTag} from './hud';

export type Layer = 'furniture' | 'hud' | 'hero' | 'interlude' | 'quiz' | 'transition';

/** type -> component. Components receive {item, frame, fps, tracks}. */
export const REGISTRY: Record<DotItemType, React.FC<ItemProps<any>>> = {
  frame_furniture: FrameFurniture,
  scorebug: Scorebug,
  goal_banner: GoalBanner,
  player_tag: PlayerTag,
  ball_marker: BallMarker,
  stat_row: StatRow,
  prob_bars: ProbBars,
  rumour_card: RumourCard,
  transfer_card: TransferCard,
  rating_badge: RatingBadge,
  lower_third: LowerThird,
  hook_title: HookTitle,
  source_card: SourceCard,
  end_card: EndCard,
  hero_word: HeroWord,
  interlude: Interlude,
  quiz_card: QuizCard,
  transition: Transition,
  spotlight: Spotlight,
  odometer: Odometer,
  blur_type: BlurType,
  word_slam: WordSlam,
  zoom_punch: ZoomPunch,
};

/** z-order layers, bottom -> top (subtitles sit between 'hero' and 'interlude', drawn by DotOverlay). */
export const LAYER_OF: Record<DotItemType, Layer> = {
  frame_furniture: 'furniture',
  scorebug: 'hud',
  goal_banner: 'hud',
  player_tag: 'hud',
  ball_marker: 'hud',
  stat_row: 'hud',
  prob_bars: 'hud',
  rumour_card: 'hud',
  transfer_card: 'hud',
  rating_badge: 'hud',
  lower_third: 'hud',
  hook_title: 'hud',
  source_card: 'hud',
  end_card: 'hud',
  hero_word: 'hero',
  interlude: 'interlude',
  quiz_card: 'quiz',
  transition: 'transition',
  spotlight: 'hud',
  odometer: 'hero',
  blur_type: 'interlude',
  word_slam: 'interlude',
  zoom_punch: 'transition',
};
export const LAYER_ORDER: Layer[] = ['furniture', 'hud', 'hero', 'interlude', 'quiz', 'transition'];
export const isKnownType = (t: string): t is DotItem['type'] => t in REGISTRY;
