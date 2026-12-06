import React from 'react';
import {interpolate} from 'remotion';
import type {Beat, BeatItem, Style} from '../../types';
import {clamp01, colorOf, ease, exitOut, FONT, FONT_DISPLAY, iconByName, pop, rand} from '../../lib/anim';
import {itemDelay, numberDelay} from '../../lib/timeline';

export type BeatCtx = {
  b: Beat;
  f: number; // local frame since beat start
  dur: number; // beat duration in frames
  fps: number;
  style: Style;
  mode: 'full' | 'compact';
  W: number; // design box
  H: number;
};

const card = (style: Style, extra?: React.CSSProperties): React.CSSProperties => ({
  background: 'linear-gradient(160deg, rgba(34,34,34,0.96), rgba(18,18,18,0.96))',
  border: '2px solid rgba(255,255,255,0.09)',
  borderRadius: 34,
  boxShadow: '0 30px 80px rgba(0,0,0,0.55), inset 0 1px 0 rgba(255,255,255,0.06)',
  ...extra,
});

const fitSize = (text: string, boxW: number, max: number, k = 0.64) =>
  Math.max(36, Math.min(max, boxW / Math.max(1, text.length * k)));

export const Icon: React.FC<{name?: string; size: number; color: string; stroke?: number}> = ({
  name,
  size,
  color,
  stroke = 2.4,
}) => {
  const I = iconByName(name);
  if (!I) return null;
  return <I size={size} color={color} strokeWidth={stroke} />;
};

const IconBadge: React.FC<{name?: string; size: number; color: string; p: number; solid?: boolean}> = ({
  name,
  size,
  color,
  p,
  solid,
}) => (
  <div
    style={{
      width: size,
      height: size,
      borderRadius: '50%',
      flexShrink: 0,
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      background: solid ? color : `${color}22`,
      border: `${Math.max(3, size * 0.035)}px solid ${color}`,
      boxShadow: `0 0 ${size * 0.4}px ${color}55`,
      transform: `scale(${p}) rotate(${(1 - p) * -40}deg)`,
    }}
  >
    <Icon name={name} size={size * 0.5} color={solid ? '#0d0d0d' : color} stroke={2.6} />
  </div>
);

const itemFrame = (ctx: BeatCtx, it: BeatItem, i: number) =>
  it.t !== undefined ? Math.round((it.t - ctx.b.s) * ctx.fps) : Math.round(itemDelay(ctx.b, i) * ctx.fps);

