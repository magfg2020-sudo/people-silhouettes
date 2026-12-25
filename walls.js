// House walls and roof sheets for scale models, printed lying flat with the pattern on top. Patterns are in real millimetres. No network, no storage.
export const PATTERNS = {
  running: { name: 'Brick, running bond', kind: 'brick', bond: 'running' },
  flemish: { name: 'Brick, Flemish bond', kind: 'brick', bond: 'flemish' },
  english: { name: 'Brick, English bond', kind: 'brick', bond: 'english' },
  block: { name: 'Concrete blocks', kind: 'block' },
  cut: { name: 'Cut stone', kind: 'cut' },
  rubble: { name: 'Rubble stone', kind: 'rubble' },
  boards: { name: 'Weatherboards', kind: 'boards' },
  planks: { name: 'Upright planks', kind: 'planks' },
  tiles: { name: 'Roof: plain tiles', kind: 'roof', w: 165, row: 100, roof: true },
  beaver: { name: 'Roof: round tiles', kind: 'roof', w: 180, row: 145, round: true, roof: true },
  slate: { name: 'Roof: slates', kind: 'roof', w: 250, row: 200, roof: true },
};
export const BRICKS = { uk: ['British, 215 x 65 mm', 215, 65], de: ['German, 240 x 71 mm', 240, 71], us: ['American, 194 x 57 mm', 194, 57], hu: ['Hungarian, 250 x 65 mm', 250, 65] };
export const LIMITS = [10, 160], MOST = 60000;

const random = (seed) => () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
/** Part of a convex outline where a*x + b*y <= c. */
export function cut(p, a, b, c) {
  const o = [];
  for (let i = 0; i < p.length; i++) {
    const q = p[i], r = p[(i + 1) % p.length], u = a * q[0] + b * q[1] - c, v = a * r[0] + b * r[1] - c;
    if (u <= 0) o.push(q);
    if ((u < 0 && v > 0) || (u > 0 && v < 0)) { const t = u / (u - v); o.push([q[0] + t * (r[0] - q[0]), q[1] + t * (r[1] - q[1])]); }
  }
  return o;
}
/** Drops corners that a cut has put (almost) on top of each other; an STL file could not tell them apart. */
const tidy = (p) => p.filter((q, i) => { const r = p[(i + 1) % p.length]; return Math.hypot(q[0] - r[0], q[1] - r[1]) > 0.003; });
/** Pieces of one stone shrink by a few ten-thousandths each, so that they never have a corner in common. */
const apart = (p, i) => { if (!i) return p; const x = p.reduce((s, q) => s + q[0], 0) / p.length, y = p.reduce((s, q) => s + q[1], 0) / p.length, f = 1 - 0.0004 * i; return p.map((q) => [x + (q[0] - x) * f, y + (q[1] - y) * f]); };
const box = (x0, y0, x1, y1) => [[x0, y0], [x1, y0], [x1, y1], [x0, y1]];
const span = (p) => { let a = 1e9, b = 1e9, c = -1e9, d = -1e9; for (const [x, y] of p) { if (x < a) a = x; if (x > c) c = x; if (y < b) b = y; if (y > d) d = y; } return [a, b, c, d]; };
/** What is left of convex outlines around a rectangle, again as convex outlines. */
function around(list, [x0, y0, x1, y1]) {
  return list.flatMap((p) => {
    const [a, b, c, d] = span(p); if (c <= x0 || a >= x1 || d <= y0 || b >= y1) return [p];
    const mid = cut(cut(p, -1, 0, -(x0 - 0.02)), 1, 0, x1 + 0.02); // overlaps its neighbours a little, so that no two parts share an edge
    return [cut(p, 1, 0, x0), cut(p, -1, 0, -x1), cut(mid, 0, 1, y0), cut(mid, 0, -1, -y1)].filter((q) => q.length > 2);
  });
}

