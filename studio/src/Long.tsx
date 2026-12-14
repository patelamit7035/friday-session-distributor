import React, {useMemo} from 'react';
import {AbsoluteFill, Audio, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import type {Rect, VideoProps} from './types';
import {Background} from './components/Background';
import {FaceVideo, ScreenVideo} from './components/Media';
import {Captions} from './components/Captions';
import {BeatLayer, Flash, HookTitle, ProgressBar, SfxTrack, type Box} from './components/Overlays';
import {Icon} from './components/beats/Beats';
import {resolveLayouts, shotStarts, type LayoutSeg} from './lib/timeline';
import {clamp01, ease, exitOut, FONT, FONT_DISPLAY, pop} from './lib/anim';
import {ensureFonts} from './lib/fonts';
import {faceZoomAt} from './lib/camera';

ensureFonts();

// 1920x1080 geometry
const G = {
  face: {captionY: 965, compact: {x: 60, y: 70, w: 820, h: 205}, captionX: 960},
  screen: {pip: {x: 1530, y: 40, w: 350, h: 350}, captionY: 985, compact: {x: 60, y: 60, w: 820, h: 205}, captionX: 960},
  split: {screenW: 1300, face: {x: 1340, y: 80, w: 540, h: 540}, captionY: 985, captionX: 650, compact: {x: 1320, y: 690, w: 580, h: 180}},
  graphic: {stage: {x: 150, y: 70, w: 1620, h: 800}, captionY: 975, captionX: 960},
};
// End screen: 16:9 next-video slot beside a subscribe panel. No face circle.
const END = {
  video: {x: 80, y: 320, w: 1040, h: 585},
  subscribe: {x: 1160, y: 320, w: 680, h: 585},
};
const FULL_DESIGN: [number, number] = [1500, 760];
const HOOK_BOX = {
  center: {x: 160, y: 200, w: 1600, h: 560},
  top: {x: 110, y: 50, w: 1700, h: 330},
  bottom: {x: 110, y: 560, w: 1700, h: 330},
};
const COMPACT_DESIGN: [number, number] = [960, 240];

const LayoutView: React.FC<{p: VideoProps; seg: LayoutSeg; t: number; lf: number; fps: number; shots: number[]}> = ({p, seg, t, lf, fps, shots}) => {
  const enter = pop(lf, fps, 0, 220, 18);
  const settle = 1 + 0.05 * (1 - enter);
  const zoom = faceZoomAt(p, t, shots) * (seg.zoom ?? 1);
  const rect: Rect = seg.rect ?? [0, 0, p.media.srcScreenW, p.media.srcScreenH];
  const rectZoom = (0.85 + 0.15 * ease(lf, 0, 14)) * (1 + 0.025 * Math.min(1, lf / (fps * 5)));
  const accent = p.style.accent;
  if (seg.layout === 'face') {
    return (
      <AbsoluteFill style={{transform: `scale(${settle})`}}>
        <FaceVideo media={p.media} w={1920} h={1080} center={p.style.faceCenter} zoom={zoom} />
        <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0) 60%, rgba(0,0,0,0.6) 100%)'}} />
      </AbsoluteFill>
    );
  }
  if (seg.layout === 'screen') {
    const g = G.screen;
    return (
      <AbsoluteFill>
        <div style={{position: 'absolute', inset: 0, transform: `scale(${settle})`}}>
          <ScreenVideo media={p.media} w={1920} h={1080} rect={rect} extraZoom={rectZoom} pad={0.04} />
        </div>
        <div style={{position: 'absolute', left: g.pip.x, top: g.pip.y, width: g.pip.w, height: g.pip.h, borderRadius: 30, overflow: 'hidden', border: `5px solid ${accent}`, boxShadow: '0 20px 50px rgba(0,0,0,0.6)', transform: `scale(${enter})`, transformOrigin: '100% 0'}}>
          <FaceVideo media={p.media} w={g.pip.w} h={g.pip.h} center={p.style.faceCenter} zoom={1.1 * zoom} />
        </div>
      </AbsoluteFill>
    );
  }
  if (seg.layout === 'split') {
    const g = G.split;
    return (
      <AbsoluteFill>
        <Background style={p.style} />
        <div style={{position: 'absolute', left: 0, top: 0, width: g.screenW, height: 1080, overflow: 'hidden', transform: `scale(${settle})`, borderRight: `5px solid ${accent}`}}>
          <ScreenVideo media={p.media} w={g.screenW} h={1080} rect={rect} extraZoom={rectZoom} pad={0.05} />
        </div>
        <div style={{position: 'absolute', left: g.face.x, top: g.face.y, width: g.face.w, height: g.face.h, borderRadius: 36, overflow: 'hidden', border: `5px solid ${accent}`, transform: `translateX(${(1 - enter) * 200}px)`, boxShadow: `0 0 50px ${accent}33`}}>
          <FaceVideo media={p.media} w={g.face.w} h={g.face.h} center={p.style.faceCenter} zoom={zoom} />
        </div>
        <div style={{position: 'absolute', left: g.face.x, top: g.face.y + g.face.h + 18, width: g.face.w, textAlign: 'center', fontFamily: FONT, fontWeight: 800, fontSize: 34, color: '#fff'}}>
          {p.style.brandName}
        </div>
      </AbsoluteFill>
    );
  }
  return (
    <AbsoluteFill>
      <Background style={p.style} />
    </AbsoluteFill>
  );
};

