/* Sailing Expeditions (mockup). Opened by Cartography: fund a ship's expedition to a region of the sea chart; it
   comes back hours later (offline too) with that region's finds. A coin sink: no XP, the haul sells for less than it
   costs; the region's rare finds and its charted % are the point. */
const G='#d9ad55',GB='#f3cd75',OK='#79a85a',DIM='#a8977e';
const ACT=['sailing','Sailing: Far Isles','#4e8fb0',48];
const fmt=n=>n.toLocaleString('en-US');
/* id, name, Cartography level, hours, cost (standard), chart x,y (0..240 x 0..170), charted %, open */
const R=[
 ['shallows','Saltmarsh Shallows',30,2,5000,26,124,100,1],
 ['isles','Southern Isles',40,4,18000,166,150,64,1],
 ['tower','Tower Isle Waters',50,4,45000,212,26,31,1],
 ['frost','Frostbound Reach',60,6,120000,126,14,12,1],
 ['sunken','Sunken Kingdom',70,8,350000,9,74,0,0,'l'],
 ['ember','Ember Archipelago',80,12,1000000,222,158,0,0,'r'],
 ['edge','??? (past the Edge)',95,24,4000000,231,84,0,0,'r']];
const HARB=[104,136];
const pin=(r,sel)=>`<div class="pin ${sel?'sel':''} ${r[8]?'':'lock'} ${r[9]||''}" style="left:${r[5]*3}px;top:${r[6]*3}px"><div class="dot"><i></i></div><div class="lb">${r[8]?r[1]:I('lock',10,'vertical-align:-1px;margin-right:3px')+'Cartography '+r[2]}</div>${r[8]?`<div class="pc">${r[7]}% CHARTED</div>`:''}</div>`;
const route=(to,dash)=>{const [x1,y1]=[HARB[0]*3,HARB[1]*3],[x2,y2]=[to[5]*3,to[6]*3];
 return `<path d="M${x1} ${y1} Q ${(x1+x2)/2+ (to[0]=='frost'?-170:60)} ${(y1+y2)/2} ${x2} ${y2}" fill="none" stroke="${dash?'#a8d0f0':GB}" stroke-width="3" stroke-dasharray="${dash?'4 8':'10 7'}" opacity="${dash?.7:1}"/>`;};
const chart=(sel,ship)=>`<div class="chart"><svg width="720" height="510">${route(R.find(r=>r[0]==sel))}${ship?route(R[1],1):''}</svg>
 <div class="pin" style="left:${HARB[0]*3}px;top:${HARB[1]*3+6}px"><div class="frame" style="width:30px;height:30px;border-width:1px">${I('sailing',24)}</div><div class="lb">Harbour</div></div>
 ${ship?`<div style="position:absolute;left:${(HARB[0]*3+R[1][5]*3)/2+38}px;top:${(HARB[1]*3+R[1][6]*3)/2-8}px;transform:translate(-50%,-50%)" ><div class="well" style="width:34px;height:34px;border-color:#a8d0f0">${I('ship',28)}</div></div>`:''}
 ${R.map(r=>pin(r,r[0]==sel)).join('')}
 <div style="position:absolute;left:10px;top:10px;display:flex;gap:6px">${tag(I('map_marker',12)+'SEA CHART')}</div>
 <div style="position:absolute;left:10px;bottom:10px;background:rgba(13,11,9,.88);border:1px solid #8a6a2c;padding:6px 10px;font-size:11px;line-height:1.6">
  <div><span class="dia"></span>&nbsp; region you can fund</div><div><span class="dia" style="background:#5a4b3c"></span>&nbsp; charted at a higher Cartography level</div></div></div>`;

const sHead=(sub)=>`<div style="display:flex;align-items:center;gap:14px;flex-shrink:0">
 <div class="frame" style="width:52px;height:52px">${I('sailing',40)}</div>
 <div><div style="font-size:26px;font-weight:800;line-height:1.1">Sailing</div><div style="display:flex;gap:6px;margin-top:4px">${tag('CAPTAIN')}${tag('LV 72','d')}</div></div>
 <div class="tabs" style="margin-left:24px"><div class="tab">Voyages</div><div class="tab ${sub!='ranks'?'selected':''}">Expeditions ${sub=='locked'?I('lock',12):tag('NEW')}</div><div class="tab">Ranks</div></div>
 <div style="margin-left:auto">${coinBox('1,482,300')}</div></div>`;

const FINDS=[['hide_frost','Frost Hide','×4–9','common'],['ore_titanium','Titanium Ore','×3–8','common'],['raw_sturgeon','Raw Sturgeon','×5–12','common'],
 ['sea_chart','Sea Chart','×1–3','common'],['treasure_map','Treasure Map','1 in 3','uncommon'],['diamond','Diamond','1 in 12','rare'],
 ['relic_gilded_coin','Frozen Doubloon','25% charted',null],['golden_statue','Ice-bound Idol','50% charted',null],['frostplate','Frost Sails','100% charted',null]];
