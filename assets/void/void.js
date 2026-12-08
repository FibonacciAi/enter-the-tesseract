import { VERT, FRAG } from './shader.js';

const $ = (id) => document.getElementById(id);
const canvas = $('gl');
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
const coarse = matchMedia('(hover: none) and (pointer: coarse)').matches;
const L = 4, R = 0.075, KW = 0.35;
const STORE = 'ett-void-fragments';

/* ---------- worlds ---------- */
const hex = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255);
const lin = (c) => c.map((v) => Math.pow(v, 2.2));
const WORLDS = [
  { name: 'Tesseract', note: 'Amber shelves and time-strands', dot: '#f3a953',
    beam: '#b86e2c', strand: '#ffd9a0', shelf: '#f3a953', fog: '#0c0603', skyA: '#140a04', skyB: '#000000', sun: '#ffcf8a',
    mod: [0, 0.25, 0, 0.2], irid: 0, shelfAmt: 1, fogD: 0.065 },
  { name: 'Sky', note: 'A sun wheeling over an open lattice', dot: '#9cc7ff',
    beam: '#8d9db5', strand: '#e8f1ff', shelf: '#ffd8b0', fog: '#22344d', skyA: '#16325a', skyB: '#b9876a', sun: '#fff1d6',
    mod: [1, 0, 0, 0.1], irid: 0, shelfAmt: 0.25, fogD: 0.045 },
  { name: 'Deep', note: 'Drowned towers and marine snow', dot: '#3fd6c0',
    beam: '#1e5a63', strand: '#7ff7e0', shelf: '#2dd4bf', fog: '#021417', skyA: '#03262b', skyB: '#000304', sun: '#7ff7e0',
    mod: [0, 1, 0, 0.35], irid: 0, shelfAmt: 0.4, fogD: 0.085 },
  { name: 'Heat', note: 'The lattice softened by heat', dot: '#ff7a3a',
    beam: '#ff8a4c', strand: '#fff0c8', shelf: '#ff5a1f', fog: '#2a0c02', skyA: '#5a1a04', skyB: '#0a0200', sun: '#ffd27a',
    mod: [0.6, 0.15, 1, 0.15], irid: 0, shelfAmt: 0.7, fogD: 0.06 },
  { name: 'Mainframe', note: 'Data running down every beam', dot: '#6dffa8',
    beam: '#183a2a', strand: '#8affc1', shelf: '#24ff8a', fog: '#010805', skyA: '#03140b', skyB: '#000000', sun: '#8affc1',
    mod: [0, 0.1, 0, 1], irid: 0, shelfAmt: 0.5, fogD: 0.06 },
  { name: 'Prism', note: 'Light bent into geometry', dot: '#d29bff',
    beam: '#bfb3ff', strand: '#ffffff', shelf: '#ff9ad5', fog: '#0b0618', skyA: '#1a0f3a', skyB: '#02010a', sun: '#ffffff',
    mod: [0.3, 0.3, 0, 0.3], irid: 0.85, shelfAmt: 0.5, fogD: 0.045 },
];
const KEYS = ['beam', 'strand', 'shelf', 'fog', 'skyA', 'skyB', 'sun'];
const palOf = (w) => {
  const o = {}; KEYS.forEach((k) => (o[k] = lin(hex(w[k]))));
  o.mod = w.mod.slice(); o.irid = w.irid; o.shelfAmt = w.shelfAmt; o.fogD = w.fogD; return o;
};
let worldIdx = 0;
let pal = palOf(WORLDS[0]);
let palTarget = palOf(WORLDS[0]);

