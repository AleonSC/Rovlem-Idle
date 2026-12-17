// Day/night on the fishing scene and the underwater backdrop behind the node list.
// Strip: the 4 sky bands get a palette per time of day; the drawn moon and its path are taken out (a sun or moon now
// crosses the sky, with a glint on the water under it); shore, water and pier are graded (multiplied), and the water
// picks up some of the horizon's colour. Underwater: the whole picture is tinted, with light from the surface on top.
const W = 384, H = 48, HORIZON = 24;
const SKY = ['#2b3550', '#3a4260', '#59506a', '#8a6670'];
const MOON = ['#f2e6c4', '#d8caa4'];
const WATER = ['#6a8aa4', '#3a5c78', '#5a80a0', '#2f5470', '#43688a', '#294a66', '#3b6080', '#23405a', '#4a7090'];
const P = {
  night: { sky: ['#0b0f22', '#10162c', '#161c36', '#1d2440'], land: [0.55, 0.6, 0.85], water: [0.5, 0.6, 0.9], reflect: 0.05,
    under: [0.33, 0.42, 0.68], glow: [120, 150, 220, 0.10], tint: [0.5, 0.55, 0.72], stars: 1, flies: 1 },
  dawn:  { sky: ['#3b3f78', '#7a5c92', '#d0848a', '#f2b27a'], land: [0.95, 0.85, 0.9], water: [0.95, 0.9, 0.95], reflect: 0.3,
    under: [0.85, 0.76, 0.8], glow: [255, 170, 130, 0.16], tint: [0.95, 0.82, 0.8], stars: 0.15, flies: 0 },
  day:   { sky: ['#4f86c6', '#6a9fd6', '#8fbbe2', '#bcd8ec'], land: [1.55, 1.6, 1.5], water: [1.4, 1.5, 1.55], reflect: 0.12,
    under: [1, 1, 1], glow: [255, 246, 200, 0.16], tint: [1, 1, 1], stars: 0, flies: 0 },
  dusk:  { sky: ['#2a2858', '#6b3a6e', '#c25a5a', '#f09050'], land: [1, 0.8, 0.75], water: [0.8, 0.7, 0.95], reflect: 0.3,
    under: [0.78, 0.6, 0.6], glow: [255, 140, 90, 0.18], tint: [1, 0.76, 0.64], stars: 0.1, flies: 0.3 },
};
const KEYS = [[0, 'night'], [4.5, 'night'], [6, 'dawn'], [8, 'day'], [17, 'day'], [18.75, 'dusk'], [20.5, 'night'], [24, 'night']];
const SUN_UP = 5.5, SUN_DOWN = 19.5;

const hex = h => [1, 3, 5].map(i => parseInt(h.substr(i, 2), 16));
const lerp = (a, b, t) => a + (b - a) * t;
const L = (A, B, t) => A.map((v, j) => lerp(v, B[j], t));
const key = c => c.join(',');
const skyKeys = SKY.map(h => key(hex(h))), moonKeys = MOON.map(h => key(hex(h))), waterKeys = WATER.map(h => key(hex(h)));

function phaseAt(hour) {
  let i = 0; while (KEYS[i + 1][0] <= hour && i < KEYS.length - 2) i++;
  const [h0, a] = KEYS[i], [h1, b] = KEYS[i + 1], t = (hour - h0) / (h1 - h0), A = P[a], B = P[b];
  return {
    sky: A.sky.map((c, k) => L(hex(c), hex(B.sky[k]), t)), land: L(A.land, B.land, t), water: L(A.water, B.water, t),
    reflect: lerp(A.reflect, B.reflect, t), under: L(A.under, B.under, t), glow: L(A.glow, B.glow, t),
    tint: L(A.tint, B.tint, t), stars: lerp(A.stars, B.stars, t), flies: lerp(A.flies, B.flies, t),
  };
}
function phaseName(h) { if (h < 5 || h >= 20.5) return 'Night'; if (h < 7.5) return 'Dawn'; if (h < 17.5) return 'Day'; return 'Dusk'; }

const img = {}; let src, rowSky = [], rowWater = [], sky, land, sprite, under;
const mk = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
function load(cb) {
  const ks = Object.keys(SPR); let n = 0;
  ks.forEach(k => { const i = new Image(); i.onload = () => { if (++n === ks.length) ready(cb); }; i.src = SPR[k]; img[k] = i; });
}
function ready(cb) {
  const c = mk(128, 48), x = c.getContext('2d'); x.drawImage(img.bg, 0, 0); src = x.getImageData(0, 0, 128, 48);
  // What the moon and its path sit on: each row's sky band, and each row's main water colour.
  for (let y = 0; y < 48; y++) {
    const cnt = {};
    for (let xx = 0; xx < 128; xx++) { const i = (y * 128 + xx) * 4, k = key([src.data[i], src.data[i + 1], src.data[i + 2]]);
      if (src.data[i + 3] === 255) cnt[k] = (cnt[k] || 0) + 1; }
    const best = (keys) => Object.keys(cnt).filter(k => keys.includes(k)).sort((a, b) => cnt[b] - cnt[a])[0];
    rowSky[y] = best(skyKeys); rowWater[y] = best(waterKeys);
  }
  sky = mk(128, 48); land = mk(128, 48); sprite = mk(48, 48);
  const u = mk(img.water.width, img.water.height); u.getContext('2d').drawImage(img.water, 0, 0); under = u;
  cb();
}

