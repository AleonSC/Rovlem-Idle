/* Trading Post: one stall per skill. Buy that skill's tier 1-2 materials (daily stock, 2x, same price for everyone,
   no XP); sell that skill's materials to the stall for more than the shop once you rank up in it. */
const G='#d9ad55',GB='#f3cd75',OK='#79a85a',DIM='#a8977e',RED='#ff7a6e';
const fmt=n=>n.toLocaleString('en-US');
const ACT=['rock_copper','Mining: Copper Rock','#b9824e',22];
/* [skill id, name, level] */
const STALLS=[['woodcutting','Woodcutting',57],['mining','Mining',42],['fishing','Fishing',38],['foraging','Foraging',30],
 ['farming','Farming',18],['smithing','Smithing',44],['cooking','Cooking',26],['crafting','Crafting',12]];
const bonus=l=>l>=60?50:l>=40?25:0;

const tpHead=`<div style="display:flex;align-items:center;gap:14px;flex-shrink:0"><div class="frame" style="width:50px;height:50px">${I('shop',40)}</div>${coinBox('32,250')}<div class="rule" style="flex:1"><i></i><b></b></div>${plank('TRADING POST',1)}<div class="rule" style="flex:1"><b></b><i></i></div>
 <div class="bc dim" style="display:flex;align-items:center;gap:8px;padding:6px 12px">${I('icon_time',16)}<div><div class="lbl" style="font-size:9px">NEW STOCK IN</div><b style="font-size:14px">14h 22m</b></div></div></div>`;

const stallList=sel=>`<div class="bc dim" style="width:250px;flex-shrink:0;padding:12px 10px;display:flex;flex-direction:column;gap:4px">
 ${sec('STALLS')}
 ${STALLS.map(s=>{const b=bonus(s[2]),on=s[0]==sel;return `<div style="display:flex;align-items:center;gap:9px;height:44px;padding:0 8px;border:1px solid ${on?'#8a6a2c':'transparent'};${on?'background:#312922;border-left:3px solid '+G:''}">
  <div class="well" style="width:32px;height:32px;border-color:${COL[s[0]]||'#8a6a2c'}">${I(s[0],24)}</div>
  <div style="flex:1"><div style="font-size:13px;font-weight:700;${on?'color:'+GB:''}">${s[1]}</div><div class="dim" style="font-size:10px">Lv ${s[2]}</div></div>
  ${b?tag('+'+b+'%'):`<span class="dim" style="font-size:10px">shop price</span>`}</div>`;}).join('')}
 <div class="dim" style="margin-top:auto;font-size:11px;line-height:1.5;border-top:1px solid #3e342b;padding-top:8px">A stall pays you more for its skill's goods as you rank up: <b style="color:${GB}">+25%</b> at Practitioner (40), <b style="color:${GB}">+50%</b> at Master (60).</div></div>`;

/* buy tile: [sprite, name, price each, stock left, stock max] or not sold: [sprite,name,null,lvl] */
const buyTile=it=>it[2]==null?`<div style="width:196px;background:#1c1815;border:1px dashed #5a4b3c;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px;padding:14px;opacity:.75">
  <div class="well" style="width:56px;height:56px;border-color:#3e342b">${I(it[0],44,'filter:grayscale(1) brightness(.6)')}</div>
  <b style="font-size:13px;color:${DIM}">${it[1]}</b>${tag(I('lock',12)+'NOT SOLD','d')}<div class="dim" style="font-size:11px;text-align:center">Tier 3 and up is never sold. ${it[3]}</div></div>`
 :`<div style="width:196px;background:#26201b;border:1px solid #3e342b;display:flex;flex-direction:column;align-items:center;gap:8px;padding:14px 12px">
  <div class="well" style="width:56px;height:56px">${I(it[0],44)}</div>
  <b style="font-size:14px">${it[1]}</b>
  <div style="display:flex;align-items:center;gap:5px;font-size:13px;font-weight:800;color:${GB}">${I('coins',14)}${it[2]}g <span class="dim" style="font-weight:400;font-size:11px">each</span></div>
  <div style="width:100%"><div style="display:flex;justify-content:space-between;font-size:10px;margin-bottom:3px"><span class="lbl" style="font-size:9px">STOCK TODAY</span><b>${fmt(it[3])} / ${fmt(it[4])}</b></div><div class="bar"><i style="width:${it[3]/it[4]*100}%;background:${G}"></i></div></div>
  <div style="display:flex;gap:4px;width:100%"><span class="btn" style="width:26px;height:26px;padding:0;background:transparent">${I('icon_minus',12)}</span><div style="flex:1;height:26px;background:#0d0b09;border:1px solid #8a6a2c;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:13px">${it[5]}</div><span class="btn" style="width:26px;height:26px;padding:0;background:transparent">${I('icon_plus',12)}</span><span class="btn" style="height:26px;padding:0 8px;font-size:11px;background:transparent">Max</span></div>
  <div style="width:100%;height:32px;display:flex;align-items:center;justify-content:center;gap:6px;background:${G};color:#1c1408;box-shadow:inset 0 2px 0 ${GB},inset 0 -2px 0 #b48a3e;font-weight:800;font-size:12px;letter-spacing:1px">BUY ${it[5]} · ${fmt(it[5]*it[2])}g</div></div>`;

