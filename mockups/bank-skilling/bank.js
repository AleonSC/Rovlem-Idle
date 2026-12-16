/* Bank · Skilling tab: the normal bank grid, filtered to the skilling items you have (outfits, jewellery, stealth items, relics). */
const G='#d9ad55',GB='#f3cd75',GD='#8a6a2c',DIM='#a8977e';
const ACT=['npc_noble','Thieving · Noble','#8a6fb0',62];
// id, count, status icon (lock / a set's icon), NEW
const ITEMS=[['outfit_mining',1],['outfit_foraging',1],['outfit_smithing',1],['outfit_cooking',1],['outfit_crafting',1],
 ['silver_amethyst_pendant',1],['silver_sapphire_pendant',2],['silver_emerald_band',1],['silver_ruby_band',1],['silver_ruby_pendant',1],
 ['burlap_hood',1,'lock'],['eelskin_gloves',1,'lock'],['shuttered_lantern',1,'lock'],['decoy_purse',1,'lock'],['masquerade_mask',1,'lock',1],
 ['relic_sun_disc',1,'lock'],['relic_anvil_heart',1,'lock']];
const st=ic=>`<span style="position:absolute;top:3px;right:3px;width:20px;height:20px;background:#0d0b09;border:1px solid ${GD};display:flex;align-items:center;justify-content:center"><img src="${ic}.png" style="width:14px;height:14px"></span>`;
const tileOf=(it,sel)=>`<div class="well" style="width:82px;height:82px;border-color:${sel?GB:'#3e342b'};background:${sel?'#312922':'#191511'};${sel?'box-shadow:0 0 12px rgba(243,205,117,.3)':''}">${I(it[0],48)}<span style="position:absolute;right:4px;bottom:2px;font-size:12px;font-weight:700;text-shadow:0 1px 2px #000">${it[1]}</span>${it[3]?'<span class="tag" style="position:absolute;top:-7px;left:-5px;font-size:9px;padding:0 4px">NEW</span>':''}${it[2]?st(it[2]):''}</div>`;
const tabs=`<div style="display:flex;gap:6px;align-items:flex-end;border-bottom:2px solid ${GD}">${[['','All','2,410'],['masquerade_mask','Skilling','17',1],['ore_copper','Ores','5'],['log_oak','Logs','2']].map(t=>`<div style="display:flex;align-items:center;gap:6px;padding:6px 14px;font-size:12px;font-weight:700;letter-spacing:1.5px;${t[3]?'background:#312922;border:1px solid '+G+';border-bottom:0;color:'+GB:'border:1px solid #3e342b;border-bottom:0;color:'+DIM}">${t[0]?I(t[0],18):''}${t[1].toUpperCase()} ${tag(t[2],t[3]?'':'d')}</div>`).join('')}<div style="padding:6px 12px;border:1px solid #3e342b;border-bottom:0;color:${G};font-weight:800">+</div><span style="margin-left:auto;margin-bottom:6px;font-size:11px;color:${DIM}">Fills itself with your skilling items</span></div>`;
const strip=`<div style="align-self:stretch;margin-left:-18px;margin-right:-18px;display:flex;border-top:1px solid ${GD}">${[['ITEMS','2,410'],['TOTAL VALUE','48,210'],['LOCKED','7']].map((s,i)=>`<div style="flex:1;text-align:center;padding:8px 0;${i?'border-left:1px solid #3e342b':''}"><div style="font-size:10px;letter-spacing:1.5px;color:${DIM};font-weight:700">${s[0]}</div><div style="font-size:15px;font-weight:700;${i==1?'color:'+GB:''}">${s[1]}</div></div>`).join('')}</div>`;
function detail(d){
 return `<div class="bc" style="width:350px;flex-shrink:0;align-self:stretch;padding:22px 18px 0;display:flex;flex-direction:column;align-items:center;gap:9px">
  <div class="ib" style="position:absolute;top:12px;right:12px;width:36px;height:36px">${I('wiki',22)}</div>
  <div class="frame" style="width:88px;height:88px">${I(d.id,72)}<span class="ft">${tag('×1')}</span></div>
  ${kick(d.kind)}<div style="font-size:21px;font-weight:800">${d.name}</div>
  <div style="display:flex;gap:6px">${d.tags.map(t=>tag(t,'d')).join('')}</div>
  <div style="font-size:12px;color:${DIM};text-align:center;line-height:1.45">${d.desc}</div>
  <div style="align-self:stretch">${rule}</div>${d.body}
  <div style="display:flex;gap:8px;margin-top:auto;margin-bottom:4px"><span class="btn" style="height:26px">Placeholder: off</span></div>${strip}</div>`;
}
const D_MASK={id:'masquerade_mask',kind:'STEALTH ITEM',name:'Masquerade Mask',tags:['<img src="coins.png">sells 1,000','+4 STEALTH'],
 desc:'Works from the bank: +4 stealth on every Thieving mark. Found pickpocketing the Noble.',body:''};
const D_OUT={id:'outfit_mining',kind:'SKILLING OUTFIT',name:'Prospector Outfit',tags:['<img src="coins.png">sells 5,000','+5% MINING XP'],
 desc:'Fills head, body and legs. Hard hat, lamp and a waistcoat with nugget pockets.',
 body:`<div style="align-self:stretch;display:flex;align-items:center;justify-content:center;gap:6px"><span style="font-size:11px;color:${DIM};margin-right:4px">Set</span><div style="width:200px;height:28px;display:flex;align-items:center;gap:8px;padding:0 10px;background:#0d0b09;border:1px solid ${G};font-size:12px;font-weight:700;color:${GB}">${I('mining',16)}Mining<img src="chevron_down.png" style="width:10px;height:10px;margin-left:auto"></div></div>
 <div style="align-self:stretch;display:flex;align-items:center;justify-content:center;gap:6px"><span style="font-size:11px;color:${DIM};margin-right:4px">Loadout</span>${chip('1',true)}${chip('2')}${chip('3')}</div>
 <div style="margin-top:4px">${ribbon('EQUIP',220)}</div>`};
function view(sel,d){
 return chrome('bank',ACT,`
 <div style="display:flex;align-items:center;gap:14px"><div class="frame" style="width:52px;height:52px">${I('bank',40)}</div><span style="font-size:28px;font-weight:800">Bank</span></div>${tabs}
 <div style="display:flex;gap:18px;flex:1;min-height:0">
  <div style="flex:1;display:flex;flex-direction:column;gap:12px">
   <div style="display:flex;align-items:center;gap:10px"><div class="search" style="width:240px;height:30px;font-size:12px">${I('magnifier',16)}Search items…</div><span style="font-size:11px;color:${DIM};margin-left:8px">Sort</span>${['Your order','Name','Value','Count','Category'].map((t,i)=>chip(t,i==0)).join('')}</div>
   <div style="display:grid;grid-template-columns:repeat(8,82px);gap:10px;align-content:start">${ITEMS.map(it=>tileOf(it,it[0]==sel)).join('')}</div>
  </div>${detail(d)}</div>`);
}
S.push(view('masquerade_mask',D_MASK));
S.push(view('outfit_mining',D_OUT));
