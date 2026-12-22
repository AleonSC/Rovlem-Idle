// The adventurer's scene, today's way and the new way, drawn from the game's sheets (assets.js).
const LOOKN = ['night', 'dawn', 'day', 'dusk'];
const X0 = 340, LW = 280, LH = 72, EXT = 72;
const BAY = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5].map(v => (v + .5) / 16);
const bay = (x, y) => BAY[(y & 3) * 4 + (x & 3)];
const IMG = {};
const ready = Promise.all(Object.keys(ART).map(k => new Promise(r => { const i = IMG[k] = new Image(); i.onload = r; i.onerror = r; i.src = ART[k]; })));
const mk = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v;
const rnd = s => { let x = Math.sin(s * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

// FarmStripSky.cs: the light on clouds and people per hour (indoors softer).
const TINT = { out: ['#a8b4dc', '#f3dcd8', '#ffffff', '#e6b8b0'], smithy: ['#d6c6c8', '#f4e0d8', '#ffffff', '#f0d0c0'] };
const CLOUD = [['#4a5a88', '#2c3862'], ['#ffe2d2', '#dea0b0'], ['#fffffa', '#c4deec'], ['#ffbe96', '#b05486']];
const tintCache = {};
function tinted(name, color) {
  const k = name + color; if (tintCache[k]) return tintCache[k];
  const im = IMG[name], c = mk(im.width, im.height), g = c.getContext('2d');
  g.drawImage(im, 0, 0); g.globalCompositeOperation = 'multiply'; g.fillStyle = color; g.fillRect(0, 0, c.width, c.height);
  g.globalCompositeOperation = 'destination-in'; g.drawImage(im, 0, 0);
  return tintCache[k] = c;
}

const HEROES = {
  tree_royal_oak: { wide: 70, cycle: 2.4, indoor: false },
  smithy: { wide: 88, cycle: 3.2, indoor: true },
  spot_shrimp: { wide: 70, cycle: 3.4, indoor: false },
};
const pose = (n, since, p) => {
  if (n <= 7) return since < .1 ? 5 : since < .22 ? 6 : p < .2 ? 0 : p < .4 ? 1 : p < .6 ? 2 : p < .88 ? 3 : 4;
  if (since < .1) return Math.min(n, 26) - 2; if (since < .22) return Math.min(n, 26) - 1;
  const cast = Math.floor((since - .22) * 12); if (26 + cast < n && p < .6) return 26 + cast;
  n = Math.min(n, 26); return clamp(Math.floor(p * (n - 2)), 0, n - 3);
};
/** The adventurer and what they work on, feet at (x, y), z canvas px per art px (MenuScene.cs's clips and places). */
function hero(g, place, look, t, x, y, z) {
  const tint = (HEROES[place].indoor ? TINT.smithy : TINT.out)[look], cyc = HEROES[place].cycle;
  const goes = Math.floor(t / cyc), since = goes ? t % cyc : 9, p = (t % cyc) / cyc;
  const put = (name, i, size, at, plain) => { const s = plain ? IMG[name] : tinted(name, tint); g.drawImage(s, i * size, 0, size, size, x + at * z, y - size * z, size * z, size * z); };
  if (place == 'tree_royal_oak') {
    const T = 'tree_royal_oak_', cut = goes % 5; let s = since;
    if (goes && cut == 0 && s < 14 / 12) put(T + 'fell', Math.floor(s * 12), 96, 11);
    else if (goes && cut == 0 && s < 14 / 12 + .5) put(T + 'stump', 0, 96, 11);
    else if (goes && cut == 0 && s < 14 / 12 + 1) put(T + 'grow', Math.floor((s - 14 / 12 - .5) * 10), 96, 11);
    else if (goes && s < 5 / 14) put(T + 'shake' + cut, Math.floor(s * 14), 96, 11);
    else put(T + 'tall', cut, 96, 11);
    put('chop', pose(7, since, p), 48, 0);
    if (goes && since < 9 / 14) put(T + 'burst', Math.floor(since * 14), 48, 22);
  } else if (place == 'smithy') {
    const N = 'smith_duskite_sword_', part = Math.min(4, Math.floor(p * 5)), hand = Math.floor(t * 12) % 12;
    put(N + 'work', part, 48, 22); put(N + 'creel', goes % 6, 24, 64);
    put('smith', part * 12 + hand, 64, 0);
    if (goes && since < 7 / 14) put(N + 'find', Math.floor(since * 14), 80, 22);
  } else {
    const N = 'spot_shrimp_';
    put(N + 'work', pose(40, since, p), 48, 22); put(N + 'creel', goes % 6, 48, 22); put('cast', pose(26, since, p), 48, 0);
    if (goes && since < 9 / 14) put(N + 'find', Math.floor(since * 14), 48, 22);
  }
}
function land(g, place, look, t, x, y) {
  const f = Math.floor(t * 6) % 24; g.drawImage(IMG['land_' + place + '_' + LOOKN[look]], f % 4 * LW, (f >> 2) * LH, LW, LH, x, y, LW, LH);
}
/** One cloud layer, wrapped, tinted for the hour. */
function clouds(g, look, x, y, a) {
  g.globalAlpha = a; x = Math.round(x) % 960; if (x > 0) x -= 960;
  for (let k = 0; k < 2; k++) { g.drawImage(tinted('clouds_shade', CLOUD[look][1]), x + k * 960, y); g.drawImage(tinted('clouds_light', CLOUD[look][0]), x + k * 960, y); }
  g.globalAlpha = 1;
}
const ORB = [[.80, 13], [.30, 22], [.62, 12], [.93, 20]]; // sun (moon at night): across, down from the strip's top
const ORBC = [[224, 230, 255], [255, 226, 178], [255, 250, 222], [255, 214, 130]];

/** Today: the 72 px strip blown up to cover the screen (12.5x), its adventurer at another scale beside it. */
function drawToday(c, place, look, t) {
  const g = c.getContext('2d'), W = c.width, x = Math.round((W - LW) / 2) + Math.round(1.5 * Math.sin(t * .157));
  g.imageSmoothingEnabled = false; g.drawImage(IMG['sky_' + LOOKN[look]], x, -EXT);
  if (look == 0) g.drawImage(IMG.stars_0, x, 0);
  disc(g, Math.round(ORB[look][0] * W), ORB[look][1], look == 0 ? 4 : 5, look, .3);
  clouds(g, look, -200 - t * 1.6, 0, 1); land(g, place, look, t, x, 0);
}
function disc(g, x, y, r, look, halo) {
  const [a, b, c] = ORBC[look], R = r * 6;
  for (let j = -R; j <= R; j++) for (let i = -R; i <= R; i++) {
    const d = Math.hypot(i, j); if (d > R) continue; if (d <= r + .3) { if (look == 0 && Math.hypot(i - 2.4, j + 1.4) < r - .2) continue; g.fillStyle = `rgb(${a},${b},${c})`; g.fillRect(x + i, y + j, 1, 1); continue; }
    const k = (1 - d / R) ** 2 * halo * 5, n = Math.floor(k + bay(x + i, y + j)); if (n > 0) { g.fillStyle = `rgba(${a},${b},${c},${n * .16})`; g.fillRect(x + i, y + j, 1, 1); }
  }
}

/** New: one pixel grid for everything: a taller sky, light from the sun, haze, a shadow, plants close to the camera. */
class Scene {
  constructor(canvas, o) { this.c = canvas; this.o = o; this.W = canvas.width; this.H = canvas.height; this.fx = mk(this.W, this.H); }
  draw(place, look, t) {
    const g = this.c.getContext('2d'), { W, H, o } = this, ind = HEROES[place].indoor, top = H - LH, x = Math.round((W - LW) / 2) + o.shift;
    g.imageSmoothingEnabled = false; g.globalAlpha = 1; g.clearRect(0, 0, W, H);
    const sx = Math.round(ORB[look][0] * W), sy = top + ORB[look][1] - (look == 2 ? 14 : look == 0 ? 12 : 0);
    if (!ind) {
      g.drawImage(IMG['sky_' + LOOKN[look]], x, H - LH - EXT);
      if (look == 0) for (let i = 0; i < 2; i++) { g.globalAlpha = .7 + .3 * Math.sin(t * 1.3 + i * 3); g.drawImage(IMG['stars_' + i], x, top); g.drawImage(IMG['stars_' + i], x + 40, top - 34); g.globalAlpha = 1; }
      disc(g, sx, sy, look == 0 ? 5 : 6, look, look == 3 ? .8 : .5);
      clouds(g, look, -620 - t * .8, top - 24, .55); clouds(g, look, -190 - t * 1.6, top - 2, 1);
    } else this.ceiling(g, top);
    if (!ind && look) this.birds(g, t, look);
    land(g, place, look, t, x, top);
    if (!ind) this.rays(g, look, sx, sy, t); else this.forgeGlow(g, t);
    const fx = o.heroX - Math.round(HEROES[place].wide / 2), fy = H - o.feet;
    if (place != 'spot_shrimp') this.shadow(g, fx + (ind ? 46 : 43), fy - 1, ind ? 20 : 15);
    hero(g, place, look, t, fx, fy, 1);
    this.motes(g, look, t, ind);
    if (!ind) this.near(g, look, t);
    this.vignette(g, ind);
  }
  birds(g, t, look) { // a few crossing high up
    g.fillStyle = ['', '#6a5a80', '#3c6a8c', '#3a1c4c'][look];
    for (let i = 0; i < 5; i++) { const x = Math.round((this.W * (this.o.left + .22) + i * 7 + (i & 1) * 3 + t * 2.2) % (this.W + 30)) - 10, y = Math.round(this.H * .17 + Math.abs(i - 2) * 3 + Math.sin(t * .7 + i) * 1.5), up = Math.sin(t * 7 + i * 1.7) > 0;
      g.fillRect(x, y, 1, 1); g.fillRect(x - 1, y - (up ? 1 : 0), 1, 1); g.fillRect(x + 1, y - (up ? 1 : 0), 1, 1); g.fillRect(x - 2, y - (up ? 1 : -1), 1, 1); g.fillRect(x + 2, y - (up ? 1 : -1), 1, 1); }
  }
  px(g, n, rgb, a, x, y) { g.fillStyle = `rgba(${rgb},${a * n})`; g.fillRect(x, y, 1, 1); }
  shadow(g, x, y, r) { for (let j = -2; j <= 2; j++) for (let i = -r; i <= r; i++) { const d = 1 - Math.hypot(i / r, j / 2.4); if (d > 0 && d + .25 > bay(x + i, y + j)) { g.fillStyle = 'rgba(8,6,10,.42)'; g.fillRect(x + i, y + j, 1, 1); } } }
  ceiling(g, top) { // indoors: the roof is lost in shadow
    g.fillStyle = '#0a0706'; g.fillRect(0, 0, this.W, top + 1);
    for (let y = Math.max(0, top - 16); y < top; y++) for (let x = 0; x < this.W; x++) if ((y - top + 16) / 16 > bay(x, y)) { g.fillStyle = '#20120c'; g.fillRect(x, y, 1, 1); }
    for (const bx of [22, 74, 126, 178]) { g.fillStyle = '#140c08'; g.fillRect(bx, 0, 5, top + 6); g.fillStyle = '#2c1a10'; g.fillRect(bx + 4, 0, 1, top + 6); }
  }
  forgeGlow(g, t) {
    const { W, H } = this, k0 = .9 + .1 * Math.sin(t * 5) * Math.sin(t * 2.3);
    for (let y = H - 46; y < H; y++) for (let x = 0; x < W; x++) { const n = Math.floor((1 - Math.abs(y - (H - 26)) / 22) * 2.2 * k0 + bay(x, y)); if (n > 0) this.px(g, n, '255,120,40', .055, x, y); }
  }
  rays(g, look, sx, sy, t) { // soft shafts fanning down from the sun, dithered like the living backdrops
    const { W, H } = this, col = ['150,170,255', '255,214,170', '255,248,214', '255,176,96'][look], str = [.55, 1.1, .8, 1.25][look];
    for (let y = Math.max(0, sy - 8); y < H; y++) for (let x = 0; x < W; x++) {
      const dx = x - sx, dy = y - sy + 14, d = Math.hypot(dx, dy); if (d < 7 || dy < 0) continue;
      const a = Math.atan2(dy, dx), v = Math.sin(a * 17 + t * .10) * .6 + Math.sin(a * 29 - t * .16) * .4 + Math.sin(a * 7 + 1) * .3;
      const n = Math.floor(clamp((v - .05) * 1.5) * str * 2 * clamp(1.25 - d / (W * .95)) + bay(x, y) * .98); if (n > 0) this.px(g, n, col, .085, x, y);
    }
    for (let y = H - 34; y < H - 16; y++) for (let x = 0; x < W; x++) { const k = 1 - Math.abs(y - (H - 26)) / 9; if (k * .55 * (0.7 + .3 * Math.sin(x * .06 + t * .3)) > bay(x, y)) this.px(g, 1, col, .13, x, y); } // haze at the edge of the wood
  }
  motes(g, look, t, ind) {
    for (let i = 0; i < 26; i++) {
      const p = (t / (7 + 5 * rnd(i)) + rnd(i + 40)) % 1, x = Math.round(this.W * (this.o.left + (1 - this.o.left) * rnd(i + 9)) + 5 * Math.sin(t * .6 + i)), y = Math.round(this.H - 12 - p * this.H * .72);
      const a = Math.sin(p * Math.PI) * (.55 + .45 * Math.sin(t * 2 + i * 2)); if (a < .1) continue;
      g.fillStyle = ind ? `rgba(255,${130 + 90 * rnd(i) | 0},60,${a})` : look == 0 ? `rgba(190,240,150,${a})` : `rgba(255,232,168,${a})`; g.fillRect(x, y, 1, 1);
      if (i % 5 == 0) { g.globalAlpha = a * .3; g.fillRect(x - 1, y, 3, 1); g.fillRect(x, y - 1, 1, 3); g.globalAlpha = 1; }
    }
  }
  near(g, look, t) { // grass close to the camera, in shadow, higher towards the edges
    const { W, H, o } = this, C = [['#060918', '#111b3c'], ['#1e1828', '#4a3a50'], ['#0c2618', '#235230'], ['#170d1c', '#4c2234']][look];
    for (let x = -3; x < W + 3; x++) {
      const e = clamp((Math.abs(x - o.heroX) - 26) / (W * .28)), base = 3 + e * 4 + 1.1 * Math.sin(x * .09) + .6 * Math.sin(x * .23 + 2), tuft = Math.sin(x * .37 + 1.3 * Math.sin(x * .11)) > .1;
      const blade = tuft && rnd(x + 5) > .3 ? 1 + rnd(x + 77) * (4 + e * 6) : 0, top = Math.round(base + blade), sway = Math.sin(t * 1.4 + x * .12) * 1.3, lean = (rnd(x) - .5) * 4;
      for (let j = 0; j < top; j++) { const k = j > base ? (j - base) / 6 : 0; g.fillStyle = blade > 3 && j >= top - 2 ? C[1] : C[0]; g.fillRect(x + Math.round((sway + lean) * k * k), H - 1 - j, 1, 1); }
    }
  }
  vignette(g, ind) {
    const { W, H } = this; if (!this.vig) { const c = this.vig = mk(W, H), v = c.getContext('2d'); for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const n = Math.floor(clamp((Math.hypot((x - W * .62) / W * 1.5, (y - H * .55) / H * 1.25) - .52) * 2.2) * 4 + bay(x, y)); if (n > 0) { v.fillStyle = `rgba(8,5,12,${n * .11})`; v.fillRect(x, y, 1, 1); } } }
    g.drawImage(this.vig, 0, 0);
  }
}
/** A place's strip for a card or row: sky and land, still or moving. */
function strip(c, place, look, t, sx, sy) {
  const g = c.getContext('2d'); g.imageSmoothingEnabled = false; g.drawImage(IMG['sky_' + LOOKN[look]], -sx, -EXT - sy); if (!HEROES[place].indoor) clouds(g, look, -190 - t * 1.6, -sy, 1); land(g, place, look, t, -sx, -sy);
}
