import {Config} from '@remotion/cli/config';

// Remotion's browser download host is blocked here; use the preinstalled headless shell.
Config.setBrowserExecutable(
  '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell',
);
Config.setConcurrency(2);
Config.setVideoImageFormat('jpeg');