const TRANSMISSIONS = [
  'Worldlines stable. Navigating the lattice.',
  'Every shelf a moment. Every moment a door.',
  'The lattice is turning through an axis you cannot see.',
  'Fifth axis aligned. Duration is now a direction.',
  'The strands remember what the pilot forgets.',
  'Time-strands resonating. Gravity may cross this boundary.',
  'Starlight bent into geometry. Hull humming.',
  'Deep structure resonance. Pressure nominal.',
];
const LORE = [
  'Fragment one. A beam is just a moment seen from the side.',
  'Fragment two. Slide along w and the beams thin out, then return. Nothing left; you moved.',
  'Fragment three. The strands are edges running straight into the fourth axis. You only ever see their cross-section.',
  'Fragment four. A tesseract has 32 edges and 24 square faces. This lattice repeats it without end.',
  'Fragment five. Turn the slice and a straight strand comes out slanted. The lattice did not bend; your view did.',
  'Fragment six. Every cell you fly through is a cube. Every cube is the shadow of a hypercube.',
  'Fragment seven. The archive is complete. The door was the shape of the room all along.',
];

/* ---------- gl ---------- */
const gl = canvas.getContext('webgl2', { antialias: false, alpha: false, powerPreference: 'high-performance', preserveDrawingBuffer: false });
if (!gl) { $('nogl').hidden = false; $('start').hidden = true; throw new Error('WebGL2 unavailable'); }
function sh(type, src) {
  const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s);
  if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s));
  return s;
}
const prog = gl.createProgram();
gl.attachShader(prog, sh(gl.VERTEX_SHADER, VERT));
gl.attachShader(prog, sh(gl.FRAGMENT_SHADER, FRAG));
gl.linkProgram(prog);
if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(prog));
gl.useProgram(prog);
const buf = gl.createBuffer();
gl.bindBuffer(gl.ARRAY_BUFFER, buf);
gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
const aPos = gl.getAttribLocation(prog, 'aPos');
gl.enableVertexAttribArray(aPos); gl.vertexAttribPointer(aPos, 2, gl.FLOAT, false, 0, 0);
const U = {};
['uRes', 'uTime', 'uPos', 'uCam', 'uR4', 'uW', 'uSteps', 'uFov', 'uFrag', 'uFlash', 'uWarp', 'cBeam', 'cStrand', 'cShelf', 'cFog', 'cSkyA', 'cSkyB', 'cSun', 'uMod', 'uIrid', 'uShelf', 'uFogD']
  .forEach((n) => (U[n] = gl.getUniformLocation(prog, n)));

/* ---------- math ---------- */
const v3 = { add: (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]], sc: (a, s) => [a[0] * s, a[1] * s, a[2] * s],
  dot: (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], len: (a) => Math.hypot(a[0], a[1], a[2]),
  cross: (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]],
  norm: (a) => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; },
  sub: (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]] };
function rotAxis(v, k, a) { // Rodrigues
  const c = Math.cos(a), s = Math.sin(a), kv = v3.cross(k, v), kd = v3.dot(k, v);
  return [v[0] * c + kv[0] * s + k[0] * kd * (1 - c), v[1] * c + kv[1] * s + k[1] * kd * (1 - c), v[2] * c + kv[2] * s + k[2] * kd * (1 - c)];
}
// 4x4 rotation, row-major for JS use; uploaded transposed (column-major)
function r4(axw, ayw, azw) {
  const mul = (A, B) => { const C = new Array(16).fill(0); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) for (let k = 0; k < 4; k++) C[i * 4 + j] += A[i * 4 + k] * B[k * 4 + j]; return C; };
  const plane = (i, a) => { const M = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]; const c = Math.cos(a), s = Math.sin(a);
    M[i * 4 + i] = c; M[i * 4 + 3] = -s; M[3 * 4 + i] = s; M[15] = c; return M; };
  return mul(plane(2, azw), mul(plane(1, ayw), plane(0, axw)));
}
const colMajor = (M) => new Float32Array([0, 1, 2, 3].flatMap((j) => [0, 1, 2, 3].map((i) => M[i * 4 + j])));
const roundL = (x) => x - L * Math.round(x / L);
function beamD(p, M, w) {
  const v = [p[0], p[1], p[2], w];
  const q = [0, 1, 2, 3].map((i) => M[i * 4] * v[0] + M[i * 4 + 1] * v[1] + M[i * 4 + 2] * v[2] + M[i * 4 + 3] * v[3]);
  const m = q.map(roundL); const r = R * (0.55 + 0.45 * Math.cos(Math.PI * m[3] / (0.5 * L)));
  return (Math.min(Math.hypot(m[1], m[2]), Math.hypot(m[0], m[2]), Math.hypot(m[0], m[1])) - r) * 0.94;
}

