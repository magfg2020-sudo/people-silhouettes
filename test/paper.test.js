import test from 'node:test'; import assert from 'node:assert/strict';
import { gables, roof, area } from '../paper-roof.js'; import { paperHouse, PLANS, overlap, shapes, toPdf, toSvg, bestScale } from '../paper-house.js';
const base = { storeys: 1, pitch: 40, overhang: 0.4, scale: 100, paper: 'a4', base: true, chimney: true, windows: true, tiles: true, colour: 'red' };
const len = (a, b) => Math.hypot(...a.map((v, i) => v - b[i]));
function check(plan, speed, o = {}) {
  const h = paperHouse({ ...base, ...o, plan, speed }), R = h.roof;
  // every roof side keeps its true lengths when laid flat
  for (const s of R.sides) s.ids.forEach((a, i) => { const j = (i + 1) % s.ids.length; assert.ok(Math.abs(len(R.pts[a], R.pts[s.ids[j]]) - len(s.uv[i], s.uv[j])) < 6e-3, 'true length'); });
  assert.ok(Math.abs(R.cover * Math.cos(R.pitch) - area(R.big)) < 1e-2 * area(R.big));
  for (const p of h.parts) {
    p.faces.forEach((a, i) => p.faces.forEach((b, j) => { if (j > i) assert.ok(!overlap(a.tri, b.tri, 0.31), `${p.name}: faces overlap`); }));
    for (const t of p.tabs) for (const f of p.faces) assert.ok(!overlap(t.tri, f.tri, 0.1), 'tab on a face');
  }
  const seen = h.parts.filter((p) => p.kind === 'roof').flatMap((p) => p.faces.map((f) => f.i)); assert.equal(new Set(seen).size, R.sides.length); assert.equal(seen.length, R.sides.length);
  // nothing leaves the paper, no two parts on top of each other
  for (const s of h.sheets) { const put = s.items.map(({ part, T }) => [...part.faces, ...part.tabs].map((q) => q.tri.map((t) => t.map(([x, y]) => [T[0] * x - T[1] * y + T[2], T[1] * x + T[0] * y + T[3]]))).flat());
    put.forEach((a, i) => { for (const t of a) for (const [x, y] of t) assert.ok(x > 8.9 && y > 8.9 && x < h.PW - 8.9 && y < h.PH - 8.9, 'off the paper'); put.forEach((b, j) => { if (j > i) assert.ok(!overlap(a, b, 0.01), 'parts overlap'); }); }); }
  // each number is there twice: on a tab and at its edge
  const count = {}; for (const p of h.parts) for (const q of [...p.tabs, ...p.numbers]) if (q.text) count[q.text] = (count[q.text] || 0) + 1; for (const [k, v] of Object.entries(count)) assert.equal(v, 2, `number ${k}`);
  return h;
}
test('the plans on the page, as gables and as hips, on all papers', () => { for (const [, plan] of Object.values(PLANS)) for (const speed of [gables(plan), plan.map(() => 1)]) for (const paper of ['a4', 'letter', 'a3']) for (const pitch of [20, 40, 60]) check(plan, speed, { paper, pitch, scale: 120 }); });
test('gable walls meet the roof', () => { for (const [, plan] of Object.values(PLANS)) { const R = roof(plan, gables(plan), 0.8, 0); for (const g of Object.values(R.gable)) assert.ok(Math.max(...g.map((p) => p[1])) <= R.top + 1e-6); } });
test('made-up floor plans', () => {
  let seed = 7, bad = 0, tabs = 0, none = 0, short = 0; const worst = [], rnd = () => ((seed = (seed * 48271) % 2147483647) / 2147483647), N = 300;
  for (let i = 0; i < N; i++) {
    let p = [[0, 0], [8 + Math.round(rnd() * 12) / 2, 0]]; p.push([p[1][0], 6 + Math.round(rnd() * 8) / 2], [0, 0]); p[3] = [0, p[2][1]];
    for (let c = 0; c < Math.floor(rnd() * 4); c++) { const k = Math.floor(rnd() * p.length), a = p[k], z = p.at(k - 1), b = p[(k + 1) % p.length], l1 = len(a, z), l2 = len(a, b), t1 = Math.min(l1 - 2, 1 + Math.round(rnd() * 6) / 2), t2 = Math.min(l2 - 2, 1 + Math.round(rnd() * 6) / 2); if (t1 < 1 || t2 < 1) continue; const u = [(z[0] - a[0]) / l1, (z[1] - a[1]) / l1], v = [(b[0] - a[0]) / l2, (b[1] - a[1]) / l2], q = p.slice(); q.splice(k, 1, [a[0] + u[0] * t1, a[1] + u[1] * t1], ...(rnd() < 0.7 ? [[a[0] + u[0] * t1 + v[0] * t2, a[1] + u[1] * t1 + v[1] * t2]] : []), [a[0] + v[0] * t2, a[1] + v[1] * t2]); p = q; }
    let h; try { h = check(p, rnd() < 0.5 ? gables(p) : p.map(() => 1), { scale: 150, pitch: 15 + Math.round(rnd() * 45), overhang: rnd() < 0.3 ? 0 : 0.5, storeys: 1 + Math.floor(rnd() * 3) }); } catch (e) { if (!/difficult|crosses|open|narrow/.test(e.message)) { e.message += ` plan ${JSON.stringify(p)}`; throw e; } bad++; continue; }
    tabs += new Set(h.parts.filter((x) => x.kind === 'roof').flatMap((x) => x.tabs.map((t) => t.text))).size; none += h.bareMm.filter((l) => l > 6).length; short += h.bareMm.filter((l) => l <= 6).length; if (h.bareMm.some((l)=>l>6)) worst.push([Math.round(Math.max(...h.bareMm)), h.o.pitch, JSON.stringify(p)]);
  }
  console.log({ refused: bad, jointsWithTab: tabs, jointsWithoutTab: none, tooShortForATab: short }); assert.ok(bad < N * 0.02); assert.ok(none < tabs * 0.05);
});
test('files', () => { const p = PLANS.ell[1], h = check(p, gables(p)), pages = shapes(h), pdf = Buffer.from(toPdf(pages)).toString('latin1'); assert.match(pdf, /%%EOF/); assert.ok(!/NaN|undefined/.test(pdf + pages.map(toSvg).join())); const x = +pdf.match(/startxref\n(\d+)/)[1]; assert.equal(pdf.slice(x, x + 4), 'xref'); assert.ok(bestScale({ ...base, plan: p, speed: gables(p) }, [25, 50, 87, 100, 160]) >= 25); });
test('folded in code, every part lands where the house needs it', async () => {
  const { prepare, pose, put } = await import('../paper-fold.js'); let faces = 0, far = 0, worst = 0;
  for (const [, plan] of Object.values(PLANS)) for (const speed of [gables(plan), plan.map(() => 1)]) for (const pitch of [25, 45]) {
    const h = check(plan, speed, { pitch }), r = prepare(h);
    for (const q of r.parts) { const P = pose(r, q, 1).faces; q.part.faces.forEach((f, n) => { faces++; for (const p of f.poly) far = Math.max(far, len(put(P[n], ...p), put(q.goals[n], ...p))); }); }
    // the finished walls reach the underside of the roof and close: compare corner points of neighbours
    for (const s of h.roof.sides) for (const [i, a] of s.ids.entries()) { const X = h.roof.pts[a], q = r.parts.find((w) => w.part.kind === 'roof' && w.part.faces.some((f) => h.roof.sides[f.i] === s)), n = q.part.faces.findIndex((f) => h.roof.sides[f.i] === s), T = q.part.faces[n].T, u = s.uv[i].map((v) => v * h.k), at = put(q.goals[n], T[0] * u[0] - T[1] * u[1] + T[2], T[1] * u[0] + T[0] * u[1] + T[3]), z = (X[2] + h.H) * h.k; worst = Math.max(worst, Math.abs(at[2] - z)); }
    for (const [i, g] of Object.entries(h.roof.gable)) { const a = plan[i], b = plan[(+i + 1) % plan.length], l = len(a, b); for (const p of g) { const x = a[0] + ((b[0] - a[0]) * p[0]) / l, y = a[1] + ((b[1] - a[1]) * p[0]) / l; let low = -1e9; for (const s of h.roof.sides) { const pt = h.roof.pts[s.ids[0]], z = pt[2] - ((x - pt[0]) * s.n[0] + (y - pt[1]) * s.n[1]) / s.n[2]; const ring = s.ids.map((k) => h.roof.pts[k]); if (ring.some((_, j) => 1) && inRing([x, y], ring, 0.01)) low = Math.max(low, z); } worst = Math.max(worst, Math.abs(low - p[1]) * h.k); } }
  }
  console.log({ faces, foldedOffByMm: +far.toFixed(5), roofAndWallsApartMm: +worst.toFixed(4) }); assert.ok(far < 0.06 && worst < 0.1);
});
function inRing(p, r, eps) { let c = false; for (let i = 0, j = r.length - 1; i < r.length; j = i++) { const a = r[j], b = r[i], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, u = ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / l, v = Math.abs((p[0] - a[0]) * (b[1] - a[1]) - (p[1] - a[1]) * (b[0] - a[0])) / l; if (v < eps && u > -eps && u < l + eps) return true; if (b[1] > p[1] !== a[1] > p[1] && p[0] < ((a[0] - b[0]) * (p[1] - b[1])) / (a[1] - b[1]) + b[0]) c = !c; } return c; }
test('flaps end up inside the house, against the part they are glued to', async () => {
  const { prepare, pose, put } = await import('../paper-fold.js'); const plan = PLANS.cross[1], h = check(plan, plan.map(() => 1)), r = prepare(h);
  for (const q of r.parts) { const P = pose(r, q, 1); q.tabs.forEach((x, n) => { const m = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], root = put(P.tabs[n], ...m(x.t.poly[0], x.t.poly[3])), tip = put(P.tabs[n], ...m(x.t.poly[1], x.t.poly[2])), out = P.faces[x.face][2], d = tip.reduce((s, v, i) => s + (v - root[i]) * out[i], 0);
    if (q.part.kind === 'wall' && x.t.kind !== 'valley') assert.ok(d < -1, 'wall flap goes inwards'); if (x.t.top) for (const c of [1, 2]) { const w = put(P.tabs[n], ...x.t.poly[c]), z = r.h.H * r.h.k; /* below every roof side */ for (const y of r.parts) if (y.part.kind === 'roof') for (const g of y.goals) if (g[2][0] ** 2 + g[2][1] ** 2 > 0.01) { const f = y.part.faces[y.goals.indexOf(g)], ring = f.poly.map((p) => put(g, ...p)); if (!inRing(w, ring, 0)) continue; assert.ok(ring[0].reduce((s, v, i) => s + (w[i] - v) * g[2][i], 0) < 0.01, 'flap pokes through the roof'); } }
    if (x.t.top) assert.ok(Math.abs((tip[2] - root[2]) / len(tip, root) - Math.sin(r.h.roof.pitch)) < 1e-6, 'lies under the roof'); if (x.t.joint) assert.ok(x.t.kind === 'valley' ? d > 0 : d < 0, 'the fold mark is right'); }); }
});
