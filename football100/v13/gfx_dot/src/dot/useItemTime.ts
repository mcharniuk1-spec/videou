import {useCurrentFrame, useVideoConfig} from 'remotion';
import {itemTime, type ItemTime} from './timing';
import type {DotItem} from './types';

/** Local-time hook for DOT components: local seconds since item.t, enter (expo-out) / exit (cubic-in) progress. */
export function useItemTime(item: Pick<DotItem, 't' | 'len'>, enterSec = 0.45, exitSec = 0.25): ItemTime {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  return itemTime(item, frame, fps, enterSec, exitSec);
}
