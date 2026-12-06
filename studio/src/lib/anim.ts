import {Easing, interpolate, spring} from 'remotion';
import {icons, type LucideIcon} from 'lucide-react';
import type {Style} from '../types';

export const FONT = 'InterX, Inter, sans-serif';
export const FONT_DISPLAY = 'InterDisplayX, InterX, Inter, sans-serif';

export const DEFAULT_STYLE: Style = {
  accent: '#FFD400',
  good: '#22C55E',
  bad: '#EF4444',
  bg: '#0d0d0d',
  captionUppercase: true,
  captionSize: 74,
  captionMaxWords: 3,
  captionMaxChars: 16,
  sfxVolume: 0.32,
  faceCenter: [0.5, 0.42],
  faceFrameZoom: 1,
  brandName: 'Amit Patel',
};

export const colorOf = (c: string | undefined, style: Style, fallback = '#ffffff') => {
  if (!c) return fallback;
  if (c === 'accent' || c === 'yellow') return style.accent;
  if (c === 'good' || c === 'green') return style.good;
  if (c === 'bad' || c === 'red') return style.bad;
  if (c === 'white') return '#ffffff';
  return c;
};

/** Springy 0..1 entrance driven by local frame. */
export const pop = (frame: number, fps: number, delay = 0, stiff = 180, damping = 14) =>
  spring({frame: frame - delay, fps, config: {stiffness: stiff, damping, mass: 0.7}});

/** 1 while visible, eases to 0 over the last `len` frames before `dur`. */
export const exitOut = (frame: number, dur: number, len = 7) =>
  interpolate(frame, [dur - len, dur], [1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.in(Easing.cubic),
  });

export const clamp01 = (v: number) => Math.max(0, Math.min(1, v));

export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

export const ease = (frame: number, from: number, to: number, a = 0, b = 1) =>
  interpolate(frame, [from, to], [a, b], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.out(Easing.cubic),
  });

/** Deterministic pseudo random 0..1 */
export const rand = (seed: number) => {
  const x = Math.sin(seed * 12.9898 + 78.233) * 43758.5453;
  return x - Math.floor(x);
};

// lucide-react 1.x renamed / removed some popular icons; keep old names working.
export const ICON_ALIASES: Record<string, string> = {
  Filter: 'Funnel',
  Trash2: 'Trash',
  TriangleAlert: 'TriangleExclamationPoint',
  AlertTriangle: 'TriangleExclamationPoint',
  Warning: 'TriangleExclamationPoint',
  PlayCircle: 'CirclePlay',
  Youtube: 'MonitorPlay',
  Instagram: 'Camera',
  Whatsapp: 'MessageCircle',
  WhatsApp: 'MessageCircle',
  Rupee: 'IndianRupee',
};

/** Resolve a lucide icon by name: accepts "MessageCircle", "message-circle", "message circle". */
export const iconByName = (name?: string): LucideIcon | null => {
  if (!name) return null;
  const pascal = name
    .split(/[-_\s]+/)
    .map((p) => p.charAt(0).toUpperCase() + p.slice(1))
    .join('');
  const map = icons as unknown as Record<string, LucideIcon>;
  const alias = ICON_ALIASES[pascal] ?? ICON_ALIASES[name];
  return map[pascal] ?? map[name] ?? (alias ? map[alias] : undefined) ?? null;
};

export const sec = (s: number, fps: number) => Math.round(s * fps);
