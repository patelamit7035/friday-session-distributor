import React, {useMemo} from 'react';
import {AbsoluteFill, Audio, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import type {Rect, VideoProps} from './types';
import {Background} from './components/Background';
import {FaceVideo, ScreenVideo} from './components/Media';
import {Captions} from './components/Captions';
import {BeatLayer, CtaCard, Flash, HookTitle, ProgressBar, SfxTrack, type Box} from './components/Overlays';
import {resolveLayouts, shotStarts, type LayoutSeg} from './lib/timeline';
import {ease, FONT, pop} from './lib/anim';
import {ensureFonts} from './lib/fonts';
import {faceZoomAt} from './lib/camera';

ensureFonts();

// 1080x1920 geometry. IG safe zone: keep key content between y=220 and y=1540.
const G = {
  face: {panel: {x: 0, y: 0, w: 1080, h: 1130}, captionY: 1200, compact: {x: 50, y: 1290, w: 980, h: 240}},
  split: {face: {x: 0, y: 0, w: 1080, h: 860}, screen: {x: 0, y: 860, w: 1080, h: 1060}, screenVisibleH: 680, captionY: 868, compact: {x: 50, y: 1330, w: 980, h: 200}},
  graphic: {stage: {x: 40, y: 250, w: 1000, h: 900}, captionY: 1245, pip: {cx: 540, cy: 1435, r: 96}},
  screen: {screen: {x: 0, y: 0, w: 1080, h: 1920}, focusTop: 240, focusH: 880, captionY: 1235, compact: {x: 50, y: 1330, w: 980, h: 200}, pip: {cx: 920, cy: 1415, r: 100}},
};
const FULL_DESIGN: [number, number] = [1000, 900];
const COMPACT_DESIGN: [number, number] = [960, 240];

const Pip: React.FC<{p: VideoProps; cx: number; cy: number; r: number; zoom: number; enter: number}> = ({p, cx, cy, r, zoom, enter}) => (
  <div style={{position: 'absolute', left: cx - r, top: cy - r, width: r * 2, height: r * 2, borderRadius: '50%', overflow: 'hidden', border: `6px solid ${p.style.accent}`, boxShadow: `0 0 40px ${p.style.accent}55, 0 20px 40px rgba(0,0,0,0.6)`, transform: `scale(${enter})`, background: '#222'}}>
    <FaceVideo media={p.media} w={r * 2} h={r * 2} center={p.style.faceCenter} zoom={1.25 * zoom} />
  </div>
);

const NameTag: React.FC<{p: VideoProps; x: number; y: number}> = ({p, x, y}) => (
  <div style={{position: 'absolute', left: x, top: y, display: 'flex', alignItems: 'center', gap: 12, background: 'rgba(13,13,13,0.78)', border: '1px solid rgba(255,255,255,0.12)', borderRadius: 999, padding: '10px 22px 10px 14px'}}>
    <div style={{width: 14, height: 14, borderRadius: '50%', background: p.style.accent, boxShadow: `0 0 12px ${p.style.accent}`}} />
    <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 30, color: '#fff', letterSpacing: 0.3}}>{p.style.brandName}</div>
  </div>
);

