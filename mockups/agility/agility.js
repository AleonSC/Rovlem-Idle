// Agility mockup: laps burn Stature (thieving's bar), tea keeps you running, 0 Stature = winded.
const agLoot=()=>`<div style="background:#26201b;border:1px solid #3e342b;display:flex;align-items:center;justify-content:center;gap:5px;padding:4px 6px;font-size:12px;font-weight:700">Loot<span style="color:#d9ad55">▸</span></div>`;
const AG='#6fb0a0', ST='#82c864', STD='#3e6a34';
COL.agility=AG; gather.splice(5,0,['agility','Agility',34,45]);
const chipS=(v,off)=>`<span style="display:inline-flex;align-items:center;gap:3px;padding:1px 7px;background:#0d0b09;border:1px solid ${off?'#3e342b':STD};font-size:11px;font-weight:700;color:${off?'#6f6352':ST}">${I('stature',12)}−${v}</span>`;
const chipF=(v,off)=>`<span style="display:inline-flex;align-items:center;padding:1px 7px;background:#0d0b09;border:1px solid ${off?'#3e342b':'#5a4b3c'};font-size:11px;font-weight:700;color:${off?'#6f6352':'#e0a070'}">${v}% slip</span>`;
// [sprite, name, level, seconds, xp, stature per lap, slip %, proficiency, state]
const C=[['c_fence','Fence Run',1,3,8,2,3,99],['c_roofs','Rooftop Dash',15,4,22,4,6,71],['c_cliff','Cliff Climb',30,5,41,6,12,28,'act'],
 ['c_bridge','Rope Bridge',45,6,68,9,18,1],['c_canopy','Canopy Trail',60,7,104,13,24,1,'lock'],['c_rigging',"Ship's Rigging",75,8,150,18,30,1,'lock']];
const card=n=>{const act=n[8]=='act',lock=n[8]=='lock';return `<div class="bc ${act?'':'dim'}" style="width:178px;padding:0;display:flex;flex-direction:column;${act?'box-shadow:0 0 18px rgba(243,205,117,.25)':''}${lock?';opacity:.55':''}">
 <div style="height:86px;background:#0d0b09;border-bottom:2px solid ${AG};display:flex;align-items:center;justify-content:center;position:relative">${I(n[0],64)}<span style="position:absolute;top:6px;left:6px;display:flex;flex-direction:column;gap:4px;align-items:flex-start">${tag('LV '+n[2],'d')}${lock?'':'<span class="sbtn" style="height:20px">+ Queue</span>'}</span>${lock?`<span style="position:absolute;top:6px;right:6px">${I('lock',14)}</span>`:''}${act?'<span style="position:absolute;bottom:5px;right:7px;font-size:9px;font-weight:800;letter-spacing:1.5px;color:#f3cd75"><span class="dia" style="width:5px;height:5px;margin-right:4px"></span>RUNNING</span>':''}</div>
 <div style="padding:8px;display:flex;flex-direction:column;gap:6px"><b style="text-align:center;font-size:14px">${n[1]}</b>${timer(n[3]+'.0s',n[4],act?55:0)}
 <div style="display:flex;justify-content:center;gap:5px">${chipS(n[5],lock)}${chipF(n[6],lock)}</div>${agLoot()}
 <div class="mast" style="height:18px"><i style="width:${n[7]/99*100}%;background:rgba(90,130,190,.55)"></i><span>Proficiency ${n[7]} ${I('icon_proficiency',12)}</span></div></div></div>`};
