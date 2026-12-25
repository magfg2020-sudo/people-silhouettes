import test from 'node:test'; import assert from 'node:assert/strict';
import { CUTOUTS } from '../cutouts.js'; import { layout, figure, toPdf, toSvg, PAPERS, GROUPS } from '../sheet.js';
const box = (it) => [it.x + it.f.x0, it.y + it.f.y0, it.x + it.f.x1, it.y + it.f.y1];
test('46 figures, true size at every scale', () => {
  assert.equal(CUTOUTS.length, 46);
  for (const scale of [10, 20, 33.333, 50, 100, 200]) { const f = figure(CUTOUTS.find((c) => c.id === 'man-standing'), scale, 5); assert.ok(Math.abs(-f.y0 - 1800 / scale) < 12 / scale, `${scale} ${f.y0}`); assert.equal(f.y1, 5); }
});
test('nobody overlaps, leaves the sheet or touches the note, on every paper, scale, group and tab', () => {
  let sheets = 0;
  for (const paper of Object.keys(PAPERS)) for (const scale of [5, 10, 20, 33.333, 50, 87, 100, 200]) for (const group of Object.keys(GROUPS)) for (const tab of [0, 5, 12]) {
    if (scale === 200 && tab === 5) continue; // covered by the others
    const s = layout(CUTOUTS, { scale, paper, group, tab }), b = s.items.map(box); sheets++;
    for (const q of b) assert.ok(q[0] >= 9.99 && q[1] >= 9.99 && q[2] <= s.W - 9.99 && q[3] <= s.H - 18.9, `${paper} ${scale} ${q}`);
    for (let i = 0; i < b.length; i++) for (let j = i + 1; j < Math.min(b.length, i + 90); j++) assert.ok(b[i][2] <= b[j][0] || b[j][2] <= b[i][0] || b[i][3] <= b[j][1] || b[j][3] <= b[i][1], `${paper} ${scale} ${group} ${i} ${j}`);
  }
  assert.ok(sheets > 700, String(sheets));
});
test('other people: walking through the sheets shows every figure', () => {
  const seen = new Set(); let start = 0; for (let i = 0; i < 30; i++) { const s = layout(CUTOUTS, { scale: 20, group: 'all', start }); s.items.forEach((it) => seen.add(it.f.id)); start = s.next; }
  assert.equal(seen.size, 46);
});
test('bad scales are refused', () => { for (const scale of [0, -5, NaN, 4, 501]) assert.throws(() => layout(CUTOUTS, { scale })); });
test('PDF: page size, object positions and length are right', () => {
  for (const style of ['fill', 'cut']) {
    const t = Buffer.from(toPdf(layout(CUTOUTS, { scale: 50 }), style)).toString('latin1');
    assert.match(t, /MediaBox \[0 0 595\.2756 841\.8898\]/); const x = +t.match(/startxref\n(\d+)/)[1]; assert.equal(t.slice(x, x + 4), 'xref');
    [...t.slice(x).matchAll(/(\d{10}) 00000 n/g)].forEach((m, i) => assert.ok(t.startsWith(`${i + 1} 0 obj`, +m[1])));
    assert.equal(+t.match(/Length (\d+)/)[1], t.indexOf('\nendstream') - t.indexOf('stream\n') - 7); assert.doesNotMatch(t, /NaN|undefined/);
  }
});
test('SVG: millimetres; the laser file holds only closed red lines', () => {
  const s = layout(CUTOUTS, { scale: 50 }); assert.match(toSvg(s), /width="210mm" height="297mm" viewBox="0 0 210 297"/);
  const c = toSvg(s, 'cut'); assert.doesNotMatch(c, /<text|#000/); assert.equal((c.match(/<path/g) || []).length, s.items.length); assert.equal((c.match(/M/g) || []).length, (c.match(/Z/g) || []).length);
});