const ChapterCard: React.FC<{p: VideoProps}> = ({p}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const c = (p.chapters ?? []).find((x) => t >= x.s && t < x.s + (x.duration ?? 2.2));
  if (!c) return null;
  const idx = (p.chapters ?? []).indexOf(c);
  const f = frame - Math.round(c.s * fps);
  const dur = Math.round((c.duration ?? 2.2) * fps);
  const inP = ease(f, 0, 9);
  const out = exitOut(f, dur, 8);
  const num = String(c.num ?? idx + 1).padStart(2, '0');
  return (
    <AbsoluteFill style={{clipPath: `inset(0 ${(1 - inP) * 100}% 0 0)`, opacity: out}}>
      <Background style={p.style} intensity={1.3} />
      <AbsoluteFill style={{display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 24}}>
        <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 44, color: '#0d0d0d', background: p.style.accent, padding: '8px 26px', borderRadius: 14, letterSpacing: 4, transform: `scale(${pop(f, fps, 4)})`}}>CHAPTER {num}</div>
        <div style={{fontFamily: FONT_DISPLAY, fontWeight: 900, fontSize: 120, color: '#fff', letterSpacing: -3, textAlign: 'center', maxWidth: 1600, lineHeight: 1.05, transform: `translateY(${(1 - pop(f, fps, 7)) * 60}px)`, opacity: clamp01(pop(f, fps, 7) * 2)}}>{c.title}</div>
        <div style={{height: 10, width: 500 * ease(f, 10, 24), background: p.style.accent, borderRadius: 6}} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const LowerThird: React.FC<{p: VideoProps}> = ({p}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const lt = p.lowerThird;
  if (!lt) return null;
  const f = frame - Math.round(lt.s * fps);
  const dur = Math.round((lt.duration ?? 5) * fps);
  if (f < 0 || f >= dur) return null;
  const inP = pop(f, fps, 0, 160, 18);
  const out = exitOut(f, dur, 10);
  return (
    <div style={{position: 'absolute', left: 70, top: 760, display: 'flex', alignItems: 'stretch', opacity: out, transform: `translateX(${(1 - inP) * -600}px)`}}>
      <div style={{width: 14, background: p.style.accent, borderRadius: 6}} />
      <div style={{background: 'rgba(13,13,13,0.9)', padding: '18px 34px', borderRadius: '0 18px 18px 0', border: '1px solid rgba(255,255,255,0.1)'}}>
        <div style={{fontFamily: FONT_DISPLAY, fontWeight: 900, fontSize: 56, color: '#fff', letterSpacing: -1}}>{lt.name}</div>
        {lt.title ? <div style={{fontFamily: FONT, fontWeight: 600, fontSize: 30, color: p.style.accent, marginTop: 4, opacity: ease(f, 8, 16)}}>{lt.title}</div> : null}
      </div>
    </div>
  );
};

const MontageTag: React.FC<{p: VideoProps}> = ({p}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const m = p.montage;
  const t = frame / fps;
  const m0 = m?.start ?? 0;
  if (!m || t < m0 || t >= m.end) return null;
  const f = frame - Math.round(m0 * fps);
  const blink = 0.5 + 0.5 * Math.sin(frame / 4);
  const bar = 70 * ease(f, 0, 6);
  return (
    <>
      <div style={{position: 'absolute', left: 0, top: 0, width: 1920, height: bar, background: '#000'}} />
      <div style={{position: 'absolute', left: 0, bottom: 0, width: 1920, height: bar, background: '#000'}} />
      <div style={{position: 'absolute', left: 60, top: 100, display: 'flex', flexDirection: 'column', alignItems: 'flex-start', gap: 12, transform: `translateX(${(1 - pop(f, fps, 0, 200, 16)) * -500}px)`}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 14, background: 'rgba(13,13,13,0.85)', padding: '12px 24px', borderRadius: 14, border: `2px solid ${p.style.accent}`}}>
          <div style={{width: 18, height: 18, borderRadius: '50%', background: p.style.bad, opacity: blink}} />
          <div style={{fontFamily: FONT, fontWeight: 900, fontSize: 34, color: '#fff', letterSpacing: 3}}>{m.label ?? 'COMING UP'}</div>
        </div>
        {m.title ? (
          <div style={{fontFamily: FONT_DISPLAY, fontWeight: 900, fontSize: 52, color: '#0d0d0d', background: p.style.accent, padding: '8px 22px', borderRadius: 14, letterSpacing: -1, opacity: ease(f, 6, 14), boxShadow: '0 20px 50px rgba(0,0,0,0.5)'}}>{m.title}</div>
        ) : null}
      </div>
    </>
  );
};

