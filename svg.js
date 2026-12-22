// Turns one shape into a finished file. No network, no storage.
export const isColor = (c) => /^#[0-9a-f]{6}$/i.test(c);
export function toSvg(s, color, height = s.h) {
  if (!isColor(color)) throw new Error('Bad colour');
  const w = Math.max(1, Math.round((s.w / s.h) * height));
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${Math.round(height)}" viewBox="0 0 ${s.w} ${s.h}"><path fill="${color}" fill-rule="evenodd" d="${s.d}"/></svg>`;
}
export const filter = (shapes, who, words) => {
  const parts = words.toLowerCase().split(/\s+/).filter(Boolean);
  return shapes.filter((s) => (who === 'all' || s.who === who) && parts.every((p) => `${s.who} ${s.pose}`.toLowerCase().split(/[^a-z]+/).some((t) => t.startsWith(p))));
};
