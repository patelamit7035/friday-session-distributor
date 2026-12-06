import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import type {VideoProps} from './types';
import {Background} from './components/Background';
import {Icon} from './components/beats/Beats';
import {FONT, FONT_DISPLAY} from './lib/anim';
import {ensureFonts} from './lib/fonts';

ensureFonts();

const breakLines = (text: string, maxChars: number) => {
  const lines: string[] = [];
  let cur = '';
  for (const w of text.split(' ').filter(Boolean)) {
    // never strand a 1-char token like '=' on its own line
    if (cur && w.length > 1 && (cur + ' ' + w).length > maxChars) {
      lines.push(cur);
      cur = w;
    } else cur = cur ? cur + ' ' + w : w;
  }
  if (cur) lines.push(cur);
  return lines;
};

/** Big title, words in `highlight` get the accent marker. */
const Title: React.FC<{text: string; highlight?: string[]; size: number; maxChars: number; accent: string; align?: 'left' | 'center'}> = ({text, highlight = [], size, maxChars, accent, align = 'left'}) => {
  const norm = (x: string) => x.toLowerCase().replace(/[^a-z0-9₹= ]/g, '').trim();
  const phrases = highlight.map(norm);
  const single = phrases.filter((h) => !h.includes(' '));
  // keep a multi-word highlight phrase on its own line when it fits
  const lines: string[] = [];
  let rest = text;
  for (const ph of highlight) {
    const i = rest.toLowerCase().indexOf(ph.toLowerCase());
    if (i >= 0 && ph.length <= maxChars + 2) {
      lines.push(...breakLines(rest.slice(0, i).trim(), maxChars));
      lines.push(rest.slice(i, i + ph.length));
      rest = rest.slice(i + ph.length).trim();
    }
  }
  lines.push(...breakLines(rest, maxChars));
  return (
    <div style={{display: 'flex', flexDirection: 'column', alignItems: align === 'left' ? 'flex-start' : 'center', gap: size * 0.1}}>
      {lines.map((ln, i) => {
        const words = ln.split(' ');
        const allHi = phrases.some((ph) => ph.includes(norm(ln)) && norm(ln).length > 0);
        return (
          <div key={i} style={{display: 'flex', gap: size * 0.22, alignItems: 'center'}}>
            {allHi ? (
              <span style={{background: accent, color: '#0d0d0d', padding: `0 ${size * 0.14}px`, borderRadius: size * 0.12, transform: 'rotate(-2deg)', display: 'inline-block', fontFamily: FONT_DISPLAY, fontWeight: 900, fontSize: size, lineHeight: 1.08, letterSpacing: -2, textTransform: 'uppercase', boxShadow: `0 0 50px ${accent}66`}}>
                {ln}
              </span>
            ) : (
              words.map((w, j) => {
                const hi = single.includes(norm(w));
                return (
                  <span key={j} style={{fontFamily: FONT_DISPLAY, fontWeight: 900, fontSize: size, lineHeight: 1.08, letterSpacing: -2, textTransform: 'uppercase', color: hi ? accent : '#fff', WebkitTextStroke: `${size * 0.05}px #000`, paintOrder: 'stroke fill', textShadow: '0 8px 30px rgba(0,0,0,0.9)'}}>
                    {w}
                  </span>
                );
              })
            )}
          </div>
        );
      })}
    </div>
  );
};

const FaceImg: React.FC<{p: VideoProps; w: number; h: number; zoom?: number; cx?: number; cy?: number}> = ({p, w, h, zoom = 1, cx, cy}) => {
  const src = p.media.thumbFace ?? p.media.faceStill;
  if (!src) return null;
  const fw = p.media.faceW;
  const fh = p.media.faceH;
  const s = Math.max(w / fw, h / fh) * zoom;
  const center = [cx ?? p.style.faceCenter[0], cy ?? p.style.faceCenter[1]];
  let left = w / 2 - center[0] * fw * s;
  let top = h / 2 - center[1] * fh * s;
  left = Math.min(0, Math.max(w - fw * s, left));
  top = Math.min(0, Math.max(h - fh * s, top));
  return (
    <div style={{position: 'absolute', inset: 0, overflow: 'hidden'}}>
      <Img src={staticFile(src)} style={{position: 'absolute', left, top, width: fw * s, height: fh * s, maxWidth: 'none', filter: 'contrast(1.12) saturate(1.15) brightness(1.04)'}} />
    </div>
  );
};