/** Cells of a pattern over W x H, in print millimetres: { p: convex outline, up: extra height 0..1, tilt: [bottom, top] or none }. */
function cells(pat, W, H, { k, line, groove, brick, seed }) {
  const out = [], rnd = random(seed), J = Math.max(10 * k, groove), add = (x0, y0, x1, y1, more) => out.push({ p: box(x0, y0, x1, y1), ...more });
  let grow = 1; const guard = (n) => { if (n > MOST * 1.5) throw new Error('Too many bricks for one file. Choose a smaller wall or another pattern.'); };
  if (pat.kind === 'brick' || pat.kind === 'block') {
    const [L, B] = pat.kind === 'block' ? [440, 215] : BRICKS[brick].slice(1);
    grow = Math.max(1, (line + groove) / ((B + 10) * k)); const row = (B + 10) * k * grow, len = (L + 10) * k * grow, head = len / 2; guard(W * H / row / len);
    for (let r = 0, y = 0; y < H; r++, y += row) {
      const odd = r % 2, seq = pat.bond === 'flemish' ? [len, head] : pat.bond === 'english' && odd ? [head] : [len];
      let x = -(odd ? pat.bond === 'english' ? head / 2 : pat.bond === 'flemish' ? 0.75 * len : len / 2 : 0);
      for (let i = 0; x < W; i++) { const l = seq[i % seq.length]; add(x, y, x + l - J, y + row - J); x += l; }
    }
  } else if (pat.kind === 'cut') {
    const least = (line + groove) / k; guard(W * H / (350 * 220 * k * k));
    for (let y = 0; y < H;) { let h = Math.max(least, 150 + 150 * rnd()) * k; if (H - y - h < Math.max(least, 120) * k) h = H - y + J; for (let x = -300 * rnd() * k; x < W;) { const l = Math.max(least * 1.5, 250 + 400 * rnd()) * k; add(x, y, x + l - J, y + h - J, { up: rnd() < 0.3 ? 1 : 0 }); x += l; } y += h; }
  } else if (pat.kind === 'rubble') {
    grow = Math.max(1, 2.2 * (line + groove) / (190 * k)); const cw = 300 * k * grow, ch = 190 * k * grow, nx = Math.ceil(W / cw) + 4, ny = Math.ceil(H / ch) + 4, at = []; guard(nx * ny);
    for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) at.push([(i - 2 + (j % 2) / 2 + 0.15 + 0.7 * rnd()) * cw, (j - 2 + 0.15 + 0.7 * rnd()) * ch]);
    for (let j = 1; j < ny - 1; j++) for (let i = 1; i < nx - 1; i++) {
      const c = at[j * nx + i]; let p = box(c[0] - 2 * cw, c[1] - 2 * ch, c[0] + 2 * cw, c[1] + 2 * ch);
      for (let b = Math.max(0, j - 2); b <= Math.min(ny - 1, j + 2); b++) for (let a = Math.max(0, i - 3); a <= Math.min(nx - 1, i + 3); a++) { const d = at[b * nx + a]; if (d === c) continue; const u = d[0] - c[0], v = d[1] - c[1], l = Math.hypot(u, v); p = cut(p, u / l, v / l, (u * (c[0] + d[0]) + v * (c[1] + d[1])) / 2 / l - J / 2); if (p.length < 3) break; }
      if (p.length > 2) out.push({ p, up: Math.floor(rnd() * 3) / 2 });
    }
  } else if (pat.kind === 'boards') {
    grow = Math.max(1, 2 * (line + groove) / (150 * k)); const row = 150 * k * grow; for (let y = 0; y < H; y += row) add(0, y, W, y + row + 0.02, { tilt: [1, 0.15] });
  } else if (pat.kind === 'planks') {
    grow = Math.max(1, (line + groove) / (150 * k)); const w = 150 * k * grow; for (let x = 0; x < W; x += w) add(x, 0, x + w - J, H);
  } else {
    grow = Math.max(1, 1.5 * (line + groove) / (pat.row * k), (line + groove) / (pat.w * k)); const row = pat.row * k * grow, w = pat.w * k * grow, gap = Math.min(J, w * 0.3), t = (w - gap) / 2; guard(W * H / row / w);
    for (let r = 0, y = 0; y < H; r++, y += row) for (let x = r % 2 ? -w / 2 : 0; x < W; x += w) {
      const y1 = y + row + 0.02, deep = Math.min(t * 0.8, row * 0.45); // round tiles: the lower edge is an arc
      const p = pat.round ? [...Array.from({ length: 7 }, (_, i) => { const a = Math.PI * (1 + i / 6); return [x + t + t * Math.cos(a), y + deep + deep * Math.sin(a)]; }), [x + w - gap, y1], [x, y1]] : box(x, y, x + w - gap, y1);
      out.push({ p, tilt: [1, 0.15], y0: y, y1 });
    }
  }
  return { list: out, grow };
}

