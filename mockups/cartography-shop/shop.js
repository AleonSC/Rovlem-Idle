/* Shop · Skills tab · Cartography, with a new MAP ROOM column of cartography-only upgrades (landscape boxes, as built). */
const ACT=['cartography','Cartography · Survey Grassland','#c2a05a',48];
const G='#d9ad55',GB='#f3cd75',RED='#ff7a6e',OK='#79a85a';
gather.find(s=>s[0]=='cartography')[2]=42; gather.find(s=>s[0]=='cartography')[3]=35;
/* header (approved "next up" B): icon + coins left, gold rule to the ◆ SHOP ◆ plank, big tabs centred, icon-only skill chips */
const header=`<div style="display:flex;align-items:center;gap:14px;flex-shrink:0">
 <div class="frame" style="width:44px;height:44px">${I('shop',36)}</div>
 <div class="bc" style="display:flex;align-items:center;gap:8px;padding:6px 12px">${I('coins',20)}<span style="font-size:16px;font-weight:800;color:${GB}">48,210</span></div>
 <div style="flex:1;height:2px;background:var(--gd)"></div>${plank('◆ SHOP ◆')}<div style="flex:1;height:2px;background:var(--gd)"></div><div style="width:190px"></div></div>
 <div style="display:flex;gap:10px;justify-content:center;flex-shrink:0">${[['food','Supplies',0,''],['shop','Skills',1,'5 NEW'],['coins','Sell',0,'']].map(t=>`<div class="${t[2]?'bc':'box'}" style="width:200px;display:flex;align-items:center;gap:10px;padding:7px 14px;${t[2]?'background:#312922':''}">${I(t[0],24)}<b style="font-size:14px;${t[2]?'color:'+GB:''}">${t[1]}</b>${t[3]?`<span style="margin-left:auto">${tag(t[3])}</span>`:''}</div>`).join('')}</div>
 <div style="display:flex;gap:6px;justify-content:center;flex-shrink:0">${['woodcutting','mining','fishing','foraging','thieving','sailing','cartography','farming','smithing','cooking','crafting'].map(s=>{const on=s=='cartography';return `<div class="box" style="display:flex;align-items:center;gap:6px;padding:4px ${on?'12px 4px 6px':'6px'};position:relative;${on?'border-color:'+G+';background:#312922':''}">${I(s,22)}${on?`<span style="font-size:12px;font-weight:700;color:${GB}">Cartography</span>`:''}${['woodcutting','cartography'].includes(s)?'<span class="dia" style="position:absolute;top:-3px;right:-3px;background:#c2483f;width:6px;height:6px"></span>':''}</div>`}).join('')}</div>`;
