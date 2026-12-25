import test from 'node:test'; import assert from 'node:assert/strict'; import fs from 'node:fs';
import { PRINTOUTS } from '../printouts.js'; import { GROUPS } from '../sheet.js'; import { bed, toStl, LIMITS } from '../stl.js';
const read = (u) => { const v = new DataView(u.buffer, u.byteOffset, u.byteLength), n = v.getUint32(80, true), t = []; assert.equal(u.byteLength, 84 + 50 * n); for (let i = 0; i < n; i++) t.push([0, 1, 2].map((k) => [0, 1, 2].map((c) => v.getFloat32(96 + 50 * i + 12 * k + 4 * c, true)))); return t; };
test('every edge has exactly one partner in the other direction, so all parts are closed', () => {
  for (const scale of [10, 12, 20, 25, 33.333, 43, 50, 60, 61, 75, 87, 100, 120]) for (const start of [0, 13, 29]) {
    const b = bed(PRINTOUTS, { scale, group: scale < 12 ? 'sit' : 'all', count: 44, size: 235, start }), e = new Map(); assert.ok(b.people > 0);
    for (const t of read(toStl(b))) for (let i = 0; i < 3; i++) { const k = t[i].join() + '>' + t[(i + 1) % 3].join(); e.set(k, (e.get(k) || 0) + 1); }
    for (const [k, n] of e) { assert.equal(n, 1, `${scale} ${k}`); assert.ok(e.has(k.split('>').reverse().join('>')), `${scale} ${k}`); }
  }
});
test('parts stay on the bed and apart, one stand for each person, slot wide enough', () => {
  for (const scale of [8, 10, 20, 25, 33.333, 50, 75, 100, 120]) for (const group of Object.keys(GROUPS)) for (const size of [105, 165, 235]) for (const count of [1, 12, 60]) {
    const b = bed(PRINTOUTS, { scale, group, size, count }), q = b.items.map((i) => [i.x + i.f.x0, i.y + i.f.y0, i.x + i.f.x1, i.y + i.f.y1]);
    assert.equal(b.items.filter((i) => i.f.kind === 'stand').length, b.people); assert.ok(b.people <= count);
    for (const i of b.items) if (i.f.tab) assert.ok(i.f.tab < b.slot);
    for (const [k, a] of q.entries()) { assert.ok(a[0] > -0.01 && a[1] > -0.01 && a[2] < size + 0.01 && a[3] < size + 0.01); for (const c of q.slice(k + 1)) assert.ok(a[2] + 2.9 < c[0] || c[2] + 2.9 < a[0] || a[3] + 2.9 < c[1] || c[3] + 2.9 < a[1], `${scale} ${group} ${size}`); }
  }
});
test('nobody is mirrored: the pointing man points to the left', () => {
  const b = bed(PRINTOUTS.filter((c) => c.id === 'man-pointing'), { scale: 25, count: 1, group: 'man' }), f = read(toStl(b)).flat().filter((p) => Math.abs(p[2] - 1.6) < 0.01), xs = f.map((p) => p[0]);
  const top = f.filter((p) => p[1] > Math.max(...f.map((q) => q[1])) - 4), head = top.reduce((s, p) => s + p[0], 0) / top.length; assert.ok(head - Math.min(...xs) > 1.5 * (Math.max(...xs) - head));
});
test('bad scales are refused, ready files are there', () => {
  for (const scale of [0, NaN, LIMITS[0] - 1, LIMITS[1] + 1]) assert.throws(() => bed(PRINTOUTS, { scale }));
  for (const n of [25, 50, 100]) assert.ok(read(new Uint8Array(fs.readFileSync(new URL(`../files/flat-people-1-${n}.stl`, import.meta.url)))).length > 1000);
});