/* ---------- state ---------- */
const S = {
  mode: 'attract', paused: false, t: 0,
  pos: [2, 2, 2], f: v3.norm([0.35, 0.12, 1]), u: [0, 1, 0],
  speed: 0, boost: 0, w: 0.6, wVel: 0, ang: [0.0, 0.0, 0.0], angRate: reduce ? 0.004 : 0.012,
  yawIn: 0, pitchIn: 0, rollIn: 0, flash: 0, warp: 0, charge: 0, charging: false,
  frag: null, fragAge: 0, found: [], txTimer: 6, txIdx: 0,
  input: 'manual', tilt: false,
};
try { S.found = JSON.parse(localStorage.getItem(STORE) || '[]').filter((n) => Number.isInteger(n)).slice(0, 7); } catch { S.found = []; }

/* ---------- resolution / perf ---------- */
let scale = coarse ? 0.6 : 0.8, steps = coarse ? 72 : 96, frameMs = 16, lastAdjust = 0;
function resize() {
  const dpr = Math.min(devicePixelRatio || 1, 2);
  const w = Math.max(1, Math.round(innerWidth * dpr * scale)), h = Math.max(1, Math.round(innerHeight * dpr * scale));
  if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; gl.viewport(0, 0, w, h); }
}
addEventListener('resize', resize); resize();
const lockQ = new URLSearchParams(location.search).has('hq');
if (lockQ) { scale = 1; steps = 110; }
function adapt(now) {
  if (lockQ || now - lastAdjust < 700) return;
  lastAdjust = now;
  if (frameMs > 22 && scale > 0.34) { scale = Math.max(0.34, scale * 0.85); steps = Math.max(48, steps - 8); resize(); }
  else if (frameMs < 13 && scale < 1) { scale = Math.min(1, scale * 1.08); steps = Math.min(120, steps + 4); resize(); }
}

/* ---------- hud ---------- */
const fragsEl = $('frags');
for (let i = 0; i < 7; i++) fragsEl.appendChild(document.createElement('i'));
function drawFrags(popIdx = -1) {
  [...fragsEl.children].forEach((el, i) => { el.classList.toggle('on', i < S.found.length); el.classList.toggle('pop', i === popIdx); });
  fragsEl.setAttribute('aria-label', `${S.found.length} of 7 fragments recovered`);
}
drawFrags();
const dots = $('worldDots'), list = $('worldList');
WORLDS.forEach((w, i) => {
  const b = document.createElement('button'); b.type = 'button'; b.style.setProperty('--c', w.dot); b.title = `${i + 1} · ${w.name}`; b.setAttribute('aria-label', w.name);
  b.onclick = () => setWorld(i); dots.appendChild(b);
  const c = document.createElement('button'); c.type = 'button'; c.style.setProperty('--c', w.dot);
  c.innerHTML = `<b>${w.name}</b><span>${w.note}</span>`; c.onclick = () => setWorld(i); list.appendChild(c);
});
function setWorld(i) {
  worldIdx = (i + WORLDS.length) % WORLDS.length; palTarget = palOf(WORLDS[worldIdx]);
  $('worldName').textContent = WORLDS[worldIdx].name;
  [...dots.children, ...list.children].forEach((b, j) => b.setAttribute('aria-pressed', String(j % WORLDS.length === worldIdx)));
  if (!reduce) S.flash = Math.max(S.flash, 0.25);
}
setWorld(0);
let txHide = 0;
function say(text, hold = 4.5) { const el = $('tx'); el.innerHTML = text; el.classList.add('on'); txHide = hold; }

