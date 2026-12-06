import React from 'react';
import {AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import type {Beat, Cta, Hook, LayoutName, Style, VideoProps} from '../types';
import {clamp01, colorOf, ease, exitOut, FONT, FONT_DISPLAY, pop} from '../lib/anim';
import {beatMode, sfxEvents} from '../lib/timeline';
import {BeatBody, Icon} from './beats/Beats';

export type Box = {x: number; y: number; w: number; h: number};

/** Fit a design box (dw x dh) into a target box with uniform scale, centred. */
export const Fit: React.FC<{box: Box; dw: number; dh: number; children: React.ReactNode}> = ({box, dw, dh, children}) => {
  const k = Math.min(box.w / dw, box.h / dh);
  return (
    <div style={{position: 'absolute', left: box.x + (box.w - dw * k) / 2, top: box.y + (box.h - dh * k) / 2, width: dw, height: dh, transform: `scale(${k})`, transformOrigin: '0 0'}}>
      {children}
    </div>
  );
};

/** Renders all active (non-camera) beats into the stage (full) or compact zone for the current layout. */
export const BeatLayer: React.FC<{
  beats: Beat[];
  style: Style;
  layoutAt: (t: number) => LayoutName;
  fullBox: Box;
  compactBox: Box;
  fullDesign: [number, number];
  compactDesign: [number, number];
}> = ({beats, style, layoutAt, fullBox, compactBox, fullDesign, compactDesign}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const active = beats.filter((b) => b.type !== 'face' && b.type !== 'screen' && t >= b.s && t < b.e);
  return (
    <>
      {active.map((b, i) => {
        const layout = layoutAt(b.s + 0.01);
        const mode = beatMode(b, layout);
        const [dw, dh] = mode === 'full' ? fullDesign : compactDesign;
        const box = mode === 'full' ? fullBox : compactBox;
        const sf = Math.round(b.s * fps);
        const ctx = {b, f: frame - sf, dur: Math.round((b.e - b.s) * fps), fps, style, mode, W: dw, H: dh};
        return (
          <Fit key={`${b.s}-${i}`} box={box} dw={dw} dh={dh}>
            <BeatBody ctx={ctx} />
          </Fit>
        );
      })}
    </>
  );
};

/** Hook title card for the first seconds: kinetic words, highlight words on a coloured marker. */
export const HookTitle: React.FC<{hook: Hook; style: Style; box: Box; size: number}> = ({hook, style, box, size}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const dur = Math.round(hook.duration * fps);
  if (frame >= dur) return null;
  const hc = colorOf(hook.highlightColor ?? 'accent', style, style.accent);
  const hl = (hook.highlight ?? []).map((h) => h.toLowerCase());
  // split into tokens, keeping highlight phrases together
  const tokens: {text: string; hi: boolean}[] = [];
  let rest = hook.text;
  while (rest.length) {
    const low = rest.toLowerCase();
    let best = -1;
    let bestH = '';
    for (const h of hl) {
      const i = low.indexOf(h);
      if (i >= 0 && (best < 0 || i < best)) {
        best = i;
        bestH = h;
      }
    }
    if (best < 0) {
      rest.split(' ').filter(Boolean).forEach((w) => tokens.push({text: w, hi: false}));
      break;
    }
    rest.slice(0, best).split(' ').filter(Boolean).forEach((w) => tokens.push({text: w, hi: false}));
    tokens.push({text: rest.slice(best, best + bestH.length), hi: true});
    rest = rest.slice(best + bestH.length);
  }
  const out = exitOut(frame, dur, 8);
  return (
    <div style={{position: 'absolute', left: box.x, top: box.y, width: box.w, height: box.h, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', opacity: out, transform: `scale(${0.9 + 0.1 * out})`}}>
      {hook.sub ? (
        <div style={{fontFamily: FONT, fontWeight: 800, fontSize: size * 0.32, color: '#0d0d0d', background: style.accent, padding: `${size * 0.06}px ${size * 0.2}px`, borderRadius: size * 0.12, marginBottom: size * 0.25, textTransform: 'uppercase', letterSpacing: 2, transform: `scale(${pop(frame, fps, 0)})`}}>
          {hook.sub}
        </div>
      ) : null}
      <div style={{display: 'flex', flexWrap: 'wrap', justifyContent: 'center', alignItems: 'center', columnGap: size * 0.24, rowGap: size * 0.12, maxWidth: box.w}}>
        {tokens.map((tk, i) => {
          const p = pop(frame, fps, 2 + i * 4, 230, 13);
          return (
            <span
              key={i}
              style={{
                display: 'inline-block',
                fontFamily: FONT_DISPLAY,
                fontWeight: 900,
                fontSize: size,
                lineHeight: 1.05,
                letterSpacing: -2,
                textTransform: 'uppercase',
                color: tk.hi ? '#fff' : '#fff',
                background: tk.hi ? hc : 'transparent',
                padding: tk.hi ? `0 ${size * 0.16}px ${size * 0.04}px` : 0,
                borderRadius: size * 0.14,
                transform: `translateY(${(1 - p) * 80}px) scale(${0.6 + 0.4 * p}) rotate(${tk.hi ? -2 * p : 0}deg)`,
                opacity: clamp01(p * 2),
                WebkitTextStroke: tk.hi ? 0 : `${size * 0.06}px #000`,
                paintOrder: 'stroke fill',
                textShadow: tk.hi ? 'none' : '0 10px 40px rgba(0,0,0,0.85)',
                boxShadow: tk.hi ? `0 0 60px ${hc}66, 0 20px 50px rgba(0,0,0,0.6)` : 'none',
              }}
            >
              {tk.text}
            </span>
          );
        })}
      </div>
    </div>
  );
};

export const ProgressBar: React.FC<{style: Style; duration: number; y?: number; h?: number}> = ({style, duration, y = 0, h = 10}) => {
  const frame = useCurrentFrame();
  const {fps, width} = useVideoConfig();
  const p = clamp01(frame / fps / duration);
  return (
    <div style={{position: 'absolute', left: 0, top: y, width, height: h, background: 'rgba(255,255,255,0.12)'}}>
      <div style={{width: width * p, height: h, background: style.accent, boxShadow: `0 0 18px ${style.accent}`, borderRadius: `0 ${h}px ${h}px 0`}} />
    </div>
  );
};

/** Synthesised SFX on beat entrances / layout changes, mixed quietly under the voice. */
export const SfxTrack: React.FC<{props: VideoProps}> = ({props}) => {
  const {fps} = useVideoConfig();
  const ev = React.useMemo(() => sfxEvents(props), [props]);
  return (
    <>
      {ev.map((e, i) => (
        <Sequence key={i} from={Math.max(0, Math.round(e.t * fps) - 1)} durationInFrames={Math.round(fps * 1.2)} layout="none">
          <Audio src={staticFile(`sfx/${e.name}.wav`)} volume={e.vol} />
        </Sequence>
      ))}
    </>
  );
};

/** End-of-reel CTA card: keyword pill, icon, sub-line. */
export const CtaCard: React.FC<{cta: Cta; style: Style; box: Box; scale?: number}> = ({cta, style, box, scale = 1}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const sf = Math.round(cta.start * fps);
  const f = frame - sf;
  if (f < 0) return null;
  const p = pop(f, fps, 0, 170, 14);
  const kw = cta.keyword ?? (cta.text.match(/'([^']+)'/)?.[1] ?? '');
  const parts = kw ? cta.text.split(new RegExp(`'?${kw}'?`)) : [cta.text];
  const pulse = 1 + 0.04 * Math.sin(f / 4);
  const S = scale;
  return (
    <div style={{position: 'absolute', left: box.x, top: box.y, width: box.w, height: box.h, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
      <div style={{width: box.w, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 34 * S, transform: `translateY(${(1 - p) * 200}px) scale(${0.8 + 0.2 * p})`, opacity: clamp01(p * 2)}}>
        <div style={{width: 190 * S, height: 190 * S, borderRadius: '50%', background: style.accent, display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: `0 0 90px ${style.accent}77`, transform: `scale(${pop(f, fps, 4, 260, 10)}) rotate(${Math.sin(f / 6) * 6}deg)`}}>
          <Icon name={cta.icon ?? 'MessageCircle'} size={104 * S} color="#0d0d0d" stroke={2.6} />
        </div>
        <div style={{fontFamily: FONT_DISPLAY, fontWeight: 900, fontSize: 96 * S, color: '#fff', textAlign: 'center', lineHeight: 1.1, letterSpacing: -2, textTransform: 'uppercase', display: 'flex', flexWrap: 'wrap', justifyContent: 'center', alignItems: 'center', columnGap: 22 * S, rowGap: 16 * S}}>
          {parts[0] ? <span>{parts[0].trim()}</span> : null}
          {kw ? (
            <span style={{background: style.accent, color: '#0d0d0d', padding: `${6 * S}px ${26 * S}px`, borderRadius: 22 * S, transform: `scale(${pulse * pop(f, fps, 8, 260, 10)})`, display: 'inline-block', boxShadow: `0 0 60px ${style.accent}88`}}>
              {kw}
            </span>
          ) : null}
          {parts[1] ? <span>{parts[1].trim()}</span> : null}
        </div>
        {cta.sub ? (
          <div style={{fontFamily: FONT, fontWeight: 700, fontSize: 52 * S, color: '#d6d6d6', textAlign: 'center', opacity: ease(f, 10, 18), transform: `translateY(${(1 - ease(f, 10, 18)) * 30}px)`}}>
            {cta.sub}
          </div>
        ) : null}
        <div style={{marginTop: 10 * S, opacity: ease(f, 16, 24), transform: `translateY(${Math.sin(f / 5) * 10}px)`}}>
          <Icon name="ChevronsDown" size={90 * S} color={style.accent} stroke={3} />
        </div>
      </div>
    </div>
  );
};

/** Short white flash on layout changes (hides the jump). */
export const Flash: React.FC<{times: number[]}> = ({times}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const near = times.find((x) => t >= x && t < x + 0.12);
  if (near === undefined) return null;
  const k = 1 - (t - near) / 0.12;
  return <AbsoluteFill style={{background: '#fff', opacity: 0.22 * k, pointerEvents: 'none'}} />;
};
