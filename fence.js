// Fences and railings for scale models, flat panels for a 3D printer. Styles are in real millimetres. No network, no storage.
export const STYLES = {
  picket: { name: 'Garden fence', height: 1000, post: 90, bay: 2000, rail: 80, rails: [240, 760], bar: 80, gap: 60, from: 60, to: 1000, point: 60 },
  bars: { name: 'Railing with bars', height: 1000, post: 50, bay: 1500, rail: 40, rails: [110, 980], bar: 15, gap: 110, from: 110, to: 980, point: 0 },
  iron: { name: 'Iron fence with points', height: 1500, post: 60, bay: 2000, rail: 40, rails: [170, 1270], bar: 20, gap: 110, from: 80, to: 1500, point: 90 },
  rails: { name: 'Post and rail', height: 1200, post: 120, bay: 2400, rail: 100, rails: [350, 700, 1050], bar: 0, gap: 0, from: 0, to: 0, point: 0 },
};
export const LIMITS = [10, 160];
/** One panel as rings (outer line, then holes), y downwards, ground at 0. */
function panel(s, { k, line, bays, bay, post, slope, peg }) {
  const t = Math.tan(slope * Math.PI / 180), w = (v) => Math.max(v * k, line), h = s.scaleY * k, up = [], railH = w(s.rail) / Math.cos(slope * Math.PI / 180);
  const top = s.height * h, rails = s.rails.map((c) => [c * h - railH / 2, c * h + railH / 2]); // handrail ends level with the posts
  if (s.point === 0 && s.bar) { rails[rails.length - 1] = [top - railH, top]; }
  for (let i = 1; i < rails.length; i++) if (rails[i][0] - rails[i - 1][1] < line) throw new Error('Too low for this scale. Choose a larger height.');
  if (rails[0][0] < 0.2) rails[0] = [0.2, 0.2 + railH];
  for (let i = 0; i <= bays; i++) {
    up.push({ x0: i * bay, x1: i * bay + post, top, bot: -peg, point: 0 });
    if (i === bays || !s.bar) continue;
    const clear = bay - post, b = w(s.bar), g = Math.max(s.gap * k, line * 1.2), n = Math.max(0, Math.round((clear - g) / (b + g))), gap = (clear - n * b) / (n + 1);
    for (let j = 0; j < n; j++) { const x = i * bay + post + gap + j * (b + gap); up.push({ x0: x, x1: x + b, top: s.point ? s.to * h : rails.at(-1)[1], bot: s.point ? Math.min(s.from * h, rails[0][0]) : rails[0][0], point: Math.min(s.point * h, b) }); }
  }
  const T = rails.at(-1)[1], B = rails[0][0], e = 1e-6, a = [], put = (r, x, y) => r.push(x, -(y + t * x));
  for (const [i, u] of up.entries()) { // along the top
    if (u.top > T + e) { if (i) put(a, u.x0, T); if (u.point) { put(a, u.x0, u.top - u.point); put(a, (u.x0 + u.x1) / 2, u.top); put(a, u.x1, u.top - u.point); } else { put(a, u.x0, u.top); put(a, u.x1, u.top); } if (i < up.length - 1) put(a, u.x1, T); }
    else if (i === 0) put(a, u.x0, T); else if (i === up.length - 1) put(a, u.x1, T);
  }
  for (const [i, u] of [...up.entries()].reverse()) if (u.bot < B - e) { if (i < up.length - 1) put(a, u.x1, B); put(a, u.x1, u.bot); put(a, u.x0, u.bot); if (i) put(a, u.x0, B); }
  const holes = [];
  for (let i = 1; i < up.length; i++) for (let j = 1; j < rails.length; j++) { const r = [], x0 = up[i - 1].x1, x1 = up[i].x0; put(r, x0, rails[j - 1][1]); put(r, x1, rails[j - 1][1]); put(r, x1, rails[j][0]); put(r, x0, rails[j][0]); holes.push(r); }
  return [a, ...holes];
}
/** Panels for a fence of `length` metres on a square bed. All results in millimetres. line = thinnest part. */
export function fence({ style = 'picket', scale, length = 10, height, slope = 0, thick = 1.2, peg = 3, line = 0.45, size = 165, gap = 3 }) {
  if (!(scale >= LIMITS[0] && scale <= LIMITS[1])) throw new Error(`Choose a scale from 1:${LIMITS[0]} to 1:${LIMITS[1]}.`);
  if (!(slope >= 0 && slope <= 45)) throw new Error('Choose a slope from 0 to 45 degrees.');
  const base = STYLES[style], real = height || base.height; if (!(real >= 400 && real <= 4000)) throw new Error('Choose a height from 0.4 to 4 m.');
  if (!(length >= 0.5 && length <= 500)) throw new Error('Choose a length from 0.5 to 500 m.');
  const s = { ...base, scaleY: real / base.height }, k = 1 / scale, post = Math.max(base.post * k, line * 1.3), L = length * 1000 * k, usual = Math.max(1, Math.round(length * 1000 / base.bay)), t = Math.tan(slope * Math.PI / 180);
  const tall = real * k + peg, step = tall + gap / Math.cos(slope * Math.PI / 180);
  for (let n = usual; n <= 3 * usual; n++) for (let p = 1; p <= n; p++) { // shorter bays only if the usual ones do not fit
    const bay = (L - p * post) / n, most = Math.ceil(n / p), W = most * bay + post; if (bay < post + line) break;
    if (W > size || W * t + step * (p - 1) + tall > size) continue;
    const items = [], drop = W * t + real * k; let y = drop;
    for (let i = 0; i < p; i++) { const bays = Math.floor(n / p) + (i < n % p ? 1 : 0), rings = panel(s, { k, line, bays, bay, post, slope, peg }); const xs = rings[0].filter((_, j) => !(j % 2)), ys = rings[0].filter((_, j) => j % 2);
      items.push({ f: { id: style, kind: 'person', z: thick, rings, x0: Math.min(...xs), x1: Math.max(...xs), y0: Math.min(...ys), y1: Math.max(...ys) }, x: 0, y }); y += step; }
    return { W: size, H: size, scale, thick, items, panels: p, bays: n, mm: L, name: `${base.name} 1:${scale}` };
  }
  throw new Error('This does not fit on the bed. Choose a shorter length, a larger bed or a smaller model scale.');
}
