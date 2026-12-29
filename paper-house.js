// Turns a house into flat paper parts: walls, roof, chimney and base, with fold lines, glue tabs and numbers. Paper sizes in millimetres.
import earcut from './earcut.js';
import { roof, area, tidy, grow } from './paper-roof.js';
const { hypot, abs, max, min, cos, sin, PI } = Math, r3 = (v) => +v.toFixed(3);
export const PAPERS = { a4: ['A4', 210, 297], letter: ['Letter', 215.9, 279.4], a3: ['A3', 297, 420], tabloid: ['Tabloid', 279.4, 431.8] };
export const FLOOR = 2.8, MARGIN = 9, FOOT = 11;
export const COLOURS = { none: ['To colour in', '#ffffff', '#ffffff'], red: ['Red roof', '#d8694a', '#ffffff'], blue: ['Blue roof', '#7d9cb8', '#fbf6ea'], green: ['Green roof', '#87a67c', '#fdf3df'], grey: ['Grey roof', '#a3a5a8', '#f7dfc8'], straw: ['Straw roof', '#e0bd68', '#ffffff'] };
const at = (T, p) => [T[0] * p[0] - T[1] * p[1] + T[2], T[1] * p[0] + T[0] * p[1] + T[3]];
const mul = (A, B) => { const o = at(A, [B[2], B[3]]); return [A[0] * B[0] - A[1] * B[1], A[1] * B[0] + A[0] * B[1], o[0], o[1]]; };
const match = (a, b, c, d) => { // the move that brings a, b onto c, d
  const t = Math.atan2(d[1] - c[1], d[0] - c[0]) - Math.atan2(b[1] - a[1], b[0] - a[0]), C = cos(t), S = sin(t); return [C, S, c[0] - (C * a[0] - S * a[1]), c[1] - (S * a[0] + C * a[1])];
};
const tris = (p) => { const t = earcut(p.flat()), o = []; for (let i = 0; i < t.length; i += 3) o.push([p[t[i]], p[t[i + 1]], p[t[i + 2]]]); return o; };
function hit(A, B, eps) { // do two triangles overlap by more than eps?
  for (const T of [A, B]) for (let i = 0; i < 3; i++) {
    const a = T[i], b = T[(i + 1) % 3], l = hypot(b[0] - a[0], b[1] - a[1]) || 1, nx = (b[1] - a[1]) / l, ny = (a[0] - b[0]) / l, f = (p) => p[0] * nx + p[1] * ny, u = A.map(f), v = B.map(f);
    if (min(max(...u) - min(...v), max(...v) - min(...u)) < eps) return false;
  }
  return true;
}
export const overlap = (P, Q, eps = 0.05) => P.some((a) => Q.some((b) => hit(a, b, eps)));
export const inside = (p, q) => { let c = false; for (let i = 0, j = q.length - 1; i < q.length; j = i++) if (q[i][1] > p[1] !== q[j][1] > p[1] && p[0] < ((q[j][0] - q[i][0]) * (p[1] - q[i][1])) / (q[j][1] - q[i][1]) + q[i][0]) c = !c; return c; };
const box = (ps) => { const x = ps.map((p) => p[0]), y = ps.map((p) => p[1]); return [min(...x), min(...y), max(...x), max(...y)]; };
const turned = (ps, t) => box(ps.map((p) => [cos(t) * p[0] - sin(t) * p[1], sin(t) * p[0] + cos(t) * p[1]]));
const ANGLES = Array.from({ length: 36 }, (_, i) => (i * PI) / 36);
/** the turn with the smallest box that fits, or null */
function fit(ps, W, H, pad = 0) {
  let best = null; for (const t of ANGLES) { const b = turned(ps, t), w = b[2] - b[0] + pad, h = b[3] - b[1] + pad; if (w <= W + 1e-6 && h <= H + 1e-6 && (!best || w * h < best.a - 1e-6)) best = { a: w * h, t, b, w, h }; }
  return best;
}
const tabShape = (a, b, depth, slant) => { // outside of the edge a -> b of a counter-clockwise part
  const l = hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / l, uy = (b[1] - a[1]) / l, d = min(depth, (l * 0.42) / slant), s = d * slant; return [a, [a[0] + ux * s + uy * d, a[1] + uy * s - ux * d], [b[0] - ux * s + uy * d, b[1] - uy * s - ux * d], b];
};
/** Joins faces along their shared edges into nets. faces: [{ poly, edges: [{ a, b, to, back, kind }] , ... }] ; to = other face, back = its edge */
function nets(faces, W, H, tab, apart) { // apart: pairs of faces that must not hang together
  const left = new Set(faces.map((_, i) => i)), out = [];
  while (left.size) {
    const first = [...left].sort((p, q) => area(faces[q].poly) - area(faces[p].poly))[0], net = [], put = (i, T, up) => { const poly = faces[i].poly.map((p) => at(T, p)); net.push({ i, T, poly, tri: tris(poly), up }); left.delete(i); };
    put(first, [1, 0, 0, 0]);
    for (let grew = true; grew;) {
      grew = false; const can = [];
      for (const g of net) for (const [k, e] of faces[g.i].edges.entries()) if (e.to >= 0 && left.has(e.to) && !apart.has(pair(g.i, e.to))) can.push({ g, k, e, l: hypot(e.b[0] - e.a[0], e.b[1] - e.a[1]) });
      can.sort((p, q) => q.l - p.l);
      for (const { g, e } of can) {
        const o = faces[e.to].edges[e.back], T = match(o.b, o.a, at(g.T, e.a), at(g.T, e.b)), poly = faces[e.to].poly.map((p) => at(T, p)), tri = tris(poly);
        if (net.some((q) => overlap(q.tri, tri, 0.3)) || !fit([...net.flatMap((q) => q.poly), ...poly], W, H, 2 * tab)) continue;
        put(e.to, T, { parent: net.indexOf(g), a: at(g.T, e.a), b: at(g.T, e.b) }); e.done = o.done = true; grew = true; break;
      }
    }
    out.push({ faces: net, tabs: [], folds: [], numbers: [] });
  }
  return out;
}
const pair = (a, b) => (a < b ? `${a},${b}` : `${b},${a}`);
function addTab(net, a, b, tab, mate, slants = [0.6, 1, 1.8, 3]) { // tries shorter and more slanted tabs until one has room, here and under the other part
  for (const depth of [tab, tab * 0.65, tab * 0.4]) for (const slant of slants) {
    const s = tabShape(a, b, depth, slant), t = tris(s); if (hypot(s[2][0] - s[1][0], s[2][1] - s[1][1]) < 0.8) continue;
    if (net.faces.some((q) => overlap(q.tri, t, 0.08)) || net.tabs.some((q) => overlap(q.tri, t, 0.08))) continue;
    if (mate && ![s[1], s[2]].every((p) => inside(mate.map(p), mate.poly))) continue;
    const q = { poly: s, tri: t }; net.tabs.push(q); return q;
  }
  return null;
}
const unit = (v) => { const l = hypot(...v); return v.map((x) => x / l); }, dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];