const agHead=`<div style="display:flex;align-items:center;gap:16px;flex-shrink:0">
 <div class="frame" style="width:96px;height:96px;border-color:${AG};margin:10px 0">${I('agility',78)}<span class="ft">${tag('LV 34')}</span><span style="position:absolute;bottom:-12px;left:50%;transform:translateX(-50%)"><span class="tag" style="font-size:12px;padding:1px 12px;letter-spacing:2px">AGILITY</span></span></div>
 <div style="flex:1"><div style="display:flex;gap:10px;font-size:12px"><span>${I('icon_xp',12,'vertical-align:-2px')} <b style="color:#f3cd75">3,120 / 6,900</b> XP · 3,780 to LV 35</span><span class="dim">Next level in 1h 31m · 29.5K xp/h</span></div>
 <div style="margin-top:4px;display:flex;flex-direction:column;gap:3px"><div class="bar" style="height:9px;border-color:#8a6a2c"><i style="width:45%;background:${AG}"></i></div><div class="bar" style="height:9px;border-color:#3e5a80"><i style="width:21%;background:rgba(90,130,190,.75)"></i></div></div>
 <div style="font-size:12px;margin-top:4px">${I('icon_proficiency',12,'vertical-align:-2px')} <b style="color:#9fc0ea">Agility proficiency 21%</b></div></div></div>`;
// stature + tea strip
const TEAS=[['nettle_tea','+30',212],['berry_tea','+60',140],['mushroom_brew','+140',84],['sunfruit_tea','+250',9],['glowcap_brew','+400',0],['starbloom_tonic','+600',0]];
const teaWell=(t,sel,out)=>`<div style="display:flex;flex-direction:column;align-items:center;gap:2px"><div class="well" style="width:42px;height:42px;${sel?'border:2px solid #d9ad55':''}${t[2]==0?';opacity:.4':''}">${I(t[0],34)}${sel?'<span class="dia" style="position:absolute;top:-5px;left:50%;margin-left:-3px;width:6px;height:6px"></span>':''}</div><span style="font-size:10px;font-weight:700;color:${out&&sel?'#e07a6e':t[2]?'#efe3cc':'#6f6352'}">${out&&sel?0:t[2]}</span></div>`;
const strip=(cur,winded)=>{const max=470,p=cur/max*100;return `<div style="display:flex;gap:12px;flex-shrink:0">
 <div class="bc" style="flex:1.3;padding:10px 14px;display:flex;flex-direction:column;gap:7px">
  <div style="display:flex;align-items:center;gap:8px">${I('stature',20)}<span style="font-size:13px;font-weight:800;letter-spacing:2px;color:#f3cd75">STATURE</span>${tag('SHARED WITH THIEVING','d')}<span style="margin-left:auto;font-size:18px;font-weight:800;color:${winded?'#e07a6e':ST}">${cur} <span class="dim" style="font-size:13px">/ ${max}</span></span></div>
  <div style="position:relative;height:14px;background:#0d0b09;border:1px solid ${STD}"><i style="position:absolute;left:0;top:0;bottom:0;width:${p}%;background:${winded?'#c2483f':ST}"></i><i style="position:absolute;left:40%;top:-3px;bottom:-3px;width:2px;background:#d9ad55"></i><span style="position:absolute;left:40%;top:15px;transform:translateX(-50%);font-size:9px;color:#d9ad55;font-weight:700">TEA</span></div>
  <div style="display:flex;gap:14px;font-size:12px;margin-top:6px"><span><b style="color:#e0a070">−6</b> per lap (Cliff Climb)</span><span><b style="color:${ST}">+0.9/s</b> regen</span><span class="dim" style="margin-left:auto">${winded?'Refills when the stun ends':'Tea at 188 · ~21 laps away'}</span></div></div>
 <div class="bc" style="flex:1;padding:10px 14px;display:flex;flex-direction:column;gap:6px">
  <div style="display:flex;align-items:center;gap:8px"><span style="font-size:13px;font-weight:800;letter-spacing:2px;color:#f3cd75">TEA</span><span class="dim" style="font-size:11px">drunk below 40%</span><span style="margin-left:auto;font-size:12px">${winded?'<b style="color:#e07a6e">Out of Mushroom Brew</b>':'Lasts <b style="color:#f3cd75">~3h 40m</b>'}</span></div>
  <div style="display:flex;gap:8px">${TEAS.map((t,i)=>teaWell(t,i==2,winded)).join('')}</div></div></div>`};
