import { createTown, STOPS } from './scene.js';
import * as P from './plan.js';
import { tell } from './story.js';
import { canFilm, makeFilm } from './film.js';
const $ = i => document.getElementById(i), esc = s => String(s).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
const calm = matchMedia('(prefers-reduced-motion:reduce)').matches, clamp = (x, a, b) => Math.min(b, Math.max(a, x));
const key = off => { const d = new Date(); d.setDate(d.getDate() + off); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; };
const nowMin = () => { const d = new Date(); return d.getHours() * 60 + d.getMinutes() + d.getSeconds() / 60; };
const label = k => new Date(k + 'T12:00').toLocaleDateString('en-GB', { weekday: 'long', day: 'numeric', month: 'long' });

const phone = () => innerWidth <= 820, W_ = { play: () => phone() ? 'Play' : 'Play my day', town: () => phone() ? 'Town' : 'Whole town', ride: () => phone() ? 'Ride' : 'Ride along' };
// ---- saved in this browser only
const KEY = 'daytown.v1'; let store = { days: {} }; try { store = JSON.parse(localStorage.getItem(KEY)) || store; } catch {}
const save = () => { try { for (const k of Object.keys(store.days)) if (k < key(-14)) delete store.days[k]; localStorage.setItem(KEY, JSON.stringify(store)); } catch {} };
const isClass = i => /\b([A-Z]{3}\s?-?\d{3}|class|lecture|tutorial|lab|seminar)\b/i.test(i.text);
const STARTERS = { 'Class day': 'Take the bus to class 7:30\nLecture 8am-10am\nBreakfast at the cafe 10:15 30m\nLecture 11am-1pm\nLunch 1:15pm 45m\nMeet course adviser 2:30pm\nRead 2h\nSports centre 5:30pm 1h\nPlay with friends 7pm 1h 30m', 'Exam mode': 'Breakfast 7am 30m\nRevise topic one 2h\nNap 30m\nPast questions 1h 30m\nLunch 1pm\nRevise topic two 2h\nWalk 30m\nDinner 6:30pm\nGroup reading 7:30pm 2h', 'Free day': 'Sleep in 8am 1h 30m\nLaundry 1h\nLunch 1pm\nMarket run 1h\nFootball 4:30pm 1h 30m\nMovie with friends 7pm 2h' };
const EXAMPLE = 'Breakfast 7:00 30m\nRead chapter 3 1h 30m\nCall mum 20m\nLunch 13:00\nBuy groceries 45m\nBasketball 17:00 1h 30m\nMovie with friends 19:30 2h';
let which = new Date().getHours() >= 21 ? 1 : 0, dayKey = key(which), view = 420, sel = null, edit = null, live = false, playing = null, visit = null, plan, town, anim = null;
const day = () => { let d = store.days[dayKey]; if (!d) { d = P.fresh(); if (!Object.values(store.days).some(x => x.mine)) { d.items = P.parseMany(EXAMPLE); d.sample = true; } store.days[dayKey] = d; } return d; };
const isToday = () => dayKey === key(0);

// ---- changing the plan
let undo = null; const change = (fn, msg) => { const before = JSON.stringify(store); fn(day()); save(); refresh(); if (msg) toast(msg, () => { store = JSON.parse(before); save(); refresh(); }); };
let tt; function toast(msg, un) { const t = $('toast'); t.firstElementChild.textContent = msg; const b = t.lastElementChild; b.hidden = !un; undo = un; t.classList.add('on'); clearTimeout(tt); tt = setTimeout(() => t.classList.remove('on'), un ? 6000 : 2600); }
$('toast').lastElementChild.onclick = () => { undo?.(); $('toast').classList.remove('on'); };
function add(text) {
  let items = P.parseMany(text); if (!items.length) { $('hint').textContent = 'Type what you want to do first.'; return; }
  if (visit != null && items.length === 1 && P.PLACES.every(p => !new RegExp('\\b(' + p.words + ')\\b', 'i').test(items[0].text))) items[0].place = visit;
  change(d => { if (d.sample) { d.items = []; d.sample = false; } d.mine = true; if (isToday()) { const n = Math.ceil(nowMin() / 5) * 5; if (n > d.start) items.forEach(i => i.fixed == null && (i.after = n)); if (n + 60 > d.end) d.end = 1439; } items.forEach(i => { if (i.fixed != null) { d.start = Math.min(d.start, i.fixed); d.end = Math.min(1439, Math.max(d.end, i.fixed + i.min)); } }); d.items.push(...items); });
  const b = plan.blocks.find(b => b.item.id === items[0].id); if (b) goTo(b); else if (items.length) toast('That one doesn’t fit. It’s under Left over.');
}
const tick = b => { const was = b.item.done; change(() => { b.item.done = !was; b.item.at = was ? null : b.s; }, null); if (!was) { chime(); const next = plan.blocks.find(x => !x.item.done); if (!next) toast('That’s everything. Enjoy the rest of your day.'); } };
let ac; function chime() { try { ac ||= new AudioContext; [659, 988].forEach((f, i) => { const o = ac.createOscillator(), g = ac.createGain(), t = ac.currentTime + i * .09; o.frequency.value = f; o.type = 'sine'; g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(.07, t + .01); g.gain.exponentialRampToValueAtTime(.0001, t + .7); o.connect(g).connect(ac.destination); o.start(t); o.stop(t + .75); }); } catch {} }

