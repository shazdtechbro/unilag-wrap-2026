// The town: loads the Blender mesh + baked light, drives sky, water, bus and camera.
import * as THREE from './a/three.module.min.js';
const TAU = Math.PI * 2, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, t) => a + (b - a) * t;
const wrap = a => ((a + Math.PI) % TAU + TAU) % TAU - Math.PI;
export const STOPS = [...Array(7)].map((_, i) => i * TAU / 7);
const roadR = t => 12.6 + .45 * Math.sin(2 * t + .6) + .28 * Math.sin(3 * t + 2.1);
const at = (t, r, y) => new THREE.Vector3(r * Math.cos(t), y, -r * Math.sin(t));
const hex = h => new THREE.Color(h);                       // -> linear
// Light keys through the day. min = minutes after midnight
const KEYS = [
  { min: 0,    map: 'night',     top: '#040a1a', mid: '#0a1c38', hor: '#1b4066', sea: '#061a2c', shal: '#0f5a68', sun: [ .5, .7, .4], sc: '#a9c4ee', si: .75, amb: '#46638f', ai: 1.0, ex: 2.1, tint: [1.12, 1.0, .84], glow: 1.6, cl: .10, star: 1 },
  { min: 318,  map: 'night',     top: '#040a1a', mid: '#0a1c38', hor: '#1b4066', sea: '#061a2c', shal: '#0f5a68', sun: [ .5, .7, .4], sc: '#a9c4ee', si: .75, amb: '#46638f', ai: 1.0, ex: 2.1, tint: [1.12, 1.0, .84], glow: 1.6, cl: .10, star: 1 },
  { min: 392,  map: 'dawn',      top: '#1f6cc0', mid: '#8cc4e8', hor: '#ffe2b0', sea: '#12657f', shal: '#5cc4bc', sun: [ .93, .2, -.33], sc: '#ffd9a4', si: 1.4, amb: '#a9bccb', ai: .8, ex: 1.08, tint: [.95, 1.04, .98], glow: .8, cl: .55, star: 0 },
  { min: 560,  map: 'morning',   top: '#0f62c8', mid: '#4ba3ea', hor: '#c4e8fb', sea: '#0a6c93', shal: '#3fd0c4', sun: [ .62, .59, -.52], sc: '#fff0d0', si: 1.9, amb: '#a9c4e6', ai: .8, ex: .86, tint: [1.02, 1, .96], glow: .0, cl: .8, star: 0 },
  { min: 900,  map: 'afternoon', top: '#0b59c0', mid: '#3f9be8', hor: '#bfe5fb', sea: '#08678f', shal: '#38cdc3', sun: [-.56, .77, -.32], sc: '#fff4dc', si: 1.9, amb: '#a9c4e6', ai: .8, ex: .84, tint: [1.02, 1, .96], glow: .0, cl: .8, star: 0 },
  { min: 1105, map: 'dusk',      top: '#154a90', mid: '#6d9fc6', hor: '#ffc56e', sea: '#0f4f6e', shal: '#46a9a6', sun: [-.93, .17, .34], sc: '#ffc382', si: 1.5, amb: '#a3a9b0', ai: .8, ex: 1.08, tint: [.96, 1.04, 1.0], glow: 1.1, cl: .6, star: 0 },
  { min: 1190, map: 'night',     top: '#040a1a', mid: '#0a1c38', hor: '#1b4066', sea: '#061a2c', shal: '#0f5a68', sun: [ .5, .7, .4], sc: '#a9c4ee', si: .75, amb: '#46638f', ai: 1.0, ex: 2.1, tint: [1.12, 1.0, .84], glow: 1.6, cl: .10, star: .9 },
  { min: 1440, map: 'night',     top: '#040a1a', mid: '#0a1c38', hor: '#1b4066', sea: '#061a2c', shal: '#0f5a68', sun: [ .5, .7, .4], sc: '#a9c4ee', si: .75, amb: '#46638f', ai: 1.0, ex: 2.1, tint: [1.12, 1.0, .84], glow: 1.6, cl: .10, star: 1 },
].map(k => ({ ...k, top: hex(k.top), mid: hex(k.mid), tint: new THREE.Vector3(...k.tint), hor: hex(k.hor), sea: hex(k.sea), shal: hex(k.shal), sc: hex(k.sc), amb: hex(k.amb), sun: new THREE.Vector3(...k.sun).normalize() }));

const TONE = `
vec3 tone(vec3 c){                                   // soft shoulder that keeps hue
  float p=max(c.r,max(c.g,c.b)); if(p>.62){ float d=.38; float n=1.-d*d/(p+d-.62); c*=n/p; float g=1.-1./(.12*(p-n)+1.); c=mix(c,vec3(n),g);} 
  return mix(c*12.92,1.055*pow(max(c,vec3(0.)),vec3(1./2.4))-.055,step(.0031308,c)); }`;