const find=f=>f[3]?`<div class="find"><div class="well">${I(f[0],48)}</div><div class="nm">${f[1]}</div><div class="chance">${f[2]}</div></div>`
 :`<div class="find unk"><div class="well">${I(f[0],48,'filter:brightness(0) opacity(.55)')}<b style="position:absolute;font-size:20px;color:${DIM}">?</b></div><div class="nm">???</div><div class="chance" style="color:${G}">at ${f[2]}</div></div>`;

const regionPanel=`<div class="bc" style="flex:1;min-width:0;padding:16px 18px;display:flex;flex-direction:column;gap:12px">
 <div style="display:flex;align-items:center;gap:12px"><div class="frame" style="width:58px;height:58px;overflow:hidden">${`<div style="width:54px;height:54px;background:url(sea_edge_day.png) 40% 70%/220px auto,url(sky_storm_day.png) 40% 70%/220px auto;image-rendering:pixelated"></div>`}</div>
  <div><div style="font-size:21px;font-weight:800">Frostbound Reach</div><div style="display:flex;gap:6px;margin-top:5px">${tag(I('cartography',12)+'CARTOGRAPHY 60','d')}${tag(I('icon_time',12)+'6H AT SEA','d')}</div></div></div>
 <div class="dim" style="font-size:12px;line-height:1.5">Pack ice and frozen wrecks past the northern peaks. Whalers' tales of a sunken ice-temple.</div>
 <div><div style="display:flex;justify-content:space-between;font-size:11px;margin-bottom:4px"><span class="lbl">CHARTED</span><b>12%</b></div>
  <div class="bar" style="position:relative;height:10px"><i style="width:12%;background:#c2a05a"></i>${[25,50,100].map(m=>`<span class="ms" style="left:calc(${m}% - 1px)"></span>`).join('')}</div>
  <div class="dim" style="font-size:10px;margin-top:4px">Each expedition charts 3–6% more. New finds open at 25%, 50% and 100%.</div></div>
 ${sec('POSSIBLE FINDS','6 of 9 found')}
 <div style="display:grid;grid-template-columns:repeat(5,1fr);gap:10px 4px;justify-items:center">${FINDS.map(find).join('')}</div>
 ${sec('PROVISIONS')}
 <div class="seg">${[['Lean','60,000','half the haul'],['Standard','120,000','the haul above',1],['Lavish','300,000','2× haul, 2× rare']].map(p=>`<div class="${p[3]?'selected':''}"><div style="font-size:12px;font-weight:800;${p[3]?'color:'+GB:''}">${p[0]}</div><div style="font-size:12px;font-weight:700;display:flex;align-items:center;justify-content:center;gap:4px;margin-top:2px">${I('coins',12)}${p[1]}</div><div class="dim" style="font-size:10px;margin-top:1px">${p[2]}</div></div>`).join('')}</div>
 <div class="box" style="display:flex;justify-content:space-between;padding:8px 12px;font-size:12px"><span class="dim">Sails in <b style="color:#efe3cc">The Gull</b> (berth 2)</span><span class="dim">Back at <b style="color:#efe3cc">3:45 AM</b></span></div>
 <div style="margin-top:auto;display:flex;flex-direction:column;align-items:center;gap:6px">${ribbon('FUND · 120,000',300)}
 <div class="dim" style="font-size:10px;text-align:center">Sails on its own, offline too · No XP (it's bought) · the haul sells for less than it costs</div></div></div>`;

const fleet=`<div class="bc dim" style="width:720px;flex-shrink:0;padding:10px 12px">
 ${sec('YOUR FLEET','2 berths as Captain (1 as Skipper)')}
 <div style="display:flex;gap:10px">
  <div class="box berth"><div class="well" style="width:44px;height:44px;border-color:#a8d0f0">${I('ship',40)}</div><div style="flex:1"><div style="display:flex;justify-content:space-between"><b style="font-size:13px">The Gull · Southern Isles</b><span class="dim" style="font-size:11px">Standard</span></div>
   <div class="timer" style="margin-top:6px"><i style="width:57%"></i><span>${I('icon_time',14)}1h 42m left</span><span style="font-size:11px;color:${DIM}">back 9:27 PM</span></div></div></div>
  <div class="box berth" style="border-style:dashed;border-color:#5a4b3c"><div class="well" style="width:44px;height:44px;border-style:dashed;border-color:#5a4b3c">${I('ship',40,'opacity:.35')}</div><div><b style="font-size:13px">Berth free</b><div class="dim" style="font-size:11px;margin-top:3px">Pick a region on the chart and fund it.</div></div></div>
 </div></div>`;

const page=(extra='')=>chrome('sailing',ACT,`${sHead()}<div style="flex:1;min-height:0;display:flex;gap:16px"><div style="display:flex;flex-direction:column;gap:12px">${chart('frost',1)}${fleet}</div>${regionPanel}</div>${extra}`);
S.push(page());