/* ---------- input: keyboard / mouse ---------- */
const keys = new Set();
addEventListener('keydown', (e) => {
  if (e.target.closest && e.target.closest('input,textarea')) return;
  const k = e.key.toLowerCase(); keys.add(k);
  if (S.mode !== 'fly') return;
  if (k >= '1' && k <= '6') setWorld(+k - 1);
  if (k === 'p' || k === 'escape') togglePause();
  if (k === 'c') recentre();
  if (k === ' ') { e.preventDefault(); S.charging = true; }
});
addEventListener('keyup', (e) => { const k = e.key.toLowerCase(); keys.delete(k); if (k === ' ') releaseRift(); });
addEventListener('blur', () => keys.clear());
let mouse = null;
canvas.addEventListener('pointermove', (e) => { if (e.pointerType === 'mouse') mouse = [e.clientX / innerWidth * 2 - 1, e.clientY / innerHeight * 2 - 1]; });
canvas.addEventListener('pointerleave', (e) => { if (e.pointerType === 'mouse') mouse = null; });
addEventListener('wheel', (e) => { if (S.mode === 'fly') S.wVel += Math.sign(e.deltaY) * Math.min(Math.abs(e.deltaY), 120) * 0.004; }, { passive: true });

/* ---------- input: touch ---------- */
const touches = new Map(); let drag = null, two = null;
canvas.addEventListener('pointerdown', (e) => {
  if (e.pointerType === 'mouse') return;
  canvas.setPointerCapture(e.pointerId); touches.set(e.pointerId, [e.clientX, e.clientY]);
  if (touches.size === 1) drag = { x0: e.clientX, y0: e.clientY, x: e.clientX, y: e.clientY };
  if (touches.size === 2) { drag = null; const ys = [...touches.values()].map((p) => p[1]); two = { y: (ys[0] + ys[1]) / 2 }; }
});
canvas.addEventListener('pointermove', (e) => {
  if (!touches.has(e.pointerId)) return; touches.set(e.pointerId, [e.clientX, e.clientY]);
  if (drag && touches.size === 1) { drag.x = e.clientX; drag.y = e.clientY; }
  if (two && touches.size === 2) { const ys = [...touches.values()].map((p) => p[1]); const y = (ys[0] + ys[1]) / 2; S.wVel += (y - two.y) * 0.01; two.y = y; }
});
const endTouch = (e) => { touches.delete(e.pointerId); if (touches.size === 0) { drag = null; two = null; } };
canvas.addEventListener('pointerup', endTouch); canvas.addEventListener('pointercancel', endTouch);
function hold(el, on, off) {
  el.addEventListener('pointerdown', (e) => { e.preventDefault(); el.setPointerCapture(e.pointerId); el.classList.add('held'); on(); });
  const up = () => { el.classList.remove('held'); off(); };
  el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up);
}
let boostHeld = false;
hold($('boostBtn'), () => (boostHeld = true), () => (boostHeld = false));
hold($('riftBtn'), () => (S.charging = true), () => releaseRift());

/* ---------- input: tilt ---------- */
let tiltRef = null, tiltNow = null;
async function enableTilt() {
  try {
    if (typeof DeviceOrientationEvent !== 'undefined' && DeviceOrientationEvent.requestPermission) {
      const r = await DeviceOrientationEvent.requestPermission(); if (r !== 'granted') { say('Tilt permission was not granted. Drag to steer instead.'); return; }
    }
    addEventListener('deviceorientation', (e) => { if (e.beta == null) return; tiltNow = [e.gamma || 0, e.beta || 0]; if (!tiltRef) tiltRef = tiltNow.slice(); });
    S.tilt = true;
  } catch { say('Tilt is not available here. Drag to steer instead.'); }
}

