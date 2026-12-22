// The loading screen's backdrop: the city's gate seen from the road outside, at the title screen's hour. The wall is lit by
// the hour's light and the two braziers, in dithered steps; sky and clouds are the game's own.
const AMB = [[.30, .36, .60], [.80, .70, .78], [1.0, .98, .95], [.60, .44, .56]], FIRE = [1.25, .62, .30, 1.0]; // night, dawn, day, dusk
const TOWN = [ // far castle, near roofs: wall, shade, roof, roof shade; lit window
  { far: ['#1b2450', '#161d44', '#141a3e', '#10153a'], near: ['#151c40', '#101634', '#0e1330', '#0b0f28'], win: '#ffcf6a' },
  { far: ['#b7a2c4', '#a18db4', '#9a7fa6', '#8a7098'], near: ['#94809f', '#816f90', '#7d5f80', '#6d5272'], win: '#ffe0a0' },
  { far: ['#a9c6d6', '#97b5c8', '#8aa3bb', '#7b94ad'], near: ['#b5b9b4', '#a0a5a4', '#a4685a', '#8f584e'], win: '#6c8494' },
  { far: ['#94507e', '#7c4274', '#6f376c', '#5e2f62'], near: ['#66355f', '#552b56', '#4a2450', '#3d1e46'], win: '#ffc65c' },
];
class City {
  constructor(canvas, o) {
    const W = this.W = canvas.width, H = this.H = canvas.height; this.c = canvas; this.o = o; this.cx = W >> 1; this.floor = o.floor; this.town = []; this.last = -1;
    this.fx = [this.cx - o.brazier, this.cx + o.brazier]; this.fy = this.floor - 24; this.fire = [new Float32Array(20 * 34), new Float32Array(20 * 34)];
    this.glow = []; this.bake(); this.lit = mk(W, H); this.img = this.lit.getContext('2d').createImageData(W, H);
  }
  stone(x, y, seed, moss) { // ashlar: courses of 7, blocks of 13
    const row = Math.floor(y / 7), xx = x + 400 + (row & 1) * 6 + Math.floor(rnd(row + seed) * 5), n = Math.floor(xx / 13), a = xx - n * 13, b = y - row * 7;
    if (a < 1 || b < 1) return [70, 62, 60];
    let k = .88 + .24 * rnd(n * 7 + row * 31 + seed); if (b < 2) k += .13; if (b > 5) k -= .10; if (a > 11) k -= .06; if (rnd(x * 13 + y * 71) > .95) k -= .13;
    const m = moss && rnd(n * 3 + row * 17) < moss; return m ? [104 * k, 116 * k, 82 * k] : [142 * k, 130 * k, 121 * k];
  }
  bake() {
    const { W, H, cx, floor, o } = this, c = mk(W, H), g = c.getContext('2d'), P = (x, y, r) => { if (x < 0 || x >= W || y < 0 || y >= H) return; g.fillStyle = typeof r == 'string' ? r : `rgb(${r[0] | 0},${r[1] | 0},${r[2] | 0})`; g.fillRect(x, y, 1, 1); }, dim = (r, k) => [r[0] * k, r[1] * k, r[2] * k];
    const INK = '#17110f', teeth = (x0, x1, y, w, gap, h, seed, f = () => 1) => { // battlements: merlons with a cap stone
      for (let x = x0; x < x1; x++) { const a = (x - x0) % (w + gap); if (a >= w) continue; for (let j = 0; j < h; j++) P(x, y - h + j, a == 0 || a == w - 1 || j == 0 ? INK : j == 1 ? dim([176, 163, 150], f(x)) : dim(this.stone(x, y - h + j, seed), f(x))); }
    };
    // The city wall either side
    for (let x = 0; x < W; x++) for (let y = o.wall; y < floor; y++) { const e = Math.max(0, y - floor + 26) / 26; P(x, y, y == o.wall ? INK : y < o.wall + 3 ? [172, 159, 146] : y == o.wall + 3 ? [62, 54, 52] : dim(this.stone(x, y, 1, .05 + e * .4), .92)); }
    teeth(-3, W, o.wall, 11, 6, 8, 1);
    // The gatehouse between the towers
    const aw = o.gate, ay = o.arch, ry = o.rise, G = o.tower - 4;
    for (let x = cx - G; x < cx + G; x++) for (let y = o.house; y < floor; y++) P(x, y, y == o.house ? INK : y < o.house + 3 ? [180, 167, 152] : y == o.house + 3 ? [58, 51, 49] : this.stone(x, y, 2, y > floor - 14 ? .25 : 0));
    teeth(cx - G - 2, cx + G, o.house, 12, 6, 8, 2);
    // The gate: a ring of long stones, oak doors, the portcullis drawn up over them
    const inside = (x, y, r) => { const d = Math.abs(x - cx + .5), rr = ry + (r - aw), sy = ay + ry; return d < r && y < floor && (y >= sy || Math.hypot(d / r, (y - sy) / rr) < 1); };
    for (let y = 0; y < floor; y++) for (let x = Math.max(0, cx - aw - 12); x < Math.min(W, cx + aw + 12); x++) {
      if (inside(x, y, aw)) {
        const n = Math.floor((x - cx + 200) / 9), k = (x - cx + 200) % 9, jamb = !inside(x - 4, y, aw) || !inside(x + 4, y, aw) || !inside(x, y - 5, aw);
        let f = k == 0 ? [34, 21, 14] : rnd(n * 3) > .5 ? [104, 66, 42] : [92, 58, 36]; if (k == 1) f = [128, 84, 54]; if (rnd(x * 31 + (y >> 2)) > .9) f = dim(f, .76); if (x == cx || x == cx - 1) f = [18, 11, 8];
        P(x, y, dim(f, jamb ? .5 : .86));
      } else if (inside(x, y, aw + 8)) {
        const sy = ay + ry, st = y >= sy, a = st ? Math.floor((floor - y) / 9) : Math.floor(Math.atan2((y - sy) / ry, (x - cx) / aw) * 9) + 90, b = st ? (floor - y) % 9 : (Math.atan2((y - sy) / ry, (x - cx) / aw) * 9 + 90) % 1 * 9;
        P(x, y, b < 1 ? [66, 58, 55] : dim([176, 161, 146], .86 + .2 * rnd(a + (x > cx ? 40 : 0))));
      }
    }
    for (let y = 0; y < floor; y++) for (let x = 0; x < W; x++) if (!inside(x, y, aw) && inside(x, y, aw + 1.3) || !inside(x, y, aw + 8) && inside(x, y, aw + 9.2)) P(x, y, INK);
    for (const by of o.bands) for (let x = cx - aw + 1; x < cx + aw; x++) if (inside(x, by, aw) && x != cx && x != cx - 1) { P(x, by, [104, 98, 96]); for (let j = 1; j < 4; j++) P(x, by + j, [58, 54, 54]); P(x, by + 4, [24, 21, 20]); if ((x - cx + 200) % 9 == 4) { P(x, by + 1, [205, 164, 84]); P(x, by + 2, [138, 106, 44]); } }
    for (const s of [-7, 6]) for (let a = 0; a < 24; a++) P(Math.round(cx + s + 3.6 * Math.cos(a / 3.8)), Math.round(o.ring + 4 + 4 * Math.sin(a / 3.8)), a < 12 ? [138, 106, 44] : [217, 173, 85]);
    for (let y = ay; y < o.grate; y++) for (let x = cx - aw; x < cx + aw; x++) if (inside(x, y, aw)) { const a = (x - cx + 203) % 9, bar = a < 3, tip = y >= o.grate - 5; if (tip ? bar && Math.abs(a - 1) <= (o.grate - 1 - y) / 2.5 : bar || (o.grate - y) % 9 < 3 && y < o.grate - 5) P(x, y, a == 0 || !bar && (o.grate - y) % 9 == 2 ? [116, 112, 114] : a == 2 ? [36, 33, 35] : [74, 70, 73]); else if (!tip) P(x, y, [30, 19, 14]); }
    // A crest over the gate: the seal on a shield
    if (o.crest) for (let y = -8; y < 11; y++) for (let x = -8; x <= 8; x++) { const w = y < 2 ? 8 : 8 - (y - 2) * .9; if (Math.abs(x) > w) continue; const e = Math.abs(x) > w - 1.1 || y == -8, d = Math.hypot(x, y + .5); P(cx + x, o.crest + y, e ? INK : Math.abs(x) > w - 2.4 || y == -7 ? [217, 173, 85] : d < 4.4 ? d > 3 ? [243, 205, 117] : [206, 78, 52] : [112, 34, 30]); }
    // Two round towers: courses squeezed at the edges, a wider crown on corbels, a tiled cone
    for (const s of [-1, 1]) {
      const tx = cx + s * (o.tower + o.tr - 6), r = o.tr, shade = u => 1.12 - .62 * u * u + -s * .10 * u;
      for (let x = -r; x <= r; x++) { const u = x / (r + .5), sx = Math.round(Math.asin(u) * r * 1.15); for (let y = o.crown; y < floor + 2; y++) P(tx + x, y, Math.abs(x) == r ? INK : dim(this.stone(sx + 60, y, 5 + s, y > floor - 30 ? .3 : .04), shade(u))); }
      const R = r + 4; for (let x = -R; x <= R; x++) { const u = x / (R + .5), sx = Math.round(Math.asin(u) * R * 1.1); for (let y = o.crown; y < o.crown + 13; y++) P(tx + x, y, Math.abs(x) == R || y == o.crown ? INK : y < o.crown + 3 ? dim([182, 168, 154], shade(u)) : dim(this.stone(sx + 90, y, 9, 0), shade(u) * 1.03)); if (((x + 200) % 7) < 4) for (let j = 0; j < 4; j++) P(tx + x, o.crown + 13 + j, j == 3 ? INK : dim([150, 137, 126], shade(u) * (1 - j * .1))); else P(tx + x, o.crown + 13, INK); }
      teeth(tx - R, tx + R + 1, o.crown, 9, 5, 7, 7, x => shade((x - tx) / R));
      const ch = o.cone, cr = r - 1, cy = o.crown - 5; for (let y = 0; y < ch; y++) { const w = Math.round(1 + (cr + 2) * Math.pow(y / ch, 1.12)); for (let x = -w; x <= w; x++) { const u = x / (w + .5), t = (x + (y >> 2) * 3 + 90) % 6, e = Math.abs(x) == w; P(tx + x, cy - ch + y, e || y == ch - 1 ? INK : dim([168, 66, 50], (1.12 - .55 * u * u - s * .12 * u) * (y % 4 == 3 ? .66 : t == 0 ? .8 : 1) * (.92 + .16 * rnd((y >> 2) * 9 + Math.floor((x + (y >> 2) * 3 + 90) / 6))))); } }
      for (let j = 0; j < 9; j++) P(tx, cy - ch - j, j > 7 ? [243, 205, 117] : [120, 92, 52]); this.poles = (this.poles || []).concat([[tx, cy - ch - 8, s]]);
      for (const [wx, wy, h] of o.slits) for (let y = -1; y <= h; y++) for (let x = -2; x <= 2; x++) { const e = Math.abs(x) == 2 || y == -1 || y == h; if (e) P(tx + s * wx + x, wy + y, Math.abs(x) == 2 && (y == -1 || y == h) ? [142, 130, 121] : [92, 82, 78]); else { P(tx + s * wx + x, wy + y, [20, 15, 16]); this.glow.push([tx + s * wx + x, wy + y]); } }
      if (o.ivy) for (let i = 0; i < 90; i++) { const k = rnd(i + s * 50 + 200), ix = tx + s * (r - 3 - Math.floor(rnd(i + 9) * 15 * (1 - k * .55))), iy = floor - Math.floor(k * o.ivy); const q = rnd(i + 3); for (const [a, b] of [[0, 0], [1, 0], [0, 1], [-1, 0], [1, 1]]) P(ix + a, iy + b, b ? [40, 68, 40] : q > .6 ? [96, 134, 66] : [66, 102, 52]); }
    }
    // The ground: a cobbled road coming out of the gate, grass, the wall's shadow
    for (let y = floor; y < H; y++) { const d = y - floor, z = (d + 5) / 5, row = Math.floor(Math.log2(z) * 5.2), pr = d ? Math.floor(Math.log2((d + 4) / 5) * 5.2) : row;
      for (let x = 0; x < W; x++) {
        const rw = aw * .86 + d * o.spread + 2.4 * Math.sin(y * .55) * z * .25, off = Math.abs(x - cx + .5), sh = clamp(.62 + d * .07, 0, 1); let f;
        if (off < rw) { const u = (x - cx) / z / 6.5 + (row & 1) * .5 + 90, a = u - Math.floor(u), seam = a * z * 6.5 < 1 || pr != row; f = seam ? [74, 62, 54] : dim([150, 132, 114], .84 + .3 * rnd(Math.floor(u) * 5 + row * 23)); if (Math.abs(off - rw * .42) < 1.6 * z) f = dim(f, .84); if (off > rw - 2 * z && rnd(x * 3 + y * 7) > .5) f = [92, 104, 58]; }
        else { const q = rnd((x >> 1) * 3 + y * 19), t = rnd(x * 7 + (y >> 1) * 5); f = q > .84 ? [126, 150, 74] : q > .5 ? [96, 124, 62] : [80, 108, 56]; if (t > .986) f = rnd(x) > .5 ? [240, 214, 130] : [226, 120, 104]; }
        P(x, y, dim(f, sh));
      } }
    for (let x = 0; x < W; x++) { if (Math.abs(x - cx) < aw + 9) { P(x, floor, INK); continue; } const h = 1 + Math.floor(rnd(x + 31) * 4); for (let j = 0; j < h; j++) P(x, floor - j, j == h - 1 ? [112, 140, 70] : [62, 88, 48]); }
    for (const s of [-1, 1]) for (const [bx, r] of o.bushes) for (let j = -r; j <= 2; j++) for (let i = -r - 3; i <= r + 3; i++) { const lump = Math.hypot(i / (r + 3), j / r) + .16 * Math.sin(i * 1.3 + bx) * Math.cos(j * 1.1); if (lump > 1) continue; const l = -j / r + -i / r * .3 + rnd(i * 7 + j * 13 + bx) * .7; P(cx + s * bx + i, floor + 1 + j, lump > .88 ? [28, 42, 28] : l > .95 ? [118, 148, 74] : l > .4 ? [78, 110, 56] : [52, 80, 44]); }
    this.base = g.getImageData(0, 0, W, H).data;
  }
  skyline(look) { // roofs, spires and the castle over the wall
    if (this.town[look]) return this.town[look]; const { W, H, cx, o } = this, c = this.town[look] = mk(W, H), g = c.getContext('2d'), T = TOWN[look], R = (x, y, w, h, f) => { g.fillStyle = f; g.fillRect(Math.round(x), Math.round(y), Math.round(w), Math.round(h)); }, B = o.wall + 6;
    const build = (x, w, top, rh, p, k, seed) => { R(x, top, w, B - top, p[0]); R(x + w * .6, top, w * .4 + .5, B - top, p[1]);
      for (let j = 0; j < rh; j++) { const hw = k == 'spire' ? (w / 2 + 1.5) * (j + 1) / rh : w / 2 + 2 - (rh - j) * .55; R(x + w / 2 - hw, top - rh + j, hw * 2, 1, p[2]); R(x + w / 2 + hw * .2, top - rh + j, hw * .8, 1, p[3]); }
      if (k == 'keep') for (let i = 0; i < w; i += 5) R(x + i, top - 3, 3, 3, p[0]); if (k == 'spire') R(x + w / 2 - .5, top - rh - 4, 1, 4, p[3]);
      for (let y = top + 4; y < B - 3; y += 6) for (let i = 2; i < w - 2; i += 5) if (rnd(seed + y * 3 + i * 7) > .62) R(x + i, y, 1.6, 2, T.win); };
    const cy = o.castle; build(cx - 34, 68, cy + 14, 0, T.far, 'keep', 1); build(cx - 13, 26, cy, 0, T.far, 'keep', 2); build(cx - 40, 11, cy + 4, 13, T.far, 'spire', 3); build(cx + 29, 11, cy + 4, 13, T.far, 'spire', 4); build(cx - 21, 8, cy + 3, 10, T.far, 'spire', 6); build(cx + 13, 8, cy + 3, 10, T.far, 'spire', 7); build(cx - 5, 10, cy - 8, 11, T.far, 'spire', 5);
    for (const s of [-1, 1]) o.roofs.forEach(([x, w, h, k], i) => build(cx + s * x - w / 2, w, B - 14 - h, k == 'spire' ? 14 : 8, T.near, k, 20 + i * 5 + s));
    return c;
  }
  banner(put, bx, y0, h, t) { // red cloth, gold hem, the seal; sways from its rod
    for (let x = -9; x <= 9; x++) { put(bx + x, y0 - 2, 206, 164, 84); put(bx + x, y0 - 1, 104, 74, 32); }
    for (let y = 0; y < h; y++) { const sw = Math.sin(t * 1.1 + y * .05 + bx) * y / h * 1.6; for (let x = -7; x <= 7; x++) { if (y > h - 6 && Math.abs(x) < (y - h + 6) * 1.2) continue; const fold = Math.sin(x * .9 + y * .06 + t * .9) * 13; let c = Math.abs(x) > 5 ? [214, 168, 82] : [172 + fold, 48 + fold * .4, 40 + fold * .3];
      const d = Math.hypot(x, y - h * .42); if (d < 4.8) c = d > 3.2 ? [243, 205, 117] : [214, 92, 62]; put(Math.round(bx + x + sw), y0 + y, ...c); } }
  }
  flag(put, x, y, s, t) { for (let i = 1; i < 15; i++) { const w = Math.sin(t * 4.2 - i * .55) * Math.min(1.5, i * .18), h = 7 - i * .34; for (let j = 0; j < h; j++) put(x + i, Math.round(y + 1 + j + w + i * .12), ...(j < 1 ? [222, 96, 70] : i < 3 ? [217, 173, 85] : [182, 54, 44])); } }
  burn(f) { for (let x = 0; x < 20; x++) f[33 * 20 + x] = x > 2 && x < 17 ? .8 + .2 * Math.random() : 0; for (let y = 0; y < 33; y++) for (let x = 0; x < 20; x++) { const s = clamp(x + Math.floor(Math.random() * 3) - 1, 0, 19); f[y * 20 + x] = Math.max(0, f[(y + 1) * 20 + s] - Math.random() * .06 - Math.abs(x - 9.5) * .0045); } }
  sky(g, look, t) {
    const { W, H, o } = this, y = o.horizon - EXT - 30; if (!this.top) this.top = LOOKN.map(n => { const c = mk(1, 1), q = c.getContext('2d', { willReadFrequently: true }); q.drawImage(IMG['sky_' + n], 0, 0, LW, 1, 0, 0, 1, 1); return `rgb(${[...q.getImageData(0, 0, 1, 1).data].slice(0, 3)})`; }); g.fillStyle = this.top[look]; g.fillRect(0, 0, W, H); // above the art, its own top colour
    for (let x = 0; x < W; x += LW) g.drawImage(IMG['sky_' + LOOKN[look]], x, y);
    if (look == 0) for (let i = 0; i < 2; i++) { g.globalAlpha = .7 + .3 * Math.sin(t * 1.3 + i * 3); for (let k = 0; k < 4; k++) g.drawImage(IMG['stars_' + i], (k & 1) * 280 - 30 * i, o.horizon - 70 - (k >> 1) * 44); g.globalAlpha = 1; }
    disc(g, Math.round(W * o.orb[0]), o.orb[1], look == 0 ? 7 : 6, look, .6);
    clouds(g, look, -560 - t * 1.0, Math.max(0, o.horizon - 78), .6); clouds(g, look, -300 - t * 2.0, o.horizon - 46, .95);
  }
  draw(t, look) {
    const { W, H, cx, o, base, fx, fy, floor } = this, px = this.img.data, g = this.c.getContext('2d'), step = Math.floor(t * 14), A = AMB[look]; g.imageSmoothingEnabled = false;
    if (step != this.last) { if (this.last < 0) for (let i = 0; i < 60; i++) this.fire.forEach(f => this.burn(f)); this.fire.forEach(f => this.burn(f)); this.last = step; }
    this.sky(g, look, t); g.drawImage(this.skyline(look), 0, 0);
    const col = new Uint8ClampedArray(base), put = (x, y, r, gg, b) => { if (x < 0 || x >= W || y < 0 || y >= H) return; const i = (y * W + x) * 4; col[i] = r; col[i + 1] = gg; col[i + 2] = b; col[i + 3] = 255; };
    for (const s of [-1, 1]) if (o.banner) this.banner(put, cx + s * (o.tower + o.tr - 6), o.banner, o.bannerH, t); for (const [x, y, s] of this.poles) this.flag(put, x, y, s, t);
    const fl = [0, 1].map(i => FIRE[look] * (.93 + .07 * Math.sin(t * 9 + i * 2) * Math.sin(t * 5.3 + i) + .04 * Math.sin(t * 23 + i * 4)));
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const k = (y * W + x) * 4; px[k + 3] = col[k + 3]; if (!col[k + 3]) continue; let L = 0;
      for (let i = 0; i < 2; i++) { const dx = x - fx[i], dy = (y - fy + 8) * (y > floor ? 1.4 : 1), d = Math.sqrt(dx * dx + dy * dy) / o.reach; L += fl[i] / (1 + d * d * 4.2); }
      const s = Math.max(0, Math.floor((L - .10) * 9 + bay(x, y))) / 9, v = y > floor ? 1 - .25 * (y - floor) / (H - floor) : 1;
      px[k] = col[k] * (A[0] * v + s * .98); px[k + 1] = col[k + 1] * (A[1] * v + s * .60); px[k + 2] = col[k + 2] * (A[2] * v + s * .24);
    }
    const lg = this.lit.getContext('2d'); lg.putImageData(this.img, 0, 0); g.drawImage(this.lit, 0, 0);
    if (look != 2) { g.fillStyle = look == 1 ? 'rgba(255,214,130,.75)' : '#ffd070'; for (const [x, y] of this.glow) g.fillRect(x, y, 1, 1); }
    const guard = tinted('guard', ['#a0a8d0', '#f3dcd8', '#ffffff', '#e2b0a4'][look]); // the game's town guards
    for (const s of [-1, 1]) { const f = Math.floor(t * 1.6 + (s > 0 ? .4 : 0)) & 1; g.save(); g.translate(cx + s * o.guard, floor + o.guardY); g.scale(s, 1); g.drawImage(guard, f * 48, 0, 48, 48, -24, -46, 48, 48); g.restore(); }
    fx.forEach((bx, i) => this.brazier(g, bx, i)); this.embers(g, t); this.near(g, look, t);
  }
  brazier(g, bx, i) {
    const { fy, floor } = this, R = (x, y, w, h, f) => { g.fillStyle = f; g.fillRect(bx + x, y, w, h); }, f = this.fire[i], b = floor + 7;
    for (let y = 0; y < 34; y++) for (let x = 0; x < 20; x++) { const v = f[y * 20 + x] + (bay(x, y) - .5) * .06; if (v < .1) continue; g.fillStyle = v > .74 ? '#fff0c4' : v > .58 ? '#ffd35e' : v > .42 ? '#ff9a2e' : v > .26 ? '#e2541c' : 'rgba(140,34,16,.75)'; g.fillRect(bx - 10 + x, fy - 33 + y, 1, 1); }
    R(-10, fy, 20, 1, '#6a625e'); R(-10, fy + 1, 20, 4, '#2b2624'); R(-8, fy + 5, 16, 2, '#231f1d'); R(-5, fy + 7, 10, 1, '#1a1615'); for (const a of [-8, -4, 0, 4, 8]) R(a - 1, fy + 2, 1, 2, '#ff9a2e');
    for (let j = 0; j < b - fy - 8; j++) { const k = Math.round(j * .22); R(-4 - k, fy + 8 + j, 2, 1, '#2b2624'); R(2 + k, fy + 8 + j, 2, 1, '#1d1918'); } R(-1, fy + 8, 2, b - fy - 9, '#231f1d');
  }
  embers(g, t) {
    for (let i = 0; i < 46; i++) { const life = 3.2 + 4 * rnd(i), p = (t / life + rnd(i + 70)) % 1, x = this.fx[i & 1] + (rnd(i + 5) - .5) * 12 + Math.sin(t * 1.1 + i * 2.1) * 6 * p + (rnd(i + 30) - .5) * 60 * p, y = this.fy - 8 - p * this.o.rise2, a = p < .1 ? p * 10 : 1 - p; if (a < .06) continue;
      g.fillStyle = p < .35 ? `rgba(255,214,120,${a})` : `rgba(255,${130 - 60 * p | 0},50,${a})`; const s = i % 11 == 0 ? 2 : 1; g.fillRect(Math.round(x), Math.round(y), s, s); }
  }
  near(g, look, t) { // grass close to the camera at both sides of the road
    const { W, H, cx, o } = this, C = [['#060918', '#111b3c'], ['#1e1828', '#4a3a50'], ['#0c2618', '#235230'], ['#170d1c', '#4c2234']][look];
    for (let x = -3; x < W + 3; x++) { const e = clamp((Math.abs(x - cx) - W * .27) / (W * .23)); if (e <= 0) continue; const b = e * 11 + 1.6 * Math.sin(x * .15), top = Math.round(b + (rnd(x + 5) > .4 ? rnd(x + 77) * (3 + e * 9) : 0)), sw = Math.sin(t * 1.4 + x * .12) * 1.2 + (rnd(x) - .5) * 4;
      for (let j = 0; j < top; j++) { const k = j > b ? (j - b) / 7 : 0; g.fillStyle = j >= top - 2 && top - b > 3 ? C[1] : C[0]; g.fillRect(x + Math.round(sw * k * k), H - 1 - j, 1, 1); } }
  }
}