/* column head */
const colHead=(t,cnt)=>`<div style="flex-shrink:0;height:40px;padding:0 10px;display:flex;align-items:center;gap:10px;border-bottom:1px solid #8a6a2c;background:#26201b"><span class="dia" style="width:6px;height:6px"></span><span style="font-size:13px;font-weight:800;letter-spacing:2px;color:${G};white-space:nowrap">${t}</span><span style="margin-left:auto">${cnt?tag(cnt):''}</span></div><div style="height:14px;flex-shrink:0"></div>`;
/* a box: art, name, desc, level track / NEXT; divider; mats + buy */
const box=(o)=>{
 const can=o.buy&&o.ok, lk=!!o.lock;
 return `<div style="position:relative;flex-shrink:0;margin-left:8px;margin-right:8px;background:#26201b;border:1px solid ${can?G:lk?'#3e342b':'#8a6a2c'};padding:12px 12px;margin-bottom:12px">
 ${o.nw?`<span class="tag" style="position:absolute;top:-8px;right:-6px;font-size:9px;padding:0 4px">NEW</span>`:''}
 ${o.head?`<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:10px"><b style="font-size:15px">${o.head[0]}</b><b style="font-size:12px;color:${GB}">${o.head[1]}</b></div>`:''}
 <div style="display:flex;align-items:center;gap:12px">
  <div class="frame" style="width:60px;height:60px;border-color:${can?G:'#8a6a2c'};${lk?'opacity:.75':''}">${I(o.ic,46)}${o.lv?`<span class="tag" style="position:absolute;top:-8px;left:-6px;font-size:9px;padding:0 4px;${o.lvOk?'':'border-color:#c2483f;color:'+RED}">LV ${o.lv}</span>`:''}</div>
  <div style="flex:1;min-width:0">${o.kick?`<div style="font-size:10px;letter-spacing:2px;font-weight:700;color:#a8977e;margin-bottom:2px">${o.kick}</div>`:''}<b style="font-size:${o.head?14:15}px;${can?'color:'+GB:''}">${o.n}</b><div class="dim" style="font-size:11.5px;margin-top:4px;line-height:1.3">${o.d}</div>
  ${o.track?`<div style="display:flex;align-items:center;gap:8px;margin-top:7px"><div class="bar" style="flex:1;height:8px"><i style="width:${o.track[0]/o.track[1]*100}%;background:${G}"></i></div><b style="font-size:11px;color:${GB}">${o.track[0]} / ${o.track[1]}</b></div>`:''}</div></div>
 <div style="height:1px;background:#3e342b;margin:11px 0"></div>
 <div style="display:flex;align-items:center;gap:8px;min-height:34px">
  <div style="flex:1;min-width:0">${o.mat?`<div style="font-size:11.5px;display:flex;align-items:center;gap:5px">${I(o.mat[0],16)}<b style="white-space:nowrap;color:${o.mat[2]?OK:RED}">${o.mat[1]}</b><span style="white-space:nowrap">${o.mat[3]}</span></div>`:''}</div>
  ${o.owned?tag('OWNED','d'):lk?`<span class="dim" style="font-size:11.5px;text-align:right">${o.lock}</span>`:can?ribS(o.buy,130):`<span class="sbtn" style="height:28px;width:110px;color:#a8977e">${o.buy}</span>`}
 </div>
 ${o.strip?`<div style="display:flex;align-items:flex-start;margin-top:10px;padding-top:12px;border-top:1px solid #3e342b">${o.strip.map((p,i)=>`${i?`<div style="flex:1;height:2px;min-width:6px;margin-top:19px;background:#3e342b"></div>`:''}<div style="display:flex;flex-direction:column;align-items:center;${p[2]=='l'?'opacity:.75':''}"><div class="well" style="width:40px;height:40px;${p[2]=='o'?'border-color:'+OK:p[2]=='n'?'border:2px solid '+GB:''}">${I(p[0],30)}${p[2]=='o'?`<img src="icon_success.png" style="position:absolute;right:-5px;bottom:-5px;width:14px;height:14px">`:''}</div><span style="margin-top:5px;font-size:11px;font-weight:700;color:${p[2]=='o'?OK:p[2]=='n'?GB:'#a8977e'}">${p[1]}</span></div>`).join('')}</div>`:''}
 </div>`;};
const col=(c,hl)=>`<div class="bc dim" style="flex:1 1 0;min-width:0;display:flex;flex-direction:column;overflow:hidden;padding:5px;${hl?'border-color:'+G:''}"><div style="display:contents">${c}</div></div>`;

const UP=colHead('UPGRADES','1 NEW')
 +box({head:['Tools','2 / 5 owned'],kick:'NEXT',ic:'cartography_tool_steel',n:'Steel Spyglass',d:'+10% Cartography speed, stacking with your other tools',lv:40,lvOk:1,nw:1,mat:['bar_steel','120 / 100','1',''],buy:'BUY 10Kg',ok:1,
   strip:[['cartography_tool_bronze','Bronze','o'],['cartography_tool_iron','Iron','o'],['cartography_tool_steel','Steel','n'],['cartography_tool_duskite','Duskite','l'],['cartography_tool_starsteel','Starsteel','l']]})
 +box({ic:'knowhow',n:'Cartography Encyclopedia',d:'+5% Cartography speed per level',track:[8,20],buy:'BUY 5.5Kg',ok:1});
const CREW=colHead('CREW','')
 +box({head:['Workers','0 / 4 hired'],kick:'NEXT',ic:'worker2',n:'Hire a second scout',d:'Second scout works alongside you: 2x Cartography items. Workers give no XP',lv:60,lock:'Needs Cartography 60',
   strip:[['worker2','2×','n'],['worker3','3×','l'],['worker4','4×','l'],['worker5','5×','l']]})
 +box({ic:'foreman',n:'Head Surveyor',d:'Keeps your scouts surveying a land you pick while you train something else. No XP',lv:75,lock:'Needs a second scout'});
const MAP=colHead('MAP ROOM','3 NEW')
 +box({head:['Surveyor\'s Chain','1 / 3 owned'],kick:'NEXT',ic:'chain_brass',n:'Brass Chain',d:'Tiles need 5% fewer surveys to chart, stacking with your other chains',lv:35,lvOk:1,nw:1,mat:['bar_bronze','80 / 50','1',''],buy:'BUY 40Kg',ok:1,
   strip:[['chain_hemp','Hemp','o'],['chain_brass','Brass','n'],['chain_duskite','Duskite','l']]})
 +box({ic:'signal_flags',n:'Signal Flags',d:'Points of interest need 8% fewer surveys to explore per level',lv:20,lvOk:1,track:[2,5],buy:'BUY 20.5Kg',ok:1})
 +box({ic:'drafting_table',n:'Drafting Table',d:'+2.5% chance per level that a Map table draw makes two',lv:25,lvOk:1,nw:1,track:[0,10],buy:'BUY 6Kg',ok:1})
 +box({ic:'fixative_ink',n:'Fixative Ink',d:'+2% chance per level to keep a Map table draw\'s materials',lv:25,lvOk:1,nw:1,track:[0,10],buy:'BUY 5Kg',ok:1});
const GEAR=colHead('GEAR','')
 +box({ic:'outfit_cartography',n:'Explorer Outfit',d:'+5% Cartography XP while worn. Fills the body, legs and feet',owned:1})
 +box({ic:'gloves_cartography',n:'Explorer\'s Gloves',d:'25% chance a survey counts twice towards charting',lv:99,lock:'Needs Cartography 99'});
const cols=`<div style="flex:1;min-height:0;display:flex;gap:12px">${col(UP)}${col(CREW)}${col(MAP,1)}${col(GEAR)}</div>`;
S.push(chrome('shop',ACT,`${header}${cols}`));
/* close-up: the whole Map room column */
S.push(`<div class="screen" style="width:360px;height:auto;padding:16px;background:#12100e">${col(MAP,1).replace('overflow:hidden;padding:5px','padding:5px')}</div>`);
