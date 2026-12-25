// Hands a file made in the browser to Prusa's slicers, as described at
// https://slicer.printables.com/developers/import (kept there for 30 minutes).
export const IMPORT = 'https://slicer.printables.com/import';

export async function handOver(bytes, name, { sourceName, sourceUrl, send = fetch } = {}) {
  const form = new FormData();
  form.append('file', new Blob([bytes], { type: 'model/stl' }), name);
  form.append('file_name', name);
  if (sourceName) form.append('file_source_name', sourceName);
  if (sourceUrl) form.append('file_source_url', sourceUrl);
  const r = await send(IMPORT, { method: 'POST', headers: { Accept: 'application/json' }, body: form });
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(j.error || `error ${r.status}`);
  // Only follow the two kinds of address the guide promises.
  if (!/^https:\/\/www\.printables\.com\/slice\?/.test(j.easyprint_url) || !/^prusaslicer:\/\/open\?/.test(j.prusaslicer_url)) throw new Error('unexpected answer');
  return j;
}

// make() returns { bytes, name } or throws; say(text) shows a line to the visitor.
export function slicerButtons({ easy, desk, make, say, sourceName }) {
  const run = (open) => async () => {
    let tab = null;
    if (open === 'easy') tab = window.open('', '_blank'); // now, or the browser blocks it later
    easy.disabled = desk.disabled = true;
    try {
      say('Sending the file to Prusa…');
      const { bytes, name } = make();
      const j = await handOver(bytes, name, { sourceName, sourceUrl: location.origin + location.pathname });
      if (open === 'easy') { if (tab) { tab.opener = null; tab.location = j.easyprint_url; } else location.href = j.easyprint_url; say('Opened in EasyPrint. It may ask you to sign in and to choose your printer.'); }
      else { location.href = j.prusaslicer_url; say('PrusaSlicer should open now. If nothing happens, it is not installed here: use Save STL.'); }
    } catch (e) { if (tab) tab.close(); say(`That did not work (${e.message}). Save STL works without it.`); }
    easy.disabled = desk.disabled = false;
  };
  easy.onclick = run('easy'); desk.onclick = run('desk');
}