const LayoutView: React.FC<{p: VideoProps; seg: LayoutSeg; t: number; lf: number; fps: number; shots: number[]}> = ({p, seg, t, lf, fps, shots}) => {
  const enter = pop(lf, fps, 0, 220, 18);
  const settle = 1 + 0.06 * (1 - enter);
  const zoom = faceZoomAt(p, t, shots) * (seg.zoom ?? 1);
  const rect: Rect = seg.rect ?? [0, 0, p.media.srcScreenW, p.media.srcScreenH];
  const screenPush = 1 + 0.03 * Math.min(1, lf / (fps * 4));
  const rectZoom = 0.82 + 0.18 * ease(lf, 0, 14); // start slightly wide, push into the rect
  if (seg.layout === 'face') {
    const {panel} = G.face;
    return (
      <AbsoluteFill style={{transform: `scale(${settle})`}}>
        <div style={{position: 'absolute', left: panel.x, top: panel.y, width: panel.w, height: panel.h, overflow: 'hidden'}}>
          <FaceVideo media={p.media} w={panel.w} h={panel.h} center={p.style.faceCenter} zoom={zoom} />
          <div style={{position: 'absolute', inset: 0, background: `linear-gradient(180deg, rgba(13,13,13,0.55) 0%, rgba(13,13,13,0) 22%, rgba(13,13,13,0) 62%, ${p.style.bg} 100%)`}} />
        </div>
        <NameTag p={p} x={40} y={panel.h - 250} />
      </AbsoluteFill>
    );
  }
  if (seg.layout === 'split') {
    const g = G.split;
    return (
      <AbsoluteFill>
        <div style={{position: 'absolute', left: 0, top: g.screen.y, width: g.screen.w, height: g.screen.h, transform: `scale(${settle})`}}>
          <ScreenVideo media={p.media} w={g.screen.w} h={g.screen.h} rect={rect} extraZoom={rectZoom * screenPush} visibleH={g.screenVisibleH} />
          <div style={{position: 'absolute', inset: 0, background: `linear-gradient(180deg, rgba(13,13,13,0.0) 55%, ${p.style.bg} 72%)`}} />
        </div>
        <div style={{position: 'absolute', left: 0, top: 0, width: g.face.w, height: g.face.h, overflow: 'hidden'}}>
          <FaceVideo media={p.media} w={g.face.w} h={g.face.h} center={p.style.faceCenter} zoom={zoom} />
          <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(180deg, rgba(13,13,13,0.5) 0%, rgba(13,13,13,0) 25%)'}} />
        </div>
        <div style={{position: 'absolute', left: 0, top: g.face.h - 4, width: 1080 * ease(lf, 0, 10), height: 8, background: p.style.accent, boxShadow: `0 0 24px ${p.style.accent}`}} />
      </AbsoluteFill>
    );
  }
  if (seg.layout === 'screen') {
    const g = G.screen;
    return (
      <AbsoluteFill style={{transform: `scale(${settle})`}}>
        <Background style={p.style} intensity={0.6} />
        <div style={{position: 'absolute', left: 0, top: g.focusTop - 60, width: 1080, height: g.focusH + 120, overflow: 'hidden', borderTop: `4px solid ${p.style.accent}`, borderBottom: `4px solid ${p.style.accent}`}}>
          <ScreenVideo media={p.media} w={1080} h={g.focusH + 120} rect={rect} extraZoom={rectZoom * screenPush} />
        </div>
        <Pip p={p} cx={g.pip.cx} cy={g.pip.cy} r={g.pip.r} zoom={zoom} enter={enter} />
      </AbsoluteFill>
    );
  }
  // graphic
  const g = G.graphic;
  return (
    <AbsoluteFill>
      <Background style={p.style} />
      <Pip p={p} cx={g.pip.cx} cy={g.pip.cy} r={g.pip.r} zoom={zoom} enter={enter} />
    </AbsoluteFill>
  );
};

export const Reel: React.FC<VideoProps> = (p) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const segs = useMemo(() => resolveLayouts(p), [p]);
  const shots = useMemo(() => shotStarts(p), [p]);
  const inCta = p.cta && p.cta.mode === 'append' && t >= p.cta.start;
  const seg = segs.find((s) => t >= s.s && t < s.e) ?? segs[segs.length - 1];
  const layoutAt = (x: number) => (segs.find((s) => x >= s.s && x < s.e) ?? seg).layout;
  const lf = frame - Math.round(seg.s * fps);
  const captionY = G[seg.layout].captionY;
  const changeTimes = segs.slice(1).filter((s, i) => s.layout !== segs[i].layout).map((s) => s.s);
  return (
    <AbsoluteFill style={{backgroundColor: p.style.bg}}>
      <Background style={p.style} />
      {!inCta ? <LayoutView p={p} seg={seg} t={t} lf={lf} fps={fps} shots={shots} /> : null}
      {!inCta ? (
        <BeatLayer
          beats={p.beats}
          style={p.style}
          layoutAt={layoutAt}
          fullBox={G.graphic.stage}
          compactBox={(G[seg.layout] as {compact?: Box}).compact ?? G.face.compact}
          fullDesign={FULL_DESIGN}
          compactDesign={COMPACT_DESIGN}
        />
      ) : null}
      {p.hook ? <HookTitle hook={p.hook} style={p.style} box={{x: 40, y: 260, w: 1000, h: 520}} size={118} /> : null}
      <Captions
        words={p.words}
        style={p.style}
        centerY={p.style.captionY ?? captionY}
        size={p.style.captionSize}
        maxWords={p.style.captionMaxWords}
        maxChars={p.style.captionMaxChars}
        maxWidth={960}
        hideFrom={p.cta && p.cta.mode === 'append' ? p.cta.start : undefined}
      />
      {p.cta && inCta ? (
        <AbsoluteFill>
          <div style={{position: 'absolute', left: 390, top: 250, width: 300, height: 300, borderRadius: '50%', overflow: 'hidden', border: `8px solid ${p.style.accent}`, transform: `scale(${pop(frame - Math.round(p.cta.start * fps), fps, 0)})`}}>
            <FaceVideo media={p.media} w={300} h={300} center={p.style.faceCenter} zoom={1.2} still />
          </div>
          <CtaCard cta={p.cta} style={p.style} box={{x: 40, y: 560, w: 1000, h: 900}} />
        </AbsoluteFill>
      ) : null}
      {p.cta && !inCta && p.cta.mode === 'overlay' && t >= p.cta.start ? <CtaCard cta={p.cta} style={p.style} box={{x: 40, y: 300, w: 1000, h: 900}} /> : null}
      <Flash times={changeTimes} />
      <ProgressBar style={p.style} duration={p.duration} />
      <Audio src={staticFile(p.media.audio)} />
      <SfxTrack props={p} />
    </AbsoluteFill>
  );
};
