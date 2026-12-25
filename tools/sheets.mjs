// Ready-made sheets for visitors without JavaScript. node tools/sheets.mjs
import fs from 'node:fs'; import { CUTOUTS } from '../cutouts.js'; import { PRINTOUTS } from '../printouts.js'; import { bed, toStl, bedSvg } from '../stl.js'; import { layout, toPdf, toSvg } from '../sheet.js';
for (const scale of [20, 25, 50, 100]) { const s = layout(CUTOUTS, { scale, tab: 5 }); fs.writeFileSync(`files/scale-people-1-${scale}-a4.pdf`, toPdf(s)); console.log('1:' + scale, s.items.length); }
for (const [scale, count, thick] of [[25, 8, 1.6], [50, 24, 1.6], [100, 30, 1.2]]) { const b = bed(PRINTOUTS, { scale, count, thick, size: 165 }); fs.writeFileSync(`files/flat-people-1-${scale}.stl`, toStl(b)); console.log('STL 1:' + scale, b.people); }
fs.writeFileSync((process.argv[2] || 'files/preview.svg') + '.bed.svg', bedSvg(bed(PRINTOUTS, { scale: 50, count: 12, size: 165 })));
fs.writeFileSync(process.argv[2] || 'files/preview.svg', toSvg(layout(CUTOUTS, { scale: 50, paper: 'a4l' })));
