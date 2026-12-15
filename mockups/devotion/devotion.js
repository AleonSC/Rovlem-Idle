const GODS=[['solenne','Solenne','Dawn Mother','Harvest',640,1,0],['meridane','Meridane','Drowned Queen','Sea',180,0,0],['varkhul','Varkhul','Anvil-Father','Forge',410,0,0],
 ['pellwick','Pellwick','Grinning Thief','Luck',0,0,40],['korrath','Korrath','Red Banner','War',0,0,55],['morvaine','Morvaine','Ash Widow','Death',0,0,70]];
const RC='#b8475e';
const favBar=(v,h=8)=>`<div class="bar" style="height:${h}px;position:relative;border-color:#8a6a2c"><i style="width:${v/10}%;background:${RC}"></i>${[25,50].map(p=>`<b style="position:absolute;left:${p}%;top:-2px;bottom:-2px;width:1px;background:#d9ad55"></b>`).join('')}</div>`;
const tierOf=v=>v>=1000?'III':v>=500?'II':v>=250?'I':'—';
const godTile=g=>{const lock=g[6];return `<div class="box" style="position:relative;width:104px;padding:10px 6px 8px;display:flex;flex-direction:column;align-items:center;gap:5px;${g[5]?'border-color:#d9ad55;background:#312922':''}${lock?';opacity:.55':''}">
 ${g[5]?'<span class="dia" style="position:absolute;top:-5px;left:50%;margin-left:-4px;width:9px;height:9px"></span>':''}
 <div class="well" style="width:48px;height:48px">${I('god_'+g[0],40,lock?'filter:grayscale(1) brightness(.5)':'')}${lock?`<img src="lock.png" style="position:absolute;width:16px;height:16px;right:-6px;bottom:-6px">`:''}</div>
 <b style="font-size:13px;${g[5]?'color:#f3cd75':''}">${g[1]}</b>
 ${lock?`<span class="tag d" style="font-size:9px">LV ${lock}</span>`:`<div style="width:100%">${favBar(g[4],6)}</div><span class="lbl" style="font-size:9px">${g[5]?'◆ ACTIVE':'TIER '+tierOf(g[4])}</span>`}
</div>`;};
const pyre=(id,name,lv,t,xp,fav,o={})=>`<div class="bc ${o.active?'':'dim'}" style="width:206px;padding:0;display:flex;flex-direction:column;${o.active?'box-shadow:0 0 18px rgba(243,205,117,.25)':''}${o.locked?';opacity:.5':''}">
 <div class="well" style="height:104px;margin:5px 5px 0;border:0;border-bottom:3px solid ${RC};background:rgba(13,11,9,.75)">${I('pyre_'+id,80,o.locked?'opacity:.6':'')}
  <div style="position:absolute;top:8px;left:8px;display:flex;flex-direction:column;gap:4px"><span class="tag d" style="width:64px;height:22px;justify-content:center;padding:0">LV ${lv}</span>${o.locked?'':'<span class="sbtn" style="width:64px;height:22px;padding:0">+ Queue</span>'}</div>
  <div class="chev" style="position:absolute;top:6px;right:6px;width:24px;height:24px">${I('chevron_up',10)}</div>
  ${o.active?`<span style="position:absolute;bottom:6px;right:10px;font-size:10px;letter-spacing:1px;font-weight:800;color:#f3cd75">◆ BURNING</span>`:''}
  ${o.locked?`<span style="position:absolute;left:0;right:0;top:40px;text-align:center;font-size:13px;font-weight:800;color:#f3cd75">Requires level ${lv}</span>`:''}
 </div>
 <div style="padding:10px 12px 14px;display:flex;flex-direction:column;gap:6px">
  <b style="font-size:15px;text-align:center">${name}</b>
  <div class="timer" style="height:22px;justify-content:center;gap:6px;font-size:11px">${o.active?'<i style="width:48%"></i>':''}<span><img src="icon_time.png" style="width:12px;height:12px">${t}</span><span style="color:#a8977e">/</span><span><img src="icon_xp.png" style="width:12px;height:12px">+${xp} xp</span></div>
  <div style="display:flex;align-items:center;gap:6px;background:#26201b;border:1px solid #3e342b;padding:3px 6px;font-size:11px">${I('log_'+id,18)}<span>1</span><span class="dim">+</span>${I('wheat',18)}<span>1</span><b style="margin-left:auto;color:#e0899a">+${fav} favor</b></div>
  ${o.locked?'':`<div class="mast" style="height:20px"><i style="width:${o.m||0}%;background:rgba(90,130,190,.55)"></i><span>Proficiency ${o.mv||0} ${I('icon_proficiency',12)}</span></div>`}
 </div></div>`;