const EndScreen: React.FC<{p: VideoProps}> = ({p}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const es = p.endScreen;
  if (!es) return null;
  const f = frame - Math.round(es.start * fps);
  if (f < 0) return null;
  const accent = p.style.accent;
  const click = f > 40 && f < 50;
  return (
    <AbsoluteFill>
      <Background style={p.style} intensity={1.2} />
      <div style={{position: 'absolute', top: 90, width: 1920, textAlign: 'center', fontFamily: FONT_DISPLAY, fontWeight: 900, fontSize: 84, color: '#fff', letterSpacing: -2, transform: `translateY(${(1 - pop(f, fps, 0)) * -80}px)`}}>
        {es.title ?? 'Agla step?'}
      </div>
      {es.text ? <div style={{position: 'absolute', top: 200, width: 1920, textAlign: 'center', fontFamily: FONT, fontWeight: 700, fontSize: 42, color: accent, opacity: ease(f, 6, 14)}}>{es.text}</div> : null}
      {/* placeholder area for a YouTube end-screen video element */}
      <div style={{position: 'absolute', left: END.video.x, top: END.video.y, width: END.video.w, height: END.video.h, borderRadius: 28, border: `4px dashed rgba(255,255,255,0.35)`, display: 'flex', alignItems: 'center', justifyContent: 'center', flexDirection: 'column', gap: 16, opacity: ease(f, 4, 14), transform: `scale(${0.94 + 0.06 * pop(f, fps, 4)})`}}>
        <Icon name="CirclePlay" size={110} color={accent} />
        <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 44, color: '#fff'}}>Agla video dekho</div>
      </div>
      <div style={{position: 'absolute', left: END.subscribe.x, top: END.subscribe.y, width: END.subscribe.w, height: END.subscribe.h, borderRadius: 28, background: 'rgba(13,13,13,0.82)', border: `4px solid ${accent}`, boxShadow: `0 0 48px ${accent}33`, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 28, opacity: ease(f, 6, 16), transform: `scale(${pop(f, fps, 8)})`}}>
        <Icon name={f > 45 ? 'BellRing' : 'MonitorPlay'} size={96} color={accent} />
        <div style={{fontFamily: FONT_DISPLAY, fontWeight: 900, fontSize: 48, color: '#fff', letterSpacing: -1, textAlign: 'center'}}>{p.style.brandName}</div>
        <div style={{display: 'flex', alignItems: 'center', gap: 14, background: f > 45 ? '#3a3a3a' : p.style.bad, color: '#fff', fontFamily: FONT, fontWeight: 900, fontSize: 40, padding: '18px 36px', borderRadius: 16, transform: `scale(${click ? 0.92 : 1})`}}>
          <Icon name={f > 45 ? 'BellRing' : 'MonitorPlay'} size={46} color="#fff" />
          {f > 45 ? 'SUBSCRIBED' : es.subscribe ?? 'SUBSCRIBE'}
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const Long: React.FC<VideoProps> = (p) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const segs = useMemo(() => resolveLayouts(p), [p]);
  const shots = useMemo(() => shotStarts(p), [p]);
  const seg = segs.find((s) => t >= s.s && t < s.e) ?? segs[segs.length - 1];
  const layoutAt = (x: number) => (segs.find((s) => x >= s.s && x < s.e) ?? seg).layout;
  const lf = frame - Math.round(seg.s * fps);
  const inEnd = p.endScreen && t >= p.endScreen.start;
  const g = G[seg.layout] as {captionY: number; captionX: number; compact?: Box};
  const changeTimes = segs.slice(1).filter((s, i) => s.layout !== segs[i].layout).map((s) => s.s);
  if (p.montage) changeTimes.push(p.montage.end, ...(p.montage.start ? [p.montage.start] : []));
  return (
    <AbsoluteFill style={{backgroundColor: p.style.bg}}>
      {!inEnd ? <LayoutView p={p} seg={seg} t={t} lf={lf} fps={fps} shots={shots} /> : null}
      {!inEnd ? (
        <BeatLayer beats={p.beats} style={p.style} layoutAt={layoutAt} fullBox={G.graphic.stage} compactBox={g.compact ?? G.face.compact} fullDesign={FULL_DESIGN} compactDesign={COMPACT_DESIGN} />
      ) : null}
      {!inEnd ? <MontageTag p={p} /> : null}
      {p.hook && !inEnd ? <HookTitle hook={p.hook} style={p.style} box={HOOK_BOX[p.hook.position ?? 'center']} size={p.hook.size ?? 130} /> : null}
      {!inEnd ? <LowerThird p={p} /> : null}
      <Captions words={p.words} style={p.style} centerY={p.style.captionY ?? g.captionY} centerX={g.captionX} size={p.style.captionSize} maxWords={p.style.captionMaxWords} maxChars={p.style.captionMaxChars} maxWidth={seg.layout === 'split' ? 1200 : 1400} hideFrom={p.endScreen?.start} gap={0.5} />
      <ChapterCard p={p} />
      <EndScreen p={p} />
      <Flash times={changeTimes} />
      <ProgressBar style={p.style} duration={p.duration} y={1074} h={6} />
      <Audio src={staticFile(p.media.audio)} />
      <SfxTrack props={p} />
    </AbsoluteFill>
  );
};
