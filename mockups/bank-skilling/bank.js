/* Bank · Finds tab: the unique items that work just by being in the bank (Thieving stealth items, Devotion relics), owned or not. */
const G='#d9ad55',GB='#f3cd75',GD='#8a6a2c',DIM='#a8977e',OK='#79a85a';
const ACT=['npc_noble','Thieving · Noble','#8a6fb0',62];
const THV=58,DEV=34;
// id, name, stealth, mark art, mark name, mark level, ~hours of thieving per find
const STEALTH=[['burlap_hood','Burlap Hood',1,'npc_farmer','Farmer',1,'45m'],['eelskin_gloves','Eel-Skin Gloves',2,'npc_fisherman','Fisherman',10,'1h'],
 ['shuttered_lantern','Shuttered Lantern',2,'npc_guard','Guard',20,'1h 15m'],['decoy_purse','Decoy Purse',3,'npc_merchant','Merchant',35,'1h 30m'],
 ['felt_slippers','Felt Slippers',3,'npc_courier','Courier',43,'1h 45m'],['masquerade_mask','Masquerade Mask',4,'npc_noble','Noble',50,'2h'],
 ['forged_seal','Forged Seal',5,'npc_banker','Banker',57,'2h 30m'],['midnight_cloak','Midnight Cloak',5,'npc_knight','Knight',65,'3h'],
 ['hushstone','Hushstone',7,'npc_archmage','Archmage',80,'3h 30m'],['shadow_key','Shadow Key',8,'npc_treasurer','Treasurer',90,'4h']];
const RELIC=[['relic_sun_disc','Sun Disc','god_solenne','Solenne'],['relic_gilded_coin','Gilded Coin','god_aurel','Aurel'],['relic_drowned_crown','Drowned Crown','god_meridane','Meridane'],
 ['relic_anvil_heart','Anvil Heart','god_varkhul','Varkhul'],['relic_loaded_die','Loaded Die','god_pellwick','Pellwick'],['relic_red_standard','Red Standard','god_korrath','Korrath'],['relic_widow_veil','Widow\'s Veil','god_morvaine','Morvaine']];
const OWN=new Set(['burlap_hood','eelskin_gloves','shuttered_lantern','decoy_purse','masquerade_mask','relic_sun_disc','relic_anvil_heart']);
const PATRON='god_solenne';

