// Skill proficiency mockup: the skill panel head (XP + Proficiency) and the skill's proficiency window.
const PB='rgba(90,130,190,.75)'; // the node cards' proficiency blue
const NODES=[['rock_copper','Copper Rock',1,99],['rock_tin','Tin Rock',1,99],['rock_iron','Iron Rock',10,71],['rock_silver','Silver Rock',20,52],['rock_coal','Coal Rock',30,48],
 ['rock_copper_seam','Copper Seam',35,40],['rock_gold','Gold Rock',40,31],['rock_amethyst','Amethyst Rock',45,22],['rock_sapphire','Sapphire Rock',50,15],['rock_emerald','Emerald Rock',55,9],
 ['rock_geode','Geode',58,4],['rock_ruby','Ruby Rock',60,2],['rock_deep_coal','Deep Coal',62,1],['rock_duskite','Duskite Rock',65,1],['rock_diamond','Diamond Rock',70,1]];
const AVG=Math.floor((NODES.reduce((a,n)=>a+n[3],0)/NODES.length-1)/98*100); // percent: 0 fresh, 100 = every node 99
const UNLOCKS=[[5,'+2% skill XP on every Mining node'],[10,'+1% double output on every node'],[25,'−5% action time on every node'],[40,'+5% skill XP on every node'],
 [50,'Foreman and workers +10% faster'],[75,'+2% double output on every node'],[90,'−5% more action time on every node'],[100,'Mining proficiency cape + the ◆ VIRTUOSO ◆ title']];
const next=UNLOCKS.find(u=>u[0]>AVG);
const profBtn=(hl)=>`<div class="ib sm" style="${hl?'border-color:#d9ad55;box-shadow:0 0 12px rgba(243,205,117,.45)':''}">${I('icon_proficiency',26)}</div>`;
const newMark=(t,st)=>`<div style="position:absolute;${st};z-index:6;display:flex;align-items:center;gap:6px;pointer-events:none"><span style="background:#c2483f;color:#fff;font-size:10px;font-weight:800;letter-spacing:1px;padding:2px 6px;border:1px solid #000">${t}</span></div>`;
const pchip=(ic,v,l,off)=>`<span style="display:inline-flex;align-items:center;gap:4px;padding:1px 7px;background:#0d0b09;border:1px solid ${off?'#3e342b':'#3e5a80'};font-size:11px;${off?'color:#6f6352':''}">${ic?I(ic,11):''}<b style="color:${off?'#6f6352':'#9fc0ea'}">${v}</b>${l}</span>`;
const speedCard=`<div class="bc dim" style="position:absolute;top:56px;right:0;z-index:7;width:230px;padding:10px 12px;background:rgba(24,20,17,.98);font-size:12px;display:flex;flex-direction:column;gap:5px;box-shadow:0 6px 20px rgba(0,0,0,.6)">
 <div class="lbl" style="color:#d9ad55">SPEED (HOVER)</div>
 <div style="display:flex;justify-content:space-between"><span>Shop upgrades</span><b>×2.31</b></div>
 <div style="display:flex;justify-content:space-between"><span>Mining proficiency 32%</span><b style="color:#9fc0ea">×1.05</b></div>
 <div style="height:1px;background:#3e342b"></div>
 <div style="display:flex;justify-content:space-between"><b>Total</b><b style="color:#f3cd75">×2.43</b></div></div>`;
const headBlock=(hl)=>`
 <div style="display:flex;align-items:center;gap:16px;flex-shrink:0;position:relative">
  <div style="flex:1;display:flex;gap:16px;align-items:center">
   <div class="frame" style="width:104px;height:104px;border-color:#b9824e;margin:10px 0">${I('mining',84)}<span class="ft">${tag('LV 42')}</span><span style="position:absolute;bottom:-12px;left:50%;transform:translateX(-50%)"><span class="tag" style="font-size:12px;padding:1px 12px;letter-spacing:2px">MINING</span></span></div>
   <div style="flex:1;display:flex;flex-direction:column;justify-content:center">
   <div style="display:flex;gap:10px;margin-top:6px;font-size:12px"><span>${I('icon_xp',12,'vertical-align:-2px')} <b style="color:#f3cd75">412 / 1,358</b> XP · 946 to LV 43</span><span class="dim">Next level in 1h 12m · 12.3K xp/h</span></div>
   <div style="margin-top:4px;display:flex;align-items:center;gap:10px"><div style="flex:1;display:flex;flex-direction:column;gap:3px">
    <div class="bar" style="height:9px;border-color:#8a6a2c"><i style="width:30%;background:#b9824e"></i></div>
    <div class="bar" style="height:9px;border-color:#3e5a80"><i style="width:${AVG}%;background:${PB}"></i></div></div>
    <div style="display:flex;gap:6px"><div class="ib sm">${I('icon_about',20)}</div><div class="ib sm">${I('mining',20)}</div>${profBtn(hl)}</div></div>
   <div style="display:flex;gap:10px;margin-top:4px;font-size:12px;align-items:center"><span>${I('icon_proficiency',12,'vertical-align:-2px')} <b style="color:#9fc0ea">Mining proficiency ${AVG}%</b></span><span class="dim" style="margin-left:4px">Next unlock at ${next[0]}%</span></div></div>
  </div>
 </div>`;
