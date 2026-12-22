// Traces the renders into shapes.js. node trace.cjs <png folder> <folder with node_modules> <out file>
const [png, mods, out] = process.argv.slice(2); const fs = require('fs'), path = require('path');
const potrace = require(path.join(mods, 'node_modules/potrace')); const Jimp = require(path.join(mods, 'node_modules/jimp'));
(async () => {
  const res = [];
  for (const n of JSON.parse(fs.readFileSync(path.join(png, 'names.json')))) {
    const im = await Jimp.read(path.join(png, n.id + '.png')); const { width: W, height: H, data: d } = im.bitmap;
    let x0 = W, x1 = 0, y0 = H, y1 = 0;
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const i = (y * W + x) * 4, a = d[i + 3]; if (a > 128) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); } d[i] = d[i + 1] = d[i + 2] = 255 - a; d[i + 3] = 255; }
    if (!x0 || !y0 || x1 === W - 1 || y1 === H - 1) throw new Error('cut off: ' + n.id);
    const buf = await im.crop(x0 - 4, y0 - 4, x1 - x0 + 9, y1 - y0 + 9).getBufferAsync('image/png');
    const svg = await new Promise((r, j) => potrace.trace(buf, { turdSize: 20, optTolerance: 0.4 }, (e, s) => e ? j(e) : r(s)));
    const p = svg.match(/ d="([^"]+)"/)[1].replace(/\d+\.\d+/g, (v) => String(+(+v).toFixed(1)));
    res.push({ ...n, w: x1 - x0 + 9, h: y1 - y0 + 9, d: p });
  }
  fs.writeFileSync(out, 'export const SHAPES = [\n' + res.map((r) => JSON.stringify(r)).join(',\n') + '\n];\n');
  console.log(res.length, 'shapes');
})();
