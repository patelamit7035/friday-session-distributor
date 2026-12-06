import {Easing, interpolate} from 'remotion';
import type {VideoProps} from '../types';

/**
 * Face "camera": alternate punch-in level per shot (shots start at jump cuts / pauses),
 * slow push-in inside each shot, plus springy punch-ins from `face` beats.
 */
export const faceZoomAt = (p: VideoProps, t: number, shots: number[]) => {
  let k = 0;
  for (let i = 0; i < shots.length; i++) if (shots[i] <= t) k = i;
  const s0 = shots[k];
  const s1 = shots[k + 1] ?? p.contentDuration;
  const base = k % 2 === 1 ? 1.12 : 1.0;
  const push = 1 + 0.045 * Math.min(1, (t - s0) / Math.max(0.5, s1 - s0));
  let punch = 1;
  for (const b of p.beats) {
    if (b.type !== 'face' || t < b.s || t >= b.e) continue;
    const z = b.zoom ?? 1.3;
    const inK = interpolate(t - b.s, [0, 0.18], [0, 1], {extrapolateRight: 'clamp', easing: Easing.out(Easing.back(2))});
    const outK = interpolate(b.e - t, [0, 0.15], [0, 1], {extrapolateRight: 'clamp'});
    punch = 1 + (z - 1) * Math.min(inK, outK);
  }
  // cap: the webcam tile is low-res, never zoom past ~1.34x of the layout crop
  return Math.min(1.34, base * push * punch);
};
