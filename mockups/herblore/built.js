// The Potion belt window as built (Game/UI/Windows/PotionWindow.cs + cosmetics.uss .loadout-* / .potion-*):
// an HTML replica with the shipped sprites (real_*.png), for screenshots outside Unity.
const R=(n,w)=>`<img src="real_${n}.png" style="width:${w}px;height:${w}px">`;
const well=(n)=>`<div class="well" style="width:50px;height:50px;display:flex;align-items:center;justify-content:center;flex:none">${n?R(n,40):'<div style="width:26px;height:26px;border:1px solid var(--bl);opacity:.6"></div>'}</div>`;
const btn=(t,cls,off)=>`<span class="sbtn ${cls||''}" style="height:24px;padding:0 12px${off?';opacity:.55':''}">${t}</span>`;
const seg=(auto)=>`<span style="display:flex;margin-bottom:6px"><span class="seg ${auto?'selected':''}">Auto</span><span class="seg ${auto?'':'selected'}">Off</span></span>`;
const kindTag=(k)=>`<span class="tag d" style="font-size:11px;padding:1px 9px;${k=='COMBAT'?'color:#e07a70;border-color:#c2483f':'color:#a8dc8c;border-color:#79a85a'}">${k}</span>`;
function slotRow(kind,p,name,eff,left,max,unit,auto){
 return `<div class="bc" style="display:flex;align-items:center;padding:10px 12px;margin-bottom:8px">${well(p)}
 <div style="flex:1;margin:0 12px;min-width:0"><div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap"><span style="font-size:14px;font-weight:800">${p?name:'Empty'}</span>${kindTag(kind)}</div>
 ${p?`<div class="dim" style="font-size:11px;margin-top:3px">${eff}  ·  ${left} / ${max} ${unit} left</div>
 <div style="height:6px;margin-top:5px;background:#0d0b09;border:1px solid var(--border)"><i style="display:block;height:100%;width:${left/max*100}%;background:${kind=='COMBAT'?'#c2483f':'#79a85a'}"></i></div>`
 :`<div class="dim" style="font-size:11px;margin-top:3px">Use a ${kind.toLowerCase()} potion from your bank below.</div>`}</div>
 <div style="display:flex;flex-direction:column;align-items:flex-end">${seg(auto)}${btn('Clear','',!p)}</div></div>`;
}
function bankRow(p,name,n,desc,inUse){
 return `<div class="bc dim" style="display:flex;align-items:center;padding:10px 12px;margin-bottom:8px;opacity:.92">${well(p)}
 <div style="flex:1;margin:0 12px;min-width:0"><div style="display:flex;align-items:center;gap:8px"><span style="font-size:14px;font-weight:800">${name}</span><span class="tag d" style="font-size:11px">×${n}</span></div>
 <div class="dim" style="font-size:11px;margin-top:3px">${desc}</div></div>
 ${inUse?btn('In use','',1):btn('Use','pri')}</div>`;
}
function beltWin(sub,slots,bank,empty){
 return `<div style="position:absolute;inset:0;background:rgba(5,4,3,.72);z-index:4"></div>
<div class="bc" style="position:absolute;z-index:5;left:50%;top:50%;transform:translate(-50%,-50%);width:560px;padding:18px 20px;box-shadow:0 10px 40px rgba(0,0,0,.7)">
 <div style="display:flex;align-items:center;gap:12px;margin-bottom:12px"><div class="frame" style="width:46px;height:46px;display:flex;align-items:center;justify-content:center">${R('herblore',36)}</div>
  <div style="flex:1"><div style="font-size:22px;font-weight:800">Potion belt</div><div class="dim" style="font-size:12px">${sub}</div></div>
  <div class="ib" style="width:32px;height:32px;align-self:flex-start">${I('icon_close',18)}</div></div>
 ${sec('YOUR BELT','one of each kind')}${slots}
 <div style="margin-top:6px">${sec('IN YOUR BANK','use one to fill its slot')}</div>
 <div style="max-height:300px;overflow:hidden">${empty?'<div class="dim" style="font-size:11px">No potions in your bank.</div>':bank}</div>
 <div class="dim" style="font-size:11px;margin-top:4px;line-height:1.4">Combat potions count down per attack, skilling potions per action. With Auto-drink on, the next one of the same potion is drunk from the bank when one runs out. Brew them with Herblore.</div>
</div>`;
}
const full=beltWin('2 of 2 open',
 slotRow('COMBAT','berry_brawn','Berry Brawn','+4% max hit',142,300,'attacks',1)+slotRow('SKILLING','thyme_haste','Thyme Haste','+8% skilling speed',61,200,'actions',1),
 bankRow('nettle_draught','Nettle Draught',57,'+4% accuracy for 300 attacks')+bankRow('ashen_draught','Ashen Draught',12,'+5% chance to keep materials for 200 actions')
 +bankRow('berry_brawn','Berry Brawn',23,'+4% max hit for 300 attacks',1)+bankRow('sage_focus','Sage Focus',40,'+5% skilling XP for 200 actions'));
const fresh=beltWin('No potions open',
 slotRow('COMBAT',null,'','',0,1,'',1)+slotRow('SKILLING',null,'','',0,1,'',1),
 bankRow('nettle_draught','Nettle Draught',3,'+4% accuracy for 300 attacks')+bankRow('ashen_draught','Ashen Draught',5,'+5% chance to keep materials for 200 actions'));
const asBuilt=h=>h.replace(/<img src="potions.png"><span class="tag"[^<]*<\/span>/,'<img src="real_herblore.png">');
S.push(asBuilt(hchrome(_st+panel+full,true)));
S.push(asBuilt(hchrome(_st+panel+fresh,true)));
