import React, {useEffect, useMemo, useState} from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {loadFonts} from './fonts';
import type {DotItem, DotOverlayProps} from './dot/types';
import {REGISTRY, LAYER_OF, LAYER_ORDER, isKnownType} from './dot/registry';
import {Subtitles} from './dot/type/Subtitles';
import {QuizTop} from './dot/hud';
import {furnitureHiddenRanges, heroRanges, interludeMix, inRanges, normalizeItem, paperRanges, quizTimes, subtitleHiddenRanges, visibleFactor} from './dot/timing';

/**
 * DotOverlay: transparent 1080x1920 overlay. z-order bottom -> top:
 *   HUD items, hero_word, SUBTITLES (Impact, hidden by interlude / quiz ask|think|reveal-large /
 *   hide_subtitle_ranges), interlude, frame_furniture (ABOVE the interlude: header + counter stay on light/dark interludes, drawn in
 *   mute-on-ink / mute-on-paper colours), quiz_card, transition, quiz top (plates/numerals/ball).
 * No <Sequence>: every component gets the GLOBAL frame and derives local time itself (itemTime), so a transition's
 * cut instant is exact (p = 0.5) instead of being rounded to the item's first frame.
 */
export const DotOverlay: React.FC<DotOverlayProps> = (props) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const [ready, setReady] = useState(false);
  useEffect(() => {
    loadFonts().then(() => setReady(true));
  }, []);

  const tracks = props.subject_tracks ?? [];
  const captions = props.captions ?? [];

  const items = useMemo(() => {
    const out: DotItem[] = [];
    // quiz pill windows [t_pill, t_think) (s): ball_marker clamps its ring + dot below the pill while one is up
    const paperR = paperRanges((props.items ?? []).filter((r: any) => r && r.type) as any);
    const pillRanges: [number, number][] = (props.items ?? [])
      .filter((r: any) => r && r.type === 'quiz_card')
      .map((r: any) => {
        const q = quizTimes(r);
        return [q.pill, q.think] as [number, number];
      });
    (props.items ?? []).forEach((raw) => {
      if (!raw || !isKnownType(raw.type)) return;
      const it = normalizeItem(raw as any) as DotItem;
      if (it.type === 'frame_furniture') {
        const p: any = it.props;
        if (p.header_left === undefined && props.header?.left !== undefined) p.header_left = props.header.left;
        if (p.header_right === undefined && props.header?.right !== undefined) p.header_right = props.header.right;
        if (p.beat_times === undefined && props.beat_times) p.beat_times = props.beat_times;
      }
      if (it.type === 'ball_marker' && pillRanges.length) (it.props as any).__pill = pillRanges;
      if (it.type === 'quiz_card') (it.props as any).__paper = paperR;
      out.push(it);
    });
    return out;
  }, [props.items, props.header, props.beat_times]);

  const subHidden = useMemo(() => subtitleHiddenRanges(items as any, props.hide_subtitle_ranges ?? []), [items, props.hide_subtitle_ranges]);
  const furnHidden = useMemo(() => furnitureHiddenRanges(items as any), [items]);
  const heroR = useMemo(() => heroRanges(items as any), [items]);

  if (!ready) return null;
  const t = frame / fps;
  const active = (it: DotItem) => t >= it.t - 1e-6 && t < it.t + it.len - 1e-6;

  const layer = (name: (typeof LAYER_ORDER)[number], part?: 'scrim' | 'text') =>
    items
      .map((it, idx) => ({it, idx}))
      .filter(({it}) => LAYER_OF[it.type] === name && active(it))
      .sort((a, b) => a.it.t - b.it.t || a.idx - b.idx)
      .map(({it, idx}) => {
        const C = REGISTRY[it.type];
        const ctx = name === 'furniture' ? {mix: interludeMix(items as any, t), heroDim: inRanges(t, heroR) ? 1 : 0, part} : undefined;
        const el = <C key={`${it.type}@${it.t}#${idx}`} item={it} frame={frame} fps={fps} tracks={tracks} ctx={ctx} />;
        if (name !== 'furniture') return el;
        return (
          <div key={`${it.type}@${it.t}#${idx}`} style={{position: 'absolute', inset: 0, opacity: visibleFactor(t, furnHidden, 0.2)}}>
            {el}
          </div>
        );
      });

  return (
    <AbsoluteFill>
      {layer('furniture', 'scrim')}
      {layer('hud')}
      {layer('hero')}
      <Subtitles captions={captions} hidden={subHidden} hi={props.subtitle_hi} />
      {layer('interlude')}
      {layer('furniture', 'text')}
      {layer('quiz')}
      {layer('transition')}
      {/* QuizTop: think plates, pendulum, numerals, reveal ball: ABOVE the transition layer so the hourglass window ink never dims them */}
      {items
        .map((it, idx) => ({it, idx}))
        .filter(({it}) => it.type === 'quiz_card' && active(it))
        .map(({it, idx}) => (
          <QuizTop key={`quiztop@${it.t}#${idx}`} item={it as any} frame={frame} fps={fps} tracks={tracks} />
        ))}
    </AbsoluteFill>
  );
};
