import React from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import type {Style} from '../types';
import {rand} from '../lib/anim';

/** Subtle animated brand background: drifting glows, slow grid, rising particles. */
export const Background: React.FC<{style: Style; intensity?: number}> = ({style, intensity = 1}) => {
  const frame = useCurrentFrame();
  const {width, height, fps} = useVideoConfig();
  const t = frame / fps;
  const g1x = 30 + 18 * Math.sin(t * 0.35);
  const g1y = 25 + 10 * Math.cos(t * 0.27);
  const g2x = 75 + 15 * Math.cos(t * 0.31);
  const g2y = 78 + 8 * Math.sin(t * 0.4);
  const grid = Math.round(Math.min(width, height) / 12);
  const particles = Array.from({length: 26}, (_, i) => {
    const speed = 18 + rand(i) * 40;
    const x = rand(i + 100) * width + Math.sin(t * 0.6 + i) * 14;
    const y = (height + 40 - ((t * speed + rand(i + 7) * height) % (height + 80))) | 0;
    const r = 1.5 + rand(i + 3) * 3;
    const o = 0.08 + rand(i + 9) * 0.22;
    return {x, y, r, o};
  });
  return (
    <AbsoluteFill style={{backgroundColor: style.bg, overflow: 'hidden'}}>
      <AbsoluteFill
        style={{
          background: `radial-gradient(circle at ${g1x}% ${g1y}%, rgba(255,212,0,${0.13 * intensity}) 0%, rgba(255,212,0,0) 42%),
             radial-gradient(circle at ${g2x}% ${g2y}%, rgba(255,140,0,${0.08 * intensity}) 0%, rgba(255,140,0,0) 40%)`,
        }}
      />
      <AbsoluteFill
        style={{
          opacity: 0.55 * intensity,
          backgroundImage: `linear-gradient(rgba(255,255,255,0.045) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.045) 1px, transparent 1px)`,
          backgroundSize: `${grid}px ${grid}px`,
          backgroundPosition: `${(t * 6) % grid}px ${(t * 10) % grid}px`,
          maskImage: 'radial-gradient(ellipse at center, black 30%, transparent 80%)',
          WebkitMaskImage: 'radial-gradient(ellipse at center, black 30%, transparent 80%)',
        }}
      />
      {particles.map((p, i) => (
        <div
          key={i}
          style={{
            position: 'absolute',
            left: p.x,
            top: p.y,
            width: p.r * 2,
            height: p.r * 2,
            borderRadius: '50%',
            background: i % 3 === 0 ? style.accent : '#ffffff',
            opacity: p.o * intensity,
          }}
        />
      ))}
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, transparent 55%, rgba(0,0,0,0.55) 100%)'}} />
    </AbsoluteFill>
  );
};