// ---- drawing the panel
function refresh() {
  const d = day(); plan = P.schedule(d); $('today').setAttribute('aria-pressed', which === 0); $('tomorrow').setAttribute('aria-pressed', which === 1);
  $('starts').hidden = !(d.sample || !d.items.length); if (d.sample) $('hint').textContent = 'Example day. Add yours, or start from one of these.'; else if (!$('hint').dataset.keep) $('hint').textContent = 'Try “gym 7am” or “call mum 20m”.';
  const B = plan.blocks, R = $('route'), y = R.scrollTop; let h = '';
  B.forEach((b, k) => { const p = P.PLACES[b.item.place], pr = B[k - 1], gap = pr ? b.s - pr.e : 0;
    if (gap >= 45) h += `<li class="free"><p>${P.dur(gap)} free</p></li>`;
    h += `<li data-i="${esc(b.item.id)}" class="${k ? '' : 'first '}${k === B.length - 1 ? 'last ' : ''}${b.item.done ? 'done ' : ''}${b.clash ? 'clash ' : ''}"><time>${P.hm(b.s)}</time><i class="dot"></i><button class="go" aria-expanded="${edit === b.item.id}"><strong>${esc(b.item.text)}</strong><span>${b.clash ? 'Overlaps with something else' : `${P.dur(b.item.min)} ${p.at}`}</span></button><button class="tick" aria-pressed="${b.item.done}" aria-label="Done: ${esc(b.item.text)}"><i><svg viewBox="0 0 14 14" fill="none" stroke="#15171c" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M2 7.5 5.5 11 12 3.5"/></svg></i></button>${edit === b.item.id ? editor(b) : ''}</li>`; });
  if (plan.left.length) h += `<li id="left" style="display:block"><h2>Left over: no room before ${P.hm(d.end)}</h2>${plan.left.map(i => `<div data-i="${esc(i.id)}"><span>${esc(i.text)}, ${P.dur(i.min)}</span><button class="btn" data-a="${which ? 'drop' : 'move'}">${which ? 'Remove' : 'Do tomorrow'}</button></div>`).join('')}</li>`;
  if (!B.length && !plan.left.length) h = '<div id="empty"><strong>Nothing planned yet</strong>Type what you need to do and it gets a time and a place in town. You can paste a whole list, one thing per line.</div>';
  R.innerHTML = h; R.scrollTop = y;
  const lo = Math.max(0, Math.min(d.start, B[0]?.s ?? 1440) - 45), hi = Math.min(1439, Math.max(d.end, ...B.map(b => b.e)) + 30), s = $('scrub'); s.min = Math.min(lo, isToday() ? Math.floor(nowMin()) : lo); s.max = Math.max(hi, isToday() ? Math.ceil(nowMin()) : hi);
  const X = m => (m - s.min) / (s.max - s.min) * 100; $('blocks').innerHTML = B.map(b => `<i data-i="${esc(b.item.id)}" class="${b.item.done ? 'd' : ''}" style="left:${X(b.s)}%;width:${Math.max(.6, X(b.e) - X(b.s) - .25)}%"></i>`).join('') + (isToday() ? `<u style="left:${X(nowMin())}%"></u>` : '');
  const n = P.PLACES.map((_, i) => B.filter(b => b.item.place === i && !b.item.done).length); $('pins').innerHTML = P.PLACES.map((p, i) => `<button data-p="${i}">${p.name}${n[i] ? `<b>${n[i]}</b>` : ''}</button>`).join(''); pinEls = [...$('pins').children];
  shown = {}; paint();
}
const editor = b => { const i = b.item; return `<div class="edit"><label class="wide">What<input id="e-text" value="${esc(i.text)}" maxlength="90"></label><label>Starts<input id="e-time" type="time" value="${P.hm(b.s)}"></label><label>Minutes<input id="e-min" type="number" inputmode="numeric" min="5" max="840" step="5" value="${i.min}"></label><label class="wide">Place<select id="e-place">${P.PLACES.map((p, k) => `<option value="${k}"${k === i.place ? ' selected' : ''}>${p.name}</option>`).join('')}</select></label>${i.fixed != null ? '<button class="btn" data-a="free">Let it move</button>' : '<button class="btn" data-a="pin">Keep this time</button>'}<button class="btn" data-a="drop">${isClass(i) ? 'Cancelled' : 'Remove'}</button></div>`; };
let pinEls = [], shown = {};
const current = m => plan.blocks.find(b => m >= b.s && m < b.e), upcoming = m => plan.blocks.find(b => b.s > m);
// everything that follows the viewed minute
function paint() {
  const m = view, c = P.hm(Math.floor(m + .001)); if (shown.c !== c) { shown.c = c; $('clock').textContent = c; } if (document.activeElement !== $('scrub') || live || anim || playing) $('scrub').value = m; $('scrub').setAttribute('aria-valuetext', c);
  const cur = current(m), nx = upcoming(m); let a, b;
  if (visit != null && !plan.blocks.some(x => x.item.place === visit)) { a = P.PLACES[visit].name; b = `Nothing planned ${P.PLACES[visit].at} yet`; }
  else if (cur) { a = cur.item.text; const l = Math.ceil(cur.e - m); b = live ? `${P.dur(l)} left ${P.PLACES[cur.item.place].at}` : `Until ${P.hm(cur.e)} ${P.PLACES[cur.item.place].at}`; }
  else if (nx) { a = `Free until ${P.hm(nx.s)}`; b = `Next: ${nx.item.text}`; } else { a = plan.blocks.length ? 'All done for the day' : label(dayKey); b = plan.blocks.length ? label(dayKey) : 'Nothing planned yet'; }
  if (shown.a !== a) $('what').firstElementChild.textContent = shown.a = a; if (shown.b !== b) $('what').lastElementChild.textContent = shown.b = b;
  const id = cur?.item.id ?? null; if (shown.id !== id) { shown.id = id; for (const e of document.querySelectorAll('#route li[data-i],#blocks i')) { const on = e.dataset.i === id; e.classList.toggle(e.tagName === 'LI' ? 'now' : 'on', on); if (on && e.tagName === 'LI' && !edit) { const R = $('route'), y = e.offsetTop - R.clientHeight / 2 + e.offsetHeight / 2; R.scrollTo({ top: y, behavior: calm ? 'auto' : 'smooth' }); } } }
  $('live').hidden = !(isToday() && !live && Math.abs(m - nowMin()) > 2);
  if (town && town.st.mode !== 'story') { const s = town.st; s.min = m; const p = P.busAt(plan.blocks, m); s.busTo = STOPS[p] + .2; if (s.mode === 'ride') s.place = p; }
}
// ---- moving through the day
const inout = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
function sweep(to, ms) { if (calm || !town) { view = to; anim = null; paint(); return; } anim = { a: view, b: to, t: 0, ms }; }
const ride = () => { if (!town) return; town.st.mode = 'ride'; visit = null; $('over').textContent = W_.town(); shown.over = 0; };
function goTo(b) { live = false; stopPlay(); ride(); sweep(clamp(b.s + Math.min(2, b.item.min / 2), 0, 1439), clamp(700 + Math.abs(b.s - view) * 2.2, 900, 2300)); }
function goPlace(i) { const b = plan.blocks.filter(b => b.item.place === i).sort((x, y) => (x.item.done - y.item.done) || Math.abs(x.s - view) - Math.abs(y.s - view))[0]; if (b) return goTo(b); live = false; stopPlay(); visit = i; town.st.mode = 'place'; town.st.place = i; $('over').textContent = W_.town(); $('new').placeholder = 'Add something ' + P.PLACES[i].at; shown = {}; paint(); }
function overview() { stopPlay(); visit = null; $('new').placeholder = 'Read chapter 3, 1h 30m'; if (town.st.mode === 'over') { ride(); paint(); return; } town.S.th.to = town.S.th.x; town.st.mode = 'over'; $('over').textContent = W_.ride(); shown = {}; paint(); }
function goLive() { stopPlay(); ride(); sweep(nowMin(), 1400); live = true; paint(); }
function stopPlay() { if (playing) { playing = null; $('play').textContent = W_.play(); } }
function play() { if (playing) return stopPlay(); if (!plan.blocks.length) return toast('Add something first, then play it.'); live = false; anim = null; ride(); const B = plan.blocks; view = Math.max(0, B[0].s - 20); playing = { end: Math.min(1439, B.at(-1).e + 25) }; $('play').textContent = 'Stop'; }
function step(d) { const B = plan.blocks; if (!B.length) return; const t = anim ? anim.b : view; const b = d > 0 ? B.find(b => b.s > t + .5) : B.findLast(b => b.s < t - 5); if (b) goTo(b); }

