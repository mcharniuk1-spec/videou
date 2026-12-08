import React from 'react';
import {Composition} from 'remotion';
import {Overlay} from './Overlay';
import type {OverlayProps} from './types';

const defaultProps: OverlayProps = {fps: 30, duration: 4, captions: [{t0: 0.3, t1: 3.5, text: 'Overlay ready'}], items: [], subject_tracks: []};

export const Root: React.FC = () => (
  <Composition
    id="Overlay"
    component={Overlay}
    width={1080}
    height={1920}
    fps={30}
    durationInFrames={120}
    defaultProps={defaultProps}
    calculateMetadata={({props}) => {
      const fps = props.fps || 30;
      return {fps, durationInFrames: Math.max(1, Math.round((props.duration || 1) * fps)), props};
    }}
  />
);
