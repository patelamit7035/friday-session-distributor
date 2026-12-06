import React from 'react';
import {Composition, Still, type CalculateMetadataFunction} from 'remotion';
import type {VideoProps} from './types';
import {Reel} from './Reel';
import {Long} from './Long';
import {Cover, Thumbnail} from './Stills';
import {DEFAULT_STYLE} from './lib/anim';

// Minimal placeholder props so `remotion studio` opens; real props come from make.py (--props).
const placeholder: VideoProps = {
  id: 'placeholder',
  type: 'reel',
  fps: 30,
  width: 1080,
  height: 1920,
  duration: 5,
  contentDuration: 5,
  media: {face: 'media/face.mp4', screen: 'media/screen.mp4', audio: 'media/audio.wav', faceW: 1440, faceH: 657, screenW: 1470, screenH: 956, srcScreenW: 1470, srcScreenH: 956},
  words: [],
  cuts: [],
  layouts: [],
  beats: [],
  style: DEFAULT_STYLE,
};

const meta: CalculateMetadataFunction<VideoProps> = ({props}) => ({
  durationInFrames: Math.max(1, Math.round(props.duration * props.fps)),
  fps: props.fps,
  width: props.width,
  height: props.height,
});

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="Reel" component={Reel} durationInFrames={150} fps={30} width={1080} height={1920} defaultProps={placeholder} calculateMetadata={meta} />
    <Composition id="Long" component={Long} durationInFrames={150} fps={30} width={1920} height={1080} defaultProps={{...placeholder, type: 'long', width: 1920, height: 1080}} calculateMetadata={meta} />
    <Still id="Thumbnail" component={Thumbnail} width={1280} height={720} defaultProps={placeholder} />
    <Still id="Cover" component={Cover} width={1080} height={1920} defaultProps={placeholder} />
  </>
);