// ---- events
$('add').onsubmit = e => { e.preventDefault(); const t = $('new'); add(t.value); if (t.value.trim()) t.value = ''; fit(); };
const fit = () => { const t = $('new'); t.style.height = '52px'; t.style.height = Math.min(148, Math.max(52, t.scrollHeight)) + 'px'; };
$('starts').innerHTML = Object.keys(STARTERS).map(k => `<button type="button">${k}</button>`).join(''); $('starts').onclick = e => { const b = e.target.closest('button'); if (!b) return; change(d => { d.items = P.parseMany(STARTERS[b.textContent]); d.sample = false; d.mine = true; d.start = 420; d.end = 1320; }, `${b.textContent} added. Change anything you like.`); goTo(plan.blocks[0]); };
$('new').oninput = () => { fit(); const i = P.parseMany($('new').value); if (i.length) { const x = i[0]; $('hint').textContent = i.length > 1 ? `${i.length} things, ready to add` : `${x.fixed != null ? P.hm(x.fixed) + ', ' : ''}${P.dur(x.min)} ${P.PLACES[x.place].at}`; } else refresh(); };
$('new').onkeydown = e => { if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) { e.preventDefault(); $('add').requestSubmit(); } };
const find = e => { const l = e.target.closest('[data-i]'); return l && { id: l.dataset.i, b: plan.blocks.find(b => b.item.id === l.dataset.i), item: day().items.find(i => i.id === l.dataset.i) }; };
$('route').onclick = e => { const f = find(e); if (!f) return; const act = e.target.closest('[data-a]')?.dataset.a;
  if (act === 'drop') { edit = null; return change(d => { d.items = d.items.filter(i => i.id !== f.id); d.sample = false; d.mine = true; }, isClass(f.item) ? `Cancelled. You just got ${P.dur(f.item.min)} back.` : 'Removed'); }
  if (act === 'move') return change(() => { const d = day(), k = key(1), t = store.days[k]?.sample || !store.days[k] ? (store.days[k] = { ...P.fresh(), mine: true }) : store.days[k]; d.items = d.items.filter(i => i.id !== f.id); t.items.push({ ...f.item, after: null, fixed: null }); }, 'Moved to tomorrow');
  if (act === 'pin') return change(() => { f.item.fixed = f.b.s; }, `Fixed at ${P.hm(f.b.s)}`);
  if (act === 'free') return change(() => { f.item.fixed = null; });
  if (e.target.closest('.tick')) return tick(f.b);
  if (e.target.closest('.go')) { edit = edit === f.id ? null : f.id; refresh(); goTo(f.b); } };
