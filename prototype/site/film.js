// Turns a plan into a short vertical video: the bus drives through the day, frame by frame, in the browser.
import { STOPS } from './scene.js';
import * as P from './plan.js';
const W = 720, H = 1280, FPS = 30, TAU = Math.PI * 2;
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ease = t => { t = cl(t); return t * t * (3 - 2 * t); }, out = t => 1 - Math.pow(1 - cl(t), 4), mix = (a, b, t) => a + (b - a) * t;
export const canFilm = () => typeof VideoEncoder !== 'undefined' && typeof VideoFrame !== 'undefined';
const fit = (g, t, w) => { if (g.measureText(t).width <= w) return t; while (t && g.measureText(t + '…').width > w) t = t.slice(0, -1); return t.trimEnd() + '…'; };
function wrapText(g, t, w, max) { const out = []; let l = ''; for (const x of t.split(' ')) { const n = l ? l + ' ' + x : x; if (g.measureText(n).width > w && l) { out.push(l); l = x; } else l = n; } out.push(l); if (out.length > max) { out[max - 1] = fit(g, out.slice(max - 1).join(' '), w); out.length = max; } return out.map(s => fit(g, s, w)); }
function big(g, text, y, size, w, max = 3) { g.font = `400 ${size}px Dela`; let L = wrapText(g, text, w, max); while (size > 44 && (L.some(s => s.endsWith('…')) || L.length > max)) { size -= 8; g.font = `400 ${size}px Dela`; L = wrapText(g, text, w, max); } L.forEach((s, i) => g.fillText(s, W / 2, y + i * size * 1.04)); return y + (L.length - 1) * size * 1.04; }

export function shots(blocks) { // up to 7 stops; if there are more, keep them spread through the day
  let B = blocks; if (B.length > 7) B = [...Array(7)].map((_, i) => blocks[Math.round(i * (blocks.length - 1) / 6)]);
  const per = B.length <= 3 ? 2.6 : B.length <= 5 ? 2.1 : 1.75, intro = 2.3, end = 2.9; return { B, per, intro, end, total: intro + B.length * per + end }; }

