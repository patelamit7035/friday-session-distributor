// Props consumed by the compositions. make.py converts a spec (SOURCE time) into these
// props (EDITED time, seconds). Every time below is seconds on the edited timeline.

export type Emph = boolean | 'accent' | 'good' | 'bad' | 'white';

export type Word = {s: number; e: number; t: string; emph?: Emph};

export type LayoutName = 'face' | 'split' | 'graphic' | 'screen';

/** Rect in SOURCE screen pixels: [x, y, w, h] inside the 1470x956 shared-screen area. */
export type Rect = [number, number, number, number];

export type LayoutEvent = {
  s: number;
  e?: number;
  layout: LayoutName;
  rect?: Rect; // screen focus rect for split/screen
  zoom?: number; // extra face zoom for face layout
};

export type BeatItem = {
  text: string;
  icon?: string;
  color?: string; // 'accent' | 'good' | 'bad' | 'white' | '#hex'
  t?: number; // edited-time appearance (optional; else evenly staggered)
  sub?: string;
};

export type Beat = {
  type:
    | 'keyword'
    | 'icon'
    | 'number'
    | 'flow'
    | 'list'
    | 'compare'
    | 'quote'
    | 'screen'
    | 'face'
    | 'stat'
    | 'warning'
    | 'burst'
    | 'funnel'
    | 'chips';
  s: number;
  e: number;
  layout?: LayoutName; // force a layout while the beat is on screen
  mode?: 'full' | 'compact' | 'auto';
  position?: 'top' | 'center' | 'bottom';
  text?: string;
  sub?: string;
  label?: string;
  /** compact icon pill: let a long label wrap to two lines instead of shrinking (opt-in) */
  wrap?: boolean;
  icon?: string;
  color?: string;
  title?: string;
  // number
  prefix?: string;
  suffix?: string;
  values?: number[];
  times?: number[]; // edited-time appearance of each value
  value?: number | string;
  // flow/list/chips/funnel
  items?: BeatItem[];
  // compare
  left?: {title: string; items: BeatItem[]; icon?: string};
  right?: {title: string; items: BeatItem[]; icon?: string};
  // quote
  author?: string;
  // screen / face
  rect?: Rect;
  zoom?: number;
  sfx?: string | false;
};

export type Hook = {
  text: string;
  highlight?: string[];
  highlightColor?: string;
  sub?: string;
  duration: number;
  icon?: string;
  position?: 'center' | 'top' | 'bottom'; // long only: where the hook title sits (default center)
  size?: number; // long only: font size (default 130)
};

export type Cta = {
  text: string;
  keyword?: string;
  sub?: string;
  icon?: string;
  duration: number;
  mode: 'append' | 'overlay';
  start: number; // edited time where CTA starts
};

export type Chapter = {s: number; title: string; num?: number; duration?: number};

export type LowerThird = {s: number; name: string; title?: string; duration?: number};

export type EndScreen = {
  start: number;
  duration: number;
  title?: string;
  text?: string;
  subscribe?: string;
};

export type Media = {
  face: string; // path relative to public dir
  screen: string;
  audio: string;
  faceStill?: string; // hi-res face frame used for CTA/end screen/cover/thumbnail
  thumbFace?: string;
  faceW: number;
  faceH: number; // pixel dims of face.mp4 (native speaker crop, or the upscaled tile on fallback)
  /** forehead-to-chin box inside face.mp4, normalized [x, y, w, h] */
  faceSafe?: Rect;
  screenW: number;
  screenH: number; // pixel dims of screen.mp4
  srcScreenW: number;
  srcScreenH: number; // source screen area dims (rect coordinate space)
  contentRect?: Rect; // useful part of the screen (e.g. below the browser chrome)
};

export type Style = {
  accent: string;
  good: string;
  bad: string;
  bg: string;
  captionUppercase: boolean;
  captionSize: number;
  captionMaxWords: number;
  captionMaxChars: number;
  captionY?: number; // centre y of caption block (px)
  sfxVolume: number;
  musicVolume?: number;
  /** face centre in the face image, normalised 0..1 */
  faceCenter: [number, number];
  /** tile crop scale for the full-frame face layout: 1 = tile height fills frame height */
  faceFrameZoom: number;
  /** max face punch-in. Set from the forehead-to-chin box when the speaker file is used. */
  faceZoomCap?: number;
  brandName: string;
  brandHandle?: string;
};

export type VideoProps = {
  id: string;
  type: 'reel' | 'long';
  fps: number;
  width: number;
  height: number;
  duration: number; // total seconds including CTA / end screen
  contentDuration: number; // seconds of edited speech
  media: Media;
  words: Word[];
  cuts: number[]; // edited times of jump cuts
  layouts: LayoutEvent[];
  beats: Beat[];
  hook?: Hook;
  cta?: Cta;
  chapters?: Chapter[];
  lowerThird?: LowerThird;
  montage?: {start?: number; end: number; label?: string; title?: string};
  endScreen?: EndScreen;
  style: Style;
  thumbnail?: {title: string; highlight?: string[]; subtitle?: string; icon?: string; badge?: string};
  cover?: {title: string; highlight?: string[]; subtitle?: string; icon?: string};
};