$('route').onchange = e => { const f = find(e); if (!f) return; const v = e.target.value; change(() => { const i = f.item; if (e.target.id === 'e-text' && v.trim()) i.text = v.trim(); if (e.target.id === 'e-min') i.min = clamp(Math.round(+v) || i.min, 5, 840); if (e.target.id === 'e-place') i.place = +v; if (e.target.id === 'e-time' && v) { const [h, m] = v.split(':'); i.fixed = +h * 60 + +m; i.done = false; i.at = null; const d = day(); d.start = Math.min(d.start, i.fixed); d.end = Math.min(1439, Math.max(d.end, i.fixed + i.min)); } const d = day(); if (d.sample) d.sample = false; d.mine = true; }); const b = plan.blocks.find(b => b.item.id === f.id); if (b) goTo(b); };
$('scrub').oninput = e => { live = false; anim = null; stopPlay(); ride(); view = +e.target.value; paint(); };
$('live').onclick = goLive; $('over').onclick = overview; $('play').onclick = play;
$('late').onclick = () => { if (!isToday()) return toast('Tomorrow hasn’t started, so you can’t be late yet.'); const n = nowMin(), k = plan.blocks.filter(b => !b.item.done && b.s < n).length; if (!k) return toast('You’re on time. Nothing to move.'); change(d => { P.late(d, n); d.mine = true; }, plan.blocks.length ? 'Day moved to start from now' : ''); goLive(); };
const setDay = w => { which = w; dayKey = key(w); edit = null; live = false; visit = null; stopPlay(); refresh(); const b = plan.blocks[0]; if (w === 0 && !day().sample) goLive(); else sweep(b ? b.s : 480, 1500); };
$('today').onclick = () => which !== 0 && setDay(0); $('tomorrow').onclick = () => which !== 1 && setDay(1);
$('pins').onclick = e => { const b = e.target.closest('button'); if (b) goPlace(+b.dataset.p); };
let DL = null; window.claude?.use?.('downloads').then(d => { DL = d; $('cal').hidden = !d; }).catch(() => {}); if (window.claude?.use) $('cal').hidden = true;
// the picture for a Status: your town, and your route under it
let mood = 1108, blob = null, purl = null, kind = 'film', vblob = null, vurl = null, job = 0;
const titleText = () => $('title').value.trim() || 'My day';
async function picture(peek) {
  document.querySelectorAll('#mood button').forEach(b => b.setAttribute('aria-pressed', +b.dataset.m === mood)); await document.fonts.load('60px Dela'); await document.fonts.load('700 40px Albert');
  const mood_ = peek ? 1108 : mood, w = 1080, h = 1920, c = document.createElement('canvas'), g = c.getContext('2d'); c.width = w; c.height = h; const B = plan.blocks, max = 7, rows = B.length > max ? B.slice(0, max - 1) : B, more = B.length - rows.length, rh = 74, ph = 150 + (rows.length + (more ? 1 : 0)) * rh, top = h - ph;
  if (town) { const shot = town.still(1080, 1500, mood_); const y = Math.min(0, top - 1330); g.drawImage(shot, 0, Math.max(-60, y + 60)); g.fillStyle = '#ffc21a'; } else { g.fillStyle = '#08182a'; g.fillRect(0, 0, w, h); }
  g.textBaseline = 'alphabetic'; g.fillStyle = '#fff'; g.shadowColor = 'rgba(4,18,30,.35)'; g.shadowBlur = 40; g.font = '400 172px Dela'; let fs = 172; while (fs > 70 && (g.font = `400 ${fs}px Dela`, g.measureText(titleText()).width > w - 128)) fs -= 6; g.fillText(titleText(), 64, 236); g.font = '700 46px Albert'; g.fillText(label(dayKey), 72, 312); g.shadowBlur = 0; g.shadowColor = 'transparent';
  g.fillStyle = '#ffc21a'; g.fillRect(0, top, w, ph); g.fillStyle = '#15171c'; g.fillRect(0, top + 16, w, 9); g.fillRect(0, top + 34, w, 9);
  const x = 262, y0 = top + 104; g.fillStyle = '#15171c'; g.fillRect(x - 6, y0, 12, (rows.length + (more ? 1 : 0) - 1) * rh);
  rows.forEach((b, i) => { const y = y0 + i * rh; g.fillStyle = '#15171c'; g.beginPath(); g.arc(x, y, 19, 0, 7); g.fill(); g.fillStyle = b.item.done ? '#15171c' : '#fff'; g.beginPath(); g.arc(x, y, 9, 0, 7); g.fill(); g.fillStyle = '#15171c'; g.font = '700 42px Albert'; g.textAlign = 'right'; g.fillText(P.hm(b.s), x - 48, y + 15); g.textAlign = 'left'; g.font = '750 46px Albert'; let t = b.item.text; const lim = w - x - 48 - 56; if (g.measureText(t).width > lim) { while (t && g.measureText(t + '…').width > lim) t = t.slice(0, -1); t = t.trimEnd() + '…'; } g.fillText(t, x + 48, y + 16); });
  if (more) { const y = y0 + rows.length * rh; g.beginPath(); g.arc(x, y, 12, 0, 7); g.fill(); g.font = '700 42px Albert'; g.fillText(`and ${more} more`, x + 48, y + 15); }
  g.font = '400 34px Dela'; g.textAlign = 'right'; g.fillStyle = '#fff'; g.shadowColor = 'rgba(4,18,30,.5)'; g.shadowBlur = 24; g.fillText('Daytown', w - 56, top - 40); g.shadowBlur = 0; g.textAlign = 'left';
  if (peek) return c.toDataURL('image/jpeg', .85);
  blob = await new Promise(r => c.toBlob(r, 'image/jpeg', .9)); if (purl) URL.revokeObjectURL(purl); $('pic').src = purl = URL.createObjectURL(blob); }
