// Ready fence files. node tools/fences.mjs
import fs from 'node:fs'; import { fence } from '../fence.js'; import { toStl } from '../stl.js';
for (const scale of [87, 50]) for (const [style, name] of [['picket', 'garden'], ['bars', 'railing'], ['iron', 'iron'], ['rails', 'post-and-rail']]) { const b = fence({ style, scale, length: 20 }); fs.writeFileSync(`files/fence-${name}-1-${scale}.stl`, toStl(b)); console.log(name, scale, b.panels); }
