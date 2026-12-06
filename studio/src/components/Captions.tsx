import React, {useMemo} from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import type {Style, Word} from '../types';
import {buildPages} from '../lib/timeline';
import {colorOf, FONT, pop} from '../lib/anim';

const emphColor = (w: Word, style: Style) => {
  if (!w.emph) return null;
  if (w.emph === true || w.emph === 'accent') return style.accent;
  return colorOf(w.emph, style);
};

/** Word-by-word captions: 2-4 words per page, active word highlighted + scaled. */
export const Captions: React.FC<{
  words: Word[];
  style: Style;
  centerY: number;
  size: number;
  maxWords: number;
  maxChars: number;
  maxWidth: number;
  centerX?: number;
  hideFrom?: number; // hide captions after this time (CTA / end screen)
  gap?: number; // word gap as a fraction of font size (default 0.36)
}> = ({words, style, centerY, size, maxWords, maxChars, maxWidth, centerX, hideFrom, gap}) => {
  const frame = useCurrentFrame();
  const {fps, width} = useVideoConfig();
  const t = frame / fps;
  const pages = useMemo(() => buildPages(words, maxWords, maxChars), [words, maxWords, maxChars]);
  if (hideFrom !== undefined && t >= hideFrom) return null;
  const page = pages.find((p) => t >= p.s - 0.03 && t < p.e);
  if (!page) return null;
  const local = frame - Math.round(page.s * fps);
  const enter = pop(local, fps, 0, 260, 16);
  // active word = last word whose start has passed
  let active = -1;
  page.words.forEach((w, i) => {
    if (t >= w.s - 0.02) active = i;
  });
  const cx = centerX ?? width / 2;
  return (
    <div
      style={{
        position: 'absolute',
        left: cx - maxWidth / 2,
        width: maxWidth,
        top: centerY,
        transform: `translateY(-50%) scale(${0.82 + 0.18 * enter})`,
        opacity: Math.min(1, enter * 2.5),
        display: 'flex',
        flexWrap: 'wrap',
        justifyContent: 'center',
        alignItems: 'center',
        columnGap: size * (gap ?? 0.36),
        rowGap: size * 0.05,
        fontFamily: FONT,
        fontWeight: 900,
        fontSize: size,
        lineHeight: 1.12,
        letterSpacing: -0.5,
        textTransform: style.captionUppercase ? 'uppercase' : 'none',
      }}
    >
      {page.words.map((w, i) => {
        const isActive = i === active;
        const ec = emphColor(w, style);
        const wf = frame - Math.round(w.s * fps);
        const wp = isActive ? pop(wf, fps, 0, 320, 13) : 1;
        const scale = isActive ? 1 + 0.1 * wp : 1;
        const spoken = i <= active;
        const color = isActive ? ec ?? style.accent : ec ?? '#ffffff';
        const usePill = isActive && !!ec;
        return (
          <span
            key={i}
            style={{
              display: 'inline-block',
              transform: `scale(${scale}) translateY(${isActive ? -3 * wp : 0}px)`,
              color: usePill ? '#0d0d0d' : color,
              background: usePill ? ec! : 'transparent',
              padding: usePill ? `0 ${size * 0.14}px` : 0,
              borderRadius: size * 0.16,
              opacity: spoken || ec ? 1 : 0.88,
              WebkitTextStroke: usePill ? '0px' : `${Math.max(2, size * 0.075)}px #000`,
              paintOrder: 'stroke fill',
              textShadow: usePill ? 'none' : `0 ${size * 0.06}px ${size * 0.18}px rgba(0,0,0,0.85)`,
              boxShadow: usePill ? `0 ${size * 0.08}px ${size * 0.3}px rgba(0,0,0,0.5)` : 'none',
            }}
          >
            {w.t}
          </span>
        );
      })}
    </div>
  );
};
