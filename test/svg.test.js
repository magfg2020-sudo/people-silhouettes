import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import { SHAPES } from '../shapes.js'; import { toSvg, filter, isColor } from '../svg.js';
test('48 shapes, 24 poses each for man and woman, unique names', () => {
  assert.equal(SHAPES.length, 48); assert.equal(new Set(SHAPES.map((s) => s.id)).size, 48);
  for (const w of ['man', 'woman']) assert.equal(new Set(SHAPES.filter((s) => s.who === w).map((s) => s.pose)).size, 24);
});
test('paths are clean and the drawn line stays inside its frame', () => {
  for (const s of SHAPES) {
    assert.match(s.d, /^[MLCZz\d\s.,-]+$/, s.id);
    const inside = (x, y) => assert.ok(x >= 0 && x <= s.w && y >= 0 && y <= s.h, `${s.id} ${x} ${y}`);
    let cur, curves = 0;
    for (const [, cmd, rest] of s.d.matchAll(/([MLC])([^MLCZz]*)/g)) {
      const n = rest.match(/-?\d+(\.\d+)?/g).map(Number);
      if (cmd !== 'C') { cur = n.slice(-2); inside(...cur); continue; }
      for (let i = 0; i < n.length; i += 6, curves++) {
        const p = [cur, n.slice(i, i + 2), n.slice(i + 2, i + 4), n.slice(i + 4, i + 6)];
        for (let t = 0; t <= 1; t += 0.05) { const u = 1 - t, q = (k) => u ** 3 * p[0][k] + 3 * u * u * t * p[1][k] + 3 * u * t * t * p[2][k] + t ** 3 * p[3][k]; inside(q(0), q(1)); }
        cur = p[3];
      }
    }
    assert.ok(curves > 10, s.id);
  }
});
test('size and colour', () => {
  const o = toSvg(SHAPES[0], '#ff0000', 2000); assert.match(o, /height="2000"/); assert.match(o, /fill="#ff0000"/);
  assert.throws(() => toSvg(SHAPES[0], '"><script>')); assert.ok(!isColor('red'));
});
test('search', () => {
  assert.equal(filter(SHAPES, 'all', '').length, 48); assert.equal(filter(SHAPES, 'man', 'sit').length, 3);
  assert.equal(filter(SHAPES, 'all', 'man running').length, 1); assert.equal(filter(SHAPES, 'all', 'zebra').length, 0);
});
test('zip has all files', () => assert.equal(fs.readFileSync(new URL('../people-silhouettes-svg.zip', import.meta.url)).toString('latin1').split('PK\x01\x02').length - 1, 49));

test('DXF: one file for each shape, plus plan views; right size (the woman is 1.68 m plus her hair), all linked', () => {
  const root = new URL('../', import.meta.url), page = fs.readFileSync(new URL('people-cad-blocks.html', root), 'utf8'); const files = fs.readdirSync(new URL('dxf/', root));
  assert.equal(files.length, 55);
  for (const s of SHAPES) assert.ok(files.includes(s.id + '.dxf'), s.id);
  for (const f of files) if (f !== 'all-people.dxf') assert.ok(page.includes(`dxf/${f}`), f);
  for (const [f, tall] of [['man-standing', 1796], ['woman-standing', 1697]]) {
    const l = fs.readFileSync(new URL(`dxf/${f}.dxf`, root), 'utf8').split(/\r?\n/); const from = l.indexOf('LWPOLYLINE', l.lastIndexOf('ENTITIES')), ys = [];
    for (let i = from + 1; i < l.length - 1 && l[i].trim() !== '0'; i += 2) if (l[i].trim() === '20') ys.push(+l[i + 1]);
    const h = Math.max(...ys) - Math.min(...ys); assert.ok(Math.abs(h - tall) < 12, `${f} ${h}`); assert.ok(Math.abs(Math.min(...ys)) < 3, f);
  }
});