const scene=(winded)=>`<div class="bc" style="height:118px;padding:5px;flex-shrink:0"><div style="height:100%;position:relative;background:url(bg_cart.png) center/cover;image-rendering:pixelated;overflow:hidden">
 <div style="position:absolute;inset:0;background:linear-gradient(0deg,rgba(13,11,9,.55),transparent 60%)"></div>
 <div style="position:absolute;left:52%;bottom:0">${I('c_cliff',96)}</div>
 <div style="position:absolute;left:calc(52% + 26px);bottom:${winded?4:44}px;${winded?'transform:rotate(-90deg)':''}">${I('player',44)}</div>
 ${winded?`<div style="position:absolute;left:50%;top:14px;transform:translateX(-50%);display:flex;flex-direction:column;align-items:center;gap:4px"><span class="tag" style="font-size:16px;padding:3px 18px;letter-spacing:4px;border-color:#c2483f;color:#ffb3a8;background:rgba(40,14,12,.9)">◆ WINDED ◆</span><span style="font-size:12px;font-weight:700;color:#efe3cc;text-shadow:0 1px 0 #000">Back on your feet in 0:42</span></div>`
 :`<span style="position:absolute;left:calc(52% + 70px);bottom:66px;font-size:13px;font-weight:800;color:#e0a070;text-shadow:0 1px 0 #000">−6 ${I('stature',12,'vertical-align:-2px')}</span><span style="position:absolute;left:calc(52% + 70px);bottom:84px;font-size:13px;font-weight:800;color:#f3cd75;text-shadow:0 1px 0 #000">+41 xp</span>`}
 <span style="position:absolute;left:10px;top:8px">${tag('LAP 118','d')}</span></div></div>`;
const sec2=t=>`<div style="display:flex;align-items:center;gap:10px;flex-shrink:0"><span style="font-size:13px;font-weight:800;letter-spacing:3px;color:#f3cd75">◆ ${t} ◆</span><i style="flex:1;height:1px;background:linear-gradient(90deg,#8a6a2c,transparent)"></i></div>`;
const body=w=>`${agHead}${strip(w?0:312,w)}${scene(w)}${sec2('COURSES')}<div style="display:flex;gap:8px;justify-content:center">${C.map(card).join('')}</div>`;
const note=(t,st)=>`<div style="position:absolute;${st};z-index:6;background:#c2483f;color:#fff;font-size:10px;font-weight:800;letter-spacing:1px;padding:2px 7px;border:1px solid #000">${t}</div>`;
const act=['c_cliff','Agility · Cliff Climb',AG,55];
S.push(chrome('agility',body(false),'',act));
const hover=`<div class="bc dim" style="position:absolute;left:250px;top:200px;z-index:7;width:270px;padding:10px 12px;background:rgba(24,20,17,.98);font-size:12px;display:flex;flex-direction:column;gap:5px;box-shadow:0 6px 20px rgba(0,0,0,.6)">
 <div class="lbl" style="color:#d9ad55">MAX STATURE (HOVER)</div>
 <div style="display:flex;justify-content:space-between"><span>Base</span><b>90</b></div>
 <div style="display:flex;justify-content:space-between"><span>Thieving LV 21 × 10</span><b>210</b></div>
 <div style="display:flex;justify-content:space-between"><span>Agility LV 34 × 5</span><b style="color:${AG}">170</b></div>
 <div style="height:1px;background:#3e342b"></div><div style="display:flex;justify-content:space-between"><b>Total</b><b style="color:${ST}">470</b></div>
 <div class="dim" style="font-size:11px;margin-top:2px">A slip costs the lap's XP and 2× its Stature.</div></div>`;
const toast=`<div class="bc" style="position:absolute;right:24px;top:84px;z-index:8;padding:8px 12px;display:flex;align-items:center;gap:10px;box-shadow:0 6px 20px rgba(0,0,0,.6)">${I('mushroom_brew',26)}<div><b style="font-size:13px;color:#ffb3a8">Out of Mushroom Brew</b><div class="dim" style="font-size:11px">Winded: 60 s stun, then you keep running</div></div></div>`;
S.push(chrome('agility',body(true)+hover,'',['c_cliff','Agility · Winded 0:42','#c2483f',30]).replace(/<\/div>$/,toast+'</div>'));
