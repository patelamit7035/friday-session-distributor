import React from 'react';
import {Img, OffthreadVideo, staticFile} from 'remotion';
import type {Media, Rect} from '../types';

/**
 * Face webcam video cropped into a box. The face video is the full (label-free) webcam tile,
 * upscaled. We "cover" the box, centre on faceCenter and apply zoom around the face.
 */
export const FaceVideo: React.FC<{
  media: Media;
  w: number;
  h: number;
  center: [number, number];
  zoom?: number;
  still?: boolean;
  filter?: string;
}> = ({media, w, h, center, zoom = 1, still, filter}) => {
  const fw = media.faceW;
  const fh = media.faceH;
  const s = Math.max(w / fw, h / fh) * zoom;
  const dw = fw * s;
  const dh = fh * s;
  let left = w / 2 - center[0] * dw;
  let top = h / 2 - center[1] * dh;
  left = Math.min(0, Math.max(w - dw, left));
  top = Math.min(0, Math.max(h - dh, top));
  const style: React.CSSProperties = {
    position: 'absolute',
    left,
    top,
    width: dw,
    height: dh,
    maxWidth: 'none',
    filter: filter ?? 'contrast(1.06) saturate(1.08) brightness(1.02)',
  };
  return (
    <div style={{position: 'absolute', inset: 0, overflow: 'hidden', width: w, height: h}}>
      {still && media.faceStill ? (
        <Img src={staticFile(media.faceStill)} style={style} />
      ) : (
        <OffthreadVideo src={staticFile(media.face)} muted style={style} />
      )}
    </div>
  );
};

/**
 * Shared-screen video positioned so that `rect` (source screen px) is fully visible and
 * centred inside the w x h box ("contain" on the rect, surrounding screen fills the rest).
 */
export const ScreenVideo: React.FC<{
  media: Media;
  w: number;
  h: number;
  rect: Rect;
  pad?: number;
  extraZoom?: number;
  offsetY?: number;
  visibleH?: number;
}> = ({media, w, h, rect, pad = 0.06, extraZoom = 1, offsetY = 0, visibleH}) => {
  // content = useful part of the shared screen (e.g. without browser tabs); never show outside it
  const [qx, qy, qw, qh] = media.contentRect ?? [0, 0, media.srcScreenW, media.srcScreenH];
  const [rx0, ry0, rw0, rh0] = rect;
  const rx = Math.max(qx, rx0);
  const ry = Math.max(qy, ry0);
  const rw = Math.min(qx + qw, rx0 + rw0) - rx;
  const rh = Math.min(qy + qh, ry0 + rh0) - ry;
  const vh = visibleH ?? h;
  const sc = Math.min(w / (rw * (1 + pad * 2)), vh / (rh * (1 + pad * 2))) * extraZoom; // display px per source px
  const dw = media.srcScreenW * sc;
  const dh = media.srcScreenH * sc;
  let left = w / 2 - (rx + rw / 2) * sc;
  let top = offsetY + vh / 2 - (ry + rh / 2) * sc;
  // clamp so the visible window stays inside the content area where possible
  const cw = qw * sc;
  const chh = qh * sc;
  if (cw >= w) left = Math.min(-qx * sc, Math.max(w - (qx + qw) * sc, left));
  else left = (w - cw) / 2 - qx * sc;
  if (chh >= vh) top = Math.min(offsetY - qy * sc, Math.max(offsetY + vh - (qy + qh) * sc, top));
  else top = offsetY + (vh - chh) / 2 - qy * sc;
  const clipL = left + qx * sc;
  const clipT = top + qy * sc;
  return (
    <div style={{position: 'absolute', inset: 0, overflow: 'hidden', width: w, height: h, background: '#121212'}}>
      <div style={{position: 'absolute', left: clipL, top: clipT, width: cw, height: chh, overflow: 'hidden'}}>
        <OffthreadVideo
          src={staticFile(media.screen)}
          muted
          style={{position: 'absolute', left: left - clipL, top: top - clipT, width: dw, height: dh, maxWidth: 'none'}}
        />
      </div>
    </div>
  );
};