/* ---------- input: camera ---------- */
let face = null, video = $('cam'), faceRef = null, faceNow = null, lastVideoT = -1;
async function enableCamera() {
  say('Starting the camera. Look at the centre of the screen.', 6);
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'user', width: { ideal: 640 }, height: { ideal: 480 } }, audio: false });
    video.srcObject = stream; video.hidden = false; await video.play();
    const VER = '0.10.21';
    const mp = await import(`https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@${VER}/vision_bundle.mjs`);
    const fileset = await mp.FilesetResolver.forVisionTasks(`https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@${VER}/wasm`);
    face = await mp.FaceLandmarker.createFromOptions(fileset, {
      baseOptions: { modelAssetPath: new URL('../../mediapipe/face_landmarker.task', import.meta.url).href, delegate: 'GPU' },
      runningMode: 'VIDEO', numFaces: 1,
    });
    S.input = 'camera'; say('Spatial control locked. Move your head to steer. C resets your neutral pose.', 6);
  } catch (err) {
    const n = err && err.name;
    say(n === 'NotAllowedError' ? 'Camera permission denied. Flying with manual controls.' : n === 'NotFoundError' ? 'No camera found. Flying with manual controls.' : 'Camera not available here. Flying with manual controls.', 6);
    video.hidden = true; S.input = 'manual';
  }
}
function readFace(now) {
  if (!face || video.readyState < 2 || video.currentTime === lastVideoT) return;
  lastVideoT = video.currentTime;
  const r = face.detectForVideo(video, now);
  const lm = r && r.faceLandmarks && r.faceLandmarks[0];
  if (!lm) { faceNow = null; return; }
  const nose = lm[1], le = lm[33], re = lm[263];
  faceNow = [nose.x, nose.y, Math.atan2(re.y - le.y, re.x - le.x)];
  if (!faceRef) faceRef = faceNow.slice();
}

