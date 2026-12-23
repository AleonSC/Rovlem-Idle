// The two screens as DOM over the canvases. Menu(root, {today, phone}) -> {show, look, tick}
const PEOPLE = [
  { name: 'Aldric', lv: 684, art: 'p_knight', place: 'tree_royal_oak', skill: 'woodcutting', node: 'Royal Oak' },
  { name: 'Maeve', lv: 412, art: 'p_hooded', place: 'smithy', skill: 'smithing', node: 'Duskite Sword' },
  { name: 'Pip', lv: 96, art: 'p_ranger', place: 'spot_shrimp', skill: 'fishing', node: 'Shrimp Spot' },
];
const el = (h) => { const d = document.createElement('div'); d.innerHTML = h.trim(); return d.firstChild; };
const mask = n => `-webkit-mask:url(${ART[n]}) center/contain no-repeat;mask:url(${ART[n]}) center/contain no-repeat`;
const plank = (t, s) => `<div class="plank ${s || ''}" style="border-image:url(${ART.plank}) 4 4 3 4 fill"><span>${t}</span></div>`;
const word = () => `<div class="gly">${[0, 1, 2, 3, 4, 5, 6].map(i => `<img src="${ART['glyph' + i]}">`).join('')}</div>`;
const tail = r => `<i class="t ${r}" style="background:${'#8a6a2c'};-webkit-mask:url(${ART.tail}) 0 0/100% 100%;mask:url(${ART.tail}) 0 0/100% 100%;mask-mode:alpha"></i>`;
const LOAD = 2.9;