export const Thumbnail: React.FC<VideoProps> = (p) => {
  const th = p.thumbnail ?? {title: p.hook?.text ?? p.id};
  const accent = p.style.accent;
  return (
    <AbsoluteFill style={{background: p.style.bg}}>
      <Background style={p.style} intensity={1.4} />
      <div style={{position: 'absolute', left: 560, top: 0, width: 720, height: 720, WebkitMaskImage: 'linear-gradient(90deg, transparent 0%, black 22%)', maskImage: 'linear-gradient(90deg, transparent 0%, black 22%)'}}>
        <FaceImg p={p} w={720} h={720} zoom={1.0} />
        <AbsoluteFill style={{background: 'linear-gradient(0deg, rgba(13,13,13,0.7) 0%, rgba(13,13,13,0) 30%)'}} />
      </div>
      <AbsoluteFill style={{border: `10px solid ${accent}`, boxSizing: 'border-box'}} />
      <div style={{position: 'absolute', left: 54, top: 50, width: 760, height: 620, display: 'flex', flexDirection: 'column', justifyContent: 'center', gap: 26}}>
        {th.subtitle ? (
          <div style={{alignSelf: 'flex-start', fontFamily: FONT, fontWeight: 900, fontSize: 34, color: '#fff', background: p.style.bad, padding: '8px 20px', borderRadius: 12, letterSpacing: 1, textTransform: 'uppercase', transform: 'rotate(-2deg)'}}>
            {th.subtitle}
          </div>
        ) : null}
        <Title text={th.title} highlight={th.highlight} size={112} maxChars={10} accent={accent} />
      </div>
      {th.icon ? (
        <div style={{position: 'absolute', right: 60, bottom: 60, width: 150, height: 150, borderRadius: '50%', background: accent, display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: `0 0 60px ${accent}88`, border: '6px solid #0d0d0d'}}>
          <Icon name={th.icon} size={84} color="#0d0d0d" stroke={2.8} />
        </div>
      ) : null}
      {th.badge ? (
        <div style={{position: 'absolute', right: 230, bottom: 90, fontFamily: FONT_DISPLAY, fontWeight: 900, fontSize: 64, color: '#fff', background: p.style.bad, padding: '4px 22px', borderRadius: 14, transform: 'rotate(4deg)', boxShadow: '0 20px 40px rgba(0,0,0,0.5)'}}>{th.badge}</div>
      ) : null}
    </AbsoluteFill>
  );
};

export const Cover: React.FC<VideoProps> = (p) => {
  const cv = p.cover ?? {title: p.hook?.text ?? p.id};
  const accent = p.style.accent;
  return (
    <AbsoluteFill style={{background: p.style.bg}}>
      <Background style={p.style} intensity={1.2} />
      <div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 980}}>
        <FaceImg p={p} w={1080} h={980} zoom={1.0} />
        <AbsoluteFill style={{background: `linear-gradient(180deg, rgba(13,13,13,0.35) 0%, rgba(13,13,13,0) 25%, rgba(13,13,13,0.15) 55%, ${p.style.bg} 100%)`}} />
      </div>
      <div style={{position: 'absolute', left: 60, top: 760, width: 960, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 30}}>
        {cv.icon ? (
          <div style={{width: 130, height: 130, borderRadius: '50%', background: accent, display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: `0 0 60px ${accent}77`}}>
            <Icon name={cv.icon} size={72} color="#0d0d0d" stroke={2.8} />
          </div>
        ) : null}
        <Title text={cv.title} highlight={cv.highlight} size={128} maxChars={11} accent={accent} align="center" />
        {cv.subtitle ? <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 48, color: '#e5e5e5', textAlign: 'center'}}>{cv.subtitle}</div> : null}
      </div>
      <div style={{position: 'absolute', left: 0, top: 1480, width: 1080, display: 'flex', justifyContent: 'center'}}>
        <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 34, color: '#fff', background: 'rgba(255,255,255,0.08)', border: '1px solid rgba(255,255,255,0.15)', padding: '10px 26px', borderRadius: 999}}>{p.style.brandName}</div>
      </div>
    </AbsoluteFill>
  );
};
