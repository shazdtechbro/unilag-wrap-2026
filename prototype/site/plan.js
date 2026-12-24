// The day planner: plain functions, no page code, so it can be tested on its own.
export const PLACES = [
  { id: 'home',  name: 'Home',    at: 'at home',         min: 30, words: 'home|hostel|hall|clean|laundry|wash|cook|tidy|sweep|iron|sleep|nap|rest|shower|bath|pack|chores?|dishes|wake|pray|prayer|devotion|journal|dress' },
  { id: 'study', name: 'Library', at: 'at the library',  min: 60, words: 'read|study|revis\\w+|chapter|assignment|homework|class|lecture|code|coding|write|writing|essay|project|exam|course|research|practice|report|test|quiz|lab|practical|seminar|presentation|registration|clearance|slides|design|build|work|learn|debug|deploy|tutorial' },
  { id: 'calls', name: 'Calls',   at: 'at the call shop', min: 20, words: 'call|phone|ring|text|reply|email|emails|message|messages|meeting|meet|zoom|interview|standup|whatsapp|bank|apply|application' },
  { id: 'eat',   name: 'Eat',     at: 'at the food spot', min: 45, words: 'eat|cafe\\w*|caf\u00e9|canteen|buka|shawarma|suya|amala|noodles|breakfast|lunch|dinner|brunch|food|snack|coffee|tea|jollof|rice|supper|meal' },
  { id: 'shop',  name: 'Market',  at: 'at the market',   min: 45, words: 'market|cab|taxi|keke|shuttle|bus|transport|buy|shop|shopping|groceries|errands?|pick up|pickup|collect|barber|haircut|salon|tailor|post|deliver|delivery|pharmacy|print|repair|fuel' },
  { id: 'move',  name: 'Court',   at: 'on the court',    min: 45, words: 'gym|sports?|field|run|running|walk|jog|workout|exercise|football|basketball|ball|train|training|stretch|yoga|swim|cycle|match|tennis|press ups|pushups' },
  { id: 'fun',   name: 'Beach',   at: 'at the beach',    min: 60, words: 'beach|movie|film|game|games|gaming|friends|party|hang|hangout|chill|relax|music|series|show|visit|date|birthday|church|wedding|play|gist' },
];
const RX = PLACES.map(p => new RegExp('\\b(' + p.words + ')\\b', 'i'));
const CAMPUS = /\b(course (advis[eo]r|rep)|lecturers?|supervisor|hod|department|faculty|dli|lecture|classes|class)\b/i, RIDE = /\b(cab|taxi|keke|shuttle|bus|trek)\b/i;
export const guess = t => { if (CAMPUS.test(t)) return 1; if (/\b[A-Z]{3}\s?-?\d{3}\b/i.test(t) && !/\bbuy|call\b/i.test(t)) return 1; let best = 1, pos = 1e9; const order = [3, 5, 2, 4, 6, 0, 1]; for (const i of order) { const m = RX[i].exec(t); if (m && m.index < pos) { pos = m.index; best = i; } } return best; };
export const hm = m => { m = ((Math.round(m) % 1440) + 1440) % 1440; return String(Math.floor(m / 60)).padStart(2, '0') + ':' + String(m % 60).padStart(2, '0'); };
export const dur = m => { m = Math.round(m); const h = Math.floor(m / 60), r = m % 60; return h ? h + 'h' + (r ? ' ' + r + 'm' : '') : r + ' min'; };
const clock = (h, m, ap) => { h = +h; m = +(m || 0); if (m > 59) return null; if (ap) { if (h < 1 || h > 12) return null; h = h % 12 + (/p/i.test(ap) ? 12 : 0); } return h > 23 ? null : h * 60 + m; };
let seq = 0; export const uid = () => Date.now().toString(36) + (seq++).toString(36) + Math.random().toString(36).slice(2, 5);
export function parse(line) {
  let s = ' ' + line.replace(/[*_~]/g, '').replace(/[()]/g, ' ').replace(/^\s*(?:[-•–]|\d+[.)])\s+/, '').trim() + ' ', fixed = null, min = null, m;
  const T = '(\\d{1,2})(?::(\\d{2}))?\\s*(am|pm)?';
  // "9 to 10:30am", "14:00-15:00"
  if ((m = new RegExp('\\s(?:from\\s+)?' + T + '\\s*(?:-|–|to|until|till)\\s*' + T + '(?=[\\s,.)])', 'i').exec(s)) && (m[2] || m[3] || m[5] || m[6])) {
    let a = clock(m[1], m[2], m[3] || (m[6] && +m[1] <= +m[4] && +m[4] !== 12 ? m[6] : m[6] && +m[4] === 12 ? 'am' : m[6] ? 'am' : '')), b = clock(m[4], m[5], m[6] || m[3]); if (a != null && b != null) { if (b <= a) b += 720; if (b > a && b <= 1440 && b - a <= 840) { fixed = a; min = b - a; s = s.replace(m[0], ' '); } } }
  if (fixed == null && (m = /\s(?:at\s+|by\s+|@\s*)?(\d{1,2})(?:[:.](\d{2}))?\s*(am|pm)(?=[\s,.)])/i.exec(s) || /\s(?:at\s+|by\s+|@\s*)?(\d{1,2}):(\d{2})(?=[\s,.)])/.exec(s) || /\s(?:at|@)\s*(\d{1,2})()(?=[\s,.)])/i.exec(s))) { const bare = !m[3] && !m[2]; let t = clock(m[1], m[2], m[3]); if (t != null) { if (bare && t < 420) t += 720; fixed = t; s = s.replace(m[0], ' '); } }
  if (min == null) { if ((m = /\s\(?(?:for\s+)?(\d+(?:\.\d+)?)\s*(?:h|hr|hrs|hour|hours)\s*(?:(?:and\s+)?(\d{1,2})\s*(?:m|min|mins|minutes)?)?\)?(?=[\s,.])/i.exec(s))) { min = Math.round(m[1] * 60) + +(m[2] || 0); s = s.replace(m[0], ' '); }
    else if ((m = /\s\(?(?:for\s+)?(\d{1,3})\s*(?:m|min|mins|minute|minutes)\)?(?=[\s,.])/i.exec(s))) { min = +m[1]; s = s.replace(m[0], ' '); }
    else if ((m = /\s(?:for\s+)?(?:an hour|1hr)(?=[\s,.])/i.exec(s))) { min = 60; s = s.replace(m[0], ' '); } else if ((m = /\s(?:for\s+)?half an hour(?=[\s,.])/i.exec(s))) { min = 30; s = s.replace(m[0], ' '); } }
  let text = s.replace(/\s+/g, ' ').replace(/^[\s,.;:–-]+|[\s,;:–-]+$/g, '').replace(/\(\s*\)/g, '').trim(); if (!text) return null;
  text = text[0].toUpperCase() + text.slice(1); const place = guess(text);
  return { id: uid(), text: text.slice(0, 90), min: Math.min(840, Math.max(5, min || (RIDE.test(text) ? 20 : /advis[eo]r|lecturer|hod/i.test(text) ? 30 : PLACES[place].min))), place, fixed, after: null, done: false, at: null };
}
export const parseMany = t => t.split(/\n|;/).filter(l => l.trim() && !/^\s*\*.*\*\s*$/.test(l) && !/^Planned (in|with) /i.test(l) && !/^\W*(mon|tues?|wed(nes)?|thur?s?|fri|sat(ur)?|sun)(day)?\W*$/i.test(l)).map(parse).filter(Boolean).slice(0, 40);
export const fresh = () => ({ items: [], start: 420, end: 1320, gap: 10 });
// Fixed times stay put. Everything else takes the earliest gap it fits, in list order.
export function schedule(day) {
  const busy = [], out = [], left = [];
  for (const i of day.items) { const t = i.done && i.at != null ? i.at : i.fixed; if (t != null) { const b = { item: i, s: t, e: t + i.min, clash: false }; for (const o of busy) if (b.s < o.e && o.s < b.e && !i.done && !o.item.done) b.clash = o.clash = true; busy.push(b); out.push(b); } }
  const place = i => { let t = Math.max(day.start, i.after ?? 0); for (;;) { const hit = busy.filter(b => t < b.e + day.gap && b.s < t + i.min + (b.s > t ? day.gap : 0)).sort((a, b) => b.e - a.e)[0]; if (!hit) break; t = Math.ceil((hit.e + day.gap) / 5) * 5; if (t > 1440) break; } return t; };
  for (const i of day.items) { if ((i.done && i.at != null) || i.fixed != null) continue; const t = place(i); if (t + i.min > day.end) { left.push(i); continue; } const b = { item: i, s: t, e: t + i.min, clash: false }; busy.push(b); out.push(b); }
  out.sort((a, b) => a.s - b.s || a.e - b.e); return { blocks: out, left };
}
export function late(day, now) { const { blocks } = schedule(day), n = Math.ceil(now / 5) * 5; for (const b of blocks) if (!b.item.done && b.s < n) { if (b.item.fixed != null) b.item.fixed = null; b.item.after = n; } for (const i of day.items) if (!i.done && i.fixed == null) i.after = Math.max(i.after ?? 0, n); return day; }
export const toText = (blocks, title) => `*${title}*\n` + blocks.map(b => `${hm(b.s)} ${b.item.text} (${dur(b.item.min).replace(' min', 'm')})`).join('\n') + '\n\nPlanned in Daytown';
const esc = s => s.replace(/[\\;,]/g, c => '\\' + c).replace(/\n/g, '\\n');
export function toICS(blocks, key) { const d = key.replace(/-/g, ''), p = m => m >= 1440 ? '235900' : hm(m).replace(':', '') + '00', stamp = new Date().toISOString().replace(/[-:]|\.\d+/g, '');
  return ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Daytown//EN', ...blocks.flatMap(b => ['BEGIN:VEVENT', `UID:${b.item.id}-${d}@daytown`, `DTSTAMP:${stamp}`, `DTSTART:${d}T${p(b.s)}`, `DTEND:${d}T${p(b.e)}`, `SUMMARY:${esc(b.item.text)}`, 'BEGIN:VALARM', 'ACTION:DISPLAY', `DESCRIPTION:${esc(b.item.text)}`, 'TRIGGER:-PT5M', 'END:VALARM', 'END:VEVENT']), 'END:VCALENDAR', ''].join('\r\n'); }
// Where the bus is at a given minute: parked at a stop, or on the road to the next one
export function busAt(blocks, min, home = 0) { let cur = null; for (let k = 0; k < blocks.length; k++) { const b = blocks[k], pe = k ? blocks[k - 1].e : -1e9, leave = Math.max(b.s - 12, Math.min(pe, b.s - 4)); if (min >= leave) cur = b; } return cur ? cur.item.place : home; }
