// The scroll film: one day passes in the town while you scroll.
import { STOPS } from './scene.js';
const mix = (a, b, t) => a + (b - a) * t, cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ease = t => t * t * (3 - 2 * t), $ = i => document.getElementById(i);
const TAU = Math.PI * 2, S = STOPS;
const pol = (th, r, y) => [r * Math.cos(th), y, -r * Math.sin(th)];
// place in front of a stop: x along the road, out towards the beach, up from the pavement
const loc = (i, x, out, up) => { const t = S[i] - Math.PI / 2, c = Math.cos(t), s = Math.sin(t); return [c * x - s * (9 + out), .6 + up, -(s * x + c * (9 + out))]; };
// The route. p = how far through the story; whole numbers are where the words are.
const PATH = [
  { p: 0,    eye: pol(-.75, 62, 20), look: [0, 11, 0], fov: 34, min: 372, bus: S[3] - 1.5, far: 1 },
  { p: .18,  eye: pol(.35, 40, 13), look: [0, 4.5, 0], fov: 36, min: 384, bus: S[3] - 1.2, far: .5 },
  { p: .42,  eye: pol(S[3] - 1.08, 19.5, 4.4), look: pol(S[3] - .55, 12.6, 1.6), fov: 40, min: 400, bus: S[3] - .62 },
  { p: .70,  eye: pol(S[3] - .60, 14.9, 2.0), look: pol(S[3] - .16, 12.2, 1.5), fov: 44, min: 420, bus: S[3] - .16 },
  { p: 1,    eye: loc(3, .55, 5.6, 1.15), look: loc(3, .25, .4, 1.05), fov: 42, min: 445, bus: S[3] + .5 },
  { p: 1.35, eye: pol(S[2] + .12, 16.4, 4.6), look: pol(S[2] - .30, 10, 1.8), fov: 42, min: 500, bus: S[2] + .1 },
  { p: 1.65, eye: pol(S[1] + .40, 14.6, 2.1), look: pol(S[1] + .02, 9.6, 2.0), fov: 44, min: 550, bus: S[1] - .1 },
  { p: 2,    eye: loc(1, 1.5, 5.2, .95), look: loc(1, .35, -.2, 1.5), fov: 44, min: 590, bus: S[1] - .5 },
  { p: 2.28, eye: loc(1, .25, 2.6, 4.9), look: [.2, 6.6, -.6], fov: 44, min: 640, bus: S[1] - .7 },
  { p: 2.55, eye: [.12, 7.15, -3.6], look: [0, 6.93, -.6], fov: 40, min: 690, bus: S[1] - .7 },
  { p: 2.76, eye: [.02, 6.95, -1.25], look: [0, 6.93, .7], fov: 52, min: 715, bus: S[1] - .7 },
  { p: 3,    eye: [.10, 6.98, -.69], look: [-.02, 6.90, .72], fov: 64, min: 740, bus: S[4] - 6.6 },
  { p: 3.22, eye: [.02, 6.94, -.30], look: [0, 6.93, 1.2], fov: 60, min: 860, bus: S[4] - 6.5 },
  { p: 3.36, eye: [0, 6.93, .45], look: [-.2, 6.8, 2.2], fov: 56, min: 930, bus: S[4] - 6.4 },
  { p: 3.50, eye: [-.35, 6.9, 2.1], look: loc(5, 0, -.8, .8), fov: 48, min: 980, bus: S[5] - .5 },
  { p: 3.74, eye: loc(5, -.9, -1.7, 3.5), look: loc(5, -.2, .6, .5), fov: 48, min: 1040, bus: S[5] },
  { p: 4,    eye: loc(5, -1.25, 3.4, .75), look: loc(5, .1, -.9, 1.15), fov: 44, min: 1098, bus: S[5] + .45 },
  { p: 4.4,  eye: pol((S[5] + S[6]) / 2 + .08, 16.4, 3.2), look: pol(S[6], 11.5, 1.6), fov: 42, min: 1160, bus: S[6] - .3 },
  { p: 5,    eye: loc(6, .9, 11.4, 1.15), look: loc(6, .1, 4.6, 1.2), fov: 40, min: 1222, bus: S[6] + .32 },
  { p: 5.45, eye: pol(TAU + .02, 36, 11), look: [0, 3.5, 0], fov: 36, min: 1262, bus: TAU + .2, far: .5 },
  { p: 6,    eye: pol(TAU + .35, 58, 25), look: [0, 10.5, 0], fov: 34, min: 1290, bus: TAU + .5, far: 1 },
];
// smooth curve through every waypoint (Catmull-Rom with uneven spacing)
const get = (w, k, j) => j == null ? (w[k] || 0) : w[k][j];
function along(p, k, j) { let i = 0; while (i < PATH.length - 2 && PATH[i + 1].p <= p) i++; const a = PATH[i], b = PATH[i + 1], h = b.p - a.p, u = cl((p - a.p) / h), va = get(a, k, j), vb = get(b, k, j), slope = (x, y, z) => { const d1 = (get(y, k, j) - get(x, k, j)) / (y.p - x.p), d2 = (get(z, k, j) - get(y, k, j)) / (z.p - y.p); return d1 * d2 <= 0 ? 0 : 2 * d1 * d2 / (d1 + d2); };
  const ma = i ? slope(PATH[i - 1], a, b) : 0, mb = i < PATH.length - 2 ? slope(a, b, PATH[i + 2]) : 0, u2 = u * u, u3 = u2 * u; return (2 * u3 - 3 * u2 + 1) * va + (u3 - 2 * u2 + u) * h * ma + (-2 * u3 + 3 * u2) * vb + (u3 - u2) * h * mb; }
