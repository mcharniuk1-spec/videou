// Usage: node tools/multistill.mjs <gfx.json> <outdir> <t1,t2,...  (seconds)> [--bg image.png] [--scale 0.5]
// Bundles once, renders each requested time of DotOverlay as a PNG (alpha). With --bg, also writes c_<t>.png composited over the image.
// Fast visual QC (one bundle for many frames); no ProRes render. Run it through v13/tools/slot.sh heavy 3 -- when rendering many frames.
import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); if (i < 0) return d; const v = args[i + 1]; args.splice(i, 2); return v; };
const bg = opt('--bg', null);
const scale = parseFloat(opt('--scale', '0.5'));
const [inJson0, outDir0, times] = args; const inJson = inJson0 && path.resolve(inJson0), outDir = outDir0 && path.resolve(outDir0); const bgA = bg && path.resolve(bg);
if (!inJson || !outDir || !times) { console.error('usage: multistill.mjs <gfx.json> <outdir> <t1,t2,...> [--bg img] [--scale s]'); process.exit(2); }
const props = JSON.parse(fs.readFileSync(inJson, 'utf8'));
fs.mkdirSync(outDir, {recursive: true});
const browser = process.env.V13_CHROME || path.join(os.homedir(), '.cache/v13-remotion/chrome-headless-shell-mac-arm64/chrome-headless-shell');
const serveUrl = await bundle({entryPoint: path.join(here, '..', 'src', 'index.ts'), publicDir: path.join(here, '..', 'public')});
const comp = await selectComposition({serveUrl, id: 'DotOverlay', inputProps: props, browserExecutable: browser});
const fps = comp.fps;
for (const ts of times.split(',')) {
  const t = parseFloat(ts);
  const frame = Math.min(comp.durationInFrames - 1, Math.max(0, Math.round(t * fps)));
  const out = path.join(outDir, `ov_${t.toFixed(2)}.png`);
  await renderStill({composition: comp, serveUrl, output: out, frame, inputProps: props, imageFormat: 'png', scale, browserExecutable: browser, overwrite: true});
  if (bg) {
    const c = path.join(outDir, `c_${t.toFixed(2)}.png`);
    const w = Math.round(1080 * scale), h = Math.round(1920 * scale);
    execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', bgA, '-i', out, '-filter_complex',
      `[0:v]scale=${w}:${h}:force_original_aspect_ratio=increase,crop=${w}:${h}[b];[b][1:v]overlay=0:0`,
      '-frames:v', '1', c]);
  }
  console.log('frame', frame, '->', out);
}