const grpHead=(ic,t,prog,open,p)=>`<div class="bc dim" style="display:flex;align-items:center;gap:12px;padding:8px 14px;flex-shrink:0">${I(open?'chevron_down':'chevron_right',10)}
 <div class="frame" style="width:34px;height:34px;border-width:1px">${I(ic,28)}</div>
 <span style="font-size:16px;font-weight:800;letter-spacing:3px;color:#f3cd75;text-transform:uppercase;text-shadow:0 1px 0 #000">◆ ${t} ◆</span>
 <div style="display:flex;align-items:center;gap:8px;border:1px solid #5a4b3c;background:#0d0b09;padding:3px 10px">${p?`<div class="bar" style="width:46px;height:4px;border:0"><i style="width:${p}%;background:#d9ad55"></i></div>`:''}${prog}</div>
 <i style="flex:1;height:1px;background:linear-gradient(90deg,#8a6a2c,transparent)"></i>
 <div class="chev" style="width:34px;height:26px;flex-direction:column;gap:1px">${I('chevron_down',9)}${I('chevron_down',9)}</div><div class="chev" style="width:34px;height:26px;flex-direction:column;gap:1px">${I('chevron_up',9)}${I('chevron_up',9)}</div></div>`;
const card=(n,act)=>`<div class="bc ${act?'':'dim'}" style="width:200px;padding:0;display:flex;flex-direction:column;${act?'box-shadow:0 0 18px rgba(243,205,117,.25)':''}">
 <div style="height:96px;background:#0d0b09;border-bottom:2px solid #b9824e;display:flex;align-items:center;justify-content:center;position:relative">${I(n[0],72)}<span style="position:absolute;top:6px;left:6px;display:flex;flex-direction:column;gap:4px;align-items:flex-start">${tag('LV '+n[2],'d')}<span class="sbtn" style="height:20px">+ Queue</span></span><div class="chev" style="position:absolute;top:6px;right:6px;width:22px;height:22px">${I('chevron_up',10)}</div>${act?'<span style="position:absolute;bottom:5px;right:7px;font-size:9px;font-weight:800;letter-spacing:1.5px;color:#f3cd75"><span class="dia" style="width:5px;height:5px;margin-right:4px"></span>WORKING</span>':''}</div>
 <div style="padding:8px;display:flex;flex-direction:column;gap:6px"><b style="text-align:center;font-size:15px">${n[1]}</b>${timer('3.0s',7,act?62:0)}${lootBox()}
 <div class="mast" style="height:20px"><i style="width:${n[3]/99*100}%;background:rgba(90,130,190,.55)"></i><span>Proficiency ${n[3]} ${I('icon_proficiency',12)}</span></div></div></div>`;
const panelBody=(hl)=>`${headBlock(hl)}
 <div class="bc" style="height:120px;padding:5px;flex-shrink:0"><div style="height:100%;background:url(bg_mining.png) center/auto 100%;image-rendering:pixelated;display:flex;align-items:flex-end;justify-content:center;padding-bottom:6px">${I('rock_copper',80)}</div></div>
 ${grpHead('ore_copper','Core Ores','<b style="font-size:12px">5 / 5</b><span class=lbl>UNLOCKED</span>',1,100)}
 <div style="display:flex;gap:8px;justify-content:center">${NODES.slice(0,5).map((n,i)=>card(n,i==0)).join('')}</div>`;

