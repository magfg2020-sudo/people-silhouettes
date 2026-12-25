// Ready-made sheets for visitors without JavaScript. node tools/sheets.mjs
import fs from 'node:fs'; import { CUTOUTS } from '../cutouts.js'; import { layout, toPdf, toSvg } from '../sheet.js';
for (const scale of [20, 25, 50, 100]) { const s = layout(CUTOUTS, { scale, tab: 5 }); fs.writeFileSync(`files/scale-people-1-${scale}-a4.pdf`, toPdf(s)); console.log('1:' + scale, s.items.length); }
fs.writeFileSync(process.argv[2] || 'files/preview.svg', toSvg(layout(CUTOUTS, { scale: 50, paper: 'a4l' })));