/** One wall or roof sheet, in print millimetres: outline and openings of the plate, and the raised parts on it. */
export function wall({ pattern = 'running', brick = 'uk', scale, length = 8, height = 3, gable = 0, storeys = 1, windows = 0, winW = 1, winH = 1.3, sill = 0.9, doors = 0, doorW = 1, doorH = 2.1, base = 1.2, relief = 0.4, line = 0.45, size = 165, copies = 1, seed = 7 }) {
  const no = (t) => { throw new Error(t); }, pat = PATTERNS[pattern], k = 1 / scale * 1000; // metres to print millimetres
  if (!(scale >= LIMITS[0] && scale <= LIMITS[1])) no(`Choose a scale from 1:${LIMITS[0]} to 1:${LIMITS[1]}.`);
  if (!(length >= 0.3 && length <= 100 && height >= 0.3 && height <= 60)) no('Choose a length and a height from 0.3 m.');
  if (!(gable >= 0 && gable <= 65)) no('Choose a gable from 0 to 65 degrees.');
  if (pat.roof) gable = windows = doors = 0;
  const W = length * k, E = height * k, peak = W / 2 * Math.tan(gable * Math.PI / 180), H = E + peak, gap = 3;
  if (W > size + 1e-6 || H > size + 1e-6) no(`This wall would be ${W.toFixed(0)} x ${H.toFixed(0)} mm. The bed takes ${size} mm, that is ${+(size / k).toFixed(1)} m at this scale. Make it in parts or choose a smaller scale.`);
  const fits = Math.floor((size + gap) / (H + gap)); copies = Math.min(Math.max(1, Math.round(copies) || 1), fits);
  const groove = 0.6 * line, open = [], trim = [], least = 2 * line, floor = E / Math.max(1, Math.round(storeys) || 1);
  const row = (n, d, up) => { // n windows and d doors with even spaces, doors in the middle
    const list = Array(n).fill(0); list.splice(Math.floor(n / 2), 0, ...Array(d).fill(1)); if (!list.length) return;
    const free = W - k * (n * winW + d * doorW), room = free / (list.length + 1); if (room < Math.max(least, 0.1 * k)) no('The windows and doors do not fit beside each other. Take fewer or narrower ones.');
    let x = room; for (const door of list) {
      const w = k * (door ? doorW : winW), y0 = up * floor + (door ? 0 : sill * k), y1 = y0 + k * (door ? doorH : winH), roofline = Math.min(E, floor * (up + 1));
      if (!(w > least && y1 - y0 > least)) no('A window or door is too small for this scale.');
      if (y1 > roofline - Math.max(least, 0.05 * k)) no(`A ${door ? 'door' : 'window'} is too tall for its storey. Change its height or the wall.`);
      if (!door && y0 - up * floor < least && up === 0) no('Windows need a sill height above the ground. Take a door instead.');
      open.push([x, y0, x + w, y1, door]); x += w + room;
      const m = Math.max(0.1 * k, line), side = Math.min(0.12 * k, room * 0.4), th = Math.min(Math.max(0.15 * k, 1.5 * line), E - y1);
      trim.push([open.at(-1)[0] - side, y1, open.at(-1)[2] + side, y1 + th]); if (!door) trim.push([open.at(-1)[0] - side / 2, y0 - m, open.at(-1)[2] + side / 2, y0]);
    }
  };
  for (let f = 0; f < Math.max(1, Math.round(storeys) || 1); f++) row(Math.max(0, Math.round(windows) || 0), f ? 0 : Math.max(0, Math.round(doors) || 0), f);
  const outline = gable ? [[0, 0], [W, 0], [W, E], [W / 2, H], [0, E]] : box(0, 0, W, H), t = Math.tan(gable * Math.PI / 180), n = Math.hypot(1, t);
  const inside = (p) => { let q = cut(cut(cut(cut(p, -1, 0, 0), 1, 0, W), 0, -1, 0), 0, 1, H); if (gable) q = cut(cut(q, -t / n, 1 / n, E / n), t / n, 1 / n, (E + t * W) / n); return q; };
  const parts = [], tall = (c, y) => { if (!c.tilt) return relief + (c.up || 0) * Math.min(0.2, relief / 2); const [a, b] = c.span, f = Math.min(1, Math.max(0, (y - a) / (b - a))); return relief * (c.tilt[0] + f * (c.tilt[1] - c.tilt[0])); };
  const { list, grow } = cells(pat, W, H, { k: k / 1000, line, groove, brick, seed });
  const holes = [...open, ...trim.map(([a, b, c, d]) => [a - groove, b - groove, c + groove, d + groove])];
  for (const c of list) {
    const s = span(c.p); c.span = [s[1], s[3]]; let q = [inside(c.p)].filter((p) => p.length > 2); for (const h of holes) if (q.length) q = around(q, h);
    for (const [i, r] of q.entries()) { const p = apart(tidy(r), i), [a, b, e, d] = span(p); if (p.length < 3) continue; if (e - a < 0.7 * line || d - b < 0.5 * line) continue; parts.push({ p, z: p.map(([, y]) => base + tall(c, y)) }); }
  }
  for (const r of trim) for (const p of open.reduce((q, o) => around(q, o), [inside(box(...r))]).map(tidy)) if (p.length > 2) parts.push({ p, z: p.map(() => base + relief + Math.min(0.2, relief / 2)), trim: true });
  if (parts.length * copies > MOST) no('Too many bricks for one file. Choose a smaller wall, fewer copies or another pattern.');
  return { W, H, size, scale, base, relief, outline, open, parts, copies, fits, gap, grow, roof: !!pat.roof, name: `${pat.name} 1:${scale}` };
}

