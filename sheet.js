// Lays out people on a sheet of paper at a model scale. All sizes in millimetres on paper. No network, no storage.
export const PAPERS = { a4: ['A4', 210, 297], a4l: ['A4 landscape', 297, 210], a3: ['A3', 297, 420], a3l: ['A3 landscape', 420, 297], letter: ['Letter', 215.9, 279.4], letterl: ['Letter landscape', 279.4, 215.9] };
const RARE = /^(Hands up|Creeping|Bowing|Kneeling, head bowed)$/;
export const GROUPS = {
  mix: ['Mixed', (c) => !RARE.test(c.pose)], up: ['Standing and walking', (c) => !RARE.test(c.pose) && !/^(Sitting|Kneeling|Running|Cheering)/.test(c.pose)],
  sit: ['Sitting', (c) => /^Sitting/.test(c.pose)], man: ['Men', (c) => c.who === 'man' && !RARE.test(c.pose)], woman: ['Women', (c) => c.who === 'woman' && !RARE.test(c.pose)], all: ['All 46 figures', () => true],
};
const TAB = 100, r3 = (v) => +v.toFixed(3);
const area = (r) => { let s = 0; for (let i = 0, j = r.length - 2; i < r.length; j = i, i += 2) s += r[j] * r[i + 1] - r[i] * r[j + 1]; return Math.abs(s / 2); };
/** One figure in paper millimetres, floor at 0. Holes too small to print or cut are left out. */
export function figure(c, scale, tab) {
  const rings = (tab ? c.t : c.a).map((r) => r.map((v, i) => (i % 2 && tab && v === TAB ? tab : v / scale))).filter((r, i) => !i || area(r) > 0.5);
  const xs = rings[0].filter((_, i) => i % 2 === 0), ys = rings[0].filter((_, i) => i % 2);
  return { id: c.id, rings, x0: Math.min(...xs), x1: Math.max(...xs), y0: Math.min(...ys), y1: Math.max(...ys) };
}
/** Fills one sheet row by row. `start` turns the list, for a sheet with other people. */
export function layout(cutouts, { scale, paper = 'a4', group = 'mix', tab = 5, start = 0, margin = 10, gap = 3, foot = 9 }) {
  if (!(scale >= 5 && scale <= 500)) throw new Error('Choose a scale from 1:5 to 1:500.');
  const [, W, H] = PAPERS[paper], pool = cutouts.filter(GROUPS[group][1]); // man, woman, man, woman
  const men = pool.filter((c) => c.who === 'man'), women = pool.filter((c) => c.who === 'woman'), list = [];
  for (let i = 0; i < Math.max(men.length, women.length); i++) list.push(...[men[i], women[(i + 3) % (women.length || 1)]].filter(Boolean));
  const figs = list.map((c) => figure(c, scale, tab)), items = []; let y = margin, i = start;
  for (;;) {
    const row = []; let x = margin, up = 0, down = 0;
    for (;; i++) {
      const f = figs[i % figs.length], w = f.x1 - f.x0; if (x + w > W - margin) break;
      const u = Math.max(up, -f.y0), d = Math.max(down, f.y1); if (y + u + d > H - margin - foot) break;
      row.push({ f, x: x - f.x0 }); up = u; down = d; x += w + gap;
    }
    if (!row.length) break;
    const spare = W - margin - (x - gap), step = row.length > 1 ? Math.min(spare / (row.length - 1), 8) : 0; // spread the row a little
    row.forEach((q, n) => items.push({ ...q, x: q.x + n * step, y: y + up })); y += up + down + gap;
  }
  return { W, H, scale, items, next: i % figs.length, margin };
}
const note = (s) => `1:${s.scale}. A man of 1.80 m is ${+(1800 / s.scale).toFixed(1)} mm high. Print at 100 %: this line must be 50 mm long.`;
const path = (it, m, l, z, sep) => it.f.rings.map((r) => { let o = ''; for (let i = 0; i < r.length; i += 2) o += sep(i ? l : m, r3(it.x + r[i]), r3(it.y + r[i + 1])); return o + z; }).join('');
const svgPath = (it) => path(it, 'M', 'L', 'Z', (c, x, y) => `${c}${x} ${y}`);
/** style: fill = black people for printing, cut = red hairlines for a laser cutter */
export function toSvg(s, style = 'fill') {
  const cut = style === 'cut', y = r3(s.H - s.margin - 1);
  const look = cut ? 'fill="none" stroke="#ff0000" stroke-width="0.1"' : 'fill="#000" fill-rule="evenodd"';
  const extra = cut ? '' : `<path d="M${s.margin} ${y - 5}h50m-50 -1v2m50 -2v2" fill="none" stroke="#000" stroke-width="0.2"/><text x="${s.margin}" y="${y}" font-family="Arial, sans-serif" font-size="3">${note(s)}</text>`;
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${s.W}mm" height="${s.H}mm" viewBox="0 0 ${s.W} ${s.H}"><g ${look}>${s.items.map((it) => `<path d="${svgPath(it)}"/>`).join('')}</g>${extra}</svg>`;
}
export function toPdf(s, style = 'fill') {
  const cut = style === 'cut', k = 72 / 25.4, y = r3(s.H - s.margin - 1), m = s.margin;
  let c = `${k.toFixed(6)} 0 0 ${(-k).toFixed(6)} 0 ${(s.H * k).toFixed(4)} cm\n${cut ? '1 0 0 RG 0.1 w' : '0 g'}\n`;
  for (const it of s.items) c += path(it, 'm', 'l', 'h\n', (op, x, v) => `${x} ${v} ${op}\n`) + (cut ? 'S\n' : 'f*\n');
  if (!cut) c += `0.2 w ${m} ${y - 5} m ${m + 50} ${y - 5} l ${m} ${y - 6} m ${m} ${y - 4} l ${m + 50} ${y - 6} m ${m + 50} ${y - 4} l S\nBT /F1 3 Tf 1 0 0 -1 ${m} ${y} Tm (${note(s)}) Tj ET\n`;
  const objs = ['<< /Type /Catalog /Pages 2 0 R /ViewerPreferences << /PrintScaling /None >> >>', '<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
    `<< /Type /Page /Parent 2 0 R /MediaBox [0 0 ${(s.W * k).toFixed(4)} ${(s.H * k).toFixed(4)}] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>`,
    `<< /Length ${c.length} >>\nstream\n${c}\nendstream`, '<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>'];
  let out = '%PDF-1.4\n'; const at = [];
  objs.forEach((o, n) => { at.push(out.length); out += `${n + 1} 0 obj\n${o}\nendobj\n`; });
  const x = out.length; out += `xref\n0 6\n0000000000 65535 f \n${at.map((a) => String(a).padStart(10, '0') + ' 00000 n \n').join('')}trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n${x}\n%%EOF\n`;
  return Uint8Array.from(out, (ch) => ch.charCodeAt(0));
}