const GRADE = `vec3 grade(vec3 c){ float l=dot(c,vec3(.2126,.7152,.0722)); c=max(mix(vec3(l),c,1.12),vec3(0.)); return .2*pow(c/.2,vec3(1.2)); }`;
const SKYF = `vec3 skyc(float y){ y=clamp(y,0.,1.); vec3 a=mix(uHor,uMid,smoothstep(0.,.11,y)); return mix(a,uTop,smoothstep(.05,.42,y)); }`;
// undo bl/pack.py: inflate, re-join the split bytes, add the differences back up
async function unpack(b64, meta) {
  const z = Uint8Array.from(atob(b64), c => c.charCodeAt(0)), d = new Uint8Array(await new Response(new Blob([z]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).arrayBuffer());
  let size = 0; for (const k of meta.order) { const m = meta[k]; size = size + 3 & ~3; m.v = size; size += m.n * 20; size = size + 3 & ~3; m.i = size; size += m.t * m.w; }
  const buf = new ArrayBuffer(size + 4), u8 = new Uint8Array(buf); let q = 0;
  for (const k of meta.order) { const m = meta[k], n = m.n, s = new Int16Array(buf, m.v, n * 10);
    for (const c of [0, 1, 2, 4, 5]) { let v = 0; for (let i = 0; i < n; i++) { const e = d[q + i] | d[q + n + i] << 8; v = v + ((e >> 1) ^ -(e & 1)) & 65535; s[i * 10 + c] = v; } q += n * 2; }
    for (let c = 0; c < 8; c++) { let v = 0; for (let i = 0; i < n; i++) { v = v + d[q + i] & 255; u8[m.v + i * 20 + 12 + c] = v; } q += n; }
    const t = m.t, I = m.w === 4 ? new Uint32Array(buf, m.i, t) : new Uint16Array(buf, m.i, t); let hw = 0; for (let i = 0; i < t; i++) { const e = d[q + i] | d[q + t + i] << 8 | d[q + 2 * t + i] << 16; const v = hw - e; I[i] = v; if (v >= hw) hw = v + 1; } q += t * 4; }
  return buf; }

export async function createTown(canvas, onProgress, opts = {}) {
  const small = Math.min(innerWidth, innerHeight) < 600 || (navigator.deviceMemory || 8) < 4;
  const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
  
  const meta = await (await fetch('a/town.json')).json(), light = await (await fetch('a/light.json')).json();
  const names = ['dawn', 'morning', 'afternoon', 'dusk', 'night'], startMap = opts.map || 'dawn';
  // first: the model, the ground and one light. The other lights stream in while people look around.
  let got = 0; const FIRST = ['a/town_geo.json', 'a/ground.webp', `a/town_${startMap}_1024.webp`, `a/ground_${startMap}_1024.webp`], total = FIRST.reduce((n, f) => n + (light.size[f] || 0), 0);
  const grab = async (u, count) => { const r = await fetch(u); if (!r.ok) throw Error(u); if (!count || !r.body) return r.blob(); const rd = r.body.getReader(), parts = []; for (;;) { const { done, value } = await rd.read(); if (done) break; parts.push(value); got += value.length; onProgress(Math.min(1, got / total)); } return new Blob(parts, { type: u.endsWith('webp') ? 'image/webp' : '' }); };
  const blobs = await Promise.all(FIRST.map(f => grab(f, true))); const bin = await unpack(JSON.parse(await blobs[0].text()).data, meta);

  const R = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
  R.outputColorSpace = THREE.LinearSRGBColorSpace; R.setPixelRatio(Math.min(devicePixelRatio, small ? 2 : 2)); R.autoClear = false;
  const tex = async (blob, mip) => { const b = await createImageBitmap(blob, { imageOrientation: 'flipY', colorSpaceConversion: 'none', premultiplyAlpha: 'none' }); const t = new THREE.Texture(b); t.flipY = false; t.colorSpace = THREE.NoColorSpace; t.generateMipmaps = mip; t.minFilter = mip ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter; t.anisotropy = mip ? 8 : 1; t.needsUpdate = true; R.initTexture(t); b.close?.(); return t; };
  const albedo = await tex(blobs[1], true), maps = {};
  const put = async (n, t, g) => { const o = maps[n], a = await tex(t, false), b = await tex(g, true); maps[n] = { town: a, ground: b, st: light.scale['town_' + n], sg: light.scale['ground_' + n] }; if (o) setTimeout(() => { o.town.dispose(); o.ground.dispose(); }, 100); };
  await put(startMap, blobs[2], blobs[3]);
  const have = n => maps[n] || maps[{ dawn: 'dusk', dusk: 'dawn', morning: 'afternoon', afternoon: 'morning', night: 'dusk' }[n]] || maps[startMap];
  const load = async (n, r) => put(n, ...await Promise.all([grab(`a/town_${n}_${r}.webp`), grab(`a/ground_${n}_${r}.webp`)]));
  const slow = navigator.connection && (navigator.connection.saveData || /2g|3g/.test(navigator.connection.effectiveType || ''));
  async function stream() { const at = names.indexOf(startMap), order = names.map((_, i) => names[(at + i) % names.length]); for (const n of order.slice(1)) { try { await load(n, 1024); } catch {} } if (!small && !slow) for (const n of order) { while (api.busy) await new Promise(r => setTimeout(r, 300)); try { await load(n, 2048); } catch {} } api.full = true; }

  // ---- shared uniforms
  const U = { T: { value: 0 }, uMix: { value: 0 }, uEx: { value: 1 }, uGlow: { value: 0 }, uTop: { value: new THREE.Color }, uHor: { value: new THREE.Color }, uMid: { value: new THREE.Color }, uCl: { value: 0 }, uSun: { value: new THREE.Vector3(0, 1, 0) }, uSunC: { value: new THREE.Color }, uAmb: { value: new THREE.Color }, uSea: { value: new THREE.Color }, uShal: { value: new THREE.Color }, uStar: { value: 0 }, uFlip: { value: 0 }, uCam: { value: new THREE.Vector3 }, uRefl: { value: null }, uRes: { value: new THREE.Vector2 }, uMoon: { value: 0 } };
  const mat = (vs, fs, extra = {}, o = {}) => new THREE.ShaderMaterial({ vertexShader: vs, fragmentShader: fs, uniforms: { ...U, ...extra }, ...o });
  const geo = (m, n) => { const g = new THREE.BufferGeometry, ib = (k, C, s) => { const b = new THREE.InterleavedBuffer(C, s); return b; };
    const i16 = ib(0, new Int16Array(bin, m.v, m.n * 10), 10), u16 = ib(0, new Uint16Array(bin, m.v, m.n * 10), 10), u8 = ib(0, new Uint8Array(bin, m.v, m.n * 20), 20), i8 = ib(0, new Int8Array(bin, m.v, m.n * 20), 20);
    g.setAttribute('position', new THREE.InterleavedBufferAttribute(i16, 3, 0)); g.setAttribute('uvl', new THREE.InterleavedBufferAttribute(u16, 2, 4, true)); g.setAttribute('col', new THREE.InterleavedBufferAttribute(u8, 4, 12, true)); g.setAttribute('nrm', new THREE.InterleavedBufferAttribute(i8, 4, 16, true));
    g.setIndex(new THREE.BufferAttribute(m.w === 4 ? new Uint32Array(bin, m.i, m.t) : new Uint16Array(bin, m.i, m.t), 1)); return g; };
  const scene = new THREE.Scene, world = new THREE.Group; scene.add(world);
  const add = (o, p = world) => { o.frustumCulled = false; o.matrixAutoUpdate = true; p.add(o); return o; };
  const CLIP = `if(uFlip>.5 && vW.y<-.03) discard;`;

  // ---- baked town + ground
  const lm = { mA: { value: null }, mB: { value: null }, sA: { value: new THREE.Vector3 }, sB: { value: new THREE.Vector3 } }, lg = { mA: { value: null }, mB: { value: null }, sA: { value: new THREE.Vector3 }, sB: { value: new THREE.Vector3 }, alb: { value: albedo } };
  const LIGHT = `vec3 a=texture2D(mA,vU).rgb,b=texture2D(mB,vU).rgb; vec3 L=mix(a*a*sA,b*b*sB,uMix);`;
  const town = add(new THREE.Mesh(geo(meta.Town), mat(`
    attribute vec2 uvl; attribute vec4 col; attribute vec4 nrm; uniform float T; varying vec2 vU; varying vec3 vC,vW; varying float vG;
    void main(){ vec3 p=position/500.; float s=col.a; p.x+=s*.07*sin(T*1.3+p.x*.6+p.z*.4); p.y+=s*.05*sin(T*1.7+p.z*.7); p.z+=s*.05*cos(T*1.1+p.x*.5);
      vU=uvl; vC=col.rgb*col.rgb; vG=max(0.,nrm.w); vW=p; gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.); }`, `
    precision highp float; uniform sampler2D mA,mB; uniform vec3 sA,sB; uniform float uMix,uEx,uGlow,uFlip; uniform vec3 uHor,uCam; varying vec2 vU; varying vec3 vC,vW; varying float vG; ${TONE} ${GRADE}
    void main(){ ${CLIP} ${LIGHT} vec3 c=grade(vC*L*uEx); c=mix(c,vec3(1.,.70,.36)*1.15,clamp(vG*uGlow,0.,1.)*.92);
      gl_FragColor=vec4(tone(c),1.); }`, lm)));
  const landG = (() => { const N = 150, w = 48, P = [], Q = [], I = [], ss = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
    for (let j = 0; j <= N; j++) for (let i = 0; i <= N; i++) { const x = -w / 2 + w * i / N, y = -w / 2 + w * j / N, r = Math.hypot(x, y), t = Math.atan2(y, x), c = 18 + .75 * Math.sin(2 * t + 1) + .5 * Math.sin(5 * t + .4) + .35 * Math.sin(3 * t); let z = .6 + 2 * (1 - ss(3, 6.3, r)); if (r > c - 2.6) z = .6 - .65 * ss(c - 2.6, c, r); if (r > c) z = -.05 - 1.6 * ss(c, c + 3.2, r); P.push(x * 500, z * 500, -y * 500); Q.push(i / N, j / N); }
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { if (Math.hypot(-w / 2 + w * (i + .5) / N, -w / 2 + w * (j + .5) / N) > 23) continue; const a = j * (N + 1) + i, b = a + 1, c = a + N + 1, d = c + 1; I.push(a, b, d, a, d, c); }
    const g = new THREE.BufferGeometry; g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uvl', new THREE.Float32BufferAttribute(Q, 2)); g.setIndex(I); return g; })();
  add(new THREE.Mesh(landG, mat(`
    attribute vec2 uvl; varying vec2 vU; varying vec3 vW; void main(){ vec3 p=position/500.; vU=uvl; vW=p; gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.); }`, `
    precision highp float; uniform sampler2D mA,mB,alb; uniform vec3 sA,sB; uniform float uMix,uEx,uFlip; uniform vec3 uHor,uCam; varying vec2 vU; varying vec3 vW; ${TONE} ${GRADE}
    void main(){ ${CLIP} ${LIGHT} vec3 k=texture2D(alb,vU).rgb; k=pow(k,vec3(2.2)); vec3 c=grade(k*L*uEx); gl_FragColor=vec4(tone(c),1.); }`, lg)));

  // ---- things that move, lit live
  const live = () => mat(`
    attribute vec4 col; attribute vec4 nrm; varying vec3 vC,vN,vW; varying float vG; void main(){ vec4 w=modelMatrix*vec4(position/500.,1.); vW=w.xyz; vC=col.rgb*col.rgb; vN=mat3(modelMatrix)*nrm.xyz; vG=max(0.,nrm.w); gl_Position=projectionMatrix*viewMatrix*w; }`, `
    precision highp float; uniform vec3 uSun,uSunC,uAmb; uniform float uGlow,uFlip,soft; varying vec3 vC,vN,vW; varying float vG; ${TONE} ${GRADE}
    void main(){ if(uFlip>.5 && vW.y>.0) {} vec3 n=normalize(vN); float d=dot(n,uSun); d=mix(max(d,0.),d*.5+.5,soft); vec3 c=grade(vC*(uSunC*d*.72+uAmb*(.62+.38*n.y))); c=mix(c,vec3(1.,.74,.42)*1.2,clamp(vG*uGlow,0.,1.)*.9); gl_FragColor=vec4(tone(c),1.); }`, { soft: { value: 0 } });
  const bus = new THREE.Group; world.add(bus); const busM = add(new THREE.Mesh(geo(meta.Bus), live()), bus);
  const canoe = add(new THREE.Mesh(geo(meta.Canoe), live())); const cm = live(); cm.uniforms.soft.value = 1; const clouds = [].map(c => { const m = add(new THREE.Mesh(geo(meta.Cloud0), cm)); m.scale.setScalar(c[3]); m.userData = c; return m; });
  const flat = (fs, o) => mat(`varying vec2 vU; void main(){ vU=uv*2.-1.; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`, `precision highp float; uniform float uGlow,uStar,uMix; varying vec2 vU; void main(){${fs}}`, {}, { transparent: true, depthWrite: false, ...o });
  const pq = (w, h) => new THREE.PlaneGeometry(w, h).rotateX(-Math.PI / 2);
  const shade = add(new THREE.Mesh(pq(2.9, 1.65), flat(`float d=1.-smoothstep(.35,1.,length(pow(abs(vU),vec2(2.4)))); gl_FragColor=vec4(.05,.05,.12,d*.5);`)), bus); shade.position.y = .018; shade.renderOrder = 1;
  const beams = add(new THREE.Mesh(pq(4.6, 2.4), flat(`float x=vU.x*.5+.5; float w=mix(.16,.95,x); float e=1.-smoothstep(w*.35,w,abs(vU.y)); gl_FragColor=vec4(vec3(1.,.82,.5)*e*pow(1.-x,1.5)*.55*clamp(uGlow-.6,0.,1.),1.);`, { blending: THREE.AdditiveBlending })), bus); beams.position.set(3.4, .03, 0); beams.renderOrder = 2;

  // ---- people: limbs are tagged in the mesh, the shader swings them
  const LIT = `uniform vec3 uSun,uSunC,uAmb; uniform float uGlow,uFlip;`;
  const figure = () => mat(`
    attribute vec4 col; attribute vec4 nrm; uniform float ph,amp,armL,armR,nod,bob; varying vec3 vC,vN; varying float vH;
    void rx(inout vec3 p,inout vec3 n,float y,float a){ float c=cos(a),s=sin(a); p.y-=y; p=vec3(p.x,p.y*c-p.z*s,p.y*s+p.z*c); p.y+=y; n=vec3(n.x,n.y*c-n.z*s,n.y*s+n.z*c); }
    void main(){ vec3 p=position/4000.,n=nrm.xyz; float k=col.a,w=sin(ph)*amp; vH=p.y;
      if(k>.1&&k<.3) rx(p,n,.36,w*.75); else if(k>.3&&k<.5) rx(p,n,.36,-w*.75); else if(k>.5&&k<.7) rx(p,n,.615+bob,-w*.8+armL); else if(k>.7&&k<.9) rx(p,n,.615+bob,w*.8+armR); else if(k>.9){ float c=cos(nod),s=sin(nod); p.xz=mat2(c,-s,s,c)*p.xz; n.xz=mat2(c,-s,s,c)*n.xz; p.y+=.012*sin(ph*2.+1.); }
      p.y+=abs(cos(ph))*.035*amp+bob*0.; vec4 q=modelMatrix*vec4(p,1.); vC=col.rgb*col.rgb; vN=mat3(modelMatrix)*n; gl_Position=projectionMatrix*viewMatrix*q; }`, `
    precision highp float; ${LIT} uniform float lamp; varying vec3 vC,vN; varying float vH; ${TONE} ${GRADE}
    void main(){ vec3 n=normalize(vN); float d=max(dot(n,uSun),0.); float w=dot(n,uSun)*.5+.5; vec3 L=uSunC*(d*.62+w*.16)+uAmb*(.66+.34*n.y)+vec3(1.,.62,.3)*lamp*clamp(uGlow-.5,0.,1.)*(.35+.3*n.y); gl_FragColor=vec4(tone(grade(vC*L*(.72+.28*smoothstep(.0,.35,vH)))),1.); }`, { ph: { value: 0 }, amp: { value: 0 }, armL: { value: 0 }, armR: { value: 0 }, nod: { value: 0 }, bob: { value: 0 }, lamp: { value: .8 } });
  const gcache = {}; const G = n => gcache[n] ||= geo(meta[n], n); const people = [];
  const blobG = new THREE.PlaneGeometry(.62, .62).rotateX(-Math.PI / 2), blobM = flat(`float d=pow(max(0.,1.-length(vU)),1.4); gl_FragColor=vec4(.02,.03,.06,d*.55);`);
  const person = (kind, o) => { const m = add(new THREE.Mesh(G(kind), figure())); m.scale.setScalar(o.s || .84); const b = add(new THREE.Mesh(blobG, blobM)); b.renderOrder = 1; const p = { m, b, u: m.material.uniforms, seed: people.length * 1.37, ...o }; people.push(p); return p; };
  const STAND = ['P5', 'P2', 'P6', 'P0', 'P4', 'P3', 'P1'], SIT = ['S0', 'S2', 'S1', 'S3']; let a1 = 0, a2 = 0;
  const nearStop = (x, z) => { const a = Math.atan2(-z, x); let k = 0; STOPS.forEach((t, i) => { if (Math.abs(wrap(a - t)) < Math.abs(wrap(a - STOPS[k]))) k = i; }); return k; };
  for (const q of meta.spots) { const st5 = nearStop(q.p[0], q.p[2]); const ball = st5 === 5 && !q.sit; const kind = q.hat === 'sand' || q.hat === 'white' || q.hat === 'orange' ? 'P7' : q.sit ? SIT[a2++ % 4] : STAND[a1++ % 7]; person(kind, { type: ball ? 'ball' : q.sit ? 'sit' : 'idle', x: q.p[0], y: q.p[1], z: q.p[2], a: q.a, arm: q.arm, stop: st5 }); }
  // walkers on both pavements, a jogger on the beach
  for (let i = 0; i < 13; i++) person(['P0', 'P4', 'P1', 'P5', 'P6', 'P2', 'P3'][i % 7], { type: 'walk', th: i * 2.399, dir: i % 2 ? 1 : -1, off: i % 3 ? -1.2 : 1.13, v: .55 + (i * 37 % 10) * .028 });
  person('P6', { type: 'walk', th: 4.4, dir: 1, beach: 1, v: 1.7 });
  const players = people.filter(p => p.type === 'ball'); const ballM = live(); ballM.vertexShader = ballM.vertexShader.replace('500.', '4000.'); const hoopBall = add(new THREE.Mesh(G('Ball'), ballM));
  const local = (i, lx, ly, up) => { const t = STOPS[i] - Math.PI / 2, c = Math.cos(t), s = Math.sin(t); return new THREE.Vector3(c * lx - s * (9 + ly), .6 + up, -(s * lx + c * (9 + ly))); };
  const hoop = local(5, 0, -1.55, 2.1), pa = new THREE.Vector3, pb = new THREE.Vector3; const face = (m, a) => { m.rotation.y = a - Math.PI / 2; };
  // model faces -z; heading angle a is measured like th
  const headTo = a => a + Math.PI / 2 - Math.PI; 
  function crowd() {
    people.forEach((p, i) => { const u = p.u, t = T + p.seed; let x = p.x, y = p.y, z = p.z, a = p.a;
      if (p.type === 'walk') { const r = p.beach ? 16.3 : roadR(p.th) + p.off; p.th += p.dir * p.v * p.dt / r; x = r * Math.cos(p.th); z = -r * Math.sin(p.th); y = p.beach ? .6 - .65 * (k => k * k * (3 - 2 * k))(clamp((r - (18 + .75 * Math.sin(2 * p.th + 1) + .5 * Math.sin(5 * p.th + .4) + .35 * Math.sin(3 * p.th)) + 2.6) / 2.6)) : .605; a = p.th + p.dir * Math.PI / 2; u.ph.value = t * p.v * 9.2; u.amp.value = p.beach ? 1.25 : .82; if (p.beach) { u.armL.value = u.armR.value = .9; } u.nod.value = Math.sin(t * .5) * .3; }
      else if (p.type === 'sit') { u.nod.value = Math.sin(t * .6) * .35 + Math.sin(t * .23) * .2; u.armR.value = .55 + Math.max(0, Math.sin(t * .7)) * .5; u.armL.value = .5; u.ph.value = t * .8; }
      else if (p.type === 'ball') { u.nod.value = 0; }
      else { const wave = p.arm > .6 ? 2.5 + Math.sin(t * 5) * .28 : Math.max(0, Math.sin(t * .45 + i)) > .86 ? 2.4 + Math.sin(t * 9) * .3 : .12 + Math.sin(t * 1.1) * .12; u.armR.value += (wave - u.armR.value) * .12; u.armL.value = .1 - Math.sin(t * 1.1) * .1; u.nod.value = Math.sin(t * .55 + i) * .4; u.ph.value = t * 1.2; }
      p.m.position.set(x, y, z); face(p.m, a); p.b.position.set(x, y + .02, z); });
    // three on the court: dribble, shoot, catch
    if (players.length) { const cyc = (T * .42) % 3, k = Math.floor(cyc), f = cyc - k, A = players[k % players.length], B = players[(k + 1) % players.length]; pa.set(A.x, A.y, A.z); pb.set(B.x, B.y, B.z);
      players.forEach((p, i) => { const mv = Math.sin(T * 1.7 + i * 2.1) * .16; p.m.position.x = p.x + mv; p.m.position.z = p.z + Math.cos(T * 1.3 + i) * .14; p.b.position.x = p.m.position.x; p.b.position.z = p.m.position.z; const tgt = p === A || f > .6 ? hoop : A.m.position; face(p.m, Math.atan2(-(tgt.z - p.m.position.z), tgt.x - p.m.position.x)); p.u.ph.value = T * 6 + i; p.u.amp.value = .35; const up = p === A ? (f < .34 ? .75 + Math.abs(Math.sin(T * 9)) * .35 : f < .62 ? 2.7 : .4) : p === B && f > .74 ? 2.2 : .5; p.u.armL.value += (up - p.u.armL.value) * .2; p.u.armR.value += (up - p.u.armR.value) * .2; if (p === A && f > .34 && f < .52) p.m.position.y = p.y + Math.sin((f - .34) / .18 * Math.PI) * .28; });
      const h = v3b.copy(hoop); if (f < .34) { hoopBall.position.copy(A.m.position); const d = v3c.copy(hoop).sub(A.m.position).setY(0).normalize(); hoopBall.position.addScaledVector(d, .3); hoopBall.position.y = A.y + .12 + Math.abs(Math.cos(T * 9)) * .42; } else if (f < .66) { const q = (f - .34) / .32; hoopBall.position.copy(A.m.position).setY(A.y + 1.05).lerp(h, q); hoopBall.position.y += Math.sin(q * Math.PI) * 1.05; } else { const q = (f - .66) / .34; hoopBall.position.copy(h).lerp(pb.setY(B.y + .5), q); hoopBall.position.y = q < .5 ? h.y - (h.y - B.y - .12) * (q * 2) ** 2 : B.y + .12 + Math.sin((q - .5) * Math.PI) * .45; } }
  }
  const v3b = new THREE.Vector3, v3c = new THREE.Vector3;

  // ---- inside the clock: gears turned by the time of day
  const works = new THREE.Group; world.add(works); const inner = () => mat(`
    attribute vec4 col; attribute vec4 nrm; varying vec3 vC,vN,vW; varying float vG; void main(){ vec4 w=modelMatrix*vec4(position/4000.,1.); vW=w.xyz; vC=col.rgb*col.rgb; vN=mat3(modelMatrix)*nrm.xyz; vG=max(0.,nrm.w); gl_Position=projectionMatrix*viewMatrix*w; }`, `
    precision highp float; uniform vec3 uHor,uSunC,uCam; uniform float uMoon; varying vec3 vC,vN,vW; varying float vG; ${TONE} ${GRADE}
    void main(){ vec3 n=normalize(vN),c=vec3(0.); vec3 sky=mix(vec3(1.,.90,.70),vec3(1.,.72,.40),uMoon); for(int i=0;i<2;i++){ vec3 d=vec3(0.,6.93,i==0?-.74:.74)-vW; float l=length(d); c+=sky*(max(dot(n,d/l),0.)*.8+.2)*(.62/(.35+l*l)); } vec3 q=vec3(0.,7.4,0.)-vW; float l=length(q); c+=vec3(1.,.66,.34)*(max(dot(n,q/l),0.)*.7+.3)*.28/(.16+l*l);
      vec3 h=normalize(normalize(uCam-vW)+normalize(vec3(0.,6.93,-.74)-vW)); vec3 o=grade(vC*c*.95)+vec3(1.,.9,.7)*pow(max(dot(n,h),0.),42.)*.35*step(.02,1.-vG); o=mix(o,sky*1.12,vG*.94); gl_FragColor=vec4(tone(o),1.); }`);
  const wm = inner(); add(new THREE.Mesh(G('Room'), wm), works); const gears = [['G0', 0, 6.93, 0.02, 1, 30], ['G1', .43, 7.28, .15, -1, 16], ['G2', -.47, 7.20, .10, -1, 13], ['G4', .45, 6.42, -.17, -1, 20], ['G3', -.40, 6.52, -.08, -1, 10], ['G2', .10, 6.36, .30, 1, 13], ['G3', -.12, 7.44, -.30, 1, 10], ['G1', -.46, 6.50, .36, 1, 16]].map(([n, x, y, z, d, t]) => { const m = add(new THREE.Mesh(G(n), wm), works); m.position.set(x, y, z); m.userData = { d, t }; return m; });
  const keeper = person('P3', { type: 'idle', s: .52, x: -.42, y: 6.30, z: -.10, a: 0, arm: .9, keeper: 1 }); works.add(keeper.m); keeper.b.visible = false; works.visible = false;

  // clock hands: they always show the time you are looking at
  const hands = [], hm = new THREE.MeshBasicMaterial({ color: '#17161a' });
  for (let k = 0; k < 4; k++) { const f = new THREE.Group; f.rotation.y = k * Math.PI / 2; const c = new THREE.Group; c.position.set(0, 6.93, -1.1); f.add(c); world.add(f);
    const h = new THREE.Mesh(new THREE.BoxGeometry(.075, .42, .03).translate(0, .17, 0), hm), m = new THREE.Mesh(new THREE.BoxGeometry(.05, .62, .03).translate(0, .26, -.02), hm); c.add(h, m); c.add(new THREE.Mesh(new THREE.CylinderGeometry(.06, .06, .07, 16).rotateX(Math.PI / 2), hm)); hands.push([h, m]); }

  // birds
  const birds = add(new THREE.Mesh((() => { const g = new THREE.BufferGeometry, p = [], id = []; for (let i = 0; i < 9; i++) for (const s of [-1, 1]) { p.push(0, 0, .12, 0, 0, -.1, s * .42, .0, -.06); for (let k = 0; k < 3; k++) id.push(i, k === 2 ? 1 : 0, s); } g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('id3', new THREE.Float32BufferAttribute(id, 3)); return g; })(),
    mat(`attribute vec3 id3; uniform float T; void main(){ float i=id3.x,a=T*.11+i*.09+sin(i*7.)*.05,r=11.+sin(i*3.)*1.6; vec3 p=position; p.y+=id3.y*.28*sin(T*7.+i*2.); float c=cos(-a),s=sin(-a); p.xz=mat2(c,-s,s,c)*p.xz; p+=vec3(r*cos(a),9.8+sin(i*5.)*.7+sin(T*.6+i)*.25,r*sin(a)); gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.); }`, `precision highp float; uniform float uStar; void main(){ if(uStar>.5) discard; gl_FragColor=vec4(.16,.17,.22,1.); }`, {}, { side: THREE.DoubleSide })));

  // lamp halos
  const halo = new THREE.Points(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(meta.lamps.flat(), 3)), mat(`uniform vec2 uRes; void main(){ vec4 m=modelViewMatrix*vec4(position,1.); gl_Position=projectionMatrix*m; gl_PointSize=min(uRes.y*3.4/-m.z,320.); }`, `precision highp float; uniform float uGlow; void main(){ float d=length(gl_PointCoord*2.-1.); float a=pow(max(0.,1.-d),2.6); gl_FragColor=vec4(vec3(1.,.68,.32)*a*.5*clamp(uGlow-.35,0.,1.),1.); }`, {}, { transparent: true, blending: THREE.AdditiveBlending, depthWrite: false })); add(halo);

  // ---- sky
  const sky = new THREE.Mesh(new THREE.SphereGeometry(300, 48, 24), mat(`varying vec3 vD; void main(){ vD=position; vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.); gl_Position=p.xyww; }`, `
    precision highp float; uniform vec3 uTop,uMid,uHor,uSun,uSunC; uniform float uStar,T,uMoon,uCl; varying vec3 vD; ${TONE} ${SKYF}
    float h31(vec3 p){ p=fract(p*.1031); p+=dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z); }
    float h21(vec2 p){ vec3 q=fract(p.xyx*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
    float ns(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*f*(f*(f*6.-15.)+10.); return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y); }
    float fbm(vec2 p){ float a=.5,s=0.; for(int i=0;i<5;i++){ s+=a*ns(p); p=mat2(1.6,1.2,-1.2,1.6)*p; a*=.5; } return s; }
    void main(){ vec3 d=normalize(vD); float y=max(d.y,0.); vec3 c=skyc(y); float s=max(dot(d,uSun),0.);
      c+=uSunC*(pow(s,6.)*.10+pow(s,40.)*.30)*(1.-uMoon*.85);
      if(uStar>.01){ vec3 q=d*150.,i=floor(q); float r=h31(i); vec3 f=fract(q)-.5; c+=step(.990,r)*smoothstep(.30,.0,length(f))*(.6+.4*sin(T*1.6+r*900.))*uStar*smoothstep(.02,.3,d.y)*1.1; }
      c+=mix(vec3(1.,.95,.82),vec3(.92,.95,1.),uMoon)*smoothstep(mix(.9988,.9991,uMoon),mix(.9992,.9994,uMoon),s)*1.6;
      // clouds: a real layer overhead, lit from the sun's side
      if(d.y>.015){ vec2 p=d.xz/(d.y+.16)*1.15+vec2(T*.006,0.); float n=fbm(p*1.3+fbm(p*2.)*.35),m=fbm((p+uSun.xz*.10)*1.3+fbm(p*2.)*.35); float k=smoothstep(.50,.74,n)*smoothstep(.015,.12,d.y)*uCl; float lit=clamp(.62+(n-m)*3.2,0.,1.);
        vec3 cc=mix(mix(uMid,vec3(.62,.68,.76),.4)*.86,mix(vec3(1.),uSunC*.62,.38),lit)*mix(1.,.16,uMoon); c=mix(c,cc,k*.94); }
      gl_FragColor=vec4(tone(c),1.); }`, {}, { side: THREE.BackSide, depthWrite: false })); sky.frustumCulled = false; sky.renderOrder = -5; scene.add(sky);

  // ---- sea, with a live mirror of the town
  const mirror = new THREE.WebGLRenderTarget(4, 4, { samples: small ? 2 : 4 });
  U.uRefl.value = mirror.texture;
  const sea = new THREE.Mesh(new THREE.CircleGeometry(290, 96).rotateX(-Math.PI / 2).translate(0, -.03, 0), mat(`varying vec3 vW; void main(){ vW=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`, `
    precision highp float; uniform vec3 uTop,uMid,uHor,uSea,uShal,uSun,uSunC,uCam; uniform sampler2D uRefl; uniform vec2 uRes; uniform float T,uMoon; varying vec3 vW; ${TONE} ${SKYF}
    float n2(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); vec4 h=fract(sin(vec4(0.,1.,57.,58.)+dot(i,vec2(1.,57.)))*43758.5453); return mix(mix(h.x,h.y,f.x),mix(h.z,h.w,f.x),f.y); }
    void main(){ vec3 V=uCam-vW; float D=length(V); V/=D; vec2 p=vW.xz; float r=length(p),t=atan(-p.y,p.x);
      float coast=18.+.75*sin(2.*t+1.)+.5*sin(5.*t+.4)+.35*sin(3.*t); float d=r-coast;
      float far=exp(-D*.018); vec2 q=p*.55; float a=n2(q+vec2(T*.35,T*.12)),b=n2(q*2.3-vec2(T*.3,-T*.42)),c2=n2(q*5.1+T*.5);
      vec2 g=(vec2(a+b*.5,n2(q.yx+vec2(-T*.27,T*.31))+c2*.35)-.72)*far; vec3 N=normalize(vec3(g.x*.32,1.,g.y*.32));
      float F=.03+.97*pow(1.-max(dot(N,V),0.),5.4);
      vec2 uv=gl_FragCoord.xy/uRes+g*vec2(.045,.075); vec4 m=texture2D(uRefl,uv); vec3 rf=pow(m.rgb,vec3(2.2));
      vec3 Rv=reflect(-V,N); vec3 sk=skyc(Rv.y+.05);
      vec3 body=mix(uShal,uSea,smoothstep(.2,8.5,d+g.x*1.6)); body*=.86+.28*a;
      vec3 c=mix(body,mix(sk,rf,m.a),clamp(F*.85+m.a*.10,0.,1.));
      vec3 H=normalize(V+uSun); float sp=pow(max(dot(N,H),0.),mix(260.,90.,uMoon)); c+=uSunC*sp*1.5*(.3+far);
      float w=n2(p*1.7+T*.15)*.9; float f1=smoothstep(.16,.0,abs(d-.35-.42*sin(T*.55+t*3.)-w*.35)),f2=smoothstep(.10,.0,abs(d-1.55-.5*sin(T*.42+t*4.+2.)-w*.6))*.55; float edge=smoothstep(.35,.0,d-.05-.2*sin(T*.55+t*3.));
      float foam=clamp((f1+f2)*(.45+.7*c2)+edge*.55,0.,1.); vec3 fo=mix(uSunC*.5,vec3(1.),.7)*(1.-uMoon*.72); c=mix(c,fo,foam*.85);
      c=mix(uHor,c,clamp(exp(-max(D-80.,0.)*.0055),0.,1.)); float al=mix(.62,1.,smoothstep(.0,3.6,d)); gl_FragColor=vec4(tone(c),clamp(max(al,foam),0.,1.)); }`, {}, { transparent: true })); sea.renderOrder = 0; sea.frustumCulled = false; scene.add(sea);

  // ---- camera rig: everything is a critically damped spring, so any move can be interrupted
  const cam = new THREE.PerspectiveCamera(34, 1, .5, 700); const S = {}; const sp = (n, v, w) => S[n] = { x: v, v: 0, to: v, w };
  sp('th', .42, 2.1); sp('r', 74, 1.7); sp('h', 46, 1.7); sp('lr', 0, 2); sp('lh', 1.8, 2); sp('fov', 30, 2); sp('bus', .3, 2.6); sp('lane', -.42, 4); sp('head', 0, 4.5); sp('off', 0, 5); sp('il', 0, 3); sp('ir', 0, 3); sp('ib', 0, 3); sp('it', 0, 3); for (const k of ['ex', 'ey', 'ez', 'lx', 'ly', 'lz']) sp(k, 0, 7); sp('mx', 0, 3); sp('my', 0, 3);
  const step = (s, dt) => { const w = s.w, f = 1 + 2 * dt * w, oo = w * w, d = 1 / (f + dt * dt * oo), x = (f * s.x + dt * s.v + dt * dt * oo * s.to) * d; s.v = (s.v + dt * oo * (s.to - s.x)) * d; s.x = x; };
  const st = { mode: 'over', min: 420, place: null, dir: 1, inset: { l: 0, b: 0, r: 0, t: 0 }, spin: 0 };
  let W = 1, H = 1; const size = () => { const b = canvas.getBoundingClientRect(); W = Math.max(1, b.width); H = Math.max(1, b.height); R.setSize(W, H, false); const p = R.getPixelRatio(); U.uRes.value.set(W * p, H * p); const q = small ? .6 : .85; mirror.setSize(Math.round(W * p * q), Math.round(H * p * q)); };
  new ResizeObserver(size).observe(canvas); size();

  const A = new THREE.Color; const col = (u, a, b, t) => u.value.copy(a).lerp(b, t);
  function setLight(min) { let i = 0; while (i < KEYS.length - 2 && KEYS[i + 1].min <= min) i++; const a = KEYS[i], b = KEYS[i + 1]; let t = clamp((min - a.min) / (b.min - a.min)); t = t * t * (3 - 2 * t);
    const f = k => mix(a[k], b[k], t); col(U.uTop, a.top, b.top, t); col(U.uHor, a.hor, b.hor, t); col(U.uMid, a.mid, b.mid, t); U.uCl.value = f('cl'); col(U.uSea, a.sea, b.sea, t); col(U.uShal, a.shal, b.shal, t); U.uSunC.value.copy(a.sc).multiplyScalar(a.si).lerp(A.copy(b.sc).multiplyScalar(b.si), t); U.uAmb.value.copy(a.amb).multiplyScalar(a.ai).lerp(A.copy(b.amb).multiplyScalar(b.ai), t);
    U.uMix.value = t; U.uGlow.value = f('glow'); U.uStar.value = f('star'); U.uEx.value = 1; // exposure folded into the map scale, so two maps blend evenly
    const n = k => k.map === 'night' ? 1 : 0; const moon = mix(n(a), n(b), t); U.uMoon.value = moon > .5 ? 1 : 0; 
    if (n(a) !== n(b)) { const day = n(a) ? b : a, k = n(a) ? t : 1 - t; if (moon > .5) U.uSun.value.set(.5, .7 - k * .9, .4).normalize(); else U.uSun.value.copy(day.sun).setY(day.sun.y - (1 - k) * .55).normalize(); } else U.uSun.value.copy(a.sun).lerp(b.sun, t).normalize();
    const ma = have(a.map), mb = have(b.map); lm.mA.value = ma.town; lm.mB.value = mb.town; lm.sA.value.copy(a.tint).multiplyScalar(ma.st * a.ex); lm.sB.value.copy(b.tint).multiplyScalar(mb.st * b.ex); lg.mA.value = ma.ground; lg.mB.value = mb.ground; lg.sA.value.copy(a.tint).multiplyScalar(ma.sg * a.ex); lg.sB.value.copy(b.tint).multiplyScalar(mb.sg * b.ex);
    return { top: U.uTop.value, hor: U.uHor.value, night: moon }; }

  let last = 0, T = 0, filming = false; const v3 = new THREE.Vector3, api = {};
  function frame(now, force) {
    const dt = Math.max(0, Math.min(.05, (now - last) / 1000 || .016)); last = now; if (!calm || filming) T += dt; U.T.value = T;
    const L = setLight(st.min);
    // bus follows the plan along the road, shortest way round
    const B = S.bus; B.to = B.x + wrap((st.busTo ?? B.x) - B.x); const v = B.v; if (Math.abs(v) > .02) st.dir = v > 0 ? 1 : -1; S.lane.to = .42 * st.dir; S.head.to = S.head.x + wrap((st.dir > 0 ? Math.PI / 2 : -Math.PI / 2) - S.head.x);
    const wide = W / H, narrow = clamp((1.25 - wide) / .8);
    if (st.mode === 'story' && st.eye) { ['ex', 'ey', 'ez'].forEach((k, i) => S[k].to = st.eye[i]); ['lx', 'ly', 'lz'].forEach((k, i) => S[k].to = st.look[i]); S.fov.to = st.fov + narrow * 15; }
    else if (st.mode === 'story' && st.pose) { const p = st.pose; S.r.to = p.r * mix(1, p.far ? 1.62 : 1.42, narrow); S.h.to = p.h * mix(1, p.far ? 1.9 : 1.75, narrow); S.lr.to = p.lr; S.lh.to = p.lh; S.fov.to = p.fov; S.th.to = S.th.x + (p.th - S.th.x); }
    else if (st.mode === 'over') { S.r.to = mix(50, 88, narrow); S.h.to = mix(24, 52, narrow); S.lr.to = 0; S.lh.to = mix(2.2, 1.2, narrow); S.fov.to = 32; if (!st.drag && !calm) S.th.to += dt * .035; }
    else { const mv = clamp(Math.abs(v) * .9), beach = st.place === 6 ? 1 : 0; S.r.to = mix(27, 41, narrow) + mv * 7 + beach * 2.5; S.h.to = mix(5.2, 11.5, narrow) + mv * 5 + beach * 1.2; S.lr.to = 8.4 + beach * 1.6; S.lh.to = 2.9; S.fov.to = 33; S.off.to *= Math.exp(-dt * (st.drag ? 0 : .5)); const c = st.mode === 'place' ? STOPS[st.place] : (mv > .12 || st.place == null ? B.x : STOPS[st.place]); S.th.to = S.th.x + wrap(c + .05 + S.off.x - S.th.x); }
    for (const k in S) step(S[k], calm && !filming ? .5 : dt); if (filming) for (const k of ['th', 'r', 'h', 'lr', 'lh', 'fov']) { S[k].x = S[k].to; S[k].v = 0; } if (calm && !filming) for (const k in S) { S[k].x = S[k].to; S[k].v = 0; }
    const th = S.th.x + S.mx.x * .05; const free = st.mode === 'story' && st.eye; if (free) { cam.position.set(S.ex.x, S.ey.x, S.ez.x); v3.set(S.lx.x, S.ly.x, S.lz.x); const q = v3.distanceTo(cam.position) * .02; v3.x += S.mx.x * q * Math.cos(S.th.x); v3.y -= S.my.x * q; } else { cam.position.copy(at(th, S.r.x, S.h.x + S.my.x * 1.2)); v3.copy(at(th, S.lr.x, S.lh.x)); }
    const ins = Math.abs(cam.position.x) < 2.4 && Math.abs(cam.position.z) < 3.4 && cam.position.y > 5.4 && cam.position.y < 8.4; cam.near = ins ? .03 : .4; works.visible = ins; const inroom = ins && Math.abs(cam.position.z) < .8 && Math.abs(cam.position.x) < .8; hands.forEach(([h, m]) => { h.parent.visible = !inroom; }); cam.fov = S.fov.x; cam.aspect = wide;
    const I = st.inset; for (const [k, v] of [['il', I.l], ['ir', I.r], ['ib', I.b], ['it', I.t]]) { S[k].to = v; if (filming || calm || st.snap) { S[k].x = v; S[k].v = 0; } } st.snap = false; cam.setViewOffset(W, H, (S.ir.x - S.il.x) / 2, (S.ib.x - S.it.x) / 2, W, H); cam.lookAt(v3); cam.updateMatrixWorld(); U.uCam.value.copy(cam.position);
    const bt = B.x, br = roadR(bt) + S.lane.x; bus.position.copy(at(bt, br, .6)); bus.rotation.y = bt + S.head.x; busM.position.y = Math.abs(Math.sin(T * 13)) * .02 * clamp(Math.abs(v) * 4); busM.rotation.z = clamp(-(S.bus.to - S.bus.x) * .02 * st.dir, -.03, .03);
    const ct = STOPS[6] + .64; canoe.position.copy(at(ct, 21.6, -.1 + Math.sin(T * .9) * .05)); canoe.rotation.set(Math.sin(T * .8) * .05, ct + 1 + Math.sin(T * .3) * .08, Math.sin(T * 1.1) * .03);
    clouds.forEach((m, i) => { const c = m.userData; m.position.copy(at(c[0] + T * .008, c[1], c[2])); m.rotation.y = c[0]; const a = Math.abs(wrap(c[0] + T * .008 - S.th.x)); m.scale.setScalar(Math.max(.001, c[3] * 1.25 * clamp((a - 1.25) / .6))); });
    people.forEach(p => p.dt = calm && !filming ? 0 : dt); crowd(); gears.forEach(m => { m.rotation.z = m.userData.d * (st.min / 720) * TAU * 30 / m.userData.t * 1.5 + (m.userData.t % 5) * .1; });
    const mi = st.min; hands.forEach(([h, m]) => { h.rotation.z = (mi / 720) * TAU; m.rotation.z = (mi / 60) * TAU; });
    // mirror pass: flip the town, keep the camera
    if (works.visible) sea.visible = false; else {
    world.scale.y = -1; world.updateMatrixWorld(true); U.uFlip.value = 1; sea.visible = sky.visible = halo.visible = false; R.setRenderTarget(mirror); R.setClearColor(0, 0); R.clear(); R.render(scene, cam);
    world.scale.y = 1; world.updateMatrixWorld(true); U.uFlip.value = 0; sea.visible = sky.visible = halo.visible = true; }
    U.uFlip.value = 0; sea.visible = true; R.setRenderTarget(null); R.clear(); R.render(scene, cam);
    api.onframe?.({ W, H, L, moving: Math.abs(v) });
  }
  const project = (i) => { v3.copy(at(STOPS[i], 9, [5.2, 4.2, 3.2, 3.6, 3.4, 4.4, 4.6][i])); const d = v3.distanceTo(cam.position); v3.project(cam); return { x: (v3.x + 1) / 2 * W, y: (1 - v3.y) / 2 * H, d }; };
  const pick = (x, y) => { const n = new THREE.Vector3(x / W * 2 - 1, 1 - y / H * 2, .5).unproject(cam).sub(cam.position).normalize(), o = cam.position; const t = (2 - o.y) / n.y; if (t < 0) return null; const px = o.x + n.x * t, pz = o.z + n.z * t, r = Math.hypot(px, pz); if (r > 19 || r < 3.5) return null; const a = Math.atan2(-pz, px); let k = 0; STOPS.forEach((s, i) => { if (Math.abs(wrap(a - s)) < Math.abs(wrap(a - STOPS[k]))) k = i; }); return k; };
  // take over the renderer at another size, for a picture or a film, then hand it back
  function film(w, h) { const keep = { min: st.min, mode: st.mode, place: st.place, inset: st.inset, busTo: st.busTo, pose: st.pose, dir: st.dir }, pr = R.getPixelRatio(), hook = api.onframe, sv = {}; for (const k in S) sv[k] = { ...S[k] }; const T0 = T; let first = true, tt = last;
    api.onframe = null; api.busy = true; R.setPixelRatio(1); R.setSize(w, h, false); W = w; H = h; U.uRes.value.set(w, h); mirror.setSize(w / 2, h / 2); st.mode = 'story'; keep.eye = st.eye; st.eye = null;
    return { canvas, frame(k, inset, dt) { st.min = k.min; st.pose = k.pose; st.busTo = k.bus; st.inset = inset; st.place = null; S.mx.to = S.my.to = 0;
        const hard = { th: k.pose.th, r: 0, h: 0, lr: 0, lh: 0, fov: 0 }; // the path is already smooth, so follow it exactly
        filming = true; if (first) { S.bus.x = k.bus; S.bus.v = 0; S.lane.x = .42; S.head.x = Math.PI / 2; st.dir = 1; } S.mx.x = S.my.x = 0; tt += dt * 1000; last = tt - dt * 1000; frame(tt); first = false; filming = false; },
      end() { for (const k in S) Object.assign(S[k], sv[k]); Object.assign(st, keep); R.setPixelRatio(pr); size(); api.onframe = hook; api.busy = false; T = T0; last = performance.now(); frame(last + 16); } }; }
  const still = (w, h, min) => { const f = film(w, h); clouds.forEach(m => m.visible = false); f.frame({ min, bus: .42, pose: { th: .42, r: 84 / 1.62, h: 40 / 1.9, lr: 0, lh: -.5, fov: 31, far: 1 } }, { l: 0, r: 0, t: 0, b: 0 }, .016); const c = document.createElement('canvas'); c.width = w; c.height = h; c.getContext('2d').drawImage(canvas, 0, 0, w, h); clouds.forEach(m => m.visible = true); f.end(); return c; };
  let ema = 16, lastT = 0, chk = 0, scale = 1; const maxPR = R.getPixelRatio();
  const tune = t => { const d = t - lastT; lastT = t; if (d > 200 || d <= 0) return; ema += (d - ema) * .05; if (t - chk < 1500) return; chk = t; const was = scale; if (ema > 27) scale = Math.max(.5, scale * .84); else if (ema < 17.5 && scale < 1) scale = Math.min(1, scale * 1.07); if (was !== scale) { R.setPixelRatio(maxPR * scale); size(); } };
  const loop = t => { if (!api.busy && !api.stopped) tune(t); if (!document.hidden && !api.stopped && !api.busy) frame(t); requestAnimationFrame(loop); };
  Object.assign(api, { stream, local, still, film, st, S, frame, project, pick, start: () => requestAnimationFrame(loop), lightAt: setLight, wrap });
  return api;
}