/* ---------- flight ---------- */
function recentre() {
  S.u = [0, 1, 0]; const f = S.f; S.f = v3.norm([f[0], f[1] * 0.2, f[2]]);
  faceRef = faceNow ? faceNow.slice() : null; tiltRef = tiltNow ? tiltNow.slice() : null;
  say('Neutral position reset.', 2.5);
}
function releaseRift() {
  if (!S.charging) return; S.charging = false;
  if (S.charge > 0.98) {
    S.warp = 1; S.w += L; S.flash = reduce ? 0.15 : 0.6; S.speed += 10;
    say('Rift complete. One cell along w. Local spacetime holding.', 3.5);
  }
  S.charge = 0;
}
function spawnFragment() {
  const M = r4(...S.ang); const right = v3.norm(v3.cross(S.u, S.f));
  for (let i = 0; i < 24; i++) {
    const p = v3.add(S.pos, v3.add(v3.sc(S.f, 14 + Math.random() * 10), v3.add(v3.sc(right, (Math.random() - 0.5) * 10), v3.sc(S.u, (Math.random() - 0.5) * 6))));
    if (beamD(p, M, S.w) > 0.7) { S.frag = p; S.fragAge = 0; return; }
  }
  S.frag = v3.add(S.pos, v3.sc(S.f, 16)); S.fragAge = 0;
}
function step(dt) {
  S.t += dt;
  // palette easing
  const k = 1 - Math.exp(-dt * 2.5);
  KEYS.forEach((c) => { for (let i = 0; i < 3; i++) pal[c][i] += (palTarget[c][i] - pal[c][i]) * k; });
  for (let i = 0; i < 4; i++) pal.mod[i] += (palTarget.mod[i] - pal.mod[i]) * k;
  ['irid', 'shelfAmt', 'fogD'].forEach((c) => (pal[c] += (palTarget[c] - pal[c]) * k));

  // the lattice keeps turning through the unseen axes
  S.ang[0] += S.angRate * dt * 1.0; S.ang[1] += S.angRate * dt * 0.61; S.ang[2] += S.angRate * dt * 0.37;

  let yaw = 0, pitch = 0, roll = 0, boost = 0;
  if (S.mode === 'attract') {
    yaw = Math.sin(S.t * 0.11) * 0.08; pitch = Math.sin(S.t * 0.07) * 0.04; S.speed += (1.1 - S.speed) * dt;
    S.w += dt * 0.05;
  } else {
    if (keys.has('a') || keys.has('arrowleft')) yaw -= 1;
    if (keys.has('d') || keys.has('arrowright')) yaw += 1;
    if (keys.has('w') || keys.has('arrowup')) pitch -= 1;
    if (keys.has('s') || keys.has('arrowdown')) pitch += 1;
    if (keys.has('q')) roll -= 1;
    if (keys.has('e')) roll += 1;
    if (keys.has('z')) S.wVel -= dt * 2.2;
    if (keys.has('x')) S.wVel += dt * 2.2;
    if (keys.has('shift')) boost = 1;
    if (boostHeld) boost = 1;
    const dz = (v, d = 0.08) => (Math.abs(v) < d ? 0 : (v - Math.sign(v) * d) / (1 - d));
    if (mouse && !yaw && !pitch) { yaw = dz(mouse[0]) * 1.1; pitch = dz(mouse[1]) * 0.9; }
    if (drag) { yaw += Math.max(-1, Math.min(1, (drag.x - drag.x0) / 90)); pitch += Math.max(-1, Math.min(1, (drag.y - drag.y0) / 90)); }
    if (S.tilt && tiltNow && tiltRef) { yaw += dz(Math.max(-1, Math.min(1, (tiltNow[0] - tiltRef[0]) / 25)), 0.12); pitch += dz(Math.max(-1, Math.min(1, (tiltNow[1] - tiltRef[1]) / 25)), 0.12); }
    if (S.input === 'camera' && faceNow && faceRef) {
      yaw += dz(Math.max(-1, Math.min(1, -(faceNow[0] - faceRef[0]) * 9)), 0.1);
      pitch += dz(Math.max(-1, Math.min(1, (faceNow[1] - faceRef[1]) * 9)), 0.1);
      roll += dz(Math.max(-1, Math.min(1, (faceNow[2] - faceRef[2]) * 3)), 0.12);
    }
    const target = 2.4 + boost * 5.5;
    S.speed += (target - S.speed) * Math.min(1, dt * (boost ? 2.2 : 1.2));
  }
  S.yawIn += (yaw - S.yawIn) * Math.min(1, dt * 6); S.pitchIn += (pitch - S.pitchIn) * Math.min(1, dt * 6); S.rollIn += (roll - S.rollIn) * Math.min(1, dt * 6);
  const right = v3.norm(v3.cross(S.u, S.f));
  const yr = S.yawIn * 1.25 * dt, pr = S.pitchIn * 1.0 * dt, rr = S.rollIn * 1.6 * dt;
  S.f = rotAxis(S.f, S.u, yr); S.f = rotAxis(S.f, right, pr); S.u = rotAxis(S.u, right, pr);
  S.u = rotAxis(S.u, S.f, rr - S.yawIn * dt * 0.35 * (reduce ? 0 : 1)); // bank into turns
  // gentle auto-level when not rolling
  if (!roll) { const r2 = v3.norm(v3.cross([0, 1, 0], S.f)); const lvl = v3.norm(v3.cross(S.f, r2)); S.u = v3.norm(v3.add(S.u, v3.sc(v3.sub(lvl, S.u), Math.min(1, dt * 0.6)))); }
  S.f = v3.norm(S.f); S.u = v3.norm(v3.sub(S.u, v3.sc(S.f, v3.dot(S.u, S.f))));

  // w drift
  S.w += S.wVel * dt; S.wVel *= Math.exp(-dt * 2.5);
  // rift charge
  if (S.charging) S.charge = Math.min(1, S.charge + dt / 0.9);
  S.warp *= Math.exp(-dt * 2.2); S.flash *= Math.exp(-dt * 3.0);
  S.boost += (boost - S.boost) * Math.min(1, dt * 3);

  // move, and slide off beams instead of passing through them
  S.pos = v3.add(S.pos, v3.sc(S.f, S.speed * dt));
  const M = r4(...S.ang);
  const d = beamD(S.pos, M, S.w);
  if (d < 0.32) {
    const h = 0.01, g = [0, 1, 2].map((i) => { const p = S.pos.slice(); p[i] += h; return (beamD(p, M, S.w) - d) / h; });
    const n = v3.norm(g); S.pos = v3.add(S.pos, v3.sc(n, (0.32 - d)));
    S.f = v3.norm(v3.add(S.f, v3.sc(n, 0.08)));
    if (!reduce) S.flash = Math.max(S.flash, 0.08);
  }

  // fragments
  if (S.mode === 'fly' && S.found.length < 7) {
    if (!S.frag) spawnFragment();
    S.fragAge += dt;
    const to = v3.sub(S.frag, S.pos), dist = v3.len(to);
    if (dist < 0.75) {
      S.found.push(S.found.length); try { localStorage.setItem(STORE, JSON.stringify(S.found)); } catch {}
      drawFrags(S.found.length - 1); S.flash = reduce ? 0.2 : 0.7;
      say(`<b>${S.found.length} of 7.</b> ${LORE[S.found.length - 1].replace(/^Fragment \w+\. /, '')}`, 7);
      S.frag = null;
    } else if (dist > 45 || (S.fragAge > 40 && v3.dot(to, S.f) < 0)) spawnFragment();
  } else if (S.mode !== 'fly') S.frag = null;

  // ambient transmissions
  if (S.mode === 'fly') {
    S.txTimer -= dt;
    if (S.txTimer < 0 && txHide <= 0) { say(TRANSMISSIONS[S.txIdx++ % TRANSMISSIONS.length], 4); S.txTimer = 22 + Math.random() * 10; }
  }
  if (txHide > 0) { txHide -= dt; if (txHide <= 0) $('tx').classList.remove('on'); }
}