function recolour(p) {
  const s = sky.getContext('2d').createImageData(128, 48), l = land.getContext('2d').createImageData(128, 48), d = src.data;
  const hz = p.sky[2]; // the water mirrors the low sky
  for (let i = 0; i < d.length; i += 4) {
    const y = Math.floor(i / 4 / 128);
    let k = key([d[i], d[i + 1], d[i + 2]]), a = d[i + 3];
    if (moonKeys.includes(k) && a === 255) k = rowSky[y];               // the drawn moon: sky again
    if (a > 0 && a < 255) { k = rowWater[y]; a = 255; }  // its path on the water: water again
    if (a === 0) continue;
    const si = skyKeys.indexOf(k), c = k.split(',').map(Number);
    let out, dst = l;
    if (si >= 0) { out = p.sky[si]; dst = s; }
    else if (waterKeys.includes(k)) out = c.map((v, j) => lerp(v * p.water[j], hz[j], p.reflect));
    else out = c.map((v, j) => v * p.land[j]);
    dst.data[i] = out[0]; dst.data[i + 1] = out[1]; dst.data[i + 2] = out[2]; dst.data[i + 3] = a;
  }
  sky.getContext('2d').putImageData(s, 0, 0); land.getContext('2d').putImageData(l, 0, 0);
}

function rng(seed) { return () => (seed = (seed * 16807) % 2147483647) / 2147483647; }
const STARS = (() => { const r = rng(7), a = []; for (let i = 0; i < 46; i++) a.push([Math.floor(r() * W), Math.floor(r() * 16), r() * 6, r() < 0.15]); return a; })();
const FLIES = (() => { const r = rng(3), a = []; for (let i = 0; i < 7; i++) a.push([60 + r() * (W - 70), 34 + r() * 6, r() * 6, 0.5 + r()]); return a; })();
const FISH = (() => { const r = rng(11), a = []; for (let i = 0; i < 4; i++) a.push([r(), 0.25 + r() * 0.55, r() * 6, 0.4 + r() * 0.5, i < 2]); return a; })();

function disc(x, cx, cy, r, col) {
  x.fillStyle = col;
  for (let dy = -r; dy <= r; dy++) for (let dx = -r; dx <= r; dx++) if (dx * dx + dy * dy <= r * r + r * 0.6) x.fillRect(Math.round(cx) + dx, Math.round(cy) + dy, 1, 1);
}
function arc(hour, up, down) {
  let h = hour; if (h < up) h += 24;
  const t = (h - up) / (down - up); if (t < 0 || t > 1) return null;
  return { x: Math.round(lerp(80, W - 16, t)), y: Math.round(HORIZON + 2 - Math.sin(Math.PI * t) * 22), t };
}
function tinted(frameImg, sx, sw, sh, tint) {
  const c = mk(sw, sh), s = c.getContext('2d');
  s.drawImage(frameImg, sx, 0, sw, sh, 0, 0, sw, sh);
  s.globalCompositeOperation = 'multiply'; s.fillStyle = `rgb(${tint.map(v => Math.round(Math.min(1, v) * 255)).join(',')})`; s.fillRect(0, 0, sw, sh);
  s.globalCompositeOperation = 'destination-in'; s.drawImage(frameImg, sx, 0, sw, sh, 0, 0, sw, sh);
  return c;
}

