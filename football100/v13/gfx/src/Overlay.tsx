import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Sequence, useVideoConfig} from 'remotion';
import {loadFonts} from './fonts';
import type {Item, OverlayProps} from './types';
import {ProbBars, SourceCard, StatRow, TransferCard} from './components/Cards';
import {ItemCtx} from './components/common';
import {GoalBanner, LowerThird, PlayerTag, RatingBadge, Scorebug, TracksCtx} from './components/Hud';
import {Subtitles} from './components/Subtitles';
import {EndCard, HookTitle, Watermark} from './components/Titles';

const Render: React.FC<{item: Item}> = ({item}) => {
  const p: any = item.props ?? {};
  switch (item.type) {
    case 'scorebug':
      return <Scorebug {...p} />;
    case 'goal_banner':
      return <GoalBanner {...p} />;
    case 'player_tag':
      return <PlayerTag {...p} />;
    case 'stat_row':
      return <StatRow {...p} />;
    case 'prob_bars':
      return <ProbBars {...p} />;
    case 'rumour_card':
      return <TransferCard kicker="Transfer rumour" {...p} />;
    case 'transfer_card':
      return <TransferCard kicker="Transfer news" {...p} />;
    case 'rating_badge':
      return p.source ? <RatingBadge {...p} /> : null;
    case 'lower_third':
      return <LowerThird {...p} />;
    case 'hook_title':
      return <HookTitle {...p} />;
    case 'source_card':
      return <SourceCard {...p} />;
    case 'end_card':
      return <EndCard {...p} />;
    default:
      return null;
  }
};

export const Overlay: React.FC<OverlayProps> = ({captions = [], items = [], subject_tracks = []}) => {
  const {fps} = useVideoConfig();
  const [ready, setReady] = useState(false);
  useEffect(() => {
    loadFonts().then(() => setReady(true));
  }, []);
  if (!ready) return null;
  // stable order: end_card above everything, subtitles above HUD (they never collide by layout)
  const order = (i: Item) => (i.type === 'end_card' ? 0 : 1);
  const sorted = [...items].sort((a, b) => order(a) - order(b) || a.t - b.t);
  return (
    <TracksCtx.Provider value={subject_tracks}>
      <AbsoluteFill>
        <Watermark />
        {sorted.map((it, idx) => {
          const from = Math.round(it.t * fps);
          const lenF = Math.max(2, Math.round(it.len * fps));
          return (
            <Sequence key={idx} from={from} durationInFrames={lenF} layout="none" name={`${it.type}@${it.t}`}>
              <ItemCtx.Provider value={{t0: from / fps, lenF, fps}}>
                <Render item={it} />
              </ItemCtx.Provider>
            </Sequence>
          );
        })}
        <Subtitles captions={captions} />
      </AbsoluteFill>
    </TracksCtx.Provider>
  );
};