/** o: { plan, speed, storeys, pitch (degrees), overhang, scale, paper, tab, base, chimney, windows, tiles, colour } */
export function paperHouse(o) {
  const plan = o.plan, n = plan.length, R = roof(plan, o.speed, (o.pitch * PI) / 180, o.overhang), H = o.storeys * FLOOR, k = 1000 / o.scale, tab = o.tab ?? 7;
  const [, PW, PH] = PAPERS[o.paper], W = PW - 2 * MARGIN, L = PH - 2 * MARGIN - FOOT, mm = (p) => [p[0] * k, p[1] * k], parts = []; let number = 0;
  // roof: faces with edges, neighbouring pieces of the same edge joined
  const where = new Map(); R.sides.forEach((s, f) => s.ids.forEach((a, i) => where.set(`${a},${s.ids[(i + 1) % s.ids.length]}`, [f, i])));
  const roofFaces = R.sides.map((s) => {
    const m = s.ids.length, raw = s.ids.map((a, i) => { const b = s.ids[(i + 1) % m], t = where.get(`${b},${a}`); return { a, b, ua: s.uv[i], ub: s.uv[(i + 1) % m], to: t ? t[0] : -1 }; }), run = [];
    const straight = (p, q) => { const ux = p.ub[0] - p.ua[0], uy = p.ub[1] - p.ua[1], vx = q.ub[0] - q.ua[0], vy = q.ub[1] - q.ua[1]; return abs(ux * vy - uy * vx) < 2e-3 * hypot(ux, uy) * hypot(vx, vy); };
    let s0 = raw.findIndex((e, i) => !(raw.at(i - 1).to === e.to && straight(raw.at(i - 1), e))); if (s0 < 0) s0 = 0;
    for (let i = 0; i < m; i++) { const e = raw[(s0 + i) % m], l = run.at(-1); if (l && l.to === e.to && straight(l, e)) { l.b = e.b; l.ub = e.ub; } else run.push({ ...e }); }
    return { type: 'roof', side: s, poly: run.map((e) => mm(e.ua)), edges: run.map((e) => ({ a: mm(e.ua), b: mm(e.ub), ia: e.a, ib: e.b, to: e.to, kind: e.to < 0 ? 'cut' : '' })) };
  });
  roofFaces.forEach((f) => f.edges.forEach((e) => {
    if (e.to < 0) return; const g = roofFaces[e.to]; e.back = g.edges.findIndex((q) => q.ia === e.ib && q.ib === e.ia); if (e.back < 0) throw new Error('This floor plan is too difficult: move a wall a little.');
    const d = unit(R.pts[e.ib].map((v, i) => v - R.pts[e.ia][i])), s = dot(cross(f.side.n, d), g.side.n); e.kind = abs(s) < 1e-3 ? 'flat' : s < 0 ? 'ridge' : 'valley';
  }));
  const tooBig = () => { const e = new Error('too big'); e.tooBig = true; return e; };
  for (const f of roofFaces) if (!fit(f.poly, W, L, 1)) throw tooBig();
  const apart = new Set(), forRoof = () => { number = 0; for (const f of roofFaces) for (const e of f.edges) e.done = e.seen = false; const list = nets(roofFaces, W, L, tab, apart); return { list, bare: finish(list, roofFaces, 'Roof'), apart: [...apart] }; };
  let good = forRoof(); // a gap in the net can be too narrow for a tab: then the net is cut at another fold instead
  for (let now = good, tries = 0; now.bare.length && tries < 14; tries++) { const cut = now.bare.map((b) => cutFor(now.list, b)).find((c) => c && !apart.has(c)); if (!cut) break; apart.add(cut); now = forRoof(); if (now.bare.length < good.bare.length) good = now; }
  apart.clear(); good.apart.forEach((a) => apart.add(a)); good = forRoof(); const roofNets = good.list, bare = good.bare.length;
  // walls: a strip, cut where the paper ends
  const wallFaces = plan.map((a, i) => {
    const b = plan[(i + 1) % n], l = hypot(b[0] - a[0], b[1] - a[1]), g = R.gable[i]; let poly = [[0, 0], [l, 0], [l, H]];
    if (g) { const up = g.filter((p) => p[1] > 1e-3).sort((p, q) => q[0] - p[0]), order = []; const s = g.findIndex((p, j) => p[1] <= 1e-3 && g[(j + 1) % g.length][1] > 1e-3); for (let j = 1; j < g.length; j++) { const p = g[(s + j) % g.length]; if (p[1] > 1e-3) order.push(p); } poly.push(...(order.length === up.length ? order : up).map((p) => [p[0] * l / max(...g.map((q) => q[0])), p[1] + H])); }
    poly.push([0, H]); poly = poly.map(mm); return { type: 'wall', wall: i, l, gable: !!g, poly, edges: [] };
  });
  let run = []; const strips = [];
  for (let i = 0, x = 0; i < n; i++) {
    const f = wallFaces[i], w = f.l * k, all = [...run.flatMap((q) => q.poly), ...f.poly.map((p) => [p[0] + x, p[1]])]; let b = box(all); const ok = () => { const w1 = b[2] - b[0] + tab, h1 = b[3] - b[1] + 2 * tab; return (w1 <= W && h1 <= L) || (w1 <= L && h1 <= W); };
    if (!ok()) { if (run.length) strips.push(run); run = []; x = 0; b = box(f.poly); if (!ok()) throw tooBig(); }
    const T = [1, 0, x, 0], poly = f.poly.map((p) => at(T, p)); run.push({ i, T, poly, tri: tris(poly), x, w, up: run.length ? { parent: run.length - 1, a: [x, 0], b: [x, H * k] } : undefined }); x += w;
  }
  strips.push(run);
  const sharp = max(1, ...plan.map((b, i) => { const a = plan.at(i - 1), c = plan[(i + 1) % n], t = Math.atan2((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]), (b[0] - a[0]) * (c[0] - b[0]) + (b[1] - a[1]) * (c[1] - b[1])); return t > 0 ? Math.tan(t / 2) : 0; }));
  strips.forEach((s, j) => {
    const topSlant = max(0.6, 1.1 * cos(R.pitch) * sharp); /* so that they do not poke through the next roof side */ const net = { faces: s, tabs: [], folds: [], numbers: [], name: 'Walls', kind: 'wall', all: wallFaces }, hk = H * k, next = strips[(j + 1) % strips.length], N = ++number, last = s.at(-1);
    s.slice(1).forEach((q) => net.folds.push({ a: [q.x, 0], b: [q.x, hk], kind: 'ridge' }));
    for (let q = 0; q < s.length - 1; q++) { const a = plan[s[q].i], b = plan[(s[q].i + 1) % n], c = plan[(s[q].i + 2) % n]; if ((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]) < 0) net.folds[q].kind = 'valley'; }
    const e = [last.x + last.w, 0], t = addTab(net, e, [e[0], hk], tab, null); if (t) { t.text = N; const a = plan[last.i], b = plan[(last.i + 1) % n], c = plan[(last.i + 2) % n]; if ((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]) < 0) t.kind = 'valley'; } next.mark = N;
    for (const q of s) { addTab(net, [q.x, 0], [q.x + q.w, 0], tab, null); if (!wallFaces[q.i].gable) { const u = addTab(net, [q.x + q.w, hk], [q.x, hk], tab, null, [topSlant, 3]); if (u) u.top = true; } }
    net.outerTabs = true; net.start = [s[0].x, hk]; net.strip = s; parts.push(net);
  });
  for (const p of parts) if (p.kind === 'wall') p.numbers.push({ at: [2.6, min(9, H * k * 0.4)], text: p.strip.mark });
  parts.push(...roofNets);
  if (o.chimney) { const c = chimney(R, roofFaces, k, tab); if (c) { c.numbers = []; parts.push(c); } }
  if (o.base) {
    const p = plan.map(mm), g = grow(plan, plan.map(() => 0.9)), out = (g ? g.plan : plan).map(mm); if (fit(out, W, L)) parts.push({ name: 'Ground', kind: 'base', all: [], faces: [{ poly: out, tri: tris(out) }], tabs: [], folds: [], numbers: [], inner: p });
  }
  function finish(list, faces, name) {
    const home = new Map(), without = []; list.forEach((net) => { net.name = name; net.kind = 'roof'; net.all = faces; net.faces.forEach((g) => home.set(g.i, [net, g])); });
    for (const [fi, f] of faces.entries()) for (const e of f.edges) {
      if (e.to < 0 || e.seen) continue; const g = faces[e.to], q = g.edges[e.back]; e.seen = q.seen = true; const [n1, h1] = home.get(fi), [n2, h2] = home.get(e.to);
      if (e.done && n1 === n2) { n1.folds.push({ a: at(h1.T, e.a), b: at(h1.T, e.b), kind: e.kind }); continue; }
      const N = ++number, side = (net, h, ed, other, od) => { const a = at(h.T, ed.a), b = at(h.T, ed.b), M = match(a, b, od.b, od.a); return addTab(net, a, b, tab, { map: (p) => { const m = at(M, p); return m; }, poly: other.poly }); };
      let t = side(n1, h1, e, g, q), mark = [n2, h2, q]; if (!t) { t = side(n2, h2, q, f, e); mark = [n1, h1, e]; }
      if (t) { t.text = N; t.kind = e.kind; t.joint = [mark[2] === q ? e : q, mark[2] === q ? fi : e.to, mark[2] === q ? e.to : fi]; } else { label(n1, h1, e, N); without.push([fi, e.to, hypot(e.b[0] - e.a[0], e.b[1] - e.a[1])]); }
      label(mark[0], mark[1], mark[2], N);
    }
    return without;
  }
  function cutFor(list, [a, b]) { // the shortest fold on the way through the net from face a to face b
    const net = list.find((q) => q.faces.some((f) => f.i === a) && q.faces.some((f) => f.i === b)); if (!net) return null;
    const from = new Map([[a, null]]), todo = [a]; while (todo.length) { const f = todo.shift(); for (const e of roofFaces[f].edges) if (e.done && !from.has(e.to)) { from.set(e.to, [f, hypot(e.b[0] - e.a[0], e.b[1] - e.a[1])]); todo.push(e.to); } }
    let best = null; for (let f = b; from.get(f); f = from.get(f)[0]) { const [g, l] = from.get(f); if (!apart.has(pair(f, g)) && (!best || l < best.l)) best = { l, k: pair(f, g) }; } return best && best.k;
  }
  function label(net, h, e, N) { const a = at(h.T, e.a), b = at(h.T, e.b), l = hypot(b[0] - a[0], b[1] - a[1]); net.numbers.push({ at: [(a[0] + b[0]) / 2 - ((b[1] - a[1]) / l) * 2.4, (a[1] + b[1]) / 2 + ((b[0] - a[0]) / l) * 2.4], text: N, edge: true }); }
  return { ...lay(parts, PW, PH, W, L), parts, roof: R, H, scale: o.scale, k, o, joints: number, bare, bareMm: good.bare.map((b) => b[2]) };
}
/** The largest house that still fits: tries smaller scales until every part has room on one sheet. */
export function bestScale(o, scales, most = Infinity) { for (const s of [...scales].sort((a, b) => a - b)) try { if (paperHouse({ ...o, scale: s }).sheets.length <= most) return s; } catch (e) { if (!e.tooBig) throw e; } return null; }