export async function makeFilm({ town, blocks, title, date, onProgress, cancelled }) {
  const { Muxer, ArrayBufferTarget } = await import('./a/mp4.js'); const { B, per, intro, end, total } = shots(blocks), N = Math.round(total * FPS);
  let cfg = null; for (const codec of ['avc1.640028', 'avc1.4d0028', 'avc1.42002a', 'avc1.42e01f']) { const c = { codec, width: W, height: H, bitrate: 2.1e6, framerate: FPS }; try { if ((await VideoEncoder.isConfigSupported(c)).supported) { cfg = c; break; } } catch {} }
  if (!cfg) throw Error('no encoder');
  const mux = new Muxer({ target: new ArrayBufferTarget(), video: { codec: 'avc', width: W, height: H, frameRate: FPS }, fastStart: 'in-memory' }); let bad = null;
  const enc = new VideoEncoder({ output: (c, m) => mux.addVideoChunk(c, m), error: e => { bad = e; } }); enc.configure(cfg);
  const c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d', { alpha: false });
  await Promise.all(['400 90px Dela', '700 40px Albert', '600 30px Albert'].map(f => document.fonts.load(f)));
  // camera path: always turns the short way, always moving
  const wr = town.wrap, keys = []; let th = STOPS[B[0].item.place] - .9, bus = STOPS[B[0].item.place] - .5;
  keys.push({ t: 0, min: 368, th, r: 62, h: 21, lr: 0, lh: 4.2, fov: 34, bus, far: 1 });
  B.forEach((b, i) => { const s = STOPS[b.item.place], side = i % 2 ? -.13 : .13, day = cl((b.s + b.e) / 2, 372, 1290), n = th + wr(s + side - th); th = Math.abs(n - th) < .05 ? th + (i % 2 ? -.22 : .22) : n; bus += wr(s + side * .85 - bus); const k = { min: day, r: 23, h: 3.7, lr: 8.4, lh: 2.2, fov: 34, bus }; keys.push({ ...k, t: intro + i * per + per * .3, th }); th += side > 0 ? -.05 : .05; keys.push({ ...k, t: intro + i * per + per * .82, min: Math.min(1290, day + 8), r: 22, th, hold: 1 }); });
  keys.push({ t: total - end * .3, min: 1262, th: th + .75, r: 58, h: 23, lr: 0, lh: 3.2, fov: 34, bus: bus + .5, far: 1 });
  const film = town.film(W, H); const at = t => { let i = 0; while (i < keys.length - 2 && keys[i + 1].t <= t) i++; const a = keys[i], b = keys[i + 1], u = ease((t - a.t) / (b.t - a.t)), q = k => mix(a[k], b[k], u), arc = Math.sin(Math.PI * u) * (a.far || b.far || b.hold ? 0 : 1), dr = (t - a.t) * .02; return { min: q('min'), bus: q('bus'), pose: { th: q('th') + dr * 0, r: q('r') + arc * 6, h: q('h') + arc * 3, lr: q('lr'), lh: q('lh'), fov: q('fov'), far: u < .5 ? a.far : b.far } }; };
  try {
    for (let f = 0; f < N; f++) {
      if (cancelled?.()) throw Error('cancelled'); if (bad) throw bad; const t = f / FPS, k = at(t);
      const near = cl((t - intro * .6) / 1) * cl((total - end * .75 - t) / 1); film.frame(k, { l: 0, r: 0, t: 60 * near, b: 250 * near }, 1 / FPS);
      g.drawImage(film.canvas, 0, 0, W, H); g.textAlign = 'center'; g.textBaseline = 'alphabetic';
      // title
      const a0 = out(t / .7) * (1 - ease((t - intro + .45) / .4)); if (a0 > .01) { g.save(); g.globalAlpha = a0; g.translate(0, (1 - out(t / .7)) * 50 - ease((t - intro + .45) / .4) * 60); g.fillStyle = '#fff'; g.shadowColor = 'rgba(4,18,30,.4)'; g.shadowBlur = 30; const y = big(g, title, 220, 104, W - 90); g.font = '700 32px Albert'; g.fillText(date, W / 2, y + 62); g.restore(); }
      // stops: a bus-side panel that changes at every stop
      const i = Math.floor((t - intro) / per), lt = t - intro - i * per; if (i >= 0 && i < B.length) { const b = B[i], inn = i ? 1 : out((t - intro) / .5), ot = i === B.length - 1 ? ease((lt - per + .3) / .3) : 0, y = 980 + (1 - inn) * 330 + ot * 330;
        g.fillStyle = '#ffc21a'; g.fillRect(0, y, W, 400); g.fillStyle = '#15171c'; g.fillRect(0, y + 12, W, 7); g.fillRect(0, y + 26, W, 7); const u = out(lt / .38), v = i < B.length - 1 ? ease((lt - per + .18) / .18) : 0; g.save(); g.beginPath(); g.rect(0, y + 36, W, 400); g.clip(); g.globalAlpha = cl(u * (1 - v)); g.translate((1 - u) * 90 - v * 90, 0); g.textAlign = 'left'; g.fillStyle = '#15171c'; g.font = '400 84px Dela'; g.fillText(P.hm(b.s), 44, y + 132); g.font = '750 46px Albert'; const L = wrapText(g, b.item.text, W - 88, 2); L.forEach((s, n) => g.fillText(s, 46, y + 194 + n * 50)); g.restore();
        // route dots
        const n = B.length, x0 = W - 44 - (n - 1) * 34; g.fillStyle = '#15171c'; if (n > 1) { g.fillRect(x0, y + 97, (n - 1) * 34, 6); for (let d = 0; d < n; d++) { g.fillStyle = '#15171c'; g.beginPath(); g.arc(x0 + d * 34, y + 100, 12, 0, TAU); g.fill(); g.fillStyle = d <= i ? '#fff' : '#15171c'; g.beginPath(); g.arc(x0 + d * 34, y + 100, 6, 0, TAU); g.fill(); } } }
      // ending
      const e = t - (total - end) - .5; if (e > 0) { const u = out(e / .7); g.save(); g.globalAlpha = u; g.translate(0, (1 - u) * 60); g.textAlign = 'center'; g.fillStyle = '#fff'; g.shadowColor = 'rgba(4,18,30,.5)'; g.shadowBlur = 30; big(g, 'What’s yours?', 230, 104, W - 80, 2); g.restore(); const w = out((e - .35) / .6); if (w > 0) { g.save(); g.globalAlpha = w; g.fillStyle = '#ffc21a'; g.beginPath(); g.roundRect(W / 2 - 170, 1120 + (1 - w) * 40, 340, 84, 42); g.fill(); g.textAlign = 'center'; g.fillStyle = '#15171c'; g.font = '400 38px Dela'; g.fillText('Daytown', W / 2, 1176 + (1 - w) * 40); g.restore(); } }
      const vf = new VideoFrame(c, { timestamp: Math.round(f * 1e6 / FPS), duration: Math.round(1e6 / FPS) }); enc.encode(vf, { keyFrame: f % 60 === 0 }); vf.close();
      if (f % 3 === 0) { onProgress?.(f / N, c); await new Promise(r => setTimeout(r)); } while (enc.encodeQueueSize > 8) await new Promise(r => setTimeout(r, 4));
    }
    await enc.flush(); mux.finalize(); return new Blob([mux.target.buffer], { type: 'video/mp4' });
  } finally { film.end(); try { enc.close(); } catch {} }
}