const g0=GODS[0];
const panel=chrome('devotion',`
 <div style="display:flex;align-items:center;gap:16px;flex-shrink:0">
  <div class="frame" style="width:70px;height:70px;margin-top:8px;border-color:${RC}">${I('devotion',56)}<span class="ft">${tag('LV 34')}</span></div>
  <div style="flex:1;max-width:640px"><div style="display:flex;align-items:center;gap:12px"><span style="font-size:28px;font-weight:800">Devotion</span>${tag('◆ ACOLYTE ◆','d')}</div>
   <div class="bar" style="margin-top:6px;height:10px;border-color:#8a6a2c"><i style="width:58%;background:${RC}"></i></div>
   <div style="display:flex;gap:10px;margin-top:5px;font-size:12px"><span><img src="icon_xp.png" style="width:12px;height:12px;vertical-align:-2px"> <b style="color:#f3cd75">8,120 / 13,960</b> XP · 5,840 to LV 35</span><span class="dim">Burn logs with an offering to win a god's favor</span></div></div>
  <div style="margin-left:auto;display:flex;gap:10px;align-items:center">${tag('×1.40 SPEED')}<div class="ib">${I('icon_about',24)}</div><div class="ib">${I('icon_proficiency',24)}</div></div>
 </div>
 <div style="display:flex;gap:12px;flex-shrink:0">
  <div class="bc" style="width:470px;flex-shrink:0;padding:14px 16px;display:flex;gap:14px;align-items:center">
   <div class="frame" style="width:92px;height:92px;margin-top:8px">${I('god_solenne',80)}<span class="ft">${tag('PATRON')}</span></div>
   <div style="flex:1;display:flex;flex-direction:column;gap:6px">
    <div style="display:flex;align-items:baseline;gap:8px"><b style="font-size:20px;color:#f3cd75">Solenne</b><span class="dim" style="font-size:12px">the Dawn Mother</span></div>
    <div style="font-size:13px">Blessing <b style="color:#f3cd75">Tier II</b>: <b>+5%</b> Farming &amp; Foraging yield</div>
    ${favBar(640,10)}
    <div style="display:flex;justify-content:space-between;font-size:11px"><span><b style="color:#e0899a">640</b> / 1,000 favor</span><span class="dim">fades ~1% an hour</span></div>
    <div style="display:flex;align-items:center;gap:6px;font-size:11px"><div class="well" style="width:24px;height:24px">${I('relic_sun_disc',20)}</div><span>Sun Disc</span><span class="dim">· slower fade, +25% blessing</span></div>
   </div>
  </div>
  <div class="bc dim" style="flex:1;padding:10px 14px">${sec('GODS','one patron at a time · click for details')}<div style="display:flex;gap:8px;justify-content:space-between">${GODS.map(godTile).join('')}</div></div>
 </div>
 <div class="bc" style="height:118px;padding:5px;flex-shrink:0"><div style="height:100%;background:url(bg_devotion.png) center/auto 100%;image-rendering:pixelated;display:flex;align-items:flex-end;justify-content:center;gap:0;padding-bottom:4px;position:relative">
  <img src="god_solenne.png" style="position:absolute;width:44px;height:44px;left:50%;margin-left:-22px;top:-4px;opacity:.9">
  <img src="player_none.png" style="width:96px;height:96px;margin-left:220px;margin-right:-30px"><img src="pyre_oak.png" style="width:72px;height:72px;margin-bottom:6px"></div></div>
 ${'' /* group header */}<div class="bc dim" style="display:flex;align-items:center;gap:10px;padding:8px 12px;flex-shrink:0">${I('chevron_down',10)}${I('log_oak',24)}<b style="color:#d9ad55;font-size:14px">Pyres</b><span class="dim" style="font-size:12px">offering: <b style="color:#efe3cc">Wheat</b> (best you hold for Solenne) · change in god details</span><div style="margin-left:auto;display:flex;align-items:center;gap:8px;border:1px solid #5a4b3c;background:#0d0b09;padding:3px 10px"><div class="bar" style="width:46px;height:4px;border:0"><i style="width:43%;background:#d9ad55"></i></div><b style="font-size:12px">3 / 7</b><span class=lbl>UNLOCKED</span></div></div>
 <div style="display:flex;gap:8px;margin-top:-4px;justify-content:center;padding:0 12px">
  ${pyre('normal','Kindling Pyre',1,'3.0s',8,2,{m:100,mv:99})}
  ${pyre('oak','Oak Pyre',15,'3.5s',14,3,{active:1,m:62,mv:41})}
  ${pyre('willow','Willow Pyre',30,'4.0s',22,4,{m:8,mv:3})}
  ${pyre('maple','Maple Pyre',45,'4.5s',33,6,{locked:1})}
  ${pyre('yew','Yew Pyre',60,'5.0s',47,8,{locked:1})}
 </div>`,'',['pyre_oak','Devotion · Oak Pyre for Solenne',RC,48]);