function chimney(R, faces, k, tab) { // sits astride the longest level ridge
  let best = null; for (const f of faces) for (const e of f.edges) if (e.kind === 'ridge' && e.to >= 0) { const a = R.pts[e.ia], b = R.pts[e.ib], l = hypot(b[0] - a[0], b[1] - a[1]); if (abs(a[2] - b[2]) < 1e-3 && l > 1.4 && (!best || l > best.l)) best = { l, a, b }; }
  if (!best) return null; const c = 0.7 * k, drop = (c / 2) * Math.tan(R.pitch), top = 0.75 * k + drop;
  const two = (x) => [[x, 0], [x + c / 2, drop], [x + c, 0], [x + c, top], [x, top]], four = [two(0), [[c, 0], [2 * c, 0], [2 * c, top], [c, top]], two(2 * c), [[3 * c, 0], [4 * c, 0], [4 * c, top], [3 * c, top]]], cap = [[c, top], [2 * c, top], [2 * c, top + c], [c, top + c]];
  const net = { name: 'Chimney', kind: 'chimney', all: [], faces: [...four, cap].map((poly, i) => ({ poly, tri: tris(poly), up: i === 0 ? undefined : i === 4 ? { parent: 1, a: [2 * c, top], b: [c, top] } : { parent: i - 1, a: [i * c, 0], b: [i * c, top] } })), tabs: [], folds: [1, 2, 3].map((i) => ({ a: [i * c, 0], b: [i * c, top], kind: 'ridge' })).concat([{ a: cap[0], b: cap[1], kind: 'ridge' }]), numbers: [] };
  const t = min(tab, c * 0.8); addTab(net, [4 * c, 0], [4 * c, top], t, null); addTab(net, cap[1], cap[2], t * 0.6, null); addTab(net, cap[2], cap[3], t * 0.6, null); addTab(net, cap[3], cap[0], t * 0.6, null);
  for (const i of [1, 3]) { const u = addTab(net, [i * c, 0], [(i + 1) * c, 0], t * 0.7, null); if (u) { u.foot = true; u.kind = 'valley'; } } net.on = best; net.c = 0.7; net.up = 0.75; return net;
}
function lay(parts, PW, PH, W, L) { // largest first into the free rectangle it fits best
  const gap = 4, sheets = [], list = parts.map((p) => { const all = [...p.faces, ...p.tabs].flatMap((q) => q.poly), f = p.kind === 'wall' ? flat(all, W, L) : fit(all, W, L); if (!f) { const e = new Error('too big'); e.tooBig = true; throw e; } return { p, all, f }; }).sort((a, b) => b.f.a - a.f.a);
  function flat(all, w, l) { let best = null; for (const t of [0, PI / 2]) { const b = turned(all, t), x = b[2] - b[0], y = b[3] - b[1]; if (x <= w && y <= l && (!best || y < best.h)) best = { a: x * y, t, b, w: x, h: y }; } return best; }
  for (const it of list) {
    let best = null;
    const look = (s) => s.free.forEach((r) => { for (const quarter of [0, 1]) { const w = quarter ? it.f.h : it.f.w, h = quarter ? it.f.w : it.f.h; if (w <= r[2] + 1e-6 && h <= r[3] + 1e-6) { const sc = min(r[2] - w, r[3] - h); if (!best || sc < best.sc) best = { sc, s, x: r[0], y: r[1], w, h, quarter }; } } });
    for (const s of sheets) look(s); if (!best) { const s = { free: [[0, 0, W, L]], items: [] }; sheets.push(s); look(s); }
    const { s, x, y, w, h, quarter } = best, t = it.f.t + (quarter ? PI / 2 : 0), b = turned(it.all, t); s.items.push({ part: it.p, T: [cos(t), sin(t), MARGIN + x - b[0], MARGIN + FOOT + y - b[1]] });
    const X = x + w + gap, Y = y + h + gap, free = []; for (const r of s.free) {
      if (x >= r[0] + r[2] || X <= r[0] || y >= r[1] + r[3] || Y <= r[1]) { free.push(r); continue; }
      if (x > r[0]) free.push([r[0], r[1], x - gap - r[0], r[3]]); if (X < r[0] + r[2]) free.push([X, r[1], r[0] + r[2] - X, r[3]]); if (y > r[1]) free.push([r[0], r[1], r[2], y - gap - r[1]]); if (Y < r[1] + r[3]) free.push([r[0], Y, r[2], r[1] + r[3] - Y]);
    }
    s.free = free.filter((r, i) => r[2] > 5 && r[3] > 5 && !free.some((q, j) => j !== i && q[0] <= r[0] && q[1] <= r[1] && q[0] + q[2] >= r[0] + r[2] && q[1] + q[3] >= r[1] + r[3] && (j < i || q.some((v, m) => v !== r[m]))));
  }
  return { sheets, PW, PH };
}
/** where a straight line at height y runs inside a polygon */
const spans = (poly, y, ax = 1) => { const xs = [], o = 1 - ax; for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) { const a = poly[j], b = poly[i]; if (a[ax] > y !== b[ax] > y) xs.push(a[o] + ((y - a[ax]) / (b[ax] - a[ax])) * (b[o] - a[o])); } xs.sort((a, b) => a - b); const r = []; for (let i = 0; i + 1 < xs.length; i += 2) r.push([xs[i], xs[i + 1]]); return r; };
/** Windows and door of one wall in metres: [x, y, width, height, 'window' | 'door'] */
export function openings(h, i) {
  const { plan, storeys, windows } = h.o, a = plan[i], b = plan[(i + 1) % plan.length], l = hypot(b[0] - a[0], b[1] - a[1]), out = []; if (!windows) return out;
  const front = plan.map((p, j) => { const q = plan[(j + 1) % plan.length], d = hypot(q[0] - p[0], q[1] - p[1]); return ((q[0] - p[0]) / d > 0.99 && d > 2.2 ? -min(p[1], q[1]) * 100 + d : -1e9); }), door = front.indexOf(max(...front)), n = Math.floor((l - 0.3) / 1.9), slot = l / max(1, n);
  if (n < 1) return out; const at0 = i === door ? Math.floor(n / 2) : -1;
  for (let s = 0; s < storeys; s++) for (let j = 0; j < n; j++) { const x = slot * (j + 0.5); if (s === 0 && j === at0) out.push([x - 0.5, 0, 1, 2.1, 'door']); else out.push([x - 0.45, s * FLOOR + 0.95, 0.9, 1.25, 'window']); }
  const g = h.roof.gable[i]; if (g) { const top = max(...g.map((p) => p[1])), H = storeys * FLOOR, m = g.filter((p) => p[1] > top - 1e-3).reduce((s, p, _, q) => s + p[0] / q.length, 0); if (top > 1.9) { const w = [[m - 0.3, 0.45], [m + 0.3, 0.45], [m + 0.3, 1.15], [m - 0.3, 1.15]]; if (w.every((p) => inside([p[0], p[1] + 0.25], g))) out.push([m - 0.3, H + 0.45, 0.6, 0.7, 'window']); } }
  return out;
}
/** Every sheet as simple shapes, y pointing up: { ring, fill, stroke, w, dash } and { text, at, size, turn, grey } */
export function shapes(h) {
  const [, roofFill, wallFill] = COLOURS[h.o.colour] || COLOURS.none, k = h.k, C = '#1b1b1b', soft = '#8a8a8a', thin = 0.12, tile = roofFill === '#ffffff' ? soft : `#${[1, 3, 5].map((i) => Math.round(parseInt(roofFill.slice(i, i + 2), 16) * 0.68).toString(16).padStart(2, '0')).join('')}`;
  return h.sheets.map((s, page) => {
    const out = [], note = `Page ${page + 1} of ${h.sheets.length}. 1:${+h.scale.toFixed(1)}. Print at 100 %: this line must be 50 mm long.`;
    for (const { part, T } of s.items) {
      const put = (ring, look) => out.push({ ring: ring.map((p) => at(T, p)), ...look }), line = (a, b, look) => put([a, b], { open: true, ...look }), turn = Math.atan2(T[1], T[0]);
      for (const t of part.tabs) { put(t.poly, { fill: '#ffffff' }); put(t.poly, { open: true, stroke: C, w: 0.2 }); }
      for (const f of part.faces) {
        const face = part.all[f.i], loc = (p) => (f.T ? at(f.T, p) : p); put(f.poly, { fill: part.kind === 'roof' ? roofFill : part.kind === 'base' ? '#ffffff' : wallFill });
        if (part.kind === 'roof' && h.o.tiles) {
          const p = face.poly, top = max(...p.map((q) => q[1])), step = max(0.33 * k, 2.2), wide = step * 1.15; let row = 0;
          for (let y = min(...p.map((q) => q[1])) + step; y < top + step; y += step, row++) {
            if (y < top) for (const [a, b] of spans(p, y)) if (b - a > 0.5) line(loc([a, y]), loc([b, y]), { stroke: tile, w: 0.16 });
            const mid = y - step / 2; if (mid < top) for (const [a, b] of spans(p, mid)) for (let x = Math.ceil(a / wide - (row % 2) / 2) * wide + ((row % 2) / 2) * wide; x < b; x += wide) { const cut = [y - step, y].map((v) => spans(p, v).some(([c, d]) => c - 1e-6 <= x && x <= d + 1e-6)); if (cut[0] && cut[1]) line(loc([x, y - step]), loc([x, y]), { stroke: tile, w: 0.16 }); }
          }
        }
        if (part.kind === 'wall') for (const [x, y, w, d, what] of openings(h, f.i)) {
          const r = (a, b, c, e, look) => put([[a, b], [a + c, b], [a + c, b + e], [a, b + e]].map((p) => loc([p[0] * k, p[1] * k])), look), colour = h.o.colour !== 'none';
          if (what === 'door') { r(x, y, w, d, { fill: colour ? '#5d7f86' : '#ffffff', stroke: C, w: 0.18 }); r(x + 0.15, 1.25, w - 0.3, 0.55, { fill: '#ffffff', stroke: C, w: 0.12 }); r(x + w - 0.2, 0.95, 0.08, 0.08, { fill: C }); continue; }
          if (w > 0.8) for (const sx of [x - 0.36, x + w + 0.03]) r(sx, y, 0.33, d, { fill: colour ? '#5d7f86' : '#ffffff', stroke: C, w: 0.12 });
          r(x, y, w, d, { fill: colour ? '#dcebf2' : '#ffffff', stroke: C, w: 0.18 }); line(loc([(x + w / 2) * k, y * k]), loc([(x + w / 2) * k, (y + d) * k]), { stroke: C, w: 0.12 }); line(loc([x * k, (y + d * 0.6) * k]), loc([(x + w) * k, (y + d * 0.6) * k]), { stroke: C, w: 0.12 });
        }
      }
      // cut lines: all edges of the faces that are neither folds nor tabs
      const near = (p, q) => hypot(p[0] - q[0], p[1] - q[1]) < 0.02, folds = part.folds, lies = (p, f) => { const l = hypot(f.b[0] - f.a[0], f.b[1] - f.a[1]), u = ((p[0] - f.a[0]) * (f.b[0] - f.a[0]) + (p[1] - f.a[1]) * (f.b[1] - f.a[1])) / l, v = ((p[0] - f.a[0]) * (f.b[1] - f.a[1]) - (p[1] - f.a[1]) * (f.b[0] - f.a[0])) / l; return u > -0.02 && u < l + 0.02 && abs(v) < 0.02; };
      const bends = [...folds, ...part.tabs.map((t) => ({ a: t.poly[0], b: t.poly[3], kind: t.kind || 'ridge', tab: true }))];
      for (const f of part.faces) f.poly.forEach((a, i) => { const b = f.poly[(i + 1) % f.poly.length]; if (!near(a, b) && !bends.some((q) => lies(a, q) && lies(b, q))) line(a, b, { stroke: C, w: 0.25 }); });
      for (const f of bends) if (f.kind !== 'flat') line(f.a, f.b, { stroke: C, w: 0.2, dash: f.kind === 'valley' ? [0.5, 1.1] : [2.2, 1.1] });
      if (part.inner) { put(part.inner, { stroke: soft, w: 0.2, dash: [1, 1] }); const b = box(part.inner); out.push({ text: 'Glue the walls on this line', at: at(T, [b[0] + 2, (b[1] + b[3]) / 2]), size: 3, turn, grey: true }); }
      for (const t of part.tabs) if (t.text) { const c = t.poly.reduce((p, q) => [p[0] + q[0] / 4, p[1] + q[1] / 4], [0, 0]); out.push({ text: String(t.text), at: at(T, c), size: 2.6, mid: true }); }
      for (const q of part.numbers) if (q.text) out.push({ text: String(q.text), at: at(T, q.at), size: 2.6, mid: true, halo: true });
    }
    line50(out); out.push({ text: note, at: [MARGIN, MARGIN - 1.5], size: 3 }, { text: 'Cut: full lines. Fold back: long dashes. Fold forward: dots. Glue tabs under the edge with the same number.', at: [MARGIN, MARGIN + 7.2], size: 2.7, grey: true });
    return { W: h.PW, H: h.PH, shapes: out };
    function line50(q) { const y = MARGIN + 3.6; q.push({ ring: [[MARGIN, y], [MARGIN + 50, y]], open: true, stroke: C, w: 0.2 }, { ring: [[MARGIN, y - 1], [MARGIN, y + 1]], open: true, stroke: C, w: 0.2 }, { ring: [[MARGIN + 50, y - 1], [MARGIN + 50, y + 1]], open: true, stroke: C, w: 0.2 }); }
  });
}
export function toSvg(page) {
  const y = (v) => r3(page.H - v), esc = (t) => t.replace(/[&<>]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' })[c]);
  const body = page.shapes.map((s) => s.ring
    ? `<path d="${s.ring.map((p, i) => `${i ? 'L' : 'M'}${r3(p[0])} ${y(p[1])}`).join('')}${s.open ? '' : 'Z'}" fill="${s.fill || 'none'}"${s.stroke ? ` stroke="${s.stroke}" stroke-width="${s.w}"${s.dash ? ` stroke-dasharray="${s.dash.join(' ')}"` : ''}` : ''}/>`
    : `<text x="${r3(s.at[0])}" y="${y(s.at[1] - (s.mid ? s.size * 0.35 : 0))}" font-size="${s.size}"${s.mid ? ' text-anchor="middle"' : ''}${s.halo ? ' stroke="#fff" stroke-width="0.7" paint-order="stroke"' : ''} fill="${s.grey ? '#666' : '#1b1b1b'}"${s.turn ? ` transform="rotate(${r3((-s.turn * 180) / PI)} ${r3(s.at[0])} ${y(s.at[1])})"` : ''}>${esc(s.text)}</text>`).join('');
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${page.W}mm" height="${page.H}mm" viewBox="0 0 ${page.W} ${page.H}" font-family="Arial, Helvetica, sans-serif" stroke-linejoin="round" stroke-linecap="butt"><rect width="${page.W}" height="${page.H}" fill="#fff"/>${body}</svg>`;
}
export function toPdf(pages) {
  const q = 72 / 25.4, rgb = (c) => [1, 3, 5].map((i) => +(parseInt(c.slice(i, i + 2), 16) / 255).toFixed(3)).join(' '), ids = pages.map((_, i) => 4 + 2 * i);
  const objs = ['<< /Type /Catalog /Pages 2 0 R /ViewerPreferences << /PrintScaling /None >> >>', `<< /Type /Pages /Kids [${ids.map((i) => `${i} 0 R`).join(' ')}] /Count ${pages.length} >>`, '<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>'];
  for (const [n, p] of pages.entries()) {
    let c = `${q.toFixed(6)} 0 0 ${q.toFixed(6)} 0 0 cm 1 j\n`;
    for (const s of p.shapes) {
      if (s.ring) { const both = s.fill && s.stroke; c += `${s.fill ? `${rgb(s.fill)} rg ` : ''}${s.stroke ? `${rgb(s.stroke)} RG ${s.w} w [${(s.dash || []).join(' ')}] 0 d ` : ''}${s.ring.map((a, i) => `${r3(a[0])} ${r3(a[1])} ${i ? 'l' : 'm'}`).join(' ')}${s.open ? '' : ' h'} ${both ? 'B' : s.fill ? 'f' : 'S'}\n`; continue; }
      const w = s.mid ? s.text.length * s.size * 0.556 : 0, t = s.turn || 0, x = s.at[0] - w / 2, y = s.at[1] - (s.mid ? s.size * 0.35 : 0), txt = s.text.replace(/[\\()]/g, '\\$&'), tm = `${r3(cos(t))} ${r3(sin(t))} ${r3(-sin(t))} ${r3(cos(t))} ${r3(x)} ${r3(y)} Tm (${txt}) Tj`;
      if (s.halo) c += `1 1 1 RG 0.7 w [] 0 d BT /F1 ${s.size} Tf 1 Tr ${tm} ET\n`; c += `${s.grey ? '0.4 g' : '0.1 g'} BT /F1 ${s.size} Tf 0 Tr ${tm} ET\n`;
    }
    objs.push(`<< /Type /Page /Parent 2 0 R /MediaBox [0 0 ${(p.W * q).toFixed(3)} ${(p.H * q).toFixed(3)}] /Contents ${ids[n] + 1} 0 R /Resources << /Font << /F1 3 0 R >> >> >>`, `<< /Length ${c.length} >>\nstream\n${c}\nendstream`);
  }
  let out = '%PDF-1.4\n'; const pos = []; objs.forEach((o, n) => { pos.push(out.length); out += `${n + 1} 0 obj\n${o}\nendobj\n`; });
  const x = out.length; out += `xref\n0 ${objs.length + 1}\n0000000000 65535 f \n${pos.map((a) => `${String(a).padStart(10, '0')} 00000 n \n`).join('')}trailer\n<< /Size ${objs.length + 1} /Root 1 0 R >>\nstartxref\n${x}\n%%EOF\n`;
  return Uint8Array.from(out, (ch) => ch.charCodeAt(0));
}
export const PLANS = {
  box: ['Rectangle', [[0, 0], [9, 0], [9, 6], [0, 6]]], ell: ['L shape', [[0, 0], [11, 0], [11, 5], [5, 5], [5, 10], [0, 10]]], tee: ['T shape', [[0, 0], [12, 0], [12, 5], [8, 5], [8, 9], [4, 9], [4, 5], [0, 5]]],
  you: ['U shape', [[0, 0], [4, 0], [4, 5], [9, 5], [9, 0], [13, 0], [13, 10], [0, 10]]], cross: ['Cross', [[4, 0], [8, 0], [8, 4], [12, 4], [12, 8], [8, 8], [8, 12], [4, 12], [4, 8], [0, 8], [0, 4], [4, 4]]], bay: ['Slanted corner', [[0, 0], [8, 0], [11, 3], [11, 8], [0, 8]]],
};
export { tidy };