window.__pic = picture;
const ideas = () => { const past = isToday() && nowMin() > 1080, school = plan.blocks.filter(b => /\b[A-Z]{3}\s?-?\d{3}\b/i.test(b.item.text)).length; return school >= 2 ? ['My classes', 'Pray for me', 'My day'] : past ? ['How my day went', 'I survived today', 'My day'] : which ? ['My day tomorrow', 'Tomorrow, don’t call me', 'My day'] : ['My day', 'Don’t call me today', 'Join me today']; };
async function film() { const me = ++job; vblob = null; $('save').disabled = true; $('vid').hidden = true; $('vid').pause(); $('making').hidden = false; const g = $('making').getContext('2d'), p = $('pct'); p.textContent = 'Filming your day'; 
  while (town.busy) await new Promise(r => setTimeout(r, 30)); if (me !== job) return;
  try { const b = await makeFilm({ town, blocks: plan.blocks, title: titleText(), date: label(dayKey), cancelled: () => me !== job, onProgress: (f, c) => { p.style.setProperty('--p', f.toFixed(3)); p.textContent = `Filming your day, ${Math.round(f * 100)}%`; g.drawImage(c, 0, 0, 360, 640); } }); if (me !== job) return; vblob = b; if (vurl) URL.revokeObjectURL(vurl); $('vid').src = vurl = URL.createObjectURL(b); $('vid').hidden = false; $('making').hidden = true; p.textContent = ''; p.style.setProperty('--p', 0); $('save').disabled = false; $('vid').play().catch(() => {}); }
  catch (e) { if (me !== job) return; console.warn(e); setKind('pic'); toast('This browser can’t make videos, so here’s a picture.'); } }
