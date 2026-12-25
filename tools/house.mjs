// Ready house, 6 x 8 m, in three files per scale. node tools/house.mjs
import fs from 'node:fs'; import { wall, wallBed } from '../walls.js'; import { toStl } from '../stl.js';
for (const scale of [87, 50]) {
  const base = 1.2, relief = 0.4, t = (base + relief) * scale / 1000, all = { scale, base, relief, brick: 'de' };
  for (const [name, o] of Object.entries({
    gable: { length: 6, height: 3, gable: 40, windows: 1, doors: 1 },
    long: { length: 8 - 2 * t, height: 3, windows: 3 },
    roof: { pattern: 'beaver', length: 8.6, height: 3 / Math.cos(40 * Math.PI / 180) + 0.4 },
  })) { const size = 180, w = wall({ ...all, size, ...o }); fs.writeFileSync(`files/house-1-${scale}-${name}.stl`, toStl(wallBed(w))); console.log(scale, name, w.W.toFixed(1), w.H.toFixed(1), w.parts.length, w.grow.toFixed(2)); }
}
