// The loading screen's backdrop: the keep's gate by firelight. Every pixel is lit from the two braziers, in dithered steps.
class Keep {
  constructor(canvas, o) {
    this.c = canvas; this.o = o; const W = this.W = canvas.width, H = this.H = canvas.height; this.cx = W >> 1; this.floor = Math.round(H * o.floor);
    this.fx = [this.cx - o.brazier, this.cx + o.brazier]; this.fy = this.floor - 33; this.fire = [new Float32Array(20 * 34), new Float32Array(20 * 34)]; this.last = -1;
    this.bake(); this.img = canvas.getContext('2d').createImageData(W, H);
  }
  bake() {
    const { W, H, cx, floor, o } = this, c = mk(W, H), g = c.getContext('2d'), R = (x, y, w, h, f) => { g.fillStyle = f; g.fillRect(x, y, w, h); };
    g.imageSmoothingEnabled = false;
    for (let y = 0; y < floor; y += 16) for (let x = cx % 32 - 32; x < W; x += 32) g.drawImage(IMG.wall, x, y);
    for (let i = 0; i < W * floor / 260; i++) { const y = (rnd(i) * floor >> 3) * 8, x = (rnd(i + 900) * W >> 4) * 16; R(x + 1, y + 1, 14, 6, rnd(i + 50) > .5 ? 'rgba(0,0,0,.16)' : 'rgba(255,220,190,.07)'); }
    // Pillars
    for (const px of [cx - o.pillar, cx + o.pillar]) {
      R(px - 11, 0, 22, floor, '#4a3c38'); for (let y = 6; y < floor - 8; y += 12) { R(px - 11, y, 22, 1, '#241c1a'); R(px - 11, y + 1, 22, 1, '#5c4c46'); }
      R(px - 11, 0, 2, floor, '#5e4e48'); R(px + 8, 0, 3, floor, '#332926'); R(px - 12, 0, 1, floor, '#120d0c'); R(px + 11, 0, 1, floor, '#120d0c');
      R(px - 14, floor - 9, 28, 9, '#54453f'); R(px - 14, floor - 9, 28, 1, '#75635a'); R(px - 14, floor - 1, 28, 1, '#1a1412');
      if (o.cap) { R(px - 14, o.cap, 28, 7, '#54453f'); R(px - 14, o.cap, 28, 1, '#75635a'); R(px - 12, o.cap + 7, 24, 1, '#1a1412'); }
    }
    // The gate: a stone arch, planks, iron bands
    const aw = o.gate, ay = o.arch, inside = (x, y, r) => Math.abs(x - cx + .5) < r && (y >= ay + r * .8 || Math.hypot(x - cx + .5, (y - ay - r * .8) * 1.25) < r) && y < floor;
    for (let y = 0; y < floor; y++) for (let x = 0; x < W; x++) {
      if (inside(x, y, aw)) {
        const n = Math.floor((x - cx + 200) / 9), k = (x - cx + 200) % 9; let f = k == 0 ? '#120a07' : rnd(n * 3) > .5 ? '#3a2417' : '#332014'; if (k == 1) f = '#4a2f1e'; if (rnd(x * 31 + (y >> 2)) > .9) f = '#2a190f';
        if (x == cx || x == cx - 1) f = '#0c0705'; R(x, y, 1, 1, f);
      } else if (inside(x, y, aw + 9)) {
        const a = y >= ay + aw * .8 ? Math.floor(y / 11) : Math.floor(Math.atan2(y - ay - aw * .8, x - cx) * 8) + 60, b = y >= ay + aw * .8 ? y % 11 : (Math.atan2(y - ay - aw * .8, x - cx) * 8 + 60) % 1 * 11;
        R(x, y, 1, 1, b < 1 ? '#1e1715' : rnd(a) > .5 ? '#5e4f49' : '#54463f');
      }
    }
    for (let y = 0; y < floor; y++) for (let x = 0; x < W; x++) if (!inside(x, y, aw) && inside(x, y, aw + 1.4) || !inside(x, y, aw + 9) && inside(x, y, aw + 10.2)) R(x, y, 1, 1, '#140e0c');
    for (const by of o.bands) for (let x = cx - aw + 1; x < cx + aw; x++) if (inside(x, by, aw) && x != cx && x != cx - 1) { R(x, by, 1, 5, '#2b2928'); R(x, by, 1, 1, '#4d4a48'); R(x, by + 4, 1, 1, '#121110'); if ((x - cx + 200) % 9 == 4) { R(x, by + 2, 1, 1, '#8a6a2c'); } }
    // The floor: flagstones going away, a red carpet
    for (let y = floor; y < H; y++) { const z = (y - floor + 3) / 3, row = Math.floor(Math.log2(z) * 2.2);
      for (let x = 0; x < W; x++) { const u = (x - cx) / z / 5 + (row & 1) * 1.5 + 90, seam = (u / 3 % 1) * 3 * z * 5 < 1, edge = Math.floor(Math.log2((y - floor + 2) / 3 + .001) * 2.2) != row; let f = seam || edge ? '#241a17' : rnd(row * 9 + Math.floor(u / 3)) > .5 ? '#66524a' : '#584740';
        const cw = aw * .42 + (y - floor) * o.spread, d = Math.abs(x - cx + .5); if (d < cw) f = d > cw - 2 ? '#2a0f0c' : d > cw - 4 ? '#b88a3a' : (x + y) % 7 == 0 ? '#7a2620' : '#6a1f1a'; R(x, y, 1, 1, f); } }
    R(0, floor, W, 1, '#0e0a09');
    this.base = g.getImageData(0, 0, W, H).data;
  }
  banner(put, bx, y0, h, t) { // red cloth, gold hem, the seal; sways from the rod
    for (let x = -12; x <= 12; x++) { put(bx + x, y0 - 2, 138, 106, 44); put(bx + x, y0 - 1, 90, 63, 20); }
    for (let y = 0; y < h; y++) { const sw = Math.sin(t * 1.1 + y * .05 + bx) * y / h * 1.8; for (let x = -10; x <= 10; x++) { if (y > h - 8 && Math.abs(x) < (y - h + 8) * 1.2) continue; const fold = Math.sin(x * .8 + y * .06 + t * .9) * 10, hem = Math.abs(x) > 8, k = Math.abs(x); let c = hem ? [200, 154, 70] : [138 + fold, 38 + fold * .4, 32 + fold * .3];
      const d = Math.hypot(x, y - h * .42); if (d < 6.5) c = d > 4.6 ? [217, 173, 85] : [196, 72, 48]; if (Math.hypot(x + 1.6, y - h * .42 + 1.6) < 1.3) c = [244, 150, 110]; put(Math.round(bx + x + sw), y0 + y, ...c); } }
  }
  burn(f, seed) { // a small "doom fire", 20 wide
    for (let x = 0; x < 20; x++) f[33 * 20 + x] = x > 2 && x < 17 ? .8 + .2 * Math.random() : 0;
    for (let y = 0; y < 33; y++) for (let x = 0; x < 20; x++) { const s = clamp(x + Math.floor(Math.random() * 3) - 1, 0, 19); f[y * 20 + x] = Math.max(0, f[(y + 1) * 20 + s] - Math.random() * .055 - Math.abs(x - 9.5) * .0042); }
  }
  draw(t) {
    const { W, H, cx, o, base, fx, fy, floor } = this, px = this.img.data, step = Math.floor(t * 14);
    if (step != this.last) { if (this.last < 0) for (let i = 0; i < 60; i++) this.fire.forEach(f => this.burn(f)); this.fire.forEach(f => this.burn(f)); this.last = step; }
    const col = new Uint8ClampedArray(base), put = (x, y, r, g, b) => { if (x < 0 || x >= W || y < 0 || y >= H) return; const i = (y * W + x) * 4; col[i] = r; col[i + 1] = g; col[i + 2] = b; };
    for (const s of [-1, 1]) if (o.banner) this.banner(put, cx + s * o.banner, o.bannerY, o.bannerH, t);
    const fl = [0, 1].map(i => .93 + .07 * Math.sin(t * 9 + i * 2) * Math.sin(t * 5.3 + i) + .04 * Math.sin(t * 23 + i * 4));
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      let L = 0; for (let i = 0; i < 2; i++) { const dx = x - fx[i], dy = (y - fy + 10) * (y > floor ? 1.15 : 1), d = Math.sqrt(dx * dx + dy * dy) / o.reach; L += fl[i] / (1 + d * d * 3.2) * 1.55; }
       const s = Math.max(0, Math.floor((L - .12) * 7 + bay(x, y))) / 7, k = (y * W + x) * 4;
      px[k] = col[k] * (.20 + s * 1.34); px[k + 1] = col[k + 1] * (.19 + s * .98); px[k + 2] = col[k + 2] * (.27 + s * .62); px[k + 3] = 255;
    }
    const g = this.c.getContext('2d'); g.putImageData(this.img, 0, 0);
    fx.forEach((bx, i) => this.brazier(g, bx, i)); this.embers(g, t);
  }
  brazier(g, bx, i) {
    const { fy, floor } = this, R = (x, y, w, h, f) => { g.fillStyle = f; g.fillRect(bx + x, y, w, h); }, f = this.fire[i];
    for (let y = 0; y < 34; y++) for (let x = 0; x < 20; x++) { const v = f[y * 20 + x] + (bay(x, y) - .5) * .06; if (v < .1) continue; g.fillStyle = v > .74 ? '#fff0c4' : v > .58 ? '#ffd35e' : v > .42 ? '#ff9a2e' : v > .26 ? '#e2541c' : 'rgba(140,34,16,.75)'; g.fillRect(bx - 10 + x, fy - 33 + y, 1, 1); }
    R(-11, fy, 22, 2, '#8a6a2c'); R(-11, fy, 22, 1, '#d9ad55'); R(-10, fy + 2, 20, 3, '#2b2624'); R(-8, fy + 5, 16, 2, '#231f1d'); R(-5, fy + 7, 10, 1, '#1a1615'); R(-10, fy + 2, 1, 3, '#5a4a3c');
    for (const a of [-7, -2, 3, 8]) R(a - 1, fy + 3, 1, 1, '#ff9a2e');
    R(-1, fy + 8, 3, floor - fy - 2, '#231f1d'); R(-1, fy + 8, 1, floor - fy - 2, '#54453f'); R(-7, floor + 5, 15, 2, '#231f1d'); R(-7, floor + 5, 15, 1, '#54453f'); R(-3, fy + 16, 7, 2, '#8a6a2c');
  }
  embers(g, t) {
    const { W, H } = this;
    for (let i = 0; i < 64; i++) {
      const life = 3.2 + 4 * rnd(i), p = (t / life + rnd(i + 70)) % 1, from = i % 3 ? this.fx[i & 1] + (rnd(i + 5) - .5) * 14 : rnd(i + 8) * W, y0 = i % 3 ? this.fy - 8 : H;
      const x = from + Math.sin(t * 1.1 + i * 2.1) * 6 * p + (rnd(i + 30) - .5) * 70 * p, y = y0 - p * (H * (i % 3 ? .62 : .8)), a = p < .1 ? p * 10 : 1 - p; if (a < .06) continue;
      g.fillStyle = p < .35 ? `rgba(255,214,120,${a})` : `rgba(255,${130 - 60 * p | 0},50,${a})`; const s = i % 9 == 0 ? 2 : 1; g.fillRect(Math.round(x), Math.round(y), s, s);
    }
  }
}