function setKind(k) { kind = k; job++; document.querySelectorAll('#kind button').forEach(b => b.setAttribute('aria-pressed', b.dataset.k === k)); const f = k === 'film'; $('mood').hidden = f; $('pic').hidden = f; $('vid').hidden = $('making').hidden = !f; $('pct').textContent = ''; $('pct').style.setProperty('--p', 0); $('save').textContent = f ? 'Save video' : 'Save picture'; $('save').disabled = false; if (f) film(); else { $('vid').pause(); const go = () => town?.busy ? setTimeout(go, 40) : picture(); go(); } }
$('share').onclick = () => { if (!plan.blocks.length) return toast('Add something first, then share it.'); $('out').value = P.toText(plan.blocks, `My day, ${label(dayKey)}`); $('out').hidden = true; const I = ideas(); $('title').value = I[0]; $('ideas').innerHTML = I.map(t => `<button type="button">${esc(t)}</button>`).join(''); $('sheet').showModal(); $('sheet').append($('toast')); $('kind').hidden = !(town && canFilm()); setKind(town && canFilm() ? 'film' : 'pic'); };
$('kind').onclick = e => { const b = e.target.closest('button'); if (b && b.dataset.k !== kind) setKind(b.dataset.k); };
$('ideas').onclick = e => { const b = e.target.closest('button'); if (b) { $('title').value = b.textContent; setKind(kind); } }; $('title').onchange = () => setKind(kind);
$('sheet').addEventListener('close', () => { job++; $('vid').pause(); });
$('sheet').addEventListener('close', () => document.body.append($('toast')));
$('mood').onclick = e => { const b = e.target.closest('button'); if (b) { mood = +b.dataset.m; picture(); } };
$('save').onclick = async () => { const isF = kind === 'film', blob_ = isF ? vblob : blob; if (!blob_) return; const name = `my-day-${dayKey}.${isF ? 'mp4' : 'jpg'}`, file = new File([blob_], name, { type: isF ? 'video/mp4' : 'image/jpeg' });
  try { if (window.claude?.use) { if (!DL) return toast(`Press and hold the ${isF ? 'video' : 'picture'} to save it.`); await DL.save({ filename: name, data: blob_ }); return toast('Saved. Now post it.'); } if (phone() && navigator.canShare?.({ files: [file] })) return await navigator.share({ files: [file] }); const a = document.createElement('a'); a.href = isF ? vurl : purl; a.download = name; a.click(); toast('Saved. Now post it.'); } catch (e) { if (e?.name !== 'AbortError') toast(`Press and hold the ${isF ? 'video' : 'picture'} to save it.`); } };