export function tell({ town, picture, open }) {
  const el = $('story'), secs = [...el.children], holds = secs.map(s => s.firstElementChild), T = town.st; let on = true, P = 0, raf = 0;
  const line = 'Read chapter 3, 1h 30m', rows = [['07:40', '09:15', 'Read chapter 3'], ['09:20', '10:55', 'Call mum'], ['09:50', '11:25', 'Buy bread'], ['13:00', '13:00', 'Lunch']];
  $('slide').innerHTML = rows.map(r => `<div><time>${r[0]}</time>${r[2]}<span></span></div>`).join('');
  const toMin = s => +s.slice(0, 2) * 60 + +s.slice(3), hm = m => String(Math.floor(m / 60)).padStart(2, '0') + ':' + String(Math.round(m) % 60).padStart(2, '0');
  el.hidden = $('bar').hidden = false; document.body.classList.add('telling'); T.mode = 'story'; T.inset = { l: 0, r: 0, t: 0, b: 0 }; T.snap = true;
  function read() { const y = el.scrollTop, H = el.clientHeight; let k = 0; while (k < secs.length - 1 && secs[k + 1].offsetTop <= y + H * .5) k++;
    // progress: holds on a shot while its words are up, travels in between
    const centre = i => i === 0 ? 0 : i === secs.length - 1 ? el.scrollHeight - H : secs[i].offsetTop + (secs[i].offsetHeight - H) / 2; let i = 0; while (i < secs.length - 2 && centre(i + 1) <= y) i++;
    const a = centre(i), b = centre(i + 1), t = cl((y - a) / (b - a)), u = .06 * t + .94 * ease(cl((t - .14) / .72)); P = i + u;
    const n0 = u < .5 ? i : i + 1, sd = n0 === 0 || n0 === secs.length - 1 ? 0 : n0 % 2 ? 1 : -1, W = innerWidth, ph = W <= 820, box = sd ? holds[n0].firstElementChild.getBoundingClientRect() : null, cw = ph ? 0 : Math.min(430, W * .4) + W * .06, w = sd ? cl(1 - (Math.abs(P - n0) - .12) / .25) : 0;
    T.inset = ph ? { l: 0, r: 0, t: sd ? Math.min(H * .5, box.height + 70) * w : 0, b: 0 } : { l: sd > 0 ? cw * w : 0, r: sd < 0 ? cw * w : 0, t: 0, b: 0 };
    const far = along(P, 'far'), wd = cl((1.25 - W / H) / .8), g = 1 + far * wd * .62; T.eye = [0, 1, 2].map(j => along(P, 'eye', j) * g); T.look = [0, 1, 2].map(j => along(P, 'look', j)); T.fov = along(P, 'fov'); T.min = along(P, 'min'); T.busTo = along(P, 'bus'); T.place = null;
    holds.forEach((h, n) => { const d = n - (i + t), o = cl(1 - (Math.abs(d) - .2) / .2); h.style.setProperty('--o', o.toFixed(3)); h.style.setProperty('--y', (cl(d, -1, 1) * 90).toFixed(1)); h.style.visibility = o > .01 ? 'visible' : 'hidden'; h.style.pointerEvents = o > .5 ? '' : 'none'; });
    const loc = n => cl(((y - secs[n].offsetTop) + H * .15) / Math.max(1, secs[n].offsetHeight - H)); // progress inside one section
    const t1 = loc(1); $('typed').textContent = line.slice(0, Math.round(cl((t1 - .1) / .42) * line.length)); [...$('landed').children].forEach((e, n) => e.style.setProperty('--in', ease(cl((t1 - .5 - n * .09) / .16)).toFixed(3))); $('landed').style.opacity = cl((t1 - .46) / .08);
    const t3 = ease(cl((loc(3) - .38) / .3)); [...$('slide').children].forEach((e, n) => { const r = rows[n], m = mix(toMin(r[0]), toMin(r[1]), t3), s = hm(Math.round(m / 5) * 5); e.firstElementChild.textContent = s; e.lastElementChild.innerHTML = n === 3 ? 'stays put' : t3 > .97 ? '<mark>moved</mark>' : ''; });
    $('phone').style.setProperty('--p', ease(cl((loc(5) - .05) / .5)).toFixed(3)); }
  el.addEventListener('scroll', () => { if (on) { cancelAnimationFrame(raf); raf = requestAnimationFrame(() => on && read()); } }, { passive: true }); const rs = () => on && read(); addEventListener('resize', rs); read();
  const pic = async () => { try { $('phone').src = await picture(); } catch {} };
  const leave = () => { if (!on) return; on = false; const e = T.eye, l = T.look; town.S.th.x = Math.atan2(-e[2], e[0]); town.S.r.x = Math.max(16, Math.hypot(e[0], e[2])); town.S.h.x = Math.max(4, e[1]); town.S.lr.x = 0; town.S.lh.x = l[1]; T.eye = null; removeEventListener('resize', rs); el.classList.add('bye'); $('bar').classList.add('bye'); document.body.classList.remove('telling'); setTimeout(() => { el.hidden = $('bar').hidden = true; el.classList.remove('bye'); $('bar').classList.remove('bye'); }, 600); open(); };
  el.querySelectorAll('.cta').forEach(b => b.onclick = leave); $('skip').onclick = leave;
  el.onpointermove = e => { if (e.pointerType === 'mouse') { town.S.mx.to = e.clientX / innerWidth * 2 - 1; town.S.my.to = e.clientY / innerHeight * 2 - 1; } };
  return { read, pic, leave, el, get on() { return on; }, jump(p) { el.scrollTop = p * (el.scrollHeight - el.clientHeight); read(); } };
}
