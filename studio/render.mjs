#!/usr/bin/env node
// Renders a props.json produced by make.py with Remotion (bundle -> renderMedia -> renderStill).
// Usage: node render.mjs --props build/<id>/props.json --public build/<id>/public
//          [--out video.mp4] [--still out.png --still-comp Cover|Thumbnail]
//          [--frames 0-149] [--concurrency 2] [--crf 15] [--jpeg-quality 100] [--audio-bitrate 256k]
import {bundle} from '@remotion/bundler';
import {renderMedia, renderStill, selectComposition} from '@remotion/renderer';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const BROWSER =
  process.env.REMOTION_BROWSER ??
  '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';

const args = {};
const argv = process.argv.slice(2);
for (let i = 0; i < argv.length; i++) {
  if (argv[i].startsWith('--')) {
    const k = argv[i].slice(2);
    const v = argv[i + 1] && !argv[i + 1].startsWith('--') ? argv[++i] : 'true';
    (args[k] ??= []).push(v);
  }
}
const one = (k, d) => (args[k] ? args[k][args[k].length - 1] : d);

const propsPath = one('props');
if (!propsPath) {
  console.error('missing --props');
  process.exit(2);
}
const inputProps = JSON.parse(fs.readFileSync(propsPath, 'utf8'));
const publicDir = path.resolve(one('public', path.join(path.dirname(propsPath), 'public')));
const concurrency = Number(one('concurrency', '2'));
const compId = inputProps.type === 'long' ? 'Long' : 'Reel';

const t0 = Date.now();
const serveUrl = await bundle({
  entryPoint: path.join(HERE, 'src/index.ts'),
  publicDir,
  outDir: path.join(path.dirname(propsPath), 'bundle'),
  onProgress: () => {},
});
console.log(`[render] bundled in ${((Date.now() - t0) / 1000).toFixed(1)}s`);

const common = {serveUrl, inputProps, browserExecutable: BROWSER, chromiumOptions: {gl: 'swangle'}, logLevel: 'warn'};

const out = one('out');
if (out) {
  const comp = await selectComposition({...common, id: compId});
  let frameRange = null;
  if (args.frames) {
    const [a, b] = one('frames').split('-').map(Number);
    frameRange = [a, Math.min(b, comp.durationInFrames - 1)];
  }
  const nFrames = frameRange ? frameRange[1] - frameRange[0] + 1 : comp.durationInFrames;
  const t1 = Date.now();
  let lastPct = -10;
  await renderMedia({
    ...common,
    composition: comp,
    codec: 'h264',
    crf: Number(one('crf', inputProps.type === 'reel' ? '15' : '16')),
    pixelFormat: 'yuv420p',
    audioCodec: 'aac',
    audioBitrate: one('audio-bitrate', inputProps.type === 'reel' ? '256k' : '192k'),
    outputLocation: out,
    concurrency,
    frameRange,
    imageFormat: 'jpeg',
    jpegQuality: Number(one('jpeg-quality', '100')),
    x264Preset: 'medium',
    onProgress: ({progress}) => {
      const pct = Math.floor(progress * 100);
      if (pct >= lastPct + 10) {
        lastPct = pct;
        console.log(`[render] ${pct}%`);
      }
    },
  });
  const secs = (Date.now() - t1) / 1000;
  const videoSecs = nFrames / comp.fps;
  console.log(
    `[render] ${out}: ${videoSecs.toFixed(1)}s of video in ${secs.toFixed(1)}s ` +
      `(${((videoSecs / secs) * 60).toFixed(1)} s video per minute, concurrency ${concurrency})`,
  );
}

const stills = args.still ?? [];
const stillComps = args['still-comp'] ?? [];
for (let i = 0; i < stills.length; i++) {
  const id = stillComps[i] ?? (inputProps.type === 'long' ? 'Thumbnail' : 'Cover');
  const comp = await selectComposition({...common, id});
  await renderStill({...common, composition: comp, output: stills[i], imageFormat: 'png'});
  console.log(`[render] still ${id} -> ${stills[i]}`);
}
