// The title screen over each wall. Title(root, {wall: 'today' | 'a' | 'b', look, phone}) -> {tick(seconds)}
const G = 25 / 6, ART = D.art; // a wall pixel: 5 at 1080p
const FOLK = [{ name: 'Aldric', lv: 24, art: 'hero' }, { name: 'Maeve', lv: 412, art: 'p2' }, { name: 'Pip', lv: 125, art: 'p3' }, { name: 'Rowan', lv: 96, art: 'p4' }];
const load = src => new Promise(r => { const i = new Image(); i.onload = () => r(i); i.src = src; });

async function Title(root, o) {
  const ph = !!o.phone, now = o.wall == 'today', W = ph ? 480 : 1600, H = ph ? 1040 : 900, px = ph ? 2.5 : G;
  const set = now ? [] : await Promise.all(D[`${o.wall}_${ph ? 'tall' : 'wide'}_${o.look}`].map(async ([k, src]) => [k, await load(src)]));
  const piece = ph && !now ? await Promise.all(D[`${o.wall}_wide_${o.look}`].map(async ([k, src]) => [k, await load(src)])) : set; // the slots' own bit of wall
  const tile = await load(ART.tinted), at = ph ? [96, 198] : [266, 186];
  const cloth = `--face:url(${ART.face});--roll:url(${ART.gold_roll})`, plank = (t, s) => `<div class="plank ${s ? 'small' : ''}" style="border-image:url(${ART[s ? 'plank_s' : 'plank']}) ${s ? '5 16 5 16' : '8 22 9 22'} fill/${s ? '10px 32px' : '16px 44px 18px'}/0 repeat;image-rendering:pixelated"><span>${t}</span></div>`;
  const size = now ? (ph ? 10 : 18) : px * 4, feet = now ? (ph ? 500 : 775) : at[1] * px, mid = now ? (ph ? 240 : 1108) : at[0] * px; // the adventurer: one of their pixels
  const lay = (k, im) => `<img class="lay" data-k="${k}" src="${im.src}" style="left:0;top:0;width:${im.width * px}px;height:${im.height * px}px">`;
  const under = set.filter(l => l[0] != 'front').map(l => lay(...l)).join(''), over = set.filter(l => l[0] == 'front').map(l => lay(...l)).join('');
  root.className = 'scr new' + (ph ? ' phone' : ''); root.style = cloth;
  root.innerHTML = (now ? `<div class="lay" style="inset:0;background:url(${ART.tinted}) 0 0/128px 64px;image-rendering:pixelated"></div><div class="raybox">${[[16, 9, 100], [33, 5, 87], [45, 14, 97], [67, 6, 77]].map(r => `<i style="left:${r[0]}%;width:${r[1]}%;height:${r[2]}%"></i>`).join('')}</div><div class="pill" style="left:${mid - (ph ? 85 : 170)}px;width:${ph ? 170 : 340}px;top:${feet - 36}px"></div>` : under)
    + `<img class="lay man" src="${ART.hero}" style="width:${32 * size}px;left:${mid - 16 * size}px;top:${feet - 31 * size}px">${over}<canvas class="lay motes" width="${Math.ceil(W / px)}" height="${Math.ceil(H / px)}" style="left:0;top:0;width:${Math.ceil(W / px) * px}px"></canvas>`
    + `<div class="scrim"></div>${ph ? '<div class="veil"></div>' : ''}<div class="col"><div class="title"><div class="halo"></div><div class="gly">${[0, 1, 2, 3, 4, 5, 6].map(i => `<img src="${ART['glyph' + i]}">`).join('')}</div><div class="rule"><u></u><i class="dia s"></i><i class="dia"></i><i class="dia s"></i><u></u></div></div>${ph ? '<div class="sp"></div>' : ''}<div class="slots">`
    + FOLK.map((p, i) => i ? `<div class="slot row"><canvas data-s="${i}" width="200" height="28"></canvas><div class="p"><img src="${ART[p.art]}"></div>${plank(p.name, 1)}<div class="r"><div class="tag">LV ${p.lv}</div></div></div>`
      : `<div class="slot hero"><div class="band"><canvas data-s="0" width="273" height="54"></canvas></div><div class="in"></div>${['left:-8px;top:-8px', 'right:-8px;top:-8px', 'left:-8px;bottom:-8px', 'right:-8px;bottom:-8px'].map(s => `<i class="cor" style="${s}"></i>`).join('')}<div class="port"><img src="${ART[p.art]}"><div class="tag">LV ${p.lv}</div></div>${plank(p.name)}<div class="ribbon"><button><b><i class="dia"></i>CONTINUE<i class="dia"></i><i class="shine"></i></b></button><i class="roll"></i><i class="roll r"></i></div><div class="trash"><i style="-webkit-mask:url(${ART.trash}) center/contain no-repeat;mask:url(${ART.trash}) center/contain no-repeat"></i></div></div>`).join('')
    + `<div class="slot free"><u></u><b><s>+</s></b><span>NEW ADVENTURER</span><u></u></div></div></div><div class="corner"><div class="gear"><img src="${ART.gear}"></div><div class="log"><i class="dia"></i>Changelog</div></div>`;

  // the slots of adventurers with no place of their own: a piece of the same wall
  for (const c of root.querySelectorAll('canvas[data-s]')) {
    const g = c.getContext('2d'), n = +c.dataset.s; g.imageSmoothingEnabled = false;
    if (now) { g.fillStyle = g.createPattern(tile, 'repeat'); g.fillRect(0, 0, 273, 54); continue; }
    const [x, y] = { a: [[100, 62], [0, 20], [60, 90], [150, 118]], b: [[130, 14], [44, 104], [150, 118], [96, 128]] }[o.wall][n];
    for (const [k, im] of piece) if (k != 'front') { g.globalAlpha = k == 'base' ? 1 : .8; g.drawImage(im, -x, -y); }
  }
  // where dust shows: only inside a ray
  const probe = document.createElement('canvas'); let mask = null;
  if (!now) { const im = set[0][1]; probe.width = im.width; probe.height = im.height; const g = probe.getContext('2d', { willReadFrequently: true }); for (const [k, i] of set) if (k.startsWith('ray')) g.drawImage(i, 0, 0); mask = g.getImageData(0, 0, im.width, im.height); }
  const rays = [...root.querySelectorAll('[data-k^=ray]')], front = root.querySelector('[data-k=front]'), man = root.querySelector('.man'), mg = root.querySelector('.motes').getContext('2d'), box = root.querySelector('.raybox'), shine = root.querySelector('.shine');
  const rn = i => { const s = Math.sin(i * 127.1 + 3.7) * 43758.5453; return s - Math.floor(s); };
  const breathe = (t, i) => .80 + .20 * Math.sin(t * 6.283 / (7 + i * 1.7) + i * 2.1); // each on its own clock
  const sun = { night: '190,210,255', dawn: '255,220,190', day: '255,240,196', dusk: '255,200,140' }[o.look || 'day'];
  return { tick(t) {
    rays.forEach((r, i) => r.style.opacity = breathe(t, i)); if (front) front.style.opacity = breathe(t, 1);
    if (box) box.style.opacity = .35 + .45 * (.5 - .5 * Math.cos(t * 6.283 / 8));
    man.style.transform = `translateY(${Math.floor(t) % 2 ? -size : 0}px)`;
    const k = (t % 5) / 1.5; shine.style.left = k < 1 ? -60 + k * 560 + 'px' : '-60px';
    const w = mg.canvas.width, h = mg.canvas.height; mg.clearRect(0, 0, w, h);
    for (let i = 0; i < (now ? 16 : 150); i++) {
      const life = 9 + rn(i) * 8, a = (t / life + rn(i + 50)) % 1, x = Math.floor(rn(i + 100) * w * (now ? .58 : 1) + (now ? w * .42 : 0) + Math.sin(t * .5 + i) * 3 - a * 8), y = Math.floor((now ? .92 - a * .57 : rn(i + 200) + (a - .5) * .16) * (ph ? 212 : h));
      let on = Math.sin(a * 3.1416) * (now ? .8 : 1);
      if (mask) { const j = (y * mask.width + x) * 4 + 3; on *= x >= 0 && y >= 0 && x < mask.width && y < mask.height ? Math.min(1, mask.data[j] / 120) : 0; on *= .55 + .45 * Math.sin(t * 1.3 + i * 2); }
      if (on > .08) { mg.fillStyle = `rgba(${sun},${on * .85})`; mg.fillRect(x, y, 1, 1); }
    }
  } };
}