/* one find: owned = the item; missing = its dark silhouette in a dashed well; where it comes from underneath */
function find(id,name,src,srcName,badge,o){
 const own=OWN.has(id),sel=o.sel==id,lock=o.lock;
 return `<div style="width:72px;display:flex;flex-direction:column;align-items:center;gap:4px">
  <div class="well" style="width:66px;height:66px;${own?`border-color:${sel?GB:'#3e342b'};background:${sel?'#312922':'#191511'}`:`border:1px dashed ${sel?GB:'#5a4b3c'};background:#120f0c`};${sel?'box-shadow:0 0 12px rgba(243,205,117,.35)':''}">
   ${I(id,46,own?'':'filter:brightness(0);opacity:.55')}
   <span style="position:absolute;top:-8px;left:50%;transform:translateX(-50%)">${tag(badge,own?'':'d')}</span>
   ${o.star?`<span style="position:absolute;bottom:3px;right:3px;width:16px;height:16px;background:#0d0b09;border:1px solid ${GD};display:flex;align-items:center;justify-content:center"><span class="dia" style="width:6px;height:6px"></span></span>`:''}
   ${lock?`<span style="position:absolute;left:0;right:0;bottom:2px;display:flex;align-items:center;justify-content:center;gap:3px;font-size:10px;font-weight:700;color:${DIM}"><img src="lock.png" style="width:9px;height:9px">Lv ${lock}</span>`:''}
  </div>
  <div style="font-size:11px;font-weight:700;text-align:center;line-height:1.2;${own?'':'color:'+DIM}">${name}</div>
  <div style="display:flex;align-items:center;gap:4px;font-size:10px;color:${DIM}">${I(src,14)}${srcName}</div></div>`;
}
const bar=(p,c)=>`<div class="bar" style="height:6px;width:160px"><i style="width:${p}%;background:${c}"></i></div>`;
function card(icon,title,lv,summary,pct,col,note,tiles){
 return `<div class="bc" style="padding:14px 16px 16px;display:flex;flex-direction:column;gap:14px">
  <div style="display:flex;align-items:center;gap:10px"><div class="frame" style="width:34px;height:34px;border-width:1px">${I(icon,26)}</div>
   <div><div style="font-size:13px;font-weight:800;letter-spacing:2px;color:${G}">${title}</div><div style="font-size:11px;color:${DIM}">${note}</div></div>
   <div style="margin-left:auto;display:flex;flex-direction:column;align-items:flex-end;gap:4px"><span style="font-size:13px;font-weight:700">${summary}</span>${bar(pct,col)}</div></div>
  <div style="display:flex;flex-wrap:wrap;gap:16px 6px">${tiles}</div></div>`;
}
const bankHead=`<div style="display:flex;align-items:center;gap:14px"><div class="frame" style="width:52px;height:52px">${I('bank',40)}</div><span style="font-size:28px;font-weight:800">Bank</span></div>`;
const tabs=`<div style="display:flex;gap:6px;align-items:flex-end;border-bottom:2px solid ${GD}">${[['','All','2,410'],['masquerade_mask','Finds','7/17',1],['log_oak','Logs','2'],['coins','Loot','11']].map(t=>`<div style="display:flex;align-items:center;gap:6px;padding:6px 14px;font-size:12px;font-weight:700;letter-spacing:1.5px;${t[3]?'background:#312922;border:1px solid '+G+';border-bottom:0;color:'+GB:'border:1px solid #3e342b;border-bottom:0;color:'+DIM}">${t[0]?I(t[0],18):''}${t[1].toUpperCase()} ${tag(t[2],t[3]?'':'d')}</div>`).join('')}<div style="padding:6px 12px;border:1px solid #3e342b;border-bottom:0;color:${G};font-weight:800">+</div><span style="margin-left:auto;margin-bottom:6px;font-size:11px;color:${DIM}">Built-in tab · these work from the bank, nothing to equip</span></div>`;

function detail(o){
 return `<div class="bc" style="width:330px;flex-shrink:0;align-self:stretch;padding:22px 18px 0;display:flex;flex-direction:column;align-items:center;gap:9px">
  <div class="ib" style="position:absolute;top:12px;right:12px;width:36px;height:36px">${I('wiki',22)}</div>
  <div class="frame" style="width:88px;height:88px;${o.own?'':'border-style:dashed;border-color:'+GD}">${I(o.id,72,o.own?'':'filter:brightness(0);opacity:.55')}<span class="ft">${o.own?tag('×1'):tag('NOT FOUND','d')}</span></div>
  ${kick(o.kind)}<div style="font-size:21px;font-weight:800;${o.own?'':'color:'+DIM}">${o.name}</div>
  <div style="display:flex;gap:6px;flex-wrap:wrap;justify-content:center">${o.tags.map(t=>tag(t,o.own?'':'d')).join('')}</div>
  <div style="font-size:12px;color:${DIM};text-align:center;line-height:1.45">${o.desc}</div>
  <div style="align-self:stretch">${rule}</div>
  <div style="align-self:stretch;display:flex;flex-direction:column;gap:6px;font-size:12px">${o.rows.map(r=>`<div style="display:flex;align-items:center;gap:8px;padding:6px 10px;background:#26201b;border:1px solid #3e342b">${I(r[0],18)}<span>${r[1]}</span>${r[2]?`<b style="margin-left:auto;color:${r[3]||GB}">${r[2]}</b>`:''}</div>`).join('')}</div>
  ${o.act||''}
  <div style="margin-top:auto"></div>
  <div style="align-self:stretch;margin-left:-18px;margin-right:-18px;display:flex;border-top:1px solid ${GD}">${[['STEALTH','+12 / 40'],['RELICS','2 / 7'],['FOUND','7 / 17']].map((s,i)=>`<div style="flex:1;text-align:center;padding:8px 0;${i?'border-left:1px solid #3e342b':''}"><div style="font-size:10px;letter-spacing:1.5px;color:${DIM};font-weight:700">${s[0]}</div><div style="font-size:15px;font-weight:700">${s[1]}</div></div>`).join('')}</div></div>`;
}
const D_OWN={id:'masquerade_mask',own:1,kind:'STEALTH ITEM',name:'Masquerade Mask',tags:['+4 STEALTH','UNIQUE'],
 desc:'Works from the bank: +4 stealth on every Thieving mark. Sell all keeps it.',
 rows:[['npc_noble','Found pickpocketing the Noble'],['thieving','Your stealth on the Noble','92 vs 160'],['bank','All your stealth items','+12','#79a85a']]};
const D_MISS={id:'forged_seal',own:0,kind:'STEALTH ITEM',name:'Forged Seal',tags:['+5 STEALTH','UNIQUE'],
 desc:'A rare find from one mark. Once found it adds +5 stealth on every Thieving mark while it\'s in your bank.',
 rows:[['npc_banker','Pickpocket the Banker','Lv 57'],['icon_time','About one per','2h 30m'],['thieving','More stealth makes it likelier','×1.0',DIM]],
 act:`<div style="margin-top:6px">${ribbon('PICKPOCKET',220)}</div>`};

function view(sel,d){
 const thv=STEALTH.map(s=>find(s[0],s[1],s[3],s[4],'+'+s[2],{sel,lock:THV<s[5]?s[5]:0})).join('');
 const dev=RELIC.map(r=>find(r[0],r[1],r[2],r[3],'+25%',{sel,star:r[2]==PATRON})).join('');
 return chrome('bank',ACT,`${bankHead}${tabs}
 <div style="display:flex;gap:18px;flex:1;min-height:0">
  <div style="flex:1;display:flex;flex-direction:column;gap:14px;min-width:0">
   <div style="display:flex;align-items:center;gap:8px"><span style="font-size:11px;color:${DIM}">Show</span>${['All','Found','Missing'].map((t,i)=>chip(t,i==0)).join('')}</div>
   ${card('thieving','THIEVING · STEALTH ITEMS',THV,'+12 of +40 stealth',30,'#8a6fb0','One per pickpocket mark · each adds stealth on every mark',thv)}
   ${card('devotion','DEVOTION · RELICS',DEV,'2 of 7 relics',29,'#b8475e','One per god, found burning for them · that god\'s favor fades half as fast, blessing +25%',dev)}
  </div>${detail(d)}</div>`);
}
S.push(view('masquerade_mask',D_OWN));
S.push(view('forged_seal',D_MISS));
