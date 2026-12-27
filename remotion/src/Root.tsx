import React from 'react';
import {Composition} from 'remotion';
import {BoyKitten} from './BoyKitten';

export const RemotionRoot: React.FC = () => (
  <Composition
    id="BoyKitten"
    component={BoyKitten}
    durationInFrames={150}
    fps={30}
    width={1080}
    height={1920}
  />
);