// The fishing strip at `hour`, `t` seconds into the animation.
function renderStrip(canvas, hour, t) {
  const x = canvas.getContext('2d'); x.imageSmoothingEnabled = false;
  const p = phaseAt(hour); recolour(p);
  x.clearRect(0, 0, W, H);
  for (let i = 0; i < W; i += 128) x.drawImage(sky, i, 0);
  if (p.stars > 0.01) for (const [sx, sy, ph, big] of STARS) {
    const a = p.stars * (0.55 + 0.45 * Math.sin(t * 2 + ph));
    x.fillStyle = `rgba(230,236,255,${a.toFixed(2)})`; x.fillRect(sx, sy, 1, 1);
    if (big) { x.fillStyle = `rgba(230,236,255,${(a * 0.4).toFixed(2)})`; x.fillRect(sx - 1, sy, 3, 1); x.fillRect(sx, sy - 1, 1, 3); }
  }
  const sun = arc(hour, SUN_UP, SUN_DOWN), moon = arc(hour, SUN_DOWN, SUN_UP + 24);
  let glint = null;
  if (sun) {
    const low = 1 - Math.min(1, Math.sin(Math.PI * sun.t) * 2.2);
    const g = x.createRadialGradient(sun.x, sun.y, 1, sun.x, sun.y, 14);
    g.addColorStop(0, `rgba(255,${Math.round(lerp(240, 170, low))},120,0.45)`); g.addColorStop(1, 'rgba(255,200,120,0)');
    x.fillStyle = g; x.fillRect(sun.x - 14, sun.y - 14, 28, 28);
    const col = [255, Math.round(lerp(238, 150, low)), Math.round(lerp(170, 80, low))];
    disc(x, sun.x, sun.y, 4, `rgb(${col})`); glint = { x: sun.x, col, a: lerp(0.5, 0.75, low) };
  }
  if (moon) {
    const g = x.createRadialGradient(moon.x, moon.y, 1, moon.x, moon.y, 10);
    g.addColorStop(0, 'rgba(200,215,255,0.25)'); g.addColorStop(1, 'rgba(200,215,255,0)');
    x.fillStyle = g; x.fillRect(moon.x - 10, moon.y - 10, 20, 20);
    disc(x, moon.x, moon.y, 3, '#e6e9f2'); disc(x, moon.x + 2, moon.y - 1, 3, `rgb(${p.sky[0].map(Math.round)})`);
    glint = { x: moon.x, col: [232, 226, 200], a: 0.55 };
  }
  for (let i = 0; i < W; i += 128) x.drawImage(land, i, 0);
  // The sun's or moon's path on the water (as the old drawn moon path: short dashes, wider and fainter toward you).
  if (glint) for (let i = 0, y = 27; y < 41; i++, y += 2) {
    const shimmer = Math.round(Math.sin(t * 3 + i) * 1), gx = glint.x + (i % 2) * 2 - 2 + shimmer;
    x.fillStyle = `rgba(${glint.col},${(glint.a * (1 - i * 0.09)).toFixed(2)})`;
    x.fillRect(gx - 1 - (i / 3 | 0), y, 3 + 2 * (i / 3 | 0), 1);
  }
  // worker (behind) and the spot (in front): WorkScene's lane, target TREE_OFFSET=22 px in
  const lx = 30, wf = Math.floor((t % 2.4) / 2.4 * 7), sf = Math.floor(t / 0.2) % 8;
  x.drawImage(tinted(img.fish, wf * 48, 48, 48, p.tint), lx, 0);
  x.drawImage(tinted(img.spot, sf * 48, 48, 48, p.tint), lx + 22, 0);
  if (p.flies > 0.01) for (const [fx, fy, ph, sp] of FLIES) {
    const px = Math.round(fx + Math.sin(t * 0.6 * sp + ph) * 6), py = Math.round(fy + Math.sin(t * 0.9 * sp + ph * 2) * 2);
    const a = p.flies * Math.max(0, Math.sin(t * 1.7 * sp + ph));
    x.fillStyle = `rgba(220,240,120,${(a * 0.35).toFixed(2)})`; x.fillRect(px - 1, py, 3, 1); x.fillRect(px, py - 1, 1, 3);
    x.fillStyle = `rgba(250,255,190,${a.toFixed(2)})`; x.fillRect(px, py, 1, 1);
  }
}

// The underwater backdrop (432x150 art) at `hour`: tinted, the surface lit from above, the catch swimming.
function renderUnder(canvas, hour, t) {
  const x = canvas.getContext('2d'), w = canvas.width, h = canvas.height; x.imageSmoothingEnabled = false;
  const p = phaseAt(hour);
  x.clearRect(0, 0, w, h);
  x.drawImage(tinted(under, 0, under.width, under.height, p.under), 0, 0);
  const [r, g, b, a] = p.glow, gr = x.createLinearGradient(0, 0, 0, h * 0.7);
  gr.addColorStop(0, `rgba(${r | 0},${g | 0},${b | 0},${a.toFixed(3)})`); gr.addColorStop(1, `rgba(${r | 0},${g | 0},${b | 0},0)`);
  x.globalCompositeOperation = 'screen'; x.fillStyle = gr; x.fillRect(0, 0, w, h); x.globalCompositeOperation = 'source-over';
  const fishImg = tinted(img.perch, 0, 32, 32, p.under), far = tinted(img.perch, 0, 32, 32, p.under.map(v => v * 0.65));
  for (const [fx, fy, ph, sp, isFar] of FISH) {
    const px = 40 + (0.5 + 0.5 * Math.sin(t * 0.15 * sp + ph)) * (w - 110) * (0.4 + fx * 0.6), py = fy * h + Math.sin(t * 0.7 + ph) * 4;
    const right = Math.cos(t * 0.15 * sp + ph) > 0, s = isFar ? 16 : 32;
    x.save(); x.translate(Math.round(px) + (right ? 0 : s), Math.round(py)); x.scale(right ? 1 : -1, 1);
    x.drawImage(isFar ? far : fishImg, 0, 0, s, s); x.restore();
  }
}
function clock(h) { const m = Math.floor(h * 60) % 1440; return String(Math.floor(m / 60)).padStart(2, '0') + ':' + String(m % 60).padStart(2, '0'); }
