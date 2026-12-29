// Draws the printed sheets and folds them into the house. WebGL, no library. The pictures on the paper are the printed ones.
import earcut from './earcut.js'; import { prepare, pose, put } from './paper-fold.js';
const VS = 'attribute vec3 p;attribute vec2 u;attribute vec3 n;uniform mat4 m;varying vec2 v;varying vec3 w;void main(){v=u;w=n;gl_Position=m*vec4(p,1.);}';
const FS = 'precision mediump float;varying vec2 v;varying vec3 w;uniform sampler2D t;uniform vec3 e;void main(){vec3 n=normalize(w);bool f=dot(n,e)>0.;vec3 c=f?texture2D(t,v).rgb:vec3(.90,.89,.87);float l=dot(f?n:-n,normalize(vec3(-.45,-.75,1.)));gl_FragColor=vec4(c*(.74+.29*max(l,0.)),1.);}';
export function paint(page, px) { // one sheet as a picture
  const c = document.createElement('canvas'), k = px / page.H; c.width = c.height = px; /* square, so that the graphics card can make smaller copies */ const g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, px, px); g.scale(px / page.W, k); g.lineJoin = 'round';
  for (const s of page.shapes) if (s.ring) { g.beginPath(); s.ring.forEach(([x, y], i) => g[i ? 'lineTo' : 'moveTo'](x, page.H - y)); if (!s.open) g.closePath(); if (s.fill) { g.fillStyle = s.fill; g.fill(); } if (s.stroke) { g.strokeStyle = s.stroke; g.lineWidth = Math.max(s.w, 0.9 / k); g.setLineDash(s.dash || []); g.stroke(); } }
  return c;
}
export class View {
  constructor(canvas) {
    this.c = canvas; const g = this.g = canvas.getContext('webgl', { antialias: true, preserveDrawingBuffer: true }); this.t = 1; this.turn = -0.6; this.tilt = 0.6; this.zoom = 1; if (!g) return;
    const sh = (type, src) => { const s = g.createShader(type); g.shaderSource(s, src); g.compileShader(s); return s; }, p = this.p = g.createProgram(); g.attachShader(p, sh(g.VERTEX_SHADER, VS)); g.attachShader(p, sh(g.FRAGMENT_SHADER, FS)); g.linkProgram(p); g.useProgram(p); g.enable(g.DEPTH_TEST); this.buf = g.createBuffer(); g.bindBuffer(g.ARRAY_BUFFER, this.buf);
    ['p', 'u', 'n'].forEach((n, i) => { const a = g.getAttribLocation(p, n); g.enableVertexAttribArray(a); g.vertexAttribPointer(a, [3, 2, 3][i], g.FLOAT, false, 32, [0, 12, 20][i]); }); this.tex = [];
    let from = null; canvas.addEventListener('pointerdown', (e) => { from = [e.clientX, e.clientY]; canvas.setPointerCapture(e.pointerId); });
    canvas.addEventListener('pointermove', (e) => { if (!from) return; this.turn -= (e.clientX - from[0]) * 0.008; this.tilt = Math.max(0.1, Math.min(1.5, this.tilt + (e.clientY - from[1]) * 0.006)); from = [e.clientX, e.clientY]; this.draw(); }); canvas.addEventListener('pointerup', () => { from = null; }); canvas.addEventListener('pointercancel', () => { from = null; });
  }
  set(house, pages) {
    this.pages = pages; this.ready = prepare(house); const g = this.g; if (!g) return; for (const t of this.tex) g.deleteTexture(t);
    const sharp = g.getExtension('EXT_texture_filter_anisotropic'); this.tex = pages.map((p) => { const t = g.createTexture(); g.bindTexture(g.TEXTURE_2D, t); g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL, true); g.texImage2D(g.TEXTURE_2D, 0, g.RGB, g.RGB, g.UNSIGNED_BYTE, paint(p, 2048)); for (const [k, v] of [[g.TEXTURE_MIN_FILTER, g.LINEAR_MIPMAP_LINEAR], [g.TEXTURE_WRAP_S, g.CLAMP_TO_EDGE], [g.TEXTURE_WRAP_T, g.CLAMP_TO_EDGE]]) g.texParameteri(g.TEXTURE_2D, k, v); g.generateMipmap(g.TEXTURE_2D); if (sharp) g.texParameterf(g.TEXTURE_2D, sharp.TEXTURE_MAX_ANISOTROPY_EXT, 8); return t; }); this.draw();
  }
  draw() {
    const { g, ready, c } = this; if (!g || !ready) return; const r = c.getBoundingClientRect(), d = Math.min(2, window.devicePixelRatio || 1), W = Math.max(2, Math.round((r.width || 600) * d)), H = Math.max(2, Math.round((r.height || 400) * d)); if (c.width !== W || c.height !== H) { c.width = W; c.height = H; }
    g.viewport(0, 0, W, H); g.clearColor(0.953, 0.957, 0.969, 1); g.clear(g.COLOR_BUFFER_BIT | g.DEPTH_BUFFER_BIT); const by = this.tex.map(() => []), tabs = this.tex.map(() => []), { PW, PH } = ready.h;
    for (const q of ready.parts) {
      const now = pose(ready, q, this.t), add = (out, P, poly, z = 0) => { const at = poly.map(([x, y]) => { const [a, b, e, f] = q.T; return [...put(P, x, y, z), (a * x - b * y + e) / PW, (b * x + a * y + f) / PH, ...P[2]]; }); for (const i of earcut(poly.flat())) out.push(...at[i]); };
      q.part.faces.forEach((f, n) => add(by[q.page], now.faces[n], f.poly)); q.tabs.forEach((x, n) => add(tabs[q.page], now.tabs[n], x.t.poly, -0.35 * this.t));
    }
    // how much has to be in view: the sheets at the start, the house at the end
    const n = this.tex.length, flat = Math.hypot(n * (PW + 12), PH) / 2, s = this.t, k = s * s * s * (s * (6 * s - 15) + 10), R = (flat * (1 - k) + Math.hypot(ready.size, ready.top / 2) * 1.12 * k) / this.zoom, asp = W / H, sx = 1 / (R * Math.max(1, asp)), sy = 1 / (R * Math.max(1, 1 / asp)), turn = this.turn * k, tilt = 1.45 * (1 - k) + this.tilt * k, ct = Math.cos(turn), st = Math.sin(turn), cp = Math.cos(tilt), sp = Math.sin(tilt), mid = (ready.top / 2) * k, D = 1 / (R * 6);
    const right = [ct, st, 0], up = [-st * sp, ct * sp, cp], eye = [st * cp, -ct * cp, sp]; g.uniformMatrix4fv(g.getUniformLocation(this.p, 'm'), false, [right[0] * sx, up[0] * sy, -eye[0] * D, 0, right[1] * sx, up[1] * sy, -eye[1] * D, 0, right[2] * sx, up[2] * sy, -eye[2] * D, 0, 0, -mid * up[2] * sy, mid * eye[2] * D, 1]);
    g.uniform3f(g.getUniformLocation(this.p, 'e'), ...eye);
    for (const [set, off] of [[by, 0], [tabs, 1]]) { if (off) { g.enable(g.POLYGON_OFFSET_FILL); g.polygonOffset(1, 2); } else g.disable(g.POLYGON_OFFSET_FILL); set.forEach((v, i) => { if (!v.length) return; g.bindTexture(g.TEXTURE_2D, this.tex[i]); g.bufferData(g.ARRAY_BUFFER, new Float32Array(v), g.DYNAMIC_DRAW); g.drawArrays(g.TRIANGLES, 0, v.length / 8); }); }
  }
}
