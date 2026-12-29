// Roof over any floor plan. The plan shrinks inwards (a straight skeleton) and what every wall sweeps over is its roof side.
// Points are [x, y] in metres, counter-clockwise. speed[i] belongs to the wall from point i to i + 1: 1 = the roof slopes up from it, 0 = gable.
const { hypot, abs, max, min } = Math;
export const area = (p) => { let s = 0; for (let i = 0, a = p[p.length - 1]; i < p.length; a = p[i++]) s += a[0] * p[i][1] - p[i][0] * a[1]; return s / 2; };
const side = (a, b, c) => (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
/** Drops points that are doubled or lie on a straight line. */
export function tidy(p, short = 1e-4, bend = 1e-5) {
  const q = p.map((a) => [...a]); if (area(q) < 0) q.reverse();
  for (let again = true; again && q.length >= 3;) {
    again = false;
    for (let i = 0; i < q.length; i++) {
      const a = q.at(i - 1), b = q[i], c = q[(i + 1) % q.length], ux = b[0] - a[0], uy = b[1] - a[1], vx = c[0] - b[0], vy = c[1] - b[1], lu = hypot(ux, uy), lv = hypot(vx, vy);
      if (lu < short || lv < short || abs(ux * vy - uy * vx) < bend * lu * lv) { q.splice(i, 1); again = true; break; }
    }
  }
  return q;
}
function crosses(a, b, c, d) {
  if (max(a[0], b[0]) < min(c[0], d[0]) || max(c[0], d[0]) < min(a[0], b[0]) || max(a[1], b[1]) < min(c[1], d[1]) || max(c[1], d[1]) < min(a[1], b[1])) return false;
  return side(a, b, c) * side(a, b, d) <= 0 && side(c, d, a) * side(c, d, b) <= 0;
}
export function simple(p) {
  const n = p.length; if (n < 3) return false;
  for (let i = 0; i < n; i++) for (let j = i + 2; j < n; j++) if (!(i === 0 && j === n - 1) && crosses(p[i], p[(i + 1) % n], p[j], p[(j + 1) % n])) return false;
  return true;
}
/** -> { strips: [[wall, t0, t1, a0, b0, a1, b1]], good } ; good is false when gables leave the shape open */
export function shrink(plan, speed, fine = 1e-7) {
  const n = plan.length, dx = [], dy = [], queue = [], out = []; let size = 0, good = true;
  for (let i = 0; i < n; i++) { const a = plan[i], b = plan[(i + 1) % n], l = hypot(b[0] - a[0], b[1] - a[1]); dx.push((b[0] - a[0]) / l); dy.push((b[1] - a[1]) / l); size = max(size, l); }
  const tol = fine * size;
  const velocity = (p, q) => {
    const det = dx[p] * dy[q] - dy[p] * dx[q];
    if (abs(det) < 1e-9) { const w = max(speed[p], speed[q]); return [-dy[q] * w, dx[q] * w]; }
    return [(dx[q] * speed[p] - dx[p] * speed[q]) / det, (dy[q] * speed[p] - dy[p] * speed[q]) / det];
  };
  const clean = (v, t) => { // drops what has shrunk to nothing, cuts where a corner has met a wall
    for (let again = true; again;) {
      again = false; if (v.length < 3) return;
      for (let i = 0; i < v.length; i++) {
        const a = v.at(i - 1), p = v[i], b = v[(i + 1) % v.length];
        if (abs(p[0] - b[0]) + abs(p[1] - b[1]) < tol) { v.splice(i, 1); again = true; break; }
        if (dx[a[2]] * dx[p[2]] + dy[a[2]] * dy[p[2]] < -1 + 1e-9) {
          if ((a[0] - p[0]) ** 2 + (a[1] - p[1]) ** 2 < (b[0] - p[0]) ** 2 + (b[1] - p[1]) ** 2) a[2] = p[2];
          v.splice(i, 1); again = true; break;
        }
      }
    }
    const m = v.length;
    for (let i = 0; i < m; i++) for (let k = 1; k < m - 1; k++) {
      const p = v[i], j = (i + k) % m, a = v[j], b = v[(j + 1) % m], e = a[2]; if (abs((p[0] - a[0]) * -dy[e] + (p[1] - a[1]) * dx[e]) >= tol) continue;
      const along = (p[0] - a[0]) * dx[e] + (p[1] - a[1]) * dy[e], length = (b[0] - a[0]) * dx[e] + (b[1] - a[1]) * dy[e], A = [], B = [], mod = (x) => ((x % m) + m) % m;
      if (along < tol && along > -tol) { for (let q = 0; q < mod(j - i); q++) A.push(v[(i + q) % m]); for (let q = 0; q < mod(i - j); q++) B.push(v[(j + q) % m]); }
      else if (tol <= along && along <= length - tol) { for (let q = 0; q <= mod(j - i); q++) A.push([...v[(i + q) % m]]); B.push([p[0], p[1], e]); for (let q = 0; q < mod(i - j - 1); q++) B.push(v[(j + 1 + q) % m]); }
      else continue;
      clean(A, t); clean(B, t); return;
    }
    if (area(v) > tol * size) queue.push([t, v]);
  };
  clean(plan.map((p, i) => [p[0], p[1], i]), 0);
  for (let rounds = 0; queue.length;) {
    if (++rounds > 40 * n) return { strips: out, good: false };
    const [t, v] = queue.pop(), m = v.length, vel = v.map((p, i) => velocity(v.at(i - 1)[2], p[2])); let dt = Infinity;
    for (let i = 0; i < m; i++) {
      const j = (i + 1) % m, e = v[i][2], rate = (vel[j][0] - vel[i][0]) * dx[e] + (vel[j][1] - vel[i][1]) * dy[e];
      if (rate < -1e-9) dt = min(dt, ((v[j][0] - v[i][0]) * dx[e] + (v[j][1] - v[i][1]) * dy[e]) / -rate);
    }
    for (let i = 0; i < m; i++) for (let k = 1; k < m - 1; k++) {
      const [x, y] = v[i], [ux, uy] = vel[i], j = (i + k) % m, a = v[j], e = a[2], gap = (x - a[0]) * -dy[e] + (y - a[1]) * dx[e]; if (gap <= tol) continue;
      const rate = speed[e] - (ux * -dy[e] + uy * dx[e]);
      if (rate > 1e-9 && gap / rate < dt) {
        const h = gap / rate, b = v[(j + 1) % m], vb = vel[(j + 1) % m], va = vel[j], px = x + ux * h, py = y + uy * h;
        if ((px - a[0] - va[0] * h) * dx[e] + (py - a[1] - va[1] * h) * dy[e] > -tol && (b[0] + vb[0] * h - px) * dx[e] + (b[1] + vb[1] * h - py) * dy[e] > -tol) dt = h;
      }
    }
    if (dt === Infinity) { good = false; continue; }
    dt = max(dt, 0); const nxt = v.map((p, i) => [p[0] + vel[i][0] * dt, p[1] + vel[i][1] * dt, p[2]]);
    for (let i = 0; i < m; i++) { const j = (i + 1) % m; out.push([v[i][2], t, t + dt, v[i].slice(0, 2), v[j].slice(0, 2), nxt[i].slice(0, 2), nxt[j].slice(0, 2)]); }
    clean(nxt, t + dt);
  }
  return { strips: out, good };
}
/** Moves every wall outwards by its own distance; less if it would not fit. */
export function grow(plan, by) {
  const n = plan.length;
  for (const k of [1, 0.5, 0.25, 0.125, 0]) {
    const out = plan.map((p, i) => {
      const a = plan.at(i - 1), b = plan[(i + 1) % n]; let ux = p[0] - a[0], uy = p[1] - a[1], vx = b[0] - p[0], vy = b[1] - p[1]; const lu = hypot(ux, uy), lv = hypot(vx, vy); ux /= lu; uy /= lu; vx /= lv; vy /= lv;
      const det = ux * vy - uy * vx, wp = -by.at(i - 1) * k, wq = -by[i] * k; return [p[0] + (vx * wp - ux * wq) / det, p[1] + (vy * wp - uy * wq) / det];
    });
    if (out.every((p, i) => { const j = (i + 1) % n; return (plan[j][0] - plan[i][0]) * (out[j][0] - p[0]) + (plan[j][1] - plan[i][1]) * (out[j][1] - p[1]) > 0; }) && simple(out)) return { plan: out, share: k };
  }
  return null;
}
/** Which walls become gables by themselves: the short ends, never two next to each other. */
export function gables(plan) {
  const n = plan.length, speed = Array(n).fill(1), last = new Map(), ends = [];
  for (const s of shrink(plan, speed).strips) { const w = hypot(s[5][0] - s[6][0], s[5][1] - s[6][1]), old = last.get(s[0]) || [0, 9]; if (s[2] > old[0] || (s[2] === old[0] && w > old[1])) last.set(s[0], [s[2], w]); }
  for (let i = 0; i < n; i++) if ((last.get(i) || [0, 9])[1] < 1e-3) {
    const z = plan.at(i - 1), a = plan[i], b = plan[(i + 1) % n], c = plan[(i + 2) % n], ux = a[0] - z[0], uy = a[1] - z[1], wx = c[0] - b[0], wy = c[1] - b[1];
    if ((b[0] - a[0]) * wy - (b[1] - a[1]) * wx > 0 && ux * (b[1] - a[1]) - uy * (b[0] - a[0]) > 0 && (ux * wx + uy * wy) / (hypot(ux, uy) * hypot(wx, wy)) < -0.9) ends.push([Math.round(hypot(b[0] - a[0], b[1] - a[1]) * 1000), i]);
  }
  ends.sort((p, q) => p[0] - q[0] || p[1] - q[1]);
  for (const [, i] of ends) if (speed.at(i - 1) && speed[(i + 1) % n]) { speed[i] = 0; if (!shrink(plan, speed).good) speed[i] = 1; }
  return speed;
}
/** quads [[label, points]] lying next to each other -> { pts, loops: Map label -> [ids], owner: Map 'a,b' -> label } */
export function regions(quads, weld = 2e-5, onLine = 1e-5) {
  const pts = [], polys = [], edge = new Map(), loops = new Map(), owner = new Map();
  for (const [label, q] of quads) {
    const ids = q.map((p) => { let k = pts.findIndex((o) => abs(o[0] - p[0]) + abs(o[1] - p[1]) < weld); if (k < 0) k = pts.push(p) - 1; return k; }), kept = ids.filter((v, i) => v !== ids.at(i - 1));
    if (kept.length > 2) polys.push([label, kept]);
  }
  for (const [label, ids] of polys) {
    if (!edge.has(label)) edge.set(label, new Set()); const mine = edge.get(label);
    ids.forEach((a, i) => {
      const b = ids[(i + 1) % ids.length], [ax, ay] = pts[a], l = hypot(pts[b][0] - ax, pts[b][1] - ay), ux = (pts[b][0] - ax) / l, uy = (pts[b][1] - ay) / l, on = [];
      pts.forEach((p, k) => { if (k === a || k === b) return; const x = p[0] - ax, y = p[1] - ay, t = x * ux + y * uy; if (0 < t && t < l && abs(x * uy - y * ux) < onLine) on.push([t, k]); });
      const chain = [a, ...on.sort((p, q) => p[0] - q[0]).map((o) => o[1]), b];
      for (let c = 0; c + 1 < chain.length; c++) if (!mine.delete(`${chain[c + 1]},${chain[c]}`)) mine.add(`${chain[c]},${chain[c + 1]}`);
    });
  }
  for (const [label, set] of edge) {
    const nxt = new Map(); for (const e of set) { const [a, b] = e.split(',').map(Number); if (!nxt.has(a)) nxt.set(a, []); nxt.get(a).push(b); owner.set(e, label); }
    while (nxt.size) {
      const start = [...nxt.keys()].sort((p, q) => nxt.get(p).length - nxt.get(q).length || p - q)[0], loop = []; let at = start, was = -1;
      while (nxt.has(at)) {
        const go = nxt.get(at); let b = go[0];
        if (go.length > 1 && was >= 0) { // two parts touch in this point: stay on this one
          const ux = pts[at][0] - pts[was][0], uy = pts[at][1] - pts[was][1]; let best = -Infinity;
          for (const k of go) { const vx = pts[k][0] - pts[at][0], vy = pts[k][1] - pts[at][1], turn = Math.atan2(ux * vy - uy * vx, ux * vx + uy * vy); if (turn > best) { best = turn; b = k; } }
        }
        go.splice(go.indexOf(b), 1); if (!go.length) nxt.delete(at); loop.push(at); was = at; at = b; if (at === start) break;
      }
      if (loop.length > 2 && area(loop.map((k) => pts[k])) > 1e-7) { if (!loops.has(label)) loops.set(label, []); loops.get(label).push(loop); }
    }
  }
  return { pts, loops, owner };
}
/** Roof without thickness. Height 0 is the top of the walls.
 *  -> { pts: [[x, y, z]], sides: [{ wall, ids, uv, n }], gable: { wall: [[along, up]] }, cover, big } ; uv: [along the eave, up the slope] */
export function roof(plan, speed, pitch, overhang) {
  const n = plan.length, co = Math.cos(pitch), si = Math.sin(pitch), ta = Math.tan(pitch); if (!simple(plan)) throw new Error('This floor plan crosses itself.');
  let trouble = 'This floor plan is too difficult: move a wall a little.';
  for (const [fine, weld, on, move] of [[1e-7, 2e-5, 1e-5, 0], [1e-6, 4e-4, 3e-4, 0], [1e-7, 2e-5, 1e-5, 0.001], [1e-7, 2e-5, 1e-5, -0.002]]) {
    const p = plan.map((a, i) => [a[0] + move * (((i * 7) % 5) / 2 - 1), a[1] + move * (((i * 3) % 7) / 3 - 1)]), own = shrink(p, speed, fine);
    if (!own.good) { trouble = 'With these gables the roof stays open: turn one of them back.'; continue; }
    const g = grow(p, speed.map((v) => (v ? overhang : overhang * 0.6))); if (!g) { trouble = 'This floor plan is too narrow.'; continue; }
    const big = shrink(g.plan, speed, fine); if (!big.good) { trouble = 'This floor plan is too narrow.'; continue; }
    const real = overhang * g.share, line = g.plan.map((a, i) => { const b = g.plan[(i + 1) % n], l = hypot(b[0] - a[0], b[1] - a[1]); return [a[0], a[1], (b[0] - a[0]) / l, (b[1] - a[1]) / l]; });
    const into = (e, x, y) => (y - line[e][1]) * line[e][2] - (x - line[e][0]) * line[e][3];
    const r = regions(big.strips.filter((s) => speed[s[0]]).map((s) => [s[0], [s[3], s[4], s[6], s[5]]]), weld, on), z = [], sides = []; let cover = 0;
    for (const [e, ls] of r.loops) for (const ids of ls) {
      const l = line[e]; for (const k of ids) z[k] ??= (into(e, ...r.pts[k]) - real) * ta;
      const uv = ids.map((k) => { const [x, y] = r.pts[k]; return [(x - l[0]) * l[2] + (y - l[1]) * l[3], into(e, x, y) / co]; });
      cover += area(uv); sides.push({ wall: e, ids, uv, n: [l[3] * si, -l[2] * si, co] });
    }
    if (abs(cover * co - area(g.plan)) > 1e-3 * area(g.plan)) continue;
    const gable = {}; let bad = false;
    for (let i = 0; i < n; i++) if (!speed[i]) {
      const a = p[i], b = p[(i + 1) % n], l = hypot(b[0] - a[0], b[1] - a[1]), al = (q) => ((q[0] - a[0]) * (b[0] - a[0]) + (q[1] - a[1]) * (b[1] - a[1])) / l;
      const q = regions(own.strips.filter((s) => s[0] === i && s[2] > s[1]).map((s) => [0, [[al(s[3]), s[1]], [al(s[4]), s[1]], [al(s[6]), s[2]], [al(s[5]), s[2]]]]), weld, on), ls = q.loops.get(0) || [];
      if (ls.length !== 1) { bad = true; break; } gable[i] = tidy(ls[0].map((k) => [q.pts[k][0], q.pts[k][1] * ta]), 1e-3, 1e-3);
    }
    if (bad) continue;
    return { pts: r.pts.map((q, k) => [q[0], q[1], z[k] ?? 0]), sides, owner: r.owner, gable, cover, big: g.plan, plan: p, top: max(...z.filter((v) => v !== undefined)), pitch };
  }
  throw new Error(trouble);
}
