// Day/night cycle for the woodcutting work scene: a palette swap on the real backdrop, a sun and moon on an arc
// behind the treeline, stars and fireflies at night, and a light tint on the worker and tree.
const W = 384, H = 48, SCALE = 3, HORIZON = 30;

// The backdrop's 10 colours (Tools/ArtGen/anim.py background_woodcutting), in this order.
const SRC = ['#232b38', '#28323f', '#2e3946', '#35404b', // sky bands, top to horizon
  '#1f2e29', '#2a3a34',                                 // far pines, near hills
  '#57803d', '#3b5a2c', '#e8d47a', '#33261b'];          // grass top, grass, flowers, dirt
const SKY = 4;
const PAL = {
  night: { c: ['#0c1020', '#10152a', '#151b33', '#1b223c', '#121c1c', '#18241f', '#2e4a33', '#213726', '#6a6a5a', '#1c1612'], tint: [0.5, 0.55, 0.72], stars: 1, flies: 1 },
  dawn:  { c: ['#3b3f78', '#7a5c92', '#d0848a', '#f2b27a', '#2c3348', '#3d4450', '#6f8a55', '#4e6640', '#e8c890', '#4a3428'], tint: [0.95, 0.82, 0.8], stars: 0.15, flies: 0 },
  day:   { c: ['#4f86c6', '#6a9fd6', '#8fbbe2', '#bcd8ec', '#3f6e58', '#50805e', '#6ea84a', '#4c7c36', '#f2dc78', '#6a4a2e'], tint: [1, 1, 1], stars: 0, flies: 0 },
  dusk:  { c: ['#2a2858', '#6b3a6e', '#c25a5a', '#f09050', '#2a2232', '#382a34', '#5e6a40', '#44482e', '#d8a868', '#3e2a20'], tint: [1, 0.76, 0.64], stars: 0.1, flies: 0.3 },
};
// Hour of day -> palette. Lerped between neighbours.
const KEYS = [[0, 'night'], [4.5, 'night'], [6, 'dawn'], [8, 'day'], [17, 'day'], [18.75, 'dusk'], [20.5, 'night'], [24, 'night']];
const SUN_UP = 5.5, SUN_DOWN = 19.5;

const hex = h => [1, 3, 5].map(i => parseInt(h.substr(i, 2), 16));
const lerp = (a, b, t) => a + (b - a) * t;
const srcKey = SRC.map(h => hex(h).join(','));

function phaseAt(hour) {
  let i = 0; while (KEYS[i + 1][0] <= hour && i < KEYS.length - 2) i++;
  const [h0, a] = KEYS[i], [h1, b] = KEYS[i + 1], t = h1 > h0 ? (hour - h0) / (h1 - h0) : 0;
  const A = PAL[a], B = PAL[b];
  return {
    c: A.c.map((c, k) => { const x = hex(c), y = hex(B.c[k]); return x.map((v, j) => Math.round(lerp(v, y[j], t))); }),
    tint: A.tint.map((v, j) => lerp(v, B.tint[j], t)),
    stars: lerp(A.stars, B.stars, t), flies: lerp(A.flies, B.flies, t),
  };
}
function phaseName(h) {
  if (h < 5 || h >= 20.5) return 'Night'; if (h < 7.5) return 'Dawn'; if (h < 17.5) return 'Day'; return 'Dusk';
}

let img = {}, srcPx, sky, land, sprite;
function load(cb) {
  let n = 0; const ks = Object.keys(SPR);
  ks.forEach(k => { const i = new Image(); i.onload = () => { if (++n === ks.length) ready(cb); }; i.src = SPR[k]; img[k] = i; });
}
function ready(cb) {
  const c = document.createElement('canvas'); c.width = 128; c.height = 48;
  const x = c.getContext('2d'); x.drawImage(img.bg, 0, 0); srcPx = x.getImageData(0, 0, 128, 48);
  sky = mk(128, 48); land = mk(128, 48); sprite = mk(48, 48);
  cb();
}
function mk(w, h) { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; }

// Recolours the backdrop tile into a sky-only and a land-only layer (the sun/moon/stars go between them).
function recolour(p) {
  const s = sky.getContext('2d').createImageData(128, 48), l = land.getContext('2d').createImageData(128, 48), d = srcPx.data;
  for (let i = 0; i < d.length; i += 4) {
    const k = srcKey.indexOf(d[i] + ',' + d[i + 1] + ',' + d[i + 2]);
    const out = k >= 0 && k < SKY ? s.data : l.data, c = k >= 0 ? p.c[k] : [d[i], d[i + 1], d[i + 2]];
    out[i] = c[0]; out[i + 1] = c[1]; out[i + 2] = c[2]; out[i + 3] = 255;
  }
  sky.getContext('2d').putImageData(s, 0, 0); land.getContext('2d').putImageData(l, 0, 0);
}

function rng(seed) { return () => (seed = (seed * 16807) % 2147483647) / 2147483647; }
const STARS = (() => { const r = rng(7), a = []; for (let i = 0; i < 46; i++) a.push([Math.floor(r() * W), Math.floor(r() * 17), r() * 6, r() < 0.15]); return a; })();
const FLIES = (() => { const r = rng(3), a = []; for (let i = 0; i < 9; i++) a.push([60 + r() * (W - 70), 27 + r() * 11, r() * 6, 0.5 + r()]); return a; })();

