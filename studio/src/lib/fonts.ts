import {loadFont} from '@remotion/fonts';
import {staticFile} from 'remotion';

// Local font files only (copied from /usr/share/fonts/opentype/inter into public/fonts).
const faces: [string, string, string][] = [
  ['InterX', 'Inter-Medium.otf', '500'],
  ['InterX', 'Inter-SemiBold.otf', '600'],
  ['InterX', 'Inter-Bold.otf', '700'],
  ['InterX', 'Inter-ExtraBold.otf', '800'],
  ['InterX', 'Inter-Black.otf', '900'],
  ['InterDisplayX', 'InterDisplay-Bold.otf', '700'],
  ['InterDisplayX', 'InterDisplay-ExtraBold.otf', '800'],
  ['InterDisplayX', 'InterDisplay-Black.otf', '900'],
];

let started = false;
export const ensureFonts = () => {
  if (started) return;
  started = true;
  for (const [family, file, weight] of faces) {
    loadFont({family, url: staticFile(`fonts/${file}`), weight, format: 'opentype'}).catch((e) =>
      console.error('font load failed', file, e),
    );
  }
};