/* ---------- hud per frame ---------- */
const locator = $('locator'), ring = $('ring'), chargeEl = $('charge');
const wTicks = $('wTicks'), wVal = $('wVal');
function hud() {
  const wm = ((S.w % L) + L) % L;
  wTicks.style.backgroundPosition = `${-S.w * 18}px 6px, ${-S.w * 18 + 90}px 0`;
  wVal.textContent = `w ${wm.toFixed(2)}  ·  cell ${Math.floor(S.w / L + 0.5)}`;
  chargeEl.style.opacity = S.charging ? 1 : 0; chargeEl.style.setProperty('--p', S.charge.toFixed(3));
  if (!S.frag || S.mode !== 'fly') { locator.style.opacity = 0; ring.style.opacity = 0; return; }
  const right = v3.norm(v3.cross(S.u, S.f)), to = v3.sub(S.frag, S.pos);
  const z = v3.dot(to, S.f), x = v3.dot(to, right), y = v3.dot(to, S.u);
  const fov = 1.25, h = innerHeight, w = innerWidth;
  const sx = w / 2 + (x / Math.max(z, 0.001)) * fov * h, sy = h / 2 - (y / Math.max(z, 0.001)) * fov * h;
  const m = 40;
  if (z > 0.2 && sx > m && sx < w - m && sy > m && sy < h - m) {
    ring.style.opacity = 1; locator.style.opacity = 0;
    const s = Math.max(0.85, Math.min(1.6, 8 / z));
    ring.style.transform = `translate(${sx}px,${sy}px) scale(${s})`;
  } else {
    ring.style.opacity = 0; locator.style.opacity = 1;
    let ax = x, ay = -y; if (z < 0 && Math.hypot(ax, ay) < 1e-3) ax = 1;
    const a = Math.atan2(ay, ax), r = Math.min(w, h) / 2 - 34;
    locator.style.transform = `translate(${w / 2 + Math.cos(a) * Math.min(r * 1.6, w / 2 - 34)}px,${h / 2 + Math.sin(a) * r}px) rotate(${a + Math.PI}rad)`;
  }
}