function Menu(root, o) {
  const N = !o.today, ph = !!o.phone, S = { sel: 0, look: o.look == null ? 3 : o.look, del: false, make: false, load: -1, t0: 0, intro: 9 };
  root.className = 'scr ' + (N ? 'new' : 'old') + (ph ? ' phone' : '');
  const Z = N ? (ph ? 5 : 25 / 3) : ph ? 478 / 72 : 12.5, cw = N ? (ph ? 96 : 192) : Math.ceil(ph ? 480 / Z : 128), chh = N ? (ph ? 116 : 108) : 72; // new: 10 screen px at 1080p
  root.innerHTML = `<canvas class="bg" width="${cw}" height="${chh}" style="left:0;top:0;width:${cw * Z}px;height:${chh * Z}px"></canvas>`
    + (N ? '' : `<div class="raybox">${[[16, 9, 100], [33, 5, 87], [45, 14, 97], [67, 6, 77]].map(r => `<i style="left:${r[0]}%;width:${r[1]}%;height:${r[2]}%"></i>`).join('')}</div>`)
    + `<div class="scrim"></div>${N && ph ? '<div class="veil"></div>' : ''}` + (N ? '' : '<canvas class="bg man"></canvas>')
    + `<div class="col"><div class="title">${N ? '<div class="halo"></div>' : ''}${word()}${N ? '<div class="rule"><u></u><i class="dia s"></i><i class="dia"></i><i class="dia s"></i><u></u></div>' : ''}</div>${ph ? '<div class="sp"></div>' : ''}<div class="slots"></div></div>`
    + `<div class="log">${N ? '<i class="dia"></i>' : ''}Changelog</div>`
    + (N ? `<div class="load"><canvas width="${ph ? 160 : 320}" height="${ph ? 347 : 180}"></canvas><div class="mid"><div class="halo"></div><div class="warm"></div>${word()}<div class="bar"><div class="tr"><div class="f"></div><div class="g"></div><div class="hd"></div></div><i class="e"></i><i class="e r"></i></div></div></div>`
      : `<div class="load"><div class="em px" style="background-image:url(${ART.embers})"></div>${word()}<div class="bar"><i></i></div></div>`);
  const $ = q => root.querySelector(q), bg = $('canvas.bg'), man = $('.man'), slots = $('.slots'), load = $('.load');
  const scene = N && new Scene(bg, ph ? { shift: 0, feet: 17, heroX: 48, left: 0, phone: true } : { shift: -8, feet: 15, heroX: 133, left: .40 });
  const city = N && new City($('.load canvas'), ph ? { floor: 282, horizon: 128, wall: 156, house: 136, arch: 160, rise: 34, gate: 50, tower: 60, tr: 22, crown: 116, cone: 38, bands: [226, 262], ring: 240, grate: 178, crest: 0, castle: 92, roofs: [[52, 16, 24, 'gable'], [70, 14, 30, 'spire']], slits: [[-11, 152, 9], [-11, 196, 9]], bushes: [[78, 7]], spread: .5, brazier: 65, reach: 74, rise2: 150, guard: 40, guardY: 12, orb: [.76, 60] }
    : { floor: 150, horizon: 66, wall: 88, house: 48, arch: 60, rise: 28, gate: 62, tower: 74, tr: 25, crown: 46, cone: 32, bands: [80, 124], ring: 110, grate: 76, crest: 0, castle: 27, roofs: [[122, 18, 12, 'gable'], [139, 16, 20, 'spire'], [155, 20, 14, 'gable']], slits: [], banner: 68, bannerH: 42, ivy: 46, bushes: [[122, 7], [148, 9]], spread: 1.5, brazier: 80, reach: 58, rise2: 110, guard: 106, guardY: 9, orb: [.88, 26] });
  let strips = [];
  function build() {
    slots.innerHTML = ''; strips = [];
    PEOPLE.forEach((p, i) => slots.append(i == S.sel ? card(p) : row(p, i)));
    for (let i = PEOPLE.length; i < 5; i++) slots.append(S.make && i == PEOPLE.length ? make() : free());
  }
  const addStrip = (c, p, sx, sy) => { strips.push([c, p.place, sx, sy]); };
  function card(p) {
    const e = el(`<div class="slot hero ${S.del ? 'del' : ''}">${N ? `<div class="band"><canvas width="${ph ? 226 : 273}" height="${ph ? 36 : 54}"></canvas></div><div class="in"></div>${[['left:-8px;top:-8px'], ['right:-8px;top:-8px'], ['left:-8px;bottom:-8px'], ['right:-8px;bottom:-8px']].map(s => `<i class="cor" style="${s}"></i>`).join('')}` : ''}
      <div class="port"><img src="${ART[p.art]}"><div class="tag">LV ${p.lv}</div></div>${plank(p.name)}
      ${S.del ? '<div class="warn">Hold to delete forever</div><div class="hold"><i></i><span>HOLD TO DELETE</span></div><div class="keepb">Keep</div>'
        : (N ? `<div class="doing"><u></u><img src="${ART[p.skill]}">${p.skill.toUpperCase()}<i class="dia"></i><em>${p.node.toUpperCase()}</em><u></u></div>` : '')
        + `<div class="ribbon">${tail('')}${tail('r')}<button>${N ? '<i class="dia"></i>' : ''}${S.sel ? 'PLAY' : 'CONTINUE'}${N ? '<i class="dia"></i>' : ''}<i class="shine"></i></button></div><div class="trash"><i style="${mask('trash')}"></i></div>`}</div>`);
    if (N) addStrip(e.querySelector('.band canvas'), p, ph ? 27 : 0, ph ? 26 : 12);
    const q = (s, f) => { const b = e.querySelector(s); if (b) b.onclick = f; };
    q('.trash', () => { S.del = true; build(); }); q('.keepb', () => { S.del = false; build(); }); q('.ribbon button', () => api.play());
    return e;
  }
  function row(p, i) {
    const e = el(`<div class="slot row">${N ? `<canvas width="${ph ? 150 : 200}" height="${ph ? 24 : 28}"></canvas>` : ''}<div class="p"><img src="${ART[p.art]}"></div>${plank(p.name, 'small')}${N ? `<div class="r"><img src="${ART[p.skill]}"><div class="tag">LV ${p.lv}</div></div>` : `<div class="tag">LV ${p.lv}</div>`}</div>`);
    if (N) addStrip(e.querySelector('canvas'), p, p.place == 'smithy' ? 76 : 40, p.place == 'spot_shrimp' ? 20 : p.place == 'smithy' ? 18 : 14);
    e.onclick = () => { S.sel = i; S.del = S.make = false; S.t0 = now; build(); }; return e;
  }
  const free = () => { const e = el('<div class="slot free"><u></u><b><s>+</s></b><span>NEW ADVENTURER</span><u></u></div>'); if (N) e.onclick = () => { S.make = true; build(); slots.querySelector('input').focus({ preventScroll: true }); }; return e; };
  const make = () => { const e = el(`<div class="slot make"><input placeholder="Name your adventurer…" maxlength="24"><button>BEGIN</button><div class="x"><i style="${mask('close')}"></i></div></div>`); e.querySelector('.x').onclick = () => { S.make = false; build(); }; e.querySelector('button').onclick = () => api.play(); return e; };
  let now = 0; const back = k => { k -= 1; return k * k * (2.70158 * k + 1.70158) + 1; };
  function loading(t) { // Transitions.TickSplash's timing
    load.style.display = t < 0 || t >= LOAD ? 'none' : ''; if (t < 0 || t >= LOAD) return;
    load.querySelectorAll('.gly img').forEach((g, i) => { const k = clamp((t - .25 - .1 * i) / .45); g.style.opacity = k; g.style.transform = `translateY(${(1 - back(k)) * -40}px)`; });
    const bar = clamp((t - .9) / 1.5), n = N ? 24 : 12, w = Math.floor(bar * n) / n * 100; $('.bar').style.opacity = clamp((t - .8) / .2); $('.bar .f,.bar i').style.width = w + '%';
    if (N) { const h = $('.hd'); h.style.left = w + '%'; h.style.opacity = w > 0 && w < 100 ? 1 : 0; city.draw(now, S.look); }
    load.style.opacity = 1 - clamp((t - (LOAD - .4)) / .4);
  }
  function tick(t) {
    now = t; const p = PEOPLE[S.sel], lt = S.hold != null ? S.hold : S.load < 0 ? -1 : t - S.load; loading(lt);
    if (lt >= 0 && lt < LOAD - .4) return;
    if (N) scene.draw(p.place, S.look, t - S.t0 + .001);
    else {
      drawToday(bg, p.place, S.look, t); const w = HEROES[p.place].wide, s = ph ? Math.min(5, Math.floor(441 / w)) : Math.min(14, Math.floor(848 / w)), W = (w + 40) * s, H = 100 * s;
      if (man.width != w + 40) { man.width = w + 40; man.height = 100; } Object.assign(man.style, { width: W + 'px', height: H + 'px', left: (ph ? 240 : 1128) - w * s / 2 + 'px', top: (ph ? 381 : 801) - H + 'px' });
      const g = man.getContext('2d'); g.clearRect(0, 0, w + 40, 100); hero(g, p.place, S.look, t - S.t0, 0, 100, 1);
    }
    for (const [c, place, sx, sy] of strips) strip(c, place, S.look, t, sx, sy);
    const sh = $('.shine'); if (sh) { const k = (t % 5) / 1.5; sh.style.left = k < 1 ? -60 + k * 560 + 'px' : '-60px'; }
    if (N) root.querySelectorAll('.col .gly img').forEach((g, i) => { const k = clamp(1 - Math.abs((t % 7) - 1 - i * .08) / .28); g.style.filter = `drop-shadow(0 ${ph ? 4 : 6}px 0 rgba(0,0,0,.5)) brightness(${1 + .5 * k})`; });
  }
  build();
  const api = { S, build, tick, play() { S.hold = null; S.load = now; }, holdLoad(t) { S.hold = t; }, look(l) { S.look = l; }, pick(i) { S.sel = i; S.t0 = now; S.del = false; build(); } };
  return api;
}
document.head.append(el(`<style>${FONTS}</style>`));
