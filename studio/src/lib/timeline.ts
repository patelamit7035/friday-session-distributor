import type {Beat, LayoutEvent, LayoutName, Rect, VideoProps, Word} from '../types';

export type Page = {s: number; e: number; words: Word[]};

/** Group words into caption pages of 1..maxWords words, breaking on pauses and punctuation. */
export const buildPages = (words: Word[], maxWords: number, maxChars: number): Page[] => {
  const pages: Page[] = [];
  let cur: Word[] = [];
  const flush = () => {
    if (cur.length) pages.push({s: cur[0].s, e: cur[cur.length - 1].e, words: cur});
    cur = [];
  };
  for (let i = 0; i < words.length; i++) {
    const w = words[i];
    const prev = cur[cur.length - 1];
    const chars = cur.reduce((a, x) => a + x.t.length + 1, 0) + w.t.length;
    if (prev && (w.s - prev.e > 0.32 || cur.length >= maxWords || chars > maxChars)) flush();
    cur.push(w);
    if (/[.?!,;:]$/.test(w.t) && cur.length >= 2) flush();
  }
  flush();
  // Hold each page until the next one starts (max +0.5 s) so captions do not flicker.
  for (let i = 0; i < pages.length; i++) {
    const next = pages[i + 1];
    const hold = next ? Math.min(next.s, pages[i].e + 0.5) : pages[i].e + 0.4;
    pages[i].e = Math.max(pages[i].e, hold);
  }
  return pages;
};

export type LayoutSeg = {
  s: number;
  e: number;
  layout: LayoutName;
  rect?: Rect;
  zoom?: number;
  pip?: 'circle' | 'none';
  key: string;
};

const FULL_SCREEN: Rect = [0, 0, 1470, 956];

/** Merge base layout events and beat-forced layouts into a flat, non-overlapping list. */
export const resolveLayouts = (p: VideoProps): LayoutSeg[] => {
  const end = p.contentDuration;
  const base = [...p.layouts].sort((a, b) => a.s - b.s);
  if (!base.length || base[0].s > 0) base.unshift({s: 0, layout: p.type === 'reel' ? 'face' : 'screen'});
  let segs: LayoutSeg[] = base.map((l, i) => ({
    s: l.s,
    e: Math.min(l.e ?? Infinity, base[i + 1]?.s ?? end, end),
    layout: l.layout,
    rect: l.rect,
    zoom: l.zoom,
    pip: l.pip,
    key: `b${i}`,
  }));
  // fill holes left by explicit e on base layouts with the previous layout
  const filled: LayoutSeg[] = [];
  for (let i = 0; i < segs.length; i++) {
    filled.push(segs[i]);
    const nxt = segs[i + 1];
    const gapEnd = nxt ? nxt.s : end;
    if (segs[i].e < gapEnd - 0.01) {
      const prev = filled.filter((x) => x.layout !== 'graphic').slice(-1)[0];
      filled.push({...(prev ?? segs[i]), layout: prev?.layout ?? 'face', s: segs[i].e, e: gapEnd, key: `f${i}`});
    }
  }
  segs = filled;
  // beat overrides (screen beats imply split/screen; complex beats imply graphic)
  const forced = p.beats
    .map((b, i) => ({b, i, layout: forcedLayout(b, p.type)}))
    .filter((x) => x.layout);
  for (const {b, i, layout} of forced) {
    const out: LayoutSeg[] = [];
    for (const sg of segs) {
      if (sg.e <= b.s || sg.s >= b.e) {
        out.push(sg);
        continue;
      }
      if (sg.s < b.s) out.push({...sg, e: b.s});
      if (sg.e > b.e) out.push({...sg, s: b.e, key: sg.key + `r${i}`});
    }
    out.push({
      s: b.s,
      e: Math.min(b.e, end),
      layout: layout!,
      rect: b.rect ?? (b.type === 'screen' ? FULL_SCREEN : undefined),
      zoom: b.zoom,
      key: `beat${i}`,
    });
    segs = out.sort((a, b2) => a.s - b2.s);
  }
  return segs.filter((s) => s.e - s.s > 0.02);
};

export const forcedLayout = (b: Beat, type: 'reel' | 'long'): LayoutName | undefined => {
  if (b.layout) return b.layout;
  if (b.type === 'screen') return type === 'reel' ? 'split' : 'screen';
  return undefined;
};

