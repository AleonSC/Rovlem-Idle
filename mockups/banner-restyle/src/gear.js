(function(){
const slot=(n,ic,cls='')=>ic?`<div class="slot f ${cls}">${I(ic,40)}<span class="sn">${n}</span></div>`:`<div class="slot empty ${cls}"><div class="e"></div><span class="sn">${n}</span></div>`;
const gap=`<div style="width:66px"></div>`;
const row=(a,b,c,h1,h2)=>`<div style="display:flex;align-items:center">${a}<div class="lh" style="${h1?'':'opacity:0'}"></div>${b}<div class="lh" style="${h2?'':'opacity:0'}"></div>${c}</div>`;
const vl=(a,b,c)=>`<div style="display:flex;gap:0">${[a,b,c].map(v=>`<div style="width:66px;display:flex;justify-content:center"><div class="lv" style="${v?'':'opacity:0'}"></div></div>`).join('<div style="width:14px"></div>')}</div>`;
const doll=`<div style="display:flex;flex-direction:column;align-items:center;padding:14px 0;background:var(--deep);border:1px solid var(--border);position:relative">
 ${row(gap,slot('Head','bronze_helmet','up'),gap)}${vl(0,1,0)}
 ${row(slot('Cape'),slot('Amulet','bronze_amulet'),slot('Ammo','arrow_bronze'),1,1)}${vl(0,1,0)}
 ${row(slot('Weapon','bronze_sword','sel up'),slot('Body','bronze_platebody'),slot('Shield','bronze_shield'),1,1)}${vl(1,1,1)}
 ${row(slot('Pocket','totem_oak'),slot('Legs','bronze_platelegs'),slot('Pocket'))}${vl(1,1,1)}
 ${row(slot('Gloves'),slot('Boots'),slot('Ring','gold_ring'))}</div>`;
const sets=[['combat','Combat',1,1],['woodcutting','Woodcutting'],['mining','Mining'],['fishing','Fishing'],['foraging','Foraging']];
const win=`<div class="bc" style="width:560px;padding:18px 20px;display:flex;flex-direction:column;gap:12px;box-shadow:0 10px 40px rgba(0,0,0,.7)">
 <div style="display:flex;align-items:center;gap:12px"><div class="frame" style="width:44px;height:44px">${I('gear',34)}</div><div style="flex:1"><div style="font-size:22px;font-weight:800">Gear</div><div class="dim" style="font-size:12px">Combat · Loadout 1 · wearing</div></div><div class="ib" style="width:32px;height:32px">${I('icon_close',18)}</div></div>
 ${rule}
 <div style="display:flex;gap:6px;overflow:hidden;padding-top:5px;-webkit-mask:linear-gradient(90deg,#000 88%,transparent)">${sets.map(s=>`<span class="chipb ${s[2]?'sel':''}">${s[3]?'<i class="wd"></i>':''}${I(s[0],20)}${s[1]}</span>`).join('')}</div>
 <div style="display:flex;align-items:center;gap:10px"><span class="lbl">LOADOUT</span><span class="seg2"><span class="sel">Loadout 1</span><span>Loadout 2</span><span>Loadout 3</span></span><span class="dim" style="font-size:11px;margin-left:auto">${I('chevron_right',8)} wearing · saves here</span></div>
 ${doll}
 <div style="display:flex;gap:6px;align-items:stretch">${[['11','MAX HIT'],['2.4s','SPEED'],['+12','ACCURACY'],['+8','DEFENCE']].map(s=>`<div class="stat"><b>${s[0]}</b><small>${s[1]}</small></div>`).join('')}<span class="btn" style="height:auto;background:var(--gold);border-color:var(--gb);color:#1c1408;font-weight:800;padding:0 14px">Equip best</span></div>
 ${sec('WEAPON SLOT','click a slot to see it')}
 <div class="bc dim" style="display:flex;align-items:center;gap:12px;padding:10px 12px;margin-top:-6px"><div class="well" style="width:50px;height:50px">${I('bronze_sword',40)}</div><div style="flex:1"><div style="display:flex;align-items:center;gap:8px"><b style="font-size:14px">Bronze sword</b>${tag('WORN','d')}</div><div class="dim" style="font-size:11px;margin-top:3px">+12 accuracy · +5 max hit · Melee 1</div><div style="font-size:11px;color:var(--good);margin-top:2px">◆ You have an Iron sword for this slot</div></div><span class="btn btn-ghost" style="height:26px;font-size:11px;background:transparent">Take off</span></div>
</div>`;
// empty-slot + saved-loadout variant (a set you don't wear)
const win2=`<div class="bc" style="width:400px;padding:14px 16px;display:flex;flex-direction:column;gap:10px">
 <div class="lbl" style="color:var(--gold)">OTHER STATES</div>
 <div style="font-size:11px" class="dim">A set you don't wear (Fishing, Loadout 2):</div>
 <div class="box" style="font-size:12px;padding:8px 10px;border-left:3px solid var(--gd)">Saved for Fishing: put on when you start it. Its items are held here, out of your bank. Pockets are shared.</div>
 <div class="bc dim" style="display:flex;align-items:center;gap:12px;padding:10px 12px"><div class="well" style="width:50px;height:50px">${I('gloves_fishing',40)}</div><div style="flex:1"><div style="display:flex;align-items:center;gap:8px"><b style="font-size:14px">Fishing gloves</b>${tag('IN LOADOUT','d')}</div><div class="dim" style="font-size:11px;margin-top:3px">+5% fishing speed</div></div><span class="btn" style="height:26px;font-size:11px;background:transparent">Remove</span></div>
 <div style="font-size:11px" class="dim">An empty slot:</div>
 <div class="box" style="display:flex;align-items:center;gap:10px;padding:10px 12px"><div class="well" style="width:50px;height:50px"><div style="width:26px;height:26px;border:1px dashed var(--bl)"></div></div><span class="dim" style="font-size:12px">Nothing in your cape slot. Equip gear from the bank.</span></div>
 <div style="font-size:11px" class="dim">A pocket (totem stack):</div>
 <div class="bc dim" style="display:flex;align-items:center;gap:12px;padding:10px 12px"><div class="well" style="width:50px;height:50px">${I('totem_oak',40)}<span style="position:absolute;right:2px;bottom:0;font-size:11px;font-weight:800">×12</span></div><div style="flex:1"><div style="display:flex;align-items:center;gap:8px"><b style="font-size:14px">Oak totem</b>${tag('POCKETED','d')}</div><div class="dim" style="font-size:11px;margin-top:3px">+10% woodcutting xp each · 340 left on the current one</div></div><span class="btn" style="height:26px;font-size:11px;background:transparent">Take off</span></div>
</div>`;
window.GEAR=chrome('',`<div style="position:absolute;inset:0;background:rgba(5,4,3,.72);z-index:3;display:flex;align-items:flex-start;justify-content:center;gap:28px;padding-top:24px">${win}${win2}</div>`+head('combat','Combat','Melee 30 · Ranged 12 · Magic 9'));
})();