/* 2: the ship comes back: the ship's log, like the Welcome back report */
const HAUL=[['hide_frost','Frost Hide',7],['ore_titanium','Titanium Ore',6],['raw_sturgeon','Raw Sturgeon',11],['sea_chart','Sea Chart',2],['treasure_map','Treasure Map',1],['relic_gilded_coin','Frozen Doubloon',1,1]];
const log=`<div class="shade"></div><div class="popup bc" style="padding:0 0 18px">
 <div style="display:flex;align-items:center;justify-content:center;position:relative;padding:14px 0 6px">${plank('◆ SHIP\'S LOG ◆',1)}<div class="btn" style="position:absolute;right:14px;top:16px;width:32px;height:32px;padding:0">${I('icon_close',16)}</div></div>
 <div style="text-align:center;margin-bottom:12px">${kick('THE GULL IS BACK FROM THE FROSTBOUND REACH')}<div class="dim" style="font-size:12px;margin-top:5px">6h at sea · Standard provisions · 120,000 paid</div></div>
 <div style="display:flex;gap:22px;padding:0 24px">
  <div style="width:340px;flex-shrink:0">${sec('THE LOG')}
   ${[['DAY 1','Cast off north, past the Tower Isle.'],['DAY 2','Pack ice. Slow going between the floes.'],['DAY 3',`A whaler frozen in the ice. The crew broke into her hold: <b style="color:${GB}">+1 crate</b>.`],['DAY 4',`Charted the Whitewater Strait: <b style="color:${GB}">+4%</b>.`],['DAY 5',`Dug a strange coin out of the ice. <b style="color:${OK}">New find!</b>`],['DAY 6','Home with a full hold.']].map(l=>`<div class="logline"><b class="d">${l[0]}</b><span>${l[1]}</span></div>`).join('')}</div>
  <div style="flex:1">${sec('THE HAUL','sells for about 84,000')}
   <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:12px">${HAUL.map(h=>`<div class="box" style="position:relative;display:flex;align-items:center;gap:10px;padding:8px;${h[3]?'border-color:#79a85a;background:#25301f':''}">${h[3]?tag('NEW FIND','newfind'):''}<div class="well" style="width:44px;height:44px">${I(h[0],38)}</div><div><div style="font-size:12px;font-weight:700">${h[1]}</div><b style="font-size:15px;color:${GB}">×${h[2]}</b></div></div>`).join('')}</div>
   <div style="margin-top:16px">${sec('FROSTBOUND REACH')}<div style="display:flex;justify-content:space-between;font-size:12px;margin-bottom:4px"><span>Charted <b>12%</b> → <b style="color:${GB}">16%</b></span><span class="dim">Ice-bound Idol at 50%</span></div>
    <div class="bar" style="position:relative;height:10px"><i style="width:16%;background:#c2a05a;box-shadow:inset -${4*5}px 0 0 #f3cd75"></i>${[25,50,100].map(m=>`<span class="ms" style="left:calc(${m}% - 1px)"></span>`).join('')}</div>
    <div class="dim" style="font-size:11px;margin-top:8px">Finds: 7 of 9 · Collection log: <b style="color:${GB}">Frozen Doubloon</b> added</div></div></div></div>
 <div style="display:flex;justify-content:center;gap:16px;margin-top:20px;align-items:center"><span class="btn" style="height:38px;padding:0 22px">Collect</span>${ribbon('COLLECT &amp; SEND AGAIN · 120,000',380)}</div></div>`;
S.push(page(log));

/* 3: before the unlock */
const locked=chrome('sailing',ACT,`${sHead("locked")}<div class="bc" style="flex:1;min-height:0;display:flex;gap:28px;padding:24px;align-items:center">
 <div class="chart" style="filter:grayscale(.75) brightness(.5)"><svg width="720" height="510"></svg></div>
 <div style="flex:1;display:flex;flex-direction:column;gap:14px">
  <div class="frame" style="width:64px;height:64px">${I('lock',40)}</div>
  <div style="font-size:24px;font-weight:800">Expeditions</div>
  <div class="dim" style="font-size:13px;line-height:1.55">Fund a ship to explore a far region of the sea. It comes back hours later with that region's materials, treasure and rare finds, and charts more of the region each trip.</div>
  ${sec('TO OPEN')}
  ${[[1,'Become a Skipper','Sailing 40 and a skiff'],[0,'Explore the Harbourmaster\'s Office','a point of interest on the Cartography map, at Cartography 30']].map(c=>`<div class="box" style="display:flex;align-items:center;gap:12px;padding:10px 12px;${c[0]?'border-color:#79a85a':''}"><div class="well" style="width:30px;height:30px">${I(c[0]?'icon_success':'map_poi',22)}</div><div><b style="font-size:13px;${c[0]?'color:'+OK:''}">${c[1]}</b><div class="dim" style="font-size:11px">${c[2]}</div></div></div>`).join('')}
  <div style="display:flex;gap:10px;align-items:center"><span class="btn" style="height:34px">${I('cartography',18,'margin-right:6px')}Open the Cartography map</span></div>
  <div class="dim" style="font-size:11px;line-height:1.5;border-top:1px solid #3e342b;padding-top:10px">New regions open as your Cartography level rises (30 to 95): it draws their sea charts.</div></div></div>`);
S.push(locked);