/** Does this beat render in full (stage-filling) or compact (overlay chip) mode? */
export const beatMode = (b: Beat, layout: LayoutName): 'full' | 'compact' => {
  if (b.mode === 'full' || b.mode === 'compact') return b.mode;
  if (layout === 'graphic') return 'full';
  return 'compact';
};

/** Face zoom "shots": toggle punch-in level on every jump cut / pause so cuts feel intentional. */
export const shotStarts = (p: VideoProps): number[] => {
  const pts = new Set<number>([0, ...p.cuts]);
  for (let i = 1; i < p.words.length; i++) {
    if (p.words[i].s - p.words[i - 1].e > 0.45) pts.add(p.words[i].s - 0.05);
  }
  const sorted = [...pts].sort((a, b) => a - b);
  const out: number[] = [];
  for (const t of sorted) if (!out.length || t - out[out.length - 1] >= 1.6) out.push(t);
  return out;
};

export type SfxEvent = {t: number; name: string; vol: number};

const BEAT_SFX: Record<string, string> = {
  keyword: 'whoosh',
  icon: 'pop',
  number: 'coin',
  flow: 'swoosh',
  list: 'swoosh',
  compare: 'whoosh',
  quote: 'swoosh',
  screen: 'swoosh',
  face: 'hit',
  stat: 'hit',
  warning: 'buzz',
  burst: 'bubble',
  funnel: 'whoosh',
  chips: 'pop',
};

export const sfxEvents = (p: VideoProps): SfxEvent[] => {
  const ev: SfxEvent[] = [];
  const v = p.style.sfxVolume;
  if (v <= 0) return ev;
  if (p.hook) ev.push({t: 0, name: 'hit', vol: v * 1.1});
  for (const b of p.beats) {
    if (b.sfx === false) continue;
    const name = typeof b.sfx === 'string' ? b.sfx : BEAT_SFX[b.type];
    if (name) ev.push({t: b.s, name, vol: v});
    const items = b.items ?? [];
    if (['flow', 'list', 'chips', 'funnel'].includes(b.type)) {
      items.forEach((it, i) => {
        const t = it.t ?? b.s + itemDelay(b, i);
        if (i > 0 || it.t !== undefined) ev.push({t, name: b.type === 'list' ? 'tick' : 'pop', vol: v * 0.8});
      });
    }
    if (b.type === 'number' && b.values && b.values.length > 1) {
      b.values.forEach((_, i) => i > 0 && ev.push({t: b.s + numberDelay(b, i), name: 'coin', vol: v * 0.7}));
    }
  }
  const segs = resolveLayouts(p);
  for (let i = 1; i < segs.length; i++) {
    if (segs[i].layout !== segs[i - 1].layout) ev.push({t: segs[i].s, name: 'swoosh', vol: v * 0.6});
  }
  for (const c of p.chapters ?? []) ev.push({t: c.s, name: 'riser', vol: v});
  if (p.cta) ev.push({t: p.cta.start, name: 'ding', vol: v * 1.1});
  if (p.endScreen) ev.push({t: p.endScreen.start, name: 'ding', vol: v});
  // de-duplicate events closer than 120 ms (keep the first)
  ev.sort((a, b) => a.t - b.t);
  return ev.filter((e, i) => i === 0 || e.t - ev[i - 1].t > 0.12 || e.name !== ev[i - 1].name);
};

/** Default stagger for list-like items without explicit times (seconds from beat start). */
export const itemDelay = (b: Beat, i: number) => {
  const n = Math.max(1, (b.items ?? []).length);
  const span = Math.max(0.3, Math.min((b.e - b.s) * 0.6, n * 0.55));
  return n === 1 ? 0 : (span / (n - 1)) * i;
};

export const numberDelay = (b: Beat, i: number) => {
  const n = Math.max(1, (b.values ?? []).length);
  const span = Math.max(0.3, (b.e - b.s) * 0.65);
  return n === 1 ? 0 : (span / (n - 1)) * i;
};

export const activeAt = <T extends {s: number; e: number}>(arr: T[], t: number) =>
  arr.find((x) => t >= x.s && t < x.e);
