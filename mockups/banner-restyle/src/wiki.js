(function(){
const res=[['ore_copper','Copper Ore','Resource','ITEM',1],['rock_copper','Copper Rock','Mining · level 1','NODE'],['survey_copper_hills','Copper Hills','Cartography · level 20','NODE'],['coins','Coins','Currency','ITEM'],['bar_bronze','Bronze Bar','Smithing recipe · level 1','NODE'],['armoured_dummy','Armoured Dummy','Monster · 16 HP','MONSTER'],['goblin','Goblin','Monster · 70 HP','MONSTER']];
const r=x=>`<div style="display:flex;align-items:center;gap:10px;padding:7px 10px;background:${x[4]?'var(--p3)':'var(--p2)'};border:1px solid ${x[4]?'var(--gold)':'var(--border)'};position:relative">${x[4]?'<span class="dia" style="position:absolute;left:-4px;top:50%;margin-top:-4px;width:8px;height:8px;background:var(--gb);border:1px solid #000"></span>':''}<div class="well" style="width:38px;height:38px">${I(x[0],32)}</div><div style="flex:1;min-width:0"><b style="font-size:13px;${x[4]?'color:var(--gb)':''}">${x[1]}</b><div class="dim" style="font-size:11px">${x[2]}</div></div><span class="tag d" style="font-size:9px;padding:0 6px;letter-spacing:1.5px">${x[3]}</span></div>`;
const line=(l,v,o={})=>`<div style="display:flex;align-items:center;gap:8px;min-height:${o.ic?40:30}px;padding:${o.ic?'4px':'0'} 8px;border-bottom:1px solid var(--border);${o.ic?'background:var(--p2);border:1px solid var(--border);margin-bottom:4px':''}">${o.ic?`<div class="well" style="width:32px;height:32px">${I(o.ic,28)}</div>`:'<span style="width:0"></span>'}<span style="flex:1;font-size:13px;${o.dimL?'color:var(--dim);font-size:12px;padding-left:14px':''}">${l}</span><span style="font-size:13px;font-weight:700;text-align:right;${o.c?'color:'+o.c:''}">${v}</span>${o.ic?I('chevron_right',10,'margin-left:4px'):''}</div>`;
const body=head('wiki','Wiki','Search any item, skill, node, monster, pet or upgrade.')+
`<div style="display:flex;align-items:center;gap:10px;height:42px;padding:0 6px 0 12px;background:var(--deep);border:1px solid var(--gd);flex-shrink:0">${I('magnifier',20)}<span style="font-size:15px">copper</span><i style="width:1px;height:18px;background:var(--gb)"></i><span style="margin-left:auto" class="btn" style="background:transparent">Clear</span></div>
<div style="display:flex;gap:18px;flex:1;min-height:0">
 <div style="width:330px;display:flex;flex-direction:column;gap:6px;flex-shrink:0">${sec('RESULTS','7 found')}<div style="display:flex;flex-direction:column;gap:5px;margin-top:-6px;padding-left:4px">${res.map(r).join('')}</div></div>
 <div class="bc" style="flex:1;padding:16px 22px 18px;display:flex;flex-direction:column;gap:10px;min-width:0;overflow:hidden">
  <div style="display:flex;align-items:center;justify-content:space-between"><span class="btn" style="height:26px;font-size:11px;background:transparent;gap:6px">${I('chevron_left',10)}Back</span><div class="ib" style="width:30px;height:30px">${I('icon_close',16)}</div></div>
  <div style="display:flex;align-items:center;gap:18px"><div class="frame" style="width:82px;height:82px">${I('ore_copper',64)}<span class="ft">${tag('ITEM')}</span></div>
   <div style="flex:1"><div class="lbl" style="color:var(--gold);letter-spacing:3px">RESOURCE</div><div style="font-size:26px;font-weight:800;line-height:1.15">Copper Ore</div>
</div></div>
  <div class="dim" style="font-size:13px;font-style:italic">Copper Ore is a resource item.</div>
  ${rule}
  <div style="display:flex;gap:26px;min-height:0">
   <div style="flex:1;min-width:0">${sec('OVERVIEW')}${line('Category','Resource')}${line('Sells for','2g each',{c:'var(--gb)'})}${line('In your bank','0')}${line('Obtained in total','0')}${line('Completion log','Not found yet',{c:'#ff7a6e'})}
    <div style="height:14px"></div>${sec('USED FOR','1')}${line('Smithing: Bronze Bar','needs 1 · Lv 1',{ic:'bar_bronze'})}</div>
   <div style="flex:1.25;min-width:0">${sec('WHERE TO GET IT','4')}
    ${line('Mining: Copper Rock','<span style="color:var(--good)">Lv 1</span> · ×1 · always · 3.0s',{ic:'rock_copper'})}
    ${line('Sailing: Merchant Ship Shiphand','<span style="color:#ff7a6e">Lv 25</span> · ×1 · 3% · Rare · 4.0s',{ic:'crew_merchant_ship'})}
    ${line('Dropped by Armoured Dummy','×1–2 · 20% · Uncommon',{ic:'armoured_dummy'})}
    ${line('Dropped by Goblin','×2–5 · 30% · Common',{ic:'goblin'})}</div>
  </div>
 </div>
</div>`;
let h=chrome('statistics',body,'',['rock_copper','Mining · Copper Rock','#b9824e',62]);
h=h.replace(/<div class="ent  ?sel">(<div class="tile"><img src="statistics)/,'<div class="ent ">$1').replace(/<div class="ent ">(<div class="tile"><img src="wiki)/,'<div class="ent sel">$1');
window.WIKI=h;
// node page variant (Copper Rock) as an inset: chips + Current/Base lines
window.WIKI_NODE=`<div class="bc" style="width:520px;padding:16px 20px;display:flex;flex-direction:column;gap:10px">
 <div style="display:flex;align-items:center;gap:16px"><div class="frame" style="width:72px;height:72px;border-color:#b9824e">${I('rock_copper',56)}<span class="ft">${tag('NODE')}</span></div><div><div class="lbl" style="color:var(--gold);letter-spacing:3px">MINING · LEVEL 1</div><div style="font-size:24px;font-weight:800">Copper Rock</div>
 <div style="display:flex;gap:6px;margin-top:6px">${tag('<img src="mining.png">Mining','d')}${tag('LV 1','d').replace('class="tag d"','class="tag d" style="color:var(--good)"')}${tag('<img src="icon_xp.png">7 xp','d')}${tag('<img src="icon_mastery.png">9 mastery xp','d')}</div></div></div>
 <div class="dim" style="font-size:13px;font-style:italic">A Mining node. Every action gives XP and mastery for this node.</div>${rule}
 ${sec('OVERVIEW')}${line('Current harvest speed','3.0s')}${line('Base','3.0s',{dimL:1})}${line('Current double output chance','0.5%')}${line('Base','0.5%',{dimL:1})}${line('Times done','0')}
 <div style="height:6px"></div>${sec('GIVES')}${line('1 × Copper Ore','100%',{ic:'ore_copper'})}</div>`;
})();