const _st=`<style>.ib.sm{width:32px;height:32px}</style>`;
S.push(chrome('mining',_st+panelBody(true)+newMark('◀ NEW: PROFICIENCY BAR','left:500px;top:140px')+newMark('▲ NEW BUTTON','right:8px;top:116px')));

// ---- the window ----
const row=u=>{const got=AVG>=u[0],nx=u===next;return `<div style="display:flex;align-items:center;gap:12px;padding:8px 12px;background:${nx?'#312922':got?'#1f1a15':'#161310'};border:1px solid ${nx?'#d9ad55':got?'#5a4b3c':'#3e342b'};${got||nx?'':'opacity:.6'}">
  <span style="width:62px;display:flex;justify-content:center">${tag(u[0]+'%',got||nx?'':'d')}</span>
  <span style="flex:1;font-size:13px;font-weight:${got||nx?700:500};color:${got?'#efe3cc':nx?'#f3cd75':'#a8977e'}">${u[1]}</span>
  ${got?`<span style="display:flex;align-items:center;gap:6px;font-size:10px;font-weight:800;letter-spacing:1.5px;color:#79a85a"><span class="dia" style="background:#79a85a"></span>ACTIVE</span>`
   :nx?`<span style="font-size:11px;color:#f3cd75;font-weight:700">${u[0]-AVG}% to go</span>`:I('lock',14)}</div>`};
const nodeTile=n=>`<div style="display:flex;align-items:center;gap:8px;padding:5px 8px;background:#26201b;border:1px solid ${n[3]>=99?'#d9ad55':'#3e342b'}"><div class="well" style="width:34px;height:34px">${I(n[0],30)}</div><div style="flex:1;min-width:0"><div style="display:flex;justify-content:space-between;font-size:11px;font-weight:700"><span style="white-space:nowrap;overflow:hidden;text-overflow:ellipsis">${n[1]}</span><b style="color:${n[3]>=99?'#f3cd75':'#9fc0ea'}">${n[3]}</b></div><div class="bar" style="height:4px;margin-top:4px;border:0"><i style="width:${n[3]/99*100}%;background:${n[3]>=99?'#d9ad55':PB}"></i></div></div></div>`;
const sorted=[...NODES].sort((a,b)=>a[3]-b[3]);
const win=`<div style="position:absolute;inset:0;background:rgba(5,4,3,.72);z-index:4"></div>
<div class="bc" style="position:absolute;z-index:5;left:50%;top:50%;transform:translate(-50%,-50%);width:640px;padding:18px 20px;display:flex;flex-direction:column;gap:12px;box-shadow:0 10px 40px rgba(0,0,0,.7)">
 <div style="display:flex;align-items:center;gap:12px"><div class="frame" style="width:46px;height:46px">${I('icon_proficiency',36)}</div><div style="flex:1"><div style="font-size:22px;font-weight:800">Mining proficiency</div><div class="dim" style="font-size:12px">How far your ${NODES.length} Mining nodes are toward 99. 100% = every node at 99.</div></div><div class="ib" style="width:32px;height:32px;align-self:flex-start">${I('icon_close',18)}</div></div>
 ${rule}
 <div style="display:flex;align-items:center;gap:14px"><div class="frame" style="width:64px;height:64px;border-color:#5a82be"><b style="font-size:24px;color:#9fc0ea">${AVG}%</b></div>
  <div style="flex:1"><div class="bar" style="height:10px;border-color:#3e5a80"><i style="width:${AVG}%;background:${PB}"></i></div>
  <div style="display:flex;justify-content:space-between;font-size:12px;margin-top:5px"><span><b style="color:#9fc0ea">${AVG}%</b> · ${NODES.filter(n=>n[3]>=99).length} of ${NODES.length} nodes at 99</span><span class="dim">Next unlock: ${next[0]}%</span></div></div></div>
 ${sec('UNLOCKS','skill-wide, on top of each node\'s own proficiency')}
 <div style="display:flex;flex-direction:column;gap:5px;margin-top:-4px">${UNLOCKS.map(row).join('')}</div>
 ${sec('YOUR NODES','lowest first: raising these lifts the average most')}
 <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin-top:-4px">${sorted.slice(0,6).map(nodeTile).join('')}</div>
 <div class="dim" style="font-size:11px;text-align:center">+ ${NODES.length-6} more · scroll</div>
</div>`;
S.push(chrome('mining',_st+panelBody(false)+win));
