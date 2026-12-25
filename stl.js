// Flat people with slotted stands for a 3D printer, lying on the bed, no supports. All sizes in millimetres. No network, no storage.
import earcut from './earcut.js'; import { figure, GROUPS } from './sheet.js';
export const STAND = { height: 3, wall: 3, depth: 9, play: 0.2 }; // height is also the depth of the tab
export const LIMITS = [8, 120];
/** Places figures and one stand for each on a square bed. thick = thickness of a figure. */
export function bed(printouts, { scale, count = 10, group = 'mix', thick = 1.6, size = 180, start = 0, gap = 3 }) {
  if (!(scale >= LIMITS[0] && scale <= LIMITS[1])) throw new Error(`For 3D printing choose a scale from 1:${LIMITS[0]} to 1:${LIMITS[1]}.`);
  const pool = printouts.filter(GROUPS[group][1]), men = pool.filter((c) => c.who === 'man'), women = pool.filter((c) => c.who === 'woman'), list = [];
  for (let i = 0; i < Math.max(men.length, women.length); i++) list.push(...[men[i], women[(i + 3) % (women.length || 1)]].filter(Boolean));
  const key = scale <= 60 ? 'a' : 'b';
  for (let n = count; n > 0; n--) {
    const figs = Array.from({ length: n }, (_, i) => { const c = list[(start + i) % list.length], f = figure({ id: c.id, t: c[key] }, scale, STAND.height); return { ...f, z: thick, kind: 'person' }; });
    for (const f of figs) { const xs = []; f.rings[0].forEach((v, i, r) => { if (i % 2 && v === STAND.height) xs.push(r[i - 1]); }); f.tab = Math.max(...xs) - Math.min(...xs); }
    const slot = Math.max(...figs.map((f) => f.tab)) + 0.4, w = slot + 2 * STAND.wall, d = STAND.depth + thick, s = (thick + STAND.play) / 2;
    const stand = { id: 'stand', kind: 'stand', z: STAND.height, x0: -w / 2, x1: w / 2, y0: -d / 2, y1: d / 2, rings: [[-w / 2, -d / 2, w / 2, -d / 2, w / 2, d / 2, -w / 2, d / 2], [-slot / 2, -s, slot / 2, -s, slot / 2, s, -slot / 2, s]] };
    const all = [...figs].sort((a, b) => (b.y1 - b.y0) - (a.y1 - a.y0)).concat(Array(n).fill(stand)), items = []; let x = 0, y = 0, row = 0, ok = true;
    for (const f of all) {
      const fw = f.x1 - f.x0, fh = f.y1 - f.y0; if (fw > size || fh > size) { ok = false; break; }
      if (x + fw > size) { x = 0; y += row + gap; row = 0; } if (y + fh > size) { ok = false; break; }
      items.push({ f, x: x - f.x0, y: y - f.y0 }); x += fw + gap; row = Math.max(row, fh);
    }
    if (ok) return { W: size, H: size, scale, thick, items, people: n, next: (start + n) % list.length, slot };
  }
  return { W: size, H: size, scale, thick, items: [], people: 0, next: start, slot: 0 };
}
const signed = (r) => { let s = 0; for (let i = 0, j = r.length - 2; i < r.length; j = i, i += 2) s += r[j] * r[i + 1] - r[i] * r[j + 1]; return s / 2; };
const turn = (r) => { const o = []; for (let i = r.length - 2; i >= 0; i -= 2) o.push(r[i], r[i + 1]); return o; };
/** Triangles of one part: [x, y, z] x 3 each. Seen from above, y is turned so that nobody is mirrored. */
function solid(it, H) {
  const rings = it.f.rings.map((r, i) => { const q = r.map((v, k) => (k % 2 ? H - (it.y + v) : it.x + v)); return (signed(q) > 0) === (i === 0) ? q : turn(q); });
  const flat = rings.flat(), holes = []; rings.slice(0, -1).reduce((n, r) => (holes.push(n + r.length / 2), n + r.length / 2), 0);
  // The cutter skips points that lie exactly in line, which would leave cracks. So it gets points moved by about a thousandth
  // of a millimetre, and the result counts only if every edge has its partner. Otherwise it tries again with other moves.
  const ends = []; { let at = 0; for (const r of rings) { const n = r.length / 2; for (let i = 0; i < n; i++) ends[at + i] = at + (i + 1) % n; at += n; } }
  const closed = (t) => { const e = new Set(); for (let i = 0; i < t.length; i += 3) for (let k = 0; k < 3; k++) { const q = t[i + k] + '>' + t[i + (k + 1) % 3]; if (e.has(q)) return false; e.add(q); } let open = 0; for (const q of e) { const [a, c] = q.split('>'); if (!e.has(c + '>' + a)) { if (ends[a] !== +c) return false; open++; } } return open === ends.length; };
  let near, t;
  for (let go = 0; ; go++) {
    if (go === 60) throw new Error('This file could not be closed. Please change a setting a little.');
    near = flat.map((v, i) => v + ((Math.sin((i + 1) * 12.9898 + go * 78.233) * 43758.5453) % 1) * 0.0005 * (1 + go % 4)); t = earcut(near, holes);
    for (let i = 0; i < t.length; i += 3) if (signed([t[i], t[i + 1], t[i + 2]].flatMap((k) => [near[2 * k], near[2 * k + 1]])) < 0) [t[i + 1], t[i + 2]] = [t[i + 2], t[i + 1]];
    if (closed(t)) break;
  }
  const P = (i, z) => [flat[2 * i], flat[2 * i + 1], z], out = [], h = it.f.z;
  for (let i = 0; i < t.length; i += 3) {
const [a, b, c] = [t[i], t[i + 1], t[i + 2]];
    out.push([P(a, h), P(b, h), P(c, h)], [P(a, 0), P(c, 0), P(b, 0)]);
  }
  let at = 0; for (const r of rings) { const n = r.length / 2; for (let i = 0; i < n; i++) { const a = at + i, b = at + (i + 1) % n; out.push([P(a, 0), P(b, 0), P(b, h)], [P(a, 0), P(b, h), P(a, h)]); } at += n; }
  return out;
}
/** Binary STL of the whole bed. */
export function toStl(b) {
  const tri = b.items.flatMap((it) => solid(it, b.H)).concat(b.extra || []), buf = new ArrayBuffer(84 + 50 * tri.length), v = new DataView(buf);
  [...`${b.name || `Flat scale people 1:${b.scale}`}, millimetres`].forEach((c, i) => v.setUint8(i, c.charCodeAt(0))); v.setUint32(80, tri.length, true);
  tri.forEach(([a, c, d], i) => {
    const u = [0, 1, 2].map((k) => c[k] - a[k]), w = [0, 1, 2].map((k) => d[k] - a[k]), n = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]], l = Math.hypot(...n) || 1;
    [...n.map((q) => q / l), ...a, ...c, ...d].forEach((q, k) => v.setFloat32(84 + 50 * i + 4 * k, q, true));
  });
  return new Uint8Array(buf);
}
/** Picture of the bed for the page. */
export function bedSvg(b) {
  const p = (it) => it.f.rings.map((r) => { let o = ''; for (let i = 0; i < r.length; i += 2) o += `${i ? 'L' : 'M'}${+(it.x + r[i]).toFixed(2)} ${+(it.y + r[i + 1]).toFixed(2)}`; return o + 'Z'; }).join('');
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="-6 -6 ${b.W + 12} ${b.H + 12}"><rect x="-4" y="-4" width="${b.W + 8}" height="${b.H + 8}" fill="none" stroke="#d3d8e0"/><g fill-rule="evenodd">${b.items.map((it) => `<path fill="${it.f.kind === 'stand' ? '#c8321f' : '#14181f'}" d="${p(it)}"/>`).join('')}</g></svg>`;
}
