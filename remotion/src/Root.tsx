import React from 'react';
import {Composition} from 'remotion';
import {BoyKitten} from './BoyKitten';
import {PirateFive} from './PirateFive';
import {EmployeeClip} from './EmployeeStory';

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="BoyKitten" component={BoyKitten} durationInFrames={150} fps={30} width={1080} height={1920}/>
    <Composition id="PirateFive" component={PirateFive} durationInFrames={150} fps={30} width={1080} height={1920}/>
    <Composition id="EmployeePart1" component={EmployeeClip} defaultProps={{part:0}} durationInFrames={600} fps={60} width={1080} height={1920}/>
    <Composition id="EmployeePart2" component={EmployeeClip} defaultProps={{part:1}} durationInFrames={600} fps={60} width={1080} height={1920}/>
    <Composition id="EmployeePart3" component={EmployeeClip} defaultProps={{part:2}} durationInFrames={600} fps={60} width={1080} height={1920}/>
    <Composition id="EmployeePart4" component={EmployeeClip} defaultProps={{part:3}} durationInFrames={600} fps={60} width={1080} height={1920}/>
  </>
);
