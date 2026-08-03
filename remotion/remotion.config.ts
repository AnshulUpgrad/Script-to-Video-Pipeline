import {Config} from '@remotion/cli/config';

Config.setVideoImageFormat('jpeg');
Config.setOverwriteOutput(true);

// The Manim assets are VP9 WebM with alpha. Chromium decodes them, but
// hardware paths sometimes drop the alpha layer, so keep it on the software
// decoder for predictable transparency.
Config.setChromiumOpenGlRenderer('angle');

Config.setEntryPoint('./src/index.ts');
