#!/usr/bin/env node
// node gfx_dot/cuts.mjs gfx.json  -> JSON list of the cut times of ALL cover transitions (window-mode hourglass excluded).
// The builder places each shot cut at `cut` (= t + len*0.5); the overlay is totally opaque for `covered`.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url));
process.emitWarning = () => {};
const T = await import(path.join(here, 'src/dot/timing.ts'));
const file = process.argv[2];
if (!file) {
  console.error('usage: cuts.mjs gfx.json');
  process.exit(2);
}
const g = JSON.parse(fs.readFileSync(file, 'utf8'));
const fps = g.fps || 30;
const cuts = T.cutList(g.items ?? [], fps);
const windows = (g.items ?? []).filter((i) => i.type === 'transition').map(T.normalizeItem).filter((i) => T.isWindow(i)).map((i) => ({t: i.t, len: i.len, end: +(i.t + i.len).toFixed(4), kind: i.props.kind}));
const interludes = (g.items ?? []).filter((i) => i.type === 'interlude').map((i) => ({t: i.t, opaque: T.interludeOpaque(i)}));
console.log(JSON.stringify({fps, cut_times: cuts.map((c) => +c.cut.toFixed(4)), cuts, window_holds: windows, interlude_opaque_spans: interludes}, null, 2));
