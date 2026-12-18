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
  // Combined-file tile: stay under 1.34x. Separate speaker file: make.py sets a
  // cap that keeps forehead through chin inside the layout.
  const cap = p.style.faceZoomCap ?? 1.34;
  return Math.min(cap, base * push * punch);
};

export type NormRect = [number, number, number, number];

/** Cover-fit the face image into a box. A safe rect (forehead to chin, normalized
 *  inside the face image) is never pushed outside the box. */
export const placeFace = (
  fw: number,
  fh: number,
  boxW: number,
  boxH: number,
  center: [number, number],
  zoom: number,
  safe?: NormRect,
) => {
  const cover = Math.max(boxW / Math.max(1, fw), boxH / Math.max(1, fh));
  let z = zoom;
  if (safe && fw > 0 && fh > 0) {
    const sw = Math.max(1, safe[2] * fw);
    const sh = Math.max(1, safe[3] * fh);
    const fit = Math.min(boxW / (sw * cover), boxH / (sh * cover));
    if (fit > 0) z = Math.min(z, fit);
  }
  const s = cover * Math.max(0.01, z);
  const dw = fw * s;
  const dh = fh * s;
  let left = boxW / 2 - center[0] * dw;
  let top = boxH / 2 - center[1] * dh;
  if (safe) {
    const nudge = (pos: number, start: number, size: number, span: number, limit: number) => {
      const a = pos + start * span;
      const b = a + size * span;
      let next = pos;
      if (a < 0) next -= a;
      if (b > limit) next -= b - limit;
      return next;
    };
    left = nudge(left, safe[0], safe[2], dw, boxW);
    top = nudge(top, safe[1], safe[3], dh, boxH);
  }
  const coverLeft = Math.min(0, Math.max(boxW - dw, left));
  const coverTop = Math.min(0, Math.max(boxH - dh, top));
  if (!safe) {
    left = coverLeft;
    top = coverTop;
  } else {
    const inside = (L: number, T: number) => {
      const sl = L + safe[0] * dw;
      const st = T + safe[1] * dh;
      const sr = sl + safe[2] * dw;
      const sb = st + safe[3] * dh;
      return sl >= -1 && st >= -1 && sr <= boxW + 1 && sb <= boxH + 1;
    };
    if (inside(coverLeft, coverTop)) {
      left = coverLeft;
      top = coverTop;
    }
  }
  return {left, top, width: dw, height: dh};
};
