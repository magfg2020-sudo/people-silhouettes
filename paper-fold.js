// Where every paper part sits in space while the house is folded: 0 = flat on the sheets, 1 = finished. Millimetres.
const { hypot, sin, cos, max, min, PI } = Math;
const sub = (a, b) => a.map((v, i) => v - b[i]), dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const unit = (v) => { const l = hypot(...v); return v.map((x) => x / l); };
// a pose is [X, Y, Z, O]: where the flat x and y axes, the printed side and the origin go
export const put = (P, x, y, z = 0) => [0, 1, 2].map((i) => P[0][i] * x + P[1][i] * y + P[2][i] * z + P[3][i]);
const dir = (P, v) => [0, 1, 2].map((i) => P[0][i] * v[0] + P[1][i] * v[1] + P[2][i] * v[2]);
/** Turn around the line a -> b of the flat net; positive = what lies beyond the line goes away from the printed side */
function hinge(P, a, b, angle) {
  const d = unit([b[0] - a[0], b[1] - a[1], 0]), c = cos(angle), s = sin(angle), rot = (v) => { const k = cross(d, v), m = dot(d, v) * (1 - c); return v.map((x, i) => x * c + k[i] * s + d[i] * m); };
  const X = rot([1, 0, 0]), Y = rot([0, 1, 0]), Z = rot([0, 0, 1]), o = rot([a[0], a[1], 0]); return [dir(P, X), dir(P, Y), dir(P, Z), put(P, a[0] - o[0], a[1] - o[1], -o[2])];
}
const quat = ([X, Y, Z]) => { const t = X[0] + Y[1] + Z[2]; let q; if (t > 0) { const s = 2 * Math.sqrt(t + 1); q = [s / 4, (Y[2] - Z[1]) / s, (Z[0] - X[2]) / s, (X[1] - Y[0]) / s]; } else if (X[0] > Y[1] && X[0] > Z[2]) { const s = 2 * Math.sqrt(1 + X[0] - Y[1] - Z[2]); q = [(Y[2] - Z[1]) / s, s / 4, (Y[0] + X[1]) / s, (Z[0] + X[2]) / s]; } else if (Y[1] > Z[2]) { const s = 2 * Math.sqrt(1 + Y[1] - X[0] - Z[2]); q = [(Z[0] - X[2]) / s, (Y[0] + X[1]) / s, s / 4, (Z[1] + Y[2]) / s]; } else { const s = 2 * Math.sqrt(1 + Z[2] - X[0] - Y[1]); q = [(X[1] - Y[0]) / s, (Z[0] + X[2]) / s, (Z[1] + Y[2]) / s, s / 4]; } return q; };
const axes = ([w, x, y, z]) => [[1 - 2 * (y * y + z * z), 2 * (x * y + w * z), 2 * (x * z - w * y)], [2 * (x * y - w * z), 1 - 2 * (x * x + z * z), 2 * (y * z + w * x)], [2 * (x * z + w * y), 2 * (y * z - w * x), 1 - 2 * (x * x + y * y)]];
function between(P, Q, t) {
  const p = quat(P), q = quat(Q); let d = p.reduce((s, v, i) => s + v * q[i], 0); const g = d < 0 ? -1 : 1; d = min(1, d * g); const w = Math.acos(d), a = w < 1e-4 ? 1 - t : sin((1 - t) * w) / sin(w), b = (w < 1e-4 ? t : sin(t * w) / sin(w)) * g;
  const m = p.map((v, i) => v * a + q[i] * b), l = hypot(...m); return [...axes(m.map((v) => v / l)), P[3].map((v, i) => v + (Q[3][i] - v) * t)];
}
/** The pose a face must have in the finished house, worked out from the building and not from the folding. */
export function goal(h, part, n) {
  const f = part.faces[n], k = h.k, g3 = (p, z) => [p[0] * k, p[1] * k, z];
  const fit = (T, X, Y, O) => { const Z = cross(X, Y), x = X.map((v, i) => v * T[0] - Y[i] * T[1]), y = X.map((v, i) => v * T[1] + Y[i] * T[0]); /* undo the turn of the face in its net */ return [x, y, Z, O.map((v, i) => v - x[i] * T[2] - y[i] * T[3])]; };
  if (part.kind === 'wall') { const a = h.roof.plan[f.i], b = h.roof.plan[(f.i + 1) % h.roof.plan.length]; return fit(f.T, unit([b[0] - a[0], b[1] - a[1], 0]), [0, 0, 1], g3(a, 0)); }
  if (part.kind === 'roof') { const s = h.roof.sides[f.i], a = h.roof.big[s.wall], b = h.roof.big[(s.wall + 1) % h.roof.big.length], X = unit([b[0] - a[0], b[1] - a[1], 0]), Y = cross(s.n, X), p = h.roof.pts[s.ids[0]], O = [p[0], p[1], p[2] + h.H].map((v, i) => (v - X[i] * s.uv[0][0] - Y[i] * s.uv[0][1]) * k); return fit(f.T, X, Y, O); }
  if (part.kind === 'chimney') {
    const { a, b, l } = part.on, d = [(b[0] - a[0]) / l, (b[1] - a[1]) / l], c = part.c * k, m = [a[0] + d[0] * min(l / 2, 1.2), a[1] + d[1] * min(l / 2, 1.2)], z = (a[2] + h.H) * k - (c / 2) * Math.tan(h.roof.pitch); let u = [d[1], -d[0], 0]; const v = [d[0], d[1], 0], O = [0, 1, 2].map((i) => (i < 2 ? m[i] * k : z) - (u[i] + v[i]) * c / 2), up = [0, 0, 1];
    if (n === 4) return fit([1, 0, c, part.c * 0 + f.poly[0][1]], v, u.map((q) => -q), [0, 1, 2].map((i) => O[i] + u[i] * c + up[i] * f.poly[0][1]));
    const way = [u, v, u.map((q) => -q), v.map((q) => -q)][n], from = [[0, 0], [1, 0], [1, 1], [0, 1]][n]; return fit([1, 0, n * c, 0], way, up, [0, 1, 2].map((i) => O[i] + (u[i] * from[0] + v[i] * from[1]) * c));
  }
  return [[1, 0, 0], [0, 1, 0], [0, 0, 1], [0, 0, -0.2]];
}
const bend = (A, B, a, b) => { const d = unit(dir(A, [b[0] - a[0], b[1] - a[1], 0])); return Math.atan2(dot(cross(A[2], B[2]), d), dot(A[2], B[2])); };
const ease = (t) => { t = max(0, min(1, t)); return t * t * (3 - 2 * t); }, WHEN = { base: [0, 0.3], wall: [0.05, 0.55], roof: [0.3, 0.9], chimney: [0.6, 1] };
/** Everything that does not change while folding. */
export function prepare(h) {
  const centre = [0, 1].map((i) => { const v = h.roof.big.map((p) => p[i] * h.k); return (max(...v) + min(...v)) / 2; }), out = [];
  h.sheets.forEach((s, page) => { for (const { part, T } of s.items) {
    const goals = part.faces.map((_, n) => { const g = goal(h, part, n); return [g[0], g[1], g[2], [g[3][0] - centre[0], g[3][1] - centre[1], g[3][2]]]; }), x = (page - (h.sheets.length - 1) / 2) * (h.PW + 12) - h.PW / 2;
    out.push({ part, page, T, goals, flat: [[T[0], T[1], 0], [-T[1], T[0], 0], [0, 0, 1], [T[2] + x, T[3] - h.PH / 2, 0]], angles: part.faces.map((f, n) => (f.up ? bend(goals[f.up.parent], goals[n], f.up.a, f.up.b) : 0)) });
  } });
  for (const q of out) q.tabs = q.part.tabs.map((t) => { // which face carries the tab, and how far it bends
    const mid = [(t.poly[0][0] + t.poly[3][0]) / 2, (t.poly[0][1] + t.poly[3][1]) / 2]; let face = 0, best = 1e9;
    q.part.faces.forEach((f, n) => f.poly.forEach((a, i) => { const b = f.poly[(i + 1) % f.poly.length], l = hypot(b[0] - a[0], b[1] - a[1]) || 1, u = ((mid[0] - a[0]) * (b[0] - a[0]) + (mid[1] - a[1]) * (b[1] - a[1])) / l, v = Math.abs((mid[0] - a[0]) * (b[1] - a[1]) - (mid[1] - a[1]) * (b[0] - a[0])) / l + max(0, -u, u - l); if (v < best - 1e-6) { best = v; face = n; } }));
    let angle = PI / 2; if (t.joint) { for (const w of out) w.part.faces.forEach((f, n) => { if (w.part.kind === 'roof' && f.i === t.joint[2]) angle = bend(q.goals[face], w.goals[n], t.poly[0], t.poly[3]); }); }
    else if (t.foot) angle = -(PI / 2 - h.roof.pitch); else if (t.kind === 'valley') angle = -PI / 2; else if (t.top) angle = PI / 2 - h.roof.pitch;
    return { t, face, angle };
  });
  return { h, parts: out, size: max(...h.roof.big.map((p) => hypot(p[0] * h.k - centre[0], p[1] * h.k - centre[1]))), top: (h.H + h.roof.top) * h.k };
}
/** Poses of all faces and tabs of one part at time t (0 to 1). */
export function pose(ready, q, t) {
  const [a, b] = WHEN[q.part.kind], s = ease((t - a) / (b - a)), first = between(q.flat, q.goals[0], s), P = [], lift = { roof: 1.1, chimney: 1.3 }[q.part.kind]; if (lift) first[3] = [first[3][0], first[3][1], first[3][2] + sin(PI * s) * ready.top * lift];
  q.part.faces.forEach((f, n) => { P[n] = f.up ? hinge(P[f.up.parent], f.up.a, f.up.b, q.angles[n] * s) : first; });
  return { faces: P, tabs: q.tabs.map((x) => hinge(P[x.face], x.t.poly[0], x.t.poly[3], x.angle * s)) };
}
