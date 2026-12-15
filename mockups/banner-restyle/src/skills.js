const node=(img,name,lv,t,xp,o={})=>{const sk=o.sk||'#b9824e';return `<div class="bc ${o.active?'':'dim'}" style="width:${o.w||230}px;padding:0;display:flex;flex-direction:column;${o.active?'box-shadow:0 0 18px rgba(243,205,117,.25)':''}${o.locked?';opacity:.5':''}">
 <div class="well" style="height:${o.h||112}px;margin:5px 5px 0;border:0;border-bottom:3px solid ${sk};background:rgba(13,11,9,.75)">${I(img,o.h?o.h-24:84,o.locked?'opacity:.6':'')}
  <div style="position:absolute;top:8px;left:8px;display:flex;flex-direction:column;gap:4px"><span class="tag d" style="width:64px;height:22px;justify-content:center;padding:0">LV ${lv}</span>${o.locked?'':'<span class="sbtn" style="width:64px;height:22px;padding:0">+ Queue</span>'}</div>
  <div class="chev" style="position:absolute;top:6px;right:6px;width:24px;height:24px">${I('chevron_up',10)}</div>
  ${o.status?`<span style="position:absolute;bottom:6px;right:10px;font-size:10px;letter-spacing:1px;font-weight:800;color:#f3cd75">◆ ${o.status}</span>`:''}
  ${o.locked?`<span style="position:absolute;left:0;right:0;top:36px;text-align:center;font-size:13px;font-weight:800;color:#f3cd75">Requires level ${lv}</span>`:''}
 </div>
 <div style="padding:10px 12px 14px;display:flex;flex-direction:column;gap:6px">
  <b style="font-size:16px;text-align:center">${name}</b>
  <div class="timer" style="height:22px;justify-content:center;gap:6px;font-size:11px">${o.active?'<i style="width:62%"></i>':''}<span><img src="icon_time.png" style="width:12px;height:12px">${t}</span><span style="color:#a8977e">/</span><span><img src="icon_xp.png" style="width:12px;height:12px">+${xp} xp</span></div>
  ${lootBox()}
  ${o.locked?'':`<div class="mast" style="height:20px"><i style="width:${o.m||0}%;background:rgba(90,130,190,.55)"></i><span>Proficiency ${o.mv||0} ${I('icon_proficiency',12)}</span></div>`}
 </div></div>`;};
const grpHead=(ic,t,prog,open,p)=>`<div class="bc dim" style="display:flex;align-items:center;gap:10px;padding:8px 12px;flex-shrink:0">${I(open?'chevron_down':'chevron_right',10)}${I(ic,24)}<b style="color:#d9ad55;font-size:14px">${t}</b><div style="margin-left:auto;display:flex;align-items:center;gap:8px;border:1px solid #5a4b3c;background:#0d0b09;padding:3px 10px">${p?`<div class="bar" style="width:46px;height:4px;border:0"><i style="width:${p}%;background:#d9ad55"></i></div>`:''}${prog}</div><div class="chev" style="width:34px;height:26px;flex-direction:column;gap:1px">${I('chevron_down',9)}${I('chevron_down',9)}</div><div class="chev" style="width:34px;height:26px;flex-direction:column;gap:1px">${I('chevron_up',9)}${I('chevron_up',9)}</div></div>`;
S.push(chrome('mining',`
 <div style="display:flex;align-items:center;gap:16px;flex-shrink:0">
  <div class="frame" style="width:70px;height:70px;margin-top:8px;border-color:#b9824e">${I('mining',56)}<span class="ft">${tag('LV 42')}</span></div>
  <div style="flex:1;max-width:640px"><div style="display:flex;align-items:center;gap:12px"><span style="font-size:28px;font-weight:800">Mining</span>${tag('◆ JOURNEYMAN ◆','d')}</div>
   <div class="bar" style="margin-top:6px;height:10px;border-color:#8a6a2c"><i style="width:30%;background:#b9824e"></i></div>
   <div style="display:flex;gap:10px;margin-top:5px;font-size:12px"><span><img src="icon_xp.png" style="width:12px;height:12px;vertical-align:-2px"> <b style="color:#f3cd75">412 / 1,358</b> XP · 946 to LV 43</span><span class="dim">Next level in 1h 12m · 12.3K xp/h</span></div></div>
  <div style="margin-left:auto;display:flex;gap:10px;align-items:center">${tag('×2.31 SPEED')}<div class="ib">${I('icon_about',24)}</div><div class="ib" style="border-color:#d9ad55;box-shadow:0 0 10px rgba(243,205,117,.4)">${I('icon_proficiency',24)}<span class="badge" style="background:#d9ad55;color:#1c1408">!</span></div></div>
 </div>
 <div class="bc" style="height:140px;padding:5px;flex-shrink:0"><div style="height:100%;background:url(bg_mining.png) center/auto 100%;image-rendering:pixelated;display:flex;align-items:flex-end;justify-content:center;padding-bottom:4px"><img src="player_mine0.png" style="width:120px;height:120px;margin-right:-50px"><img src="rock_copper.png" style="width:80px;height:80px;margin-bottom:14px"></div></div>
 <div class="bc dim" style="display:flex;align-items:center;gap:10px;padding:8px 12px;flex-shrink:0">${I('chevron_right',10)}<div class="well" style="width:30px;height:30px">${I('foreman',26)}</div><b>Foreman</b><span class="dim" style="font-size:12px">Mining Iron Rock · a trip every 3.2s</span></div>
 ${grpHead('ore_copper','Core Ores','<b style="font-size:12px">12 / 12</b><span class=lbl>UNLOCKED</span>',1,100)}
 <div style="display:flex;gap:8px;margin-top:-4px;justify-content:center;padding:0 24px">
   ${node('rock_copper','Copper Rock',1,'3.0s',7,{w:212,active:1,status:'WORKING',m:70,mv:20})}
   ${node('rock_tin','Tin Rock',1,'3.0s',7,{w:212,m:5,mv:1})}
   ${node('rock_iron','Iron Rock',10,'4.0s',14,{w:212,m:5,mv:1})}
   ${node('rock_silver','Silver Rock',20,'4.5s',17,{w:212,m:5,mv:1})}
   ${node('rock_coal','Coal Rock',30,'5.0s',20,{w:212,m:5,mv:1})}
 </div>
 ${grpHead('ore_gold','Precious Ores','<span class=lbl>FROM LEVEL</span><b style="font-size:12px">40</b>',0,0)}
 ${grpHead('ore_duskite','Deep Ores','<span class=lbl>FROM LEVEL</span><b style="font-size:12px">60</b>',0,0)}
</div>`,'Skill panel (real contents): badge + tier tag, XP line, xp/h, speed tag, About and Proficiency icons; scene; Foreman bar (when hired); node cards = LV tag + "+ Queue" on the art, status tag (WORKING), ActionTimer, Loot fold, Proficiency bar. The card itself is the start button. Unfold/Fold-all strip on the right.'));