/* sell row: [sprite, name, have, shop price] */
const sellRow=(it,b)=>{const each=it[3]*(1+b/100),tot=Math.floor(it[2]*each);return `<div style="display:flex;align-items:center;gap:12px;height:46px;padding:0 10px;border-top:1px solid #3e342b">
 <div class="well" style="width:34px;height:34px">${I(it[0],28)}</div><b style="width:140px;font-size:14px">${it[1]}</b>
 <span style="width:90px;font-weight:700">×${fmt(it[2])}</span>
 <span style="width:150px;font-size:13px">${b?`<s class="dim">${it[3]}g</s> <b style="color:${OK}">${+each.toFixed(2)}g</b> <span class="dim" style="font-size:11px">each</span>`:`<b>${it[3]}g</b> <span class="dim" style="font-size:11px">each (shop price)</span>`}</span>
 <span style="width:110px;text-align:right;font-weight:800;color:${GB}">${fmt(tot)}g</span>
 ${b?`<span style="width:90px;font-size:11px;color:${OK}">+${fmt(tot-it[2]*it[3])}g extra</span>`:'<span style="width:90px"></span>'}
 <div style="margin-left:auto;display:flex;gap:6px"><span class="sbtn" style="height:26px;width:70px">Sell…</span><span class="sbtn dan" style="height:26px;width:110px">Sell all · ${fmt(tot)}g</span></div></div>`;};

function stall(sk,name,lvl,buys,sells){const b=bonus(lvl),next=lvl>=60?null:lvl>=40?[60,50,'MASTER']:[40,25,'PRACTITIONER'];
 const rank=lvl>=60?'MASTER':lvl>=40?'PRACTITIONER':'APPRENTICE';
 return `<div class="bc" style="flex:1;min-width:0;padding:16px 20px;display:flex;flex-direction:column;gap:14px">
 <div style="display:flex;align-items:center;gap:14px">
  <div class="frame" style="width:64px;height:64px">${I(sk,52)}</div>
  <div><div style="font-size:22px;font-weight:800">${name} stall</div><div style="display:flex;gap:6px;margin-top:5px">${tag(rank,b?'':'d')}${tag('LV '+lvl,'d')}</div></div>
  <div class="box" style="margin-left:auto;width:320px;padding:10px 14px;${b?'border-color:#8a6a2c':''}">
   <div style="display:flex;align-items:baseline;justify-content:space-between"><span class="lbl">PAYS YOU</span><b style="font-size:20px;color:${b?OK:DIM}">${b?'+'+b+'%':'Shop price'}</b></div>
   ${next?`<div style="display:flex;justify-content:space-between;font-size:11px;margin:6px 0 3px"><span class="dim">${next[2].charAt(0)+next[2].slice(1).toLowerCase()} at ${next[0]}: <b style="color:${GB}">+${next[1]}%</b></span><b>${lvl} / ${next[0]}</b></div><div class="bar"><i style="width:${Math.min(100,(lvl-(next[0]==60?40:0))/(next[0]-(next[0]==60?40:0))*100)}%;background:${COL[sk]||G}"></i></div>`:''}</div></div>
 ${sec('BUY · TODAY\'S STOCK','same price for everyone · bought goods give no XP')}
 <div style="display:flex;gap:12px">${buys.map(buyTile).join('')}</div>
 ${sec('SELL TO THE STALL',b?`pays +${b}% over the shop`:`pays the shop price until Practitioner (40)`)}
 <div>${sells.map(s=>sellRow(s,b)).join('')}</div></div>`;}


S.push(chrome('post',ACT,`${tpHead}<div style="flex:1;min-height:0;display:flex;gap:16px">${stallList('woodcutting')}${stall('woodcutting','Woodcutting',57,
 [['log_normal','Logs',2,380,500,100],['log_oak','Oak Logs',10,120,200,50],['bark_basic','Basic Bark',8,60,100,20],['log_willow','Willow Logs',null,'Chop them yourself.']],
 [['log_normal','Logs',29555,1],['log_oak','Oak Logs',2140,5],['log_willow','Willow Logs',812,10],['bark_basic','Basic Bark',1518,4]])}</div>`));
S.push(chrome('post',ACT,`${tpHead}<div style="flex:1;min-height:0;display:flex;gap:16px">${stallList('fishing')}${stall('fishing','Fishing',38,
 [['raw_shrimp','Raw Shrimp',2,500,500,100],['raw_trout','Raw Trout',12,150,150,50],['raw_perch','Raw Perch',null,'Catch them yourself.']],
 [['raw_shrimp','Raw Shrimp',66,1],['raw_trout','Raw Trout',340,6]])}</div>`));