/* ------------------------------------------------------------------ keyword */
const Keyword: React.FC<{ctx: BeatCtx}> = ({ctx}) => {
  const {b, f, fps, style, mode, W, H} = ctx;
  const text = b.text ?? '';
  const color = colorOf(b.color, style, '#ffffff');
  const words = text.split(' ');
  if (mode === 'compact') {
    const size = fitSize(text, W * 0.94, 118, 0.66);
    return (
      <div style={{width: W, height: H, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 10}}>
        {b.sub ? (
          <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 34, color: '#0d0d0d', background: style.accent, padding: '6px 18px', borderRadius: 12, transform: `scale(${pop(f, fps, 0)})`, textTransform: 'uppercase', letterSpacing: 1}}>
            {b.sub}
          </div>
        ) : null}
        <div style={{display: 'flex', gap: size * 0.25, fontFamily: FONT_DISPLAY, fontWeight: 900, fontSize: size, textTransform: 'uppercase', letterSpacing: -1, lineHeight: 1}}>
          {words.map((w, i) => {
            const p = pop(f, fps, 2 + i * 3, 260, 15);
            return (
              <span key={i} style={{color, transform: `translateY(${(1 - p) * 60}px) scale(${0.6 + 0.4 * p})`, opacity: clamp01(p * 2), display: 'inline-block', textShadow: '0 8px 30px rgba(0,0,0,0.8)', WebkitTextStroke: '3px #000', paintOrder: 'stroke fill'}}>
                {w}
              </span>
            );
          })}
        </div>
      </div>
    );
  }
  const lines: string[] = [];
  let cur = '';
  for (const w of words) {
    if ((cur + ' ' + w).trim().length > 11 && cur) {
      lines.push(cur);
      cur = w;
    } else cur = (cur + ' ' + w).trim();
  }
  if (cur) lines.push(cur);
  const longest = Math.max(...lines.map((l) => l.length));
  const size = Math.min(fitSize('x'.repeat(longest), W * 0.92, 170, 0.66), (H * 0.7) / lines.length / 1.05);
  const bar = ease(f, 8, 22);
  let wi = 0;
  return (
    <div style={{width: W, height: H, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 18}}>
      {b.sub ? (
        <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 40, color: '#0d0d0d', background: style.accent, padding: '8px 22px', borderRadius: 14, transform: `scale(${pop(f, fps, 0)})`, textTransform: 'uppercase', letterSpacing: 1.5, marginBottom: 12}}>
          {b.sub}
        </div>
      ) : null}
      {b.icon ? <IconBadge name={b.icon} size={150} color={color === '#ffffff' ? style.accent : color} p={pop(f, fps, 0)} /> : null}
      {lines.map((ln, li) => (
        <div key={li} style={{display: 'flex', gap: size * 0.22, fontFamily: FONT_DISPLAY, fontWeight: 900, fontSize: size, lineHeight: 1.02, textTransform: 'uppercase', letterSpacing: -2}}>
          {ln.split(' ').map((w) => {
            const p = pop(f, fps, 1 + wi++ * 3, 240, 14);
            return (
              <span key={wi} style={{display: 'inline-block', color, transform: `translateY(${(1 - p) * 90}px) rotate(${(1 - p) * 8}deg)`, opacity: clamp01(p * 2), textShadow: '0 12px 40px rgba(0,0,0,0.6)'}}>
                {w}
              </span>
            );
          })}
        </div>
      ))}
      <div style={{height: 14, width: W * 0.5 * bar, background: color === '#ffffff' ? style.accent : color, borderRadius: 8, marginTop: 10}} />
    </div>
  );
};