$('copy').onclick = async () => { try { await navigator.clipboard.writeText($('out').value); toast('Copied. Paste it to a friend.'); } catch { $('out').hidden = false; $('out').select(); toast('Press and hold the text to copy it.'); } };
$('cal').onclick = async () => { const data = P.toICS(plan.blocks, dayKey), filename = `daytown-${dayKey}.ics`; try { if (DL) await DL.save({ filename, data }); else { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([data], { type: 'text/calendar' })); a.download = filename; a.click(); } $('sheet').close(); toast('Open the file to add your day, with reminders.'); } catch { toast('The calendar file wasn’t saved.'); } };
$('how').onclick = null; $('shut').onclick = () => $('sheet').close(); $('sheet').onclick = e => e.target === $('sheet') && $('sheet').close();
addEventListener('keydown', e => { if (story?.on || e.target.closest('input,textarea,select,dialog') || e.metaKey || e.ctrlKey || e.altKey) return; if (e.key === 'ArrowRight' || e.key === 'ArrowDown') { e.preventDefault(); step(1); } else if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') { e.preventDefault(); step(-1); } else if (e.key === 'Escape') overview(); });
{ const c = $('town'); let p = null, wheelT = 0;
  c.onpointerdown = e => { c.setPointerCapture(e.pointerId); p = { x: e.clientX, y: e.clientY, px: e.clientX, m: 0, t: e.timeStamp, v: 0 }; };
  c.onpointermove = e => { if (!town) return; if (!p) { if (e.pointerType === 'mouse') { town.S.mx.to = e.clientX / innerWidth * 2 - 1; town.S.my.to = e.clientY / innerHeight * 2 - 1; const b = c.getBoundingClientRect(); c.style.cursor = town.pick(e.clientX - b.left, e.clientY - b.top) != null ? 'pointer' : 'grab'; } return; }
    const dx = e.clientX - p.px; p.px = e.clientX; p.m += Math.abs(dx); const a = dx / town.st.w * (town.st.mode === 'over' ? 3.2 : 2.2); p.v = a; if (p.m > 5) { town.st.drag = true; if (town.st.mode === 'over') { town.S.th.to -= a; } else town.S.off.to = clamp(town.S.off.to - a, -1.3, 1.3); } };
  c.onpointerup = c.onpointercancel = e => { if (!p || !town) return; if (p.m < 6 && Math.abs(e.clientY - p.y) < 8 && e.type === 'pointerup') { const b = c.getBoundingClientRect(), i = town.pick(e.clientX - b.left, e.clientY - b.top); if (i != null) goPlace(i); } else if (town.st.mode === 'over') town.S.th.to -= clamp(p.v * 9, -1, 1); town.st.drag = false; p = null; };
  c.addEventListener('wheel', e => { e.preventDefault(); if (!town) return; const d = (Math.abs(e.deltaY) > Math.abs(e.deltaX) ? e.deltaY : e.deltaX) * (e.deltaMode ? 16 : 1); live = false; stopPlay(); if (town.st.mode !== 'ride') ride(); anim = null; const s = $('scrub'); wheelTo = clamp((wheelTo ?? view) + d * .16, +s.min, +s.max); }, { passive: false }); }
let wheelTo = null;

// ---- start
$('load').querySelector('p').textContent = 'Waking the town up'; refresh();
let story = null; const inset = () => { if (story?.on) return; const phone = innerWidth <= 820, s = $('side').getBoundingClientRect(), d = $('dock').getBoundingClientRect(); town.st.inset = phone ? { l: 0, r: 0, t: 40, b: innerHeight - d.top } : { l: s.right, r: 0, t: 30, b: innerHeight - d.top }; town.st.w = innerWidth; };
try {
  town = await createTown($('town'), p => { $('road').firstElementChild.style.left = `calc(${p * 100}% - ${p * 44}px)`; }, { map: Object.values(store.days).some(d => d.mine) ? (m => m < 330 || m > 1150 ? 'night' : m < 470 ? 'dawn' : m < 740 ? 'morning' : m < 1000 ? 'afternoon' : 'dusk')(isToday() ? nowMin() : 480) : 'dawn' });
  const names = () => { inset(); $('live').textContent = phone() ? 'Now' : 'Back to now'; $('play').textContent = playing ? 'Stop' : W_.play(); $('over').textContent = town.st.mode === 'over' ? W_.ride() : W_.town(); }; names(); addEventListener('resize', names);
  let last = 0, night = null, tn = 0; const V = { x: 0, y: 0 };
  town.onframe = ({ W, H, L }) => { const t = performance.now(), dt = Math.min(.05, (t - last) / 1000); last = t;
    if (anim) { anim.t += dt * 1000 / anim.ms; if (anim.t >= 1) { view = anim.b; anim = null; } else view = anim.a + (anim.b - anim.a) * inout(anim.t); paint(); }
    else if (playing) { const c = current(view); view += dt * (c ? Math.max(14, c.item.min / 2.6) : 26); if (view >= playing.end) { view = playing.end; stopPlay(); } paint(); }
    else if (wheelTo != null) { view += (wheelTo - view) * (1 - Math.exp(-dt * 9)); if (Math.abs(wheelTo - view) < .1) { view = wheelTo; wheelTo = null; } paint(); }
    else if (live && t - tn > 1000) { tn = t; const was = current(view)?.item.id; view = nowMin(); paint(); const is = current(view)?.item.id; if (is && is !== was) chime(); }
    const n = L.night > .5; if (n !== night) { night = n; document.documentElement.classList.toggle('night', n); }
    const over = town.st.mode === 'over', pv = over && ready ? 1 : 0; if (shown.pv !== pv) { shown.pv = pv; $('pins').style.opacity = pv; $('pins').style.visibility = pv ? 'visible' : 'hidden'; }
    if (pv) { const q = P.PLACES.map((_, i) => ({ i, ...town.project(i) })), near = Math.min(...q.map(a => a.d)); q.forEach(a => { const e = pinEls[a.i], back = (a.d - near) / 18; const hw = e.offsetWidth / 2 + 8; a.x = clamp(a.x, hw, W - hw); e.style.transform = `translate(${a.x.toFixed(1)}px,${a.y.toFixed(1)}px) translate(-50%,-100%)`; e.style.zIndex = 100 - Math.round(a.d); e.style.opacity = clamp(1.25 - back * .55, .62, 1); }); } };
  let ready = false; const target = isToday() && !day().sample ? nowMin() : (plan.blocks[0]?.s ?? 480) + 95;
  town.st.busTo = STOPS[0] + .2; window.__town = town; window.__app = { set view(v) { view = v; anim = null; paint(); }, get view() { return view; }, goPlace, overview, goTo, plan: () => plan, ride };
  const mine = Object.values(store.days).some(d => d.mine);
  const enter = first => { inset(); $('today').blur(); if (first) { town.S.th.x = town.wrap(town.S.th.x); town.S.th.to = town.S.th.x; } live = isToday() && !day().sample; view = first ? town.st.min : calm ? target : 330; town.st.mode = 'over'; paint(); sweep(target, first ? 2600 : 4200); $('over').textContent = W_.ride(); setTimeout(() => { ready = true; shown = {}; paint(); }, calm ? 0 : 1500); if (first) setTimeout(() => $('new').focus({ preventScroll: true }), 900); };
  if (mine) enter(false); else { story = tell({ town, picture: () => picture(true), open: () => { story = null; enter(true); names(); } }); window.__story = story; const S = town.S, e = town.st.eye, l = town.st.look; ['ex', 'ey', 'ez'].forEach((k, i) => S[k].x = e[i] * 1.5); ['lx', 'ly', 'lz'].forEach((k, i) => S[k].x = l[i]); S.fov.x = town.st.fov; S.bus.x = town.st.busTo; }
  town.frame(performance.now()); town.start(); if (story) story.el.focus({ preventScroll: true });
  town.stream().then(() => { const st = story; if (st) (window.requestIdleCallback || setTimeout)(() => st.on && st.pic()); });
  $('load').classList.add('gone'); setTimeout(() => $('load')?.remove(), 1100);
} catch (e) { console.error(e); $('loadmsg').textContent = 'The 3D town couldn’t open on this device, but the planner still works.'; setTimeout(() => $('load').classList.add('gone'), 1800); $('tools').hidden = true; ride(); }