/* ---------- render ---------- */
function render() {
  const right = v3.norm(v3.cross(S.u, S.f));
  gl.uniform2f(U.uRes, canvas.width, canvas.height);
  gl.uniform1f(U.uTime, S.t);
  gl.uniform3fv(U.uPos, S.pos);
  gl.uniformMatrix3fv(U.uCam, false, new Float32Array([...right, ...S.u, ...S.f]));
  gl.uniformMatrix4fv(U.uR4, false, colMajor(r4(...S.ang)));
  gl.uniform1f(U.uW, S.w);
  gl.uniform1f(U.uSteps, steps);
  gl.uniform1f(U.uFov, 1.25 - S.boost * 0.18);
  gl.uniform4f(U.uFrag, ...(S.frag || [0, 0, 0]), S.frag ? 1 : 0);
  gl.uniform1f(U.uFlash, S.flash);
  gl.uniform1f(U.uWarp, reduce ? 0 : Math.max(S.warp, S.charge * 0.25, S.boost * 0.12));
  gl.uniform3fv(U.cBeam, pal.beam); gl.uniform3fv(U.cStrand, pal.strand); gl.uniform3fv(U.cShelf, pal.shelf);
  gl.uniform3fv(U.cFog, pal.fog); gl.uniform3fv(U.cSkyA, pal.skyA); gl.uniform3fv(U.cSkyB, pal.skyB); gl.uniform3fv(U.cSun, pal.sun);
  gl.uniform4fv(U.uMod, pal.mod); gl.uniform1f(U.uIrid, pal.irid); gl.uniform1f(U.uShelf, pal.shelfAmt); gl.uniform1f(U.uFogD, pal.fogD);
  gl.drawArrays(gl.TRIANGLES, 0, 3);
}

let last = performance.now(), raf = 0;
function frame(now) {
  raf = requestAnimationFrame(frame);
  const dt = Math.min(0.05, (now - last) / 1000); last = now;
  frameMs += ((dt * 1000) - frameMs) * 0.08; adapt(now);
  if (S.input === 'camera') readFace(now);
  if (!S.paused) step(dt);
  render(); if (S.mode === 'fly') hud();
}
document.addEventListener('visibilitychange', () => {
  if (document.hidden) { cancelAnimationFrame(raf); raf = 0; } else if (!raf) { last = performance.now(); raf = requestAnimationFrame(frame); }
});

/* ---------- screens ---------- */
function startFlight(useCamera) {
  $('start').hidden = true; $('hud').hidden = false; S.mode = 'fly'; S.paused = false;
  if ($('tiltOpt').checked) enableTilt();
  if (useCamera) enableCamera(); else say(coarse ? 'Drag to steer. Hold Boost to speed up. Follow the amber marker to a fragment.' : 'Point to steer. Shift boosts. Follow the amber marker to a fragment.', 6);
  S.txTimer = 18;
}
function togglePause(force) {
  S.paused = force !== undefined ? force : !S.paused; $('pause').hidden = !S.paused;
  if (S.paused) $('resume').focus();
}
$('goManual').onclick = () => startFlight(false);
$('goCamera').onclick = () => startFlight(true);
$('pauseBtn').onclick = () => togglePause(true);
$('resume').onclick = () => togglePause(false);
$('recentre').onclick = () => { recentre(); togglePause(false); };
$('toStart').onclick = () => { togglePause(false); S.mode = 'attract'; $('hud').hidden = true; $('start').hidden = false; $('tx').classList.remove('on'); };
$('forget').onclick = () => { if (confirm('Forget all recovered fragments?')) { S.found = []; try { localStorage.removeItem(STORE); } catch {} drawFrags(); } };
$('openMore').onclick = () => { $('more').hidden = false; $('closeMore').focus(); };
$('closeMore').onclick = () => { $('more').hidden = true; $('openMore').focus(); };
$('more').addEventListener('click', (e) => { if (e.target.id === 'more') $('more').hidden = true; });
addEventListener('keydown', (e) => { if (e.key === 'Escape' && !$('more').hidden) $('more').hidden = true; });

// test hooks for headless checks (no effect for visitors)
window.__ett = { S, setWorld, startFlight, get scale() { return scale; }, get steps() { return steps; } };

raf = requestAnimationFrame(frame);