/* ------------------------------------------------------------------ icon */
const IconBeat: React.FC<{ctx: BeatCtx}> = ({ctx}) => {
  const {b, f, fps, style, mode, W, H} = ctx;
  const color = colorOf(b.color, style, style.accent);
  const p = pop(f, fps, 0, 200, 12);
  const label = b.label ?? b.text ?? '';
  if (mode === 'compact') {
    const wrap = !!b.wrap && label.length > 16;
    const size = wrap ? Math.min(72, fitSize(label, (W - 260) * 1.8, 84, 0.62)) : fitSize(label, W - 260, 84, 0.62);
    return (
      <div style={{width: W, height: H, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
        <div style={{...card(style), display: 'flex', alignItems: 'center', gap: 28, padding: '22px 40px 22px 24px', borderRadius: 120, transform: `scale(${0.7 + 0.3 * p})`, opacity: clamp01(p * 2)}}>
          <IconBadge name={b.icon} size={150} color={color} p={pop(f, fps, 2)} solid />
          <div style={{display: 'flex', flexDirection: 'column'}}>
            <div style={{fontFamily: FONT, fontWeight: 900, fontSize: size, color: '#fff', textTransform: 'uppercase', letterSpacing: -1, lineHeight: 1, ...(wrap ? {maxWidth: W - 300, lineHeight: 1.05} : {})}}>{label}</div>
            {b.sub ? <div style={{fontFamily: FONT, fontWeight: 600, fontSize: 36, color: '#bbb', marginTop: 8}}>{b.sub}</div> : null}
          </div>
        </div>
      </div>
    );
  }
  const ring = (f % 30) / 30;
  return (
    <div style={{width: W, height: H, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 40}}>
      <div style={{position: 'relative', width: 340, height: 340, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
        <div style={{position: 'absolute', width: 340, height: 340, borderRadius: '50%', border: `4px solid ${color}`, opacity: (1 - ring) * 0.6 * p, transform: `scale(${1 + ring * 0.35})`}} />
        <IconBadge name={b.icon} size={300} color={color} p={p} />
      </div>
      <div style={{fontFamily: FONT_DISPLAY, fontWeight: 900, fontSize: fitSize(label, W * 0.9, 110, 0.64), color: '#fff', textTransform: 'uppercase', textAlign: 'center', letterSpacing: -1.5, lineHeight: 1.05, transform: `translateY(${(1 - pop(f, fps, 4)) * 50}px)`, opacity: clamp01(pop(f, fps, 4) * 2)}}>
        {label}
      </div>
      {b.sub ? <div style={{fontFamily: FONT, fontWeight: 600, fontSize: 44, color: '#bdbdbd', opacity: ease(f, 8, 16)}}>{b.sub}</div> : null}
    </div>
  );
};

/* ------------------------------------------------------------------ number */
const fmtNum = (v: number) => (Number.isInteger(v) ? v.toLocaleString('en-IN') : v.toFixed(1));

const NumberBeat: React.FC<{ctx: BeatCtx}> = ({ctx}) => {
  const {b, f, fps, style, mode, W, H} = ctx;
  const values = b.values ?? (typeof b.value === 'number' ? [b.value] : [Number(b.value) || 0]);
  const times = b.times;
  const color = colorOf(b.color, style, style.accent);
  const startF = (i: number) => (times?.[i] !== undefined ? Math.round((times[i] - b.s) * fps) : Math.round(numberDelay(b, i) * fps));
  const shown = values.map((v, i) => {
    const lf = f - startF(i);
    const p = pop(lf, fps, 0, 220, 13);
    const count = interpolate(lf, [0, 12], [0, v], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
    return {v, p, lf, count: Math.round(count)};
  });
  const latest = shown.reduce((acc, s, i) => (s.lf >= 0 ? i : acc), 0);
  const compact = mode === 'compact';
  const n = values.length;
  const size = compact ? Math.min(120, (W / n) * 0.5) : n === 1 ? 260 : Math.min(150, (W / n) * 0.42);
  // keep the row inside the stage: shrink by the widest final value (prefix + digits + suffix)
  const maxChars = Math.max(...values.map((v) => `${b.prefix ?? ''}${fmtNum(v)}${b.suffix ?? ''}`.length));
  const fitRow = (W - (compact ? 24 : 34) * (n - 1)) / n / (maxChars * 0.62 + 0.75);
  const sizeFit = Math.min(size, fitRow);
  const horizontal = compact || W / H > 1.3 || n <= 3;
  return (
    <div style={{width: W, height: H, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: compact ? 8 : 40}}>
      {b.label && !compact ? (
        <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 50, color: '#fff', textTransform: 'uppercase', letterSpacing: 1, opacity: ease(f, 0, 8), transform: `translateY(${(1 - ease(f, 0, 8)) * -30}px)`}}>{b.label}</div>
      ) : null}
      <div style={{display: 'flex', flexDirection: horizontal ? 'row' : 'column', gap: compact ? 24 : 34, alignItems: 'center'}}>
        {shown.map((s, i) => {
          if (s.lf < 0) return <div key={i} style={{width: sizeFit * 2.2, opacity: 0}} />;
          const isLatest = i === latest;
          return (
            <div
              key={i}
              style={{
                ...card(style, {borderRadius: compact ? 28 : 40, border: `3px solid ${isLatest ? color : 'rgba(255,255,255,0.12)'}`}),
                padding: compact ? '14px 30px' : `${sizeFit * 0.22}px ${sizeFit * 0.3}px`,
                transform: `scale(${(0.5 + 0.5 * s.p) * (isLatest ? 1.06 : 0.94)}) translateY(${(1 - s.p) * 80}px)`,
                opacity: clamp01(s.p * 2) * (isLatest ? 1 : 0.75),
                fontFamily: FONT_DISPLAY,
                fontWeight: 900,
                fontSize: sizeFit,
                color: isLatest ? color : '#fff',
                letterSpacing: -2,
                lineHeight: 1,
                boxShadow: isLatest ? `0 0 60px ${color}44, 0 30px 60px rgba(0,0,0,0.5)` : undefined,
              }}
            >
              {b.prefix ?? ''}
              {fmtNum(s.count)}
              {b.suffix ?? ''}
            </div>
          );
        })}
      </div>
      {b.sub ? <div style={{fontFamily: FONT, fontWeight: 600, fontSize: compact ? 32 : 44, color: '#c8c8c8', opacity: ease(f, 6, 14)}}>{b.sub}</div> : null}
    </div>
  );
};

/* ------------------------------------------------------------------ flow */
const Flow: React.FC<{ctx: BeatCtx}> = ({ctx}) => {
  const {b, f, fps, style, W, H, mode} = ctx;
  const items = b.items ?? [];
  const horizontal = mode === 'compact' || W / H > 1.3;
  const n = items.length;
  const nodeW = horizontal ? Math.min(360, (W - (n - 1) * 90) / n) : Math.min(700, W * 0.72);
  const nodeH = horizontal ? (mode === 'compact' ? Math.min(H * 0.8, 190) : 260) : Math.min(170, (H - (n - 1) * 70 - (b.title ? 90 : 0)) / n);
  return (
    <div style={{width: W, height: H, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 26}}>
      {b.title && mode !== 'compact' ? (
        <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 46, color: style.accent, textTransform: 'uppercase', letterSpacing: 2, opacity: ease(f, 0, 8)}}>{b.title}</div>
      ) : null}
      <div style={{display: 'flex', flexDirection: horizontal ? 'row' : 'column', alignItems: 'center'}}>
        {items.map((it, i) => {
          const lf = f - itemFrame(ctx, it, i);
          const p = pop(lf, fps, 0, 220, 13);
          const color = colorOf(it.color, style, '#ffffff');
          const arrowP = ease(lf, 0, 8);
          const isBad = it.color === 'bad';
          const shake = isBad && lf >= 0 && lf < 12 ? Math.sin(lf * 2.2) * (12 - lf) * 1.2 : 0;
          const labelSize = fitSize(it.text, nodeW - (horizontal ? 40 : nodeH + 60), horizontal ? 64 : 72, 0.64);
          return (
            <React.Fragment key={i}>
              {i > 0 ? (
                <div style={{width: horizontal ? 90 : 60, height: horizontal ? 60 : 70, display: 'flex', alignItems: 'center', justifyContent: 'center', opacity: arrowP}}>
                  <div style={{transform: `scale(${0.4 + 0.6 * arrowP})`}}>
                    <Icon name={horizontal ? 'ArrowRight' : 'ArrowDown'} size={56} color={style.accent} stroke={3.2} />
                  </div>
                </div>
              ) : null}
              <div
                style={{
                  ...card(style, {border: `3px solid ${lf >= 0 ? color : 'transparent'}`}),
                  width: nodeW,
                  height: nodeH,
                  display: 'flex',
                  flexDirection: horizontal ? 'column' : 'row',
                  alignItems: 'center',
                  justifyContent: horizontal ? 'center' : 'flex-start',
                  gap: horizontal ? 14 : 28,
                  padding: horizontal ? 14 : '0 34px',
                  boxSizing: 'border-box',
                  opacity: lf < 0 ? 0.0 : clamp01(p * 2),
                  transform: `scale(${0.6 + 0.4 * p}) translateX(${shake}px)`,
                  boxShadow: lf >= 0 && color !== '#ffffff' ? `0 0 50px ${color}40, 0 30px 70px rgba(0,0,0,0.5)` : undefined,
                }}
              >
                {it.icon ? <IconBadge name={it.icon} size={horizontal ? Math.min(110, nodeH * 0.45) : nodeH * 0.62} color={color === '#ffffff' ? style.accent : color} p={pop(lf, fps, 3)} solid={isBad} /> : null}
                <div style={{fontFamily: FONT_DISPLAY, fontWeight: 900, fontSize: labelSize, color, textTransform: 'uppercase', letterSpacing: -1, lineHeight: 1, textAlign: 'center'}}>
                  {it.text}
                </div>
              </div>
            </React.Fragment>
          );
        })}
      </div>
      {b.sub && mode !== 'compact' ? <div style={{fontFamily: FONT, fontWeight: 700, fontSize: 44, color: '#cfcfcf', opacity: ease(f, Math.round((b.e - b.s) * fps * 0.6), Math.round((b.e - b.s) * fps * 0.6) + 8)}}>{b.sub}</div> : null}
    </div>
  );
};

/* ------------------------------------------------------------------ list */
const List: React.FC<{ctx: BeatCtx}> = ({ctx}) => {
  const {b, f, fps, style, W, H} = ctx;
  const items = b.items ?? [];
  const rowH = Math.min(150, (H - (b.title ? 120 : 0)) / Math.max(1, items.length) - 18);
  return (
    <div style={{width: W, height: H, display: 'flex', flexDirection: 'column', justifyContent: 'center', alignItems: 'center', gap: 18}}>
      {b.title ? <div style={{fontFamily: FONT_DISPLAY, fontWeight: 900, fontSize: 70, color: '#fff', textTransform: 'uppercase', marginBottom: 16, opacity: ease(f, 0, 8), letterSpacing: -1}}>{b.title}</div> : null}
      {items.map((it, i) => {
        const lf = f - itemFrame(ctx, it, i);
        const p = pop(lf, fps, 0, 220, 14);
        const tick = pop(lf, fps, 5, 300, 12);
        const color = colorOf(it.color, style, style.good);
        return (
          <div key={i} style={{...card(style), width: W * 0.9, height: rowH, display: 'flex', alignItems: 'center', gap: 30, padding: '0 34px', boxSizing: 'border-box', opacity: lf < 0 ? 0.0 : clamp01(p * 2), transform: `translateX(${(1 - p) * -120}px)`}}>
            <div style={{width: rowH * 0.6, height: rowH * 0.6, borderRadius: '50%', background: color, display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${tick})`, flexShrink: 0}}>
              <Icon name={it.icon ?? 'Check'} size={rowH * 0.38} color="#0d0d0d" stroke={3.5} />
            </div>
            <div style={{fontFamily: FONT, fontWeight: 800, fontSize: fitSize(it.text, W * 0.62, rowH * 0.42, 0.58), color: '#fff', lineHeight: 1.05}}>{it.text}</div>
          </div>
        );
      })}
    </div>
  );
};

/* ------------------------------------------------------------------ compare */
const Compare: React.FC<{ctx: BeatCtx}> = ({ctx}) => {
  const {b, f, fps, style, W, H} = ctx;
  const cols = [
    {side: b.left, color: style.bad, icon: b.left?.icon ?? 'X', mark: 'X', delay: 0},
    {side: b.right, color: style.good, icon: b.right?.icon ?? 'Check', mark: 'Check', delay: Math.round(((b.e - b.s) * fps) * 0.35)},
  ];
  const colW = (W - 40) / 2;
  return (
    <div style={{width: W, height: H, display: 'flex', gap: 40, alignItems: 'center', justifyContent: 'center', padding: '40px 0', boxSizing: 'border-box'}}>
      {cols.map((c, ci) => {
        const p = pop(f, fps, c.delay, 200, 14);
        const items = c.side?.items ?? [];
        return (
          <div key={ci} style={{...card(style, {border: `3px solid ${c.color}`}), width: colW, display: 'flex', flexDirection: 'column', alignItems: 'center', padding: '36px 22px', boxSizing: 'border-box', gap: 22, opacity: clamp01(p * 2), transform: `translateY(${(1 - p) * 120}px) scale(${0.8 + 0.2 * p})`, boxShadow: `0 0 60px ${c.color}30`}}>
            <IconBadge name={c.icon} size={130} color={c.color} p={pop(f, fps, c.delay + 4)} solid />
            <div style={{fontFamily: FONT_DISPLAY, fontWeight: 900, fontSize: fitSize(c.side?.title ?? '', colW - 40, 62, 0.62), color: c.color, textTransform: 'uppercase', textAlign: 'center', lineHeight: 1}}>{c.side?.title}</div>
            {items.map((it, i) => {
              const lf = f - (it.t !== undefined ? Math.round((it.t - b.s) * fps) : c.delay + 8 + i * 6);
              const ip = pop(lf, fps, 0, 240, 14);
              return (
                <div key={i} style={{display: 'flex', alignItems: 'center', gap: 14, width: '100%', opacity: lf < 0 ? 0 : clamp01(ip * 2), transform: `translateX(${(1 - ip) * (ci === 0 ? -60 : 60)}px)`}}>
                  <Icon name={c.mark} size={50} color={c.color} stroke={3.6} />
                  <div style={{fontFamily: FONT, fontWeight: 800, fontSize: fitSize(it.text, colW - 120, 54, 0.6), color: '#fff', lineHeight: 1.1, whiteSpace: 'nowrap'}}>{it.text}</div>
                </div>
              );
            })}
          </div>
        );
      })}
    </div>
  );
};

/* ------------------------------------------------------------------ quote */
const Quote: React.FC<{ctx: BeatCtx}> = ({ctx}) => {
  const {b, f, fps, style, W, H, mode} = ctx;
  const p = pop(f, fps, 0, 180, 15);
  const text = b.text ?? '';
  const words = text.split(' ');
  const size = mode === 'compact' ? fitSize(text, W * 1.6, 56, 0.55) : Math.min(84, fitSize(text, W * 2.6, 84, 0.55));
  return (
    <div style={{width: W, height: H, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
      <div style={{...card(style, {borderLeft: `12px solid ${style.accent}`}), width: W * 0.94, padding: mode === 'compact' ? '20px 34px' : '60px 56px', boxSizing: 'border-box', transform: `scale(${0.85 + 0.15 * p}) rotate(${(1 - p) * -3}deg)`, opacity: clamp01(p * 2)}}>
        {mode !== 'compact' ? <Icon name="Quote" size={90} color={style.accent} stroke={2.6} /> : null}
        <div style={{fontFamily: FONT_DISPLAY, fontWeight: 800, fontSize: size, color: '#fff', lineHeight: 1.15, marginTop: mode === 'compact' ? 0 : 16}}>
          {words.map((w, i) => {
            const on = ease(f, 3 + i * 1.6, 7 + i * 1.6);
            const hl = b.items?.some((x) => x.text.toLowerCase() === w.toLowerCase().replace(/[^a-z0-9₹]/g, ''));
            return (
              <span key={i} style={{opacity: 0.15 + 0.85 * on, color: hl ? style.accent : '#fff'}}>
                {w}{' '}
              </span>
            );
          })}
        </div>
        {b.author ? <div style={{fontFamily: FONT, fontWeight: 700, fontSize: 38, color: style.accent, marginTop: 24, opacity: ease(f, 14, 22)}}>{b.author}</div> : null}
      </div>
    </div>
  );
};

/* ------------------------------------------------------------------ stat */
const Stat: React.FC<{ctx: BeatCtx}> = ({ctx}) => {
  const {b, f, fps, style, W, H, mode} = ctx;
  const color = colorOf(b.color, style, style.accent);
  const raw = String(b.value ?? b.text ?? '');
  const m = raw.match(/^([^0-9]*)([0-9]+(?:\.[0-9]+)?)(.*)$/);
  const p = pop(f, fps, 0, 200, 12);
  let shown = raw;
  if (m) {
    const v = parseFloat(m[2]);
    const c = interpolate(f, [0, 16], [0, v], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
    shown = `${m[1]}${m[2].includes('.') ? c.toFixed(1) : Math.round(c)}${m[3]}`;
  }
  const big = mode === 'compact' ? 130 : 280;
  return (
    <div style={{width: W, height: H, display: 'flex', flexDirection: mode === 'compact' ? 'row' : 'column', alignItems: 'center', justifyContent: 'center', gap: mode === 'compact' ? 30 : 10}}>
      {b.icon && mode !== 'compact' ? <IconBadge name={b.icon} size={130} color={color} p={pop(f, fps, 2)} /> : null}
      <div style={{fontFamily: FONT_DISPLAY, fontWeight: 900, fontSize: fitSize(shown, W * 0.8, big, 0.62), color, letterSpacing: -4, lineHeight: 1, transform: `scale(${0.5 + 0.5 * p})`, textShadow: `0 0 80px ${color}55`}}>{shown}</div>
      <div style={{display: 'flex', flexDirection: 'column', alignItems: mode === 'compact' ? 'flex-start' : 'center'}}>
        <div style={{fontFamily: FONT, fontWeight: 900, fontSize: mode === 'compact' ? 52 : 64, color: '#fff', textTransform: 'uppercase', opacity: ease(f, 5, 12), letterSpacing: -0.5, textAlign: 'center'}}>{b.label}</div>
        {b.sub ? <div style={{fontFamily: FONT, fontWeight: 600, fontSize: 40, color: '#bbb', opacity: ease(f, 9, 16)}}>{b.sub}</div> : null}
      </div>
    </div>
  );
};

/* ------------------------------------------------------------------ warning */
const Warning: React.FC<{ctx: BeatCtx}> = ({ctx}) => {
  const {b, f, fps, style, W, H, mode} = ctx;
  const color = colorOf(b.color, style, style.bad);
  const p = pop(f, fps, 0, 260, 11);
  const shake = f < 14 ? Math.sin(f * 2.4) * (14 - f) * 1.4 : 0;
  const text = b.text ?? '';
  const size = fitSize(text, W - (mode === 'compact' ? 260 : 120), mode === 'compact' ? 80 : 110, 0.64);
  return (
    <div style={{width: W, height: H, display: 'flex', flexDirection: mode === 'compact' ? 'row' : 'column', alignItems: 'center', justifyContent: 'center', gap: 26, transform: `translateX(${shake}px)`}}>
      <div style={{position: 'relative'}}>
        <IconBadge name={b.icon ?? 'TriangleExclamationPoint'} size={mode === 'compact' ? 150 : 240} color={color} p={p} solid />
      </div>
      <div style={{background: color, padding: mode === 'compact' ? '14px 28px' : '22px 40px', borderRadius: 22, transform: `scale(${0.6 + 0.4 * pop(f, fps, 3)}) rotate(-2deg)`, boxShadow: `0 0 70px ${color}66`}}>
        <div style={{fontFamily: FONT_DISPLAY, fontWeight: 900, fontSize: size, color: '#fff', textTransform: 'uppercase', letterSpacing: -1, lineHeight: 1, textAlign: 'center'}}>{text}</div>
      </div>
      {b.sub && mode !== 'compact' ? <div style={{fontFamily: FONT, fontWeight: 700, fontSize: 44, color: '#ddd', opacity: ease(f, 8, 16)}}>{b.sub}</div> : null}
    </div>
  );
};

/* ------------------------------------------------------------------ burst */
const Burst: React.FC<{ctx: BeatCtx}> = ({ctx}) => {
  const {b, f, fps, style, W, H, mode} = ctx;
  const color = colorOf(b.color, style, style.accent);
  const n = 12;
  const icons = (b.items ?? []).map((x) => x.icon ?? x.text);
  const p = pop(f, fps, 0, 160, 12);
  return (
    <div style={{width: W, height: H, position: 'relative'}}>
      {Array.from({length: n}).map((_, i) => {
        const ang = (i / n) * Math.PI * 2 + rand(i) * 0.4;
        const dist = ease(f, 0, 18) * (Math.min(W, H) * (0.32 + rand(i + 4) * 0.18));
        const x = W / 2 + Math.cos(ang) * dist * (W > H ? 1.5 : 1);
        const y = H / 2 + Math.sin(ang) * dist;
        const sz = (mode === 'compact' ? 50 : 70) + rand(i + 2) * 40;
        return (
          <div key={i} style={{position: 'absolute', left: x - sz / 2, top: y - sz / 2, transform: `rotate(${(rand(i) - 0.5) * 60 + f * 2}deg) scale(${p})`, opacity: exitOut(f, Math.round((b.e - b.s) * fps), 10)}}>
            <Icon name={icons[i % Math.max(1, icons.length)] ?? b.icon ?? 'Sparkles'} size={sz} color={i % 2 ? color : '#fff'} stroke={2.6} />
          </div>
        );
      })}
      {b.text ? (
        <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
          <div style={{fontFamily: FONT_DISPLAY, fontWeight: 900, fontSize: fitSize(b.text, W * 0.7, mode === 'compact' ? 100 : 150, 0.64), color, textTransform: 'uppercase', transform: `scale(${pop(f, fps, 2, 260, 10)})`, textShadow: '0 10px 40px rgba(0,0,0,0.8)', WebkitTextStroke: '3px #000', paintOrder: 'stroke fill'}}>{b.text}</div>
        </div>
      ) : null}
    </div>
  );
};

/* ------------------------------------------------------------------ funnel */
const Funnel: React.FC<{ctx: BeatCtx}> = ({ctx}) => {
  const {b, f, fps, style, W, H} = ctx;
  const items = b.items ?? [];
  const n = Math.max(1, items.length);
  const top = b.title ? 90 : 0;
  const rowH = Math.min(170, (H - top - 40) / n - 14);
  return (
    <div style={{width: W, height: H, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 14}}>
      {b.title ? <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 46, color: style.accent, textTransform: 'uppercase', letterSpacing: 2, marginBottom: 10, opacity: ease(f, 0, 8)}}>{b.title}</div> : null}
      {items.map((it, i) => {
        const lf = f - itemFrame(ctx, it, i);
        const p = pop(lf, fps, 0, 220, 14);
        const w = W * (0.95 - (0.5 * i) / Math.max(1, n - 1));
        const color = colorOf(it.color, style, i === n - 1 ? style.good : '#2a2a2a');
        const filled = color !== '#2a2a2a';
        return (
          <div key={i} style={{width: w, height: rowH, clipPath: `polygon(0 0, 100% 0, ${100 - 4}% 100%, 4% 100%)`, background: filled ? color : 'linear-gradient(180deg,#333,#222)', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 18, opacity: lf < 0 ? 0 : clamp01(p * 2), transform: `scaleX(${0.3 + 0.7 * p})`}}>
            {it.icon ? <Icon name={it.icon} size={rowH * 0.42} color={filled ? '#0d0d0d' : style.accent} stroke={2.8} /> : null}
            <div style={{fontFamily: FONT_DISPLAY, fontWeight: 900, fontSize: fitSize(it.text, w * 0.7, rowH * 0.42, 0.62), color: filled ? '#0d0d0d' : '#fff', textTransform: 'uppercase'}}>{it.text}</div>
          </div>
        );
      })}
    </div>
  );
};

/* ------------------------------------------------------------------ chips */
const Chips: React.FC<{ctx: BeatCtx}> = ({ctx}) => {
  const {b, f, fps, style, W, H, mode} = ctx;
  const items = b.items ?? [];
  const size = mode === 'compact' ? 52 : 64;
  return (
    <div style={{width: W, height: H, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 26}}>
      {b.title && mode !== 'compact' ? <div style={{fontFamily: FONT_DISPLAY, fontWeight: 900, fontSize: 72, color: '#fff', textTransform: 'uppercase', opacity: ease(f, 0, 8)}}>{b.title}</div> : null}
      <div style={{display: 'flex', flexWrap: 'wrap', gap: 20, justifyContent: 'center', maxWidth: W}}>
        {items.map((it, i) => {
          const lf = f - itemFrame(ctx, it, i);
          const p = pop(lf, fps, 0, 300, 12);
          const color = colorOf(it.color, style, style.accent);
          return (
            <div key={i} style={{display: 'flex', alignItems: 'center', gap: 14, padding: `${size * 0.25}px ${size * 0.45}px`, borderRadius: 999, background: `${color}1f`, border: `3px solid ${color}`, transform: `scale(${p})`, opacity: lf < 0 ? 0 : 1}}>
              {it.icon ? <Icon name={it.icon} size={size * 0.9} color={color} stroke={2.8} /> : null}
              <div style={{fontFamily: FONT, fontWeight: 900, fontSize: size, color: '#fff', textTransform: 'uppercase'}}>{it.text}</div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

const REGISTRY: Record<string, React.FC<{ctx: BeatCtx}>> = {
  keyword: Keyword,
  icon: IconBeat,
  number: NumberBeat,
  flow: Flow,
  list: List,
  compare: Compare,
  quote: Quote,
  stat: Stat,
  warning: Warning,
  burst: Burst,
  funnel: Funnel,
  chips: Chips,
};

export const BEAT_TYPES = [...Object.keys(REGISTRY), 'screen', 'face'];

/** Renders one beat inside a W x H design box, with a shared exit animation. */
export const BeatBody: React.FC<{ctx: BeatCtx}> = ({ctx}) => {
  const C = REGISTRY[ctx.b.type];
  if (!C) return null;
  const out = exitOut(ctx.f, ctx.dur, 6);
  return (
    <div style={{width: ctx.W, height: ctx.H, opacity: out, transform: `scale(${0.92 + 0.08 * out})`}}>
      <C ctx={ctx} />
    </div>
  );
};