S.push(panel);
// ---- screen 2: god detail popup over the panel
const offer=(it,n,fav,cnt,sel)=>`<div class="box" style="position:relative;width:82px;padding:8px 2px 6px;display:flex;flex-direction:column;align-items:center;gap:3px;${sel?'border-color:#d9ad55;background:#312922':''}">${sel?'<span class="dia" style="position:absolute;top:-5px;left:50%;margin-left:-4px;width:9px;height:9px"></span>':''}${I(it,32)}<span style="font-size:11px">${n}</span><b style="font-size:11px;color:#e0899a">+${fav} favor</b><span class="dim" style="font-size:10px">${cnt} in bank</span></div>`;
const tierRow=(t,at,txt,cur,done)=>`<div class="box" style="display:flex;align-items:center;gap:10px;padding:7px 10px;${cur?'border-color:#d9ad55;background:#312922':''}">${tag('TIER '+t,cur?'':'d')}<span style="font-size:12px;flex:1">${txt}</span><span class="dim" style="font-size:11px">${at} favor</span>${done?'<span class="dia"></span>':'<span style="width:7px"></span>'}</div>`;
S.push(panel.replace('<div class="cap">','<div class="cap">')+'');
S[1]=S[1].replace(/<\/div>$/,`<div style="position:absolute;inset:0;background:rgba(0,0,0,.62);display:flex;align-items:center;justify-content:center">
 <div class="bc" style="width:820px;padding:18px 22px 20px;display:flex;flex-direction:column;gap:12px">
  <div style="display:flex;align-items:center;gap:14px"><div class="frame" style="width:52px;height:52px">${I('god_solenne',40)}</div><div><div style="font-size:26px;font-weight:800;line-height:1.1">Solenne</div><div class="dim" style="font-size:12px">The Dawn Mother · goddess of the harvest</div></div>
   <div class="chev" style="margin-left:auto;align-self:flex-start;width:30px;height:30px">${I('icon_close',16)}</div></div>
  ${rule}
  <div style="display:flex;gap:20px">
   <div style="width:250px;display:flex;flex-direction:column;align-items:center;gap:10px">
    <div class="frame" style="width:150px;height:150px;margin-top:10px">${I('god_solenne',128)}<span class="ft">${tag('◆ PATRON ◆')}</span></div>
    ${plank('SOLENNE')}
    <div style="width:100%">${favBar(640,10)}</div>
    <div style="font-size:12px"><b style="color:#e0899a">640</b> / 1,000 favor</div>
    <div class="dim" style="font-size:11px;text-align:center;line-height:1.5">Favor fades ~1% an hour, offline too.<br>Gods you leave keep what's left.</div>
    <div style="margin-top:4px">${ribbon('PATRON',200).replace('<button>','<button style="background:#3e342b;color:#a8977e;box-shadow:none">').replace(/class="t([lr])"/g,'class="t$1" style="filter:grayscale(1) brightness(.6)"')}</div>
   </div>
   <div style="flex:1;display:flex;flex-direction:column;gap:6px">
    ${sec('BLESSING','Farming & Foraging yield')}
    ${tierRow('I',250,'+2.5% yield',0,1)}${tierRow('II',500,'+5% yield',1,1)}${tierRow('III','1,000','+10% yield',0,0)}
    <div style="height:6px"></div>${sec('OFFERINGS','pick what the pyres burn')}
    <div style="display:flex;gap:6px">${offer('wheat','Wheat',2,'1,240',1)}${offer('potato','Potato',2,'380')}${offer('cabbage','Cabbage',3,'95')}${offer('wild_berries','Berries',3,'612')}${offer('apple','Apple',5,'40')}${offer('sunfruit','Sunfruit',8,'12')}</div>
    <div style="height:6px"></div>${sec('RELIC')}
    <div class="box" style="display:flex;align-items:center;gap:12px;padding:8px 10px;border-color:#8a6a2c">
     <div class="well" style="width:48px;height:48px">${I('relic_sun_disc',40)}</div>
     <div style="flex:1"><b style="font-size:14px;color:#f3cd75">Sun Disc</b><div style="font-size:12px;margin-top:2px">Solenne's favor fades half as fast and her blessing is 25% stronger.</div></div>
     ${tag('FOUND','d')}</div>
   </div>
  </div>
 </div></div></div>`);
