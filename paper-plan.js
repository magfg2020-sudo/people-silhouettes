// The floor plan as painted squares of one metre.
import { inside } from './paper-house.js'; import { tidy } from './paper-roof.js';
export const COLS = 16, ROWS = 12;
export const cellsOf = (plan) => { const s = new Set(), x0 = Math.floor((COLS - Math.max(...plan.map((p) => p[0]))) / 2), y0 = Math.floor((ROWS - Math.max(...plan.map((p) => p[1]))) / 2); for (let y = 0; y < ROWS; y++) for (let x = 0; x < COLS; x++) if (inside([x - x0 + 0.5, y - y0 + 0.5], plan)) s.add(x + y * COLS); return s; };
/** -> { plan } counter-clockwise from the lower left, or { problem } */
export function outline(cells) {
  if (!cells.size) return { problem: 'Paint some squares for the floor of the house.' };
  const has = (x, y) => x >= 0 && y >= 0 && x < COLS && y < ROWS && cells.has(x + y * COLS), next = new Map(); let twice = false;
  const add = (a, b) => { const k = a.join(); if (next.has(k)) twice = true; next.set(k, b); };
  for (const c of cells) { const x = c % COLS, y = Math.floor(c / COLS); if (!has(x, y - 1)) add([x, y], [x + 1, y]); if (!has(x + 1, y)) add([x + 1, y], [x + 1, y + 1]); if (!has(x, y + 1)) add([x + 1, y + 1], [x, y + 1]); if (!has(x - 1, y)) add([x, y + 1], [x, y]); }
  if (twice) return { problem: 'Two parts touch only at a corner. Join them or take one square away.' };
  const start = [...next.keys()][0].split(',').map(Number), loop = []; let p = start; do { loop.push(p); p = next.get(p.join()); } while (p[0] !== start[0] || p[1] !== start[1]);
  if (loop.length < next.size) return { problem: 'The house must be one piece without a courtyard inside.' };
  const q = tidy(loop), x0 = Math.min(...q.map((a) => a[0])), y0 = Math.min(...q.map((a) => a[1])); return { plan: q.map((a) => [a[0] - x0, a[1] - y0]), x0, y0 };
}
