import React from 'react';
import {Composition} from 'remotion';
import {BoyKitten} from './BoyKitten';
import {PirateFive} from './PirateFive';

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="BoyKitten" component={BoyKitten} durationInFrames={150} fps={30} width={1080} height={1920}/>
    <Composition id="PirateFive" component={PirateFive} durationInFrames={150} fps={30} width={1080} height={1920}/>
  </>
);