const flat = (p) => p.flatMap(([x, y]) => [x, -y]);
/** The same as a bed for stl.js: the plate goes through its cutter, the raised parts are ready triangles. */
export function wallBed(w) {
  const items = [], extra = [], H = w.size, sink = Math.min(0.2, w.base / 2), z0 = w.base - sink;
  for (let c = 0; c < w.copies; c++) {
    const up = c * (w.H + w.gap), doors = w.open.filter((o) => o[4]).sort((a, b) => a[0] - b[0]), wins = w.open.filter((o) => !o[4]);
    // Doors reach the ground, so they are notches in the outline and not holes.
    const ring = [[0, 0], ...doors.flatMap(([x0, , x1, y1]) => [[x0, 0], [x0, y1], [x1, y1], [x1, 0]]), ...w.outline.slice(1)];
    items.push({ x: 0, y: H - up, f: { kind: 'wall', z: w.base, rings: [flat(ring), ...wins.map((o) => flat(box(o[0], o[1], o[2], o[3])))] } });
    for (const { p, z } of w.parts) {
      const T = p.map(([x, y], i) => [x, y + up, z[i]]), B = p.map(([x, y]) => [x, y + up, z0]), n = p.length;
      for (let i = 1; i < n - 1; i++) extra.push([T[0], T[i], T[i + 1]], [B[0], B[i + 1], B[i]]);
      for (let i = 0; i < n; i++) { const j = (i + 1) % n; extra.push([B[i], B[j], T[j]], [B[i], T[j], T[i]]); }
    }
  }
  return { W: w.size, H, items, extra, name: w.name };
}
/** Draws the bed on a canvas. */
export function paint(canvas, w) {
  const px = canvas.width, m = px * 0.02, s = (px - 2 * m) / w.size, g = canvas.getContext('2d'); canvas.height = px; g.fillStyle = '#fff'; g.fillRect(0, 0, px, px); g.strokeStyle = '#d3d8e0'; g.lineWidth = 2; g.strokeRect(m / 2, m / 2, px - m, px - m);
  for (let c = 0; c < w.copies; c++) {
    const up = c * (w.H + w.gap), X = (x) => m + x * s, Y = (y) => px - m - (y + up) * s, path = (p) => { p.forEach(([x, y], i) => (i ? g.lineTo(X(x), Y(y)) : g.moveTo(X(x), Y(y)))); g.closePath(); };
    g.fillStyle = '#3b2420'; g.beginPath(); path(w.outline); g.fill();
    for (const { p, z, trim } of w.parts) { const lo = Math.min(...z), hi = Math.max(...z); if (hi - lo > 0.01) { const [, a, , b] = span(p), d = g.createLinearGradient(0, Y(a), 0, Y(b)); d.addColorStop(0, '#d8492f'); d.addColorStop(1, '#8a2a1b'); g.fillStyle = d; } else g.fillStyle = trim ? '#e9d9c6' : hi > w.base + w.relief + 0.01 ? '#d4563c' : '#c03a24'; g.beginPath(); path(p); g.fill(); }
    g.fillStyle = '#fff'; for (const [x0, y0, x1, y1] of w.open) { g.beginPath(); path(box(x0, y0, x1, y1)); g.fill(); }
  }
}