function disc(x, cx, cy, r, col) {
  x.fillStyle = col;
  for (let dy = -r; dy <= r; dy++) for (let dx = -r; dx <= r; dx++) if (dx * dx + dy * dy <= r * r + r * 0.6) x.fillRect(Math.round(cx) + dx, Math.round(cy) + dy, 1, 1);
}
function arc(hour, up, down) {
  let h = hour; if (h < up) h += 24;
  const t = (h - up) / (down - up); if (t < 0 || t > 1) return null;
  return { x: lerp(80, W - 16, t), y: HORIZON + 2 - Math.sin(Math.PI * t) * 26, t };
}

function drawSprite(x, frameImg, frame, dx, tint) {
  const s = sprite.getContext('2d');
  s.globalCompositeOperation = 'source-over'; s.clearRect(0, 0, 48, 48);
  s.drawImage(frameImg, frame * 48, 0, 48, 48, 0, 0, 48, 48);
  s.globalCompositeOperation = 'multiply';
  s.fillStyle = `rgb(${tint.map(v => Math.round(v * 255)).join(',')})`; s.fillRect(0, 0, 48, 48);
  s.globalCompositeOperation = 'destination-in'; s.drawImage(frameImg, frame * 48, 0, 48, 48, 0, 0, 48, 48);
  x.drawImage(sprite, dx, 0);
}

// Draws the strip at `hour` (0..24), `t` seconds into the animation.
function render(canvas, hour, t) {
  const x = canvas.getContext('2d'); x.imageSmoothingEnabled = false;
  const p = phaseAt(hour); recolour(p);
  for (let i = 0; i < W; i += 128) x.drawImage(sky, i, 0);
  // stars (behind the treeline)
  if (p.stars > 0.01) for (const [sx, sy, ph, big] of STARS) {
    const a = p.stars * (0.55 + 0.45 * Math.sin(t * 2 + ph));
    x.fillStyle = `rgba(230,236,255,${a.toFixed(2)})`; x.fillRect(sx, sy, 1, 1);
    if (big) { x.fillStyle = `rgba(230,236,255,${(a * 0.4).toFixed(2)})`; x.fillRect(sx - 1, sy, 3, 1); x.fillRect(sx, sy - 1, 1, 3); }
  }
  // sun: warm at the horizon, pale at noon
  const sun = arc(hour, SUN_UP, SUN_DOWN);
  if (sun) {
    const low = 1 - Math.min(1, Math.sin(Math.PI * sun.t) * 2.2);
    const g = x.createRadialGradient(sun.x, sun.y, 1, sun.x, sun.y, 14);
    g.addColorStop(0, `rgba(255,${Math.round(lerp(240, 170, low))},120,0.45)`); g.addColorStop(1, 'rgba(255,200,120,0)');
    x.fillStyle = g; x.fillRect(sun.x - 14, sun.y - 14, 28, 28);
    disc(x, sun.x, sun.y, 4, `rgb(255,${Math.round(lerp(238, 150, low))},${Math.round(lerp(170, 80, low))})`);
  }
  // moon: a crescent (a disc with the sky-coloured bite taken out)
  const moon = arc(hour, SUN_DOWN, SUN_UP + 24);
  if (moon) {
    const g = x.createRadialGradient(moon.x, moon.y, 1, moon.x, moon.y, 10);
    g.addColorStop(0, 'rgba(200,215,255,0.25)'); g.addColorStop(1, 'rgba(200,215,255,0)');
    x.fillStyle = g; x.fillRect(moon.x - 10, moon.y - 10, 20, 20);
    disc(x, moon.x, moon.y, 3, '#e6e9f2');
    x.save(); x.beginPath(); x.rect(0, 0, W, H); x.clip();
    disc(x, moon.x + 2, moon.y - 1, 3, `rgb(${p.c[0].join(',')})`); x.restore();
  }
  for (let i = 0; i < W; i += 128) x.drawImage(land, i, 0);

  // worker + tree (WorkScene lane: tree TREE_OFFSET=22 px in, worker drawn over it)
  const lx = 24, chopF = Math.floor((t % 1.9) / 1.9 * 7), treeF = Math.floor(t / 0.3) % 4;
  drawSprite(x, img.tree, treeF, lx + 22, p.tint);
  drawSprite(x, img.chop, chopF, lx, p.tint);

  // fireflies
  if (p.flies > 0.01) for (const [fx, fy, ph, sp] of FLIES) {
    const px = Math.round(fx + Math.sin(t * 0.6 * sp + ph) * 6), py = Math.round(fy + Math.sin(t * 0.9 * sp + ph * 2) * 3);
    const a = p.flies * Math.max(0, Math.sin(t * 1.7 * sp + ph));
    x.fillStyle = `rgba(220,240,120,${(a * 0.35).toFixed(2)})`; x.fillRect(px - 1, py, 3, 1); x.fillRect(px, py - 1, 1, 3);
    x.fillStyle = `rgba(250,255,190,${a.toFixed(2)})`; x.fillRect(px, py, 1, 1);
  }
}
function clock(h) { const m = Math.floor(h * 60) % 1440; return String(Math.floor(m / 60)).padStart(2, '0') + ':' + String(m % 60).padStart(2, '0'); }
