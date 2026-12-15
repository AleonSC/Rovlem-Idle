// Overtime mockup v2: a small worker button in the work scene's bottom-left corner opens the Overtime window.
// Mining 72: you + 2 hired workers (2nd 10K, 3rd 100K) -> a shift is 3% of 110K = 3.3K, workers +50%.
const N=[['rock_copper','Copper Rock',1],['rock_tin','Tin Rock',1],['rock_iron','Iron Rock',10],['rock_silver','Silver Rock',20],['rock_coal','Coal Rock',30]];
const newMark=(t,st)=>`<div style="position:absolute;${st};z-index:6;pointer-events:none"><span style="background:#c2483f;color:#fff;font-size:10px;font-weight:800;letter-spacing:1px;padding:2px 6px;border:1px solid #000">${t}</span></div>`;
const hd=`<div style="display:flex;align-items:center;gap:16px;flex-shrink:0">
  <div class="frame" style="width:104px;height:104px;border-color:#b9824e;margin:10px 0">${I('mining',84)}<span class="ft">${tag('LV 72')}</span><span style="position:absolute;bottom:-12px;left:50%;transform:translateX(-50%)"><span class="tag" style="font-size:12px;padding:1px 12px;letter-spacing:2px">MINING</span></span></div>
  <div style="flex:1"><div style="font-size:12px">${I('icon_xp',12,'vertical-align:-2px')} <b style="color:#f3cd75">41,220 / 98,500</b> XP · 57,280 to LV 73 <span class="dim" style="margin-left:8px">Next level in 2h 05m · 27.4K xp/h</span></div>
  <div class="bar" style="height:9px;border-color:#8a6a2c;margin-top:6px"><i style="width:42%;background:#b9824e"></i></div></div></div>`;
// the work scene: a small worker button in its bottom-left corner opens the Overtime window.
// Off: dim icon. Running: gold edge, a clock pip and the time left in a tag beside it.
const otBtn=(on,lk)=>`<div style="position:absolute;left:8px;bottom:8px;display:flex;align-items:center;gap:6px;z-index:2">
 <div class="ib" style="width:36px;height:36px;background:rgba(13,11,9,.85);${on?'border-color:#f3cd75;box-shadow:0 0 10px rgba(243,205,117,.5)':lk?'opacity:.5':''}">${I('worker2',28)}${on?`<span style="position:absolute;right:-5px;top:-5px">${I('icon_time',14)}</span>`:''}${lk?`<span style="position:absolute;right:-5px;top:-5px">${I('lock',12)}</span>`:''}</div>
 ${on?tag(on):''}</div>`;
const scene=(on,crew,lk,hl)=>`<div class="bc" style="height:120px;padding:5px;flex-shrink:0"><div style="height:100%;position:relative;background:url(bg_mining.png) center/auto 100%;image-rendering:pixelated;display:flex;align-items:flex-end;justify-content:space-evenly;padding-bottom:6px">
 ${I('rock_copper',72)}${crew?I('rock_copper',72)+I('rock_copper',72):''}${otBtn(on,lk)}${hl?`<div style="position:absolute;left:2px;bottom:2px;width:48px;height:48px;border:2px dashed #c2483f"></div>`:''}</div></div>`;
const foreman=`<div class="bc dim" style="display:flex;align-items:center;gap:10px;padding:7px 12px;flex-shrink:0">${I('chevron_right',10)}<div class="well" style="width:30px;height:30px">${I('foreman',24)}</div><div><b style="font-size:13px">Pit Boss</b><div class="dim" style="font-size:11px">Working Iron Rock while you're away</div></div></div>`;
// the window (Popup: h1 title + close top-right)
const row=(a,b,c='')=>`<div style="display:flex;justify-content:space-between;font-size:13px"><span>${a}</span><b style="${c}">${b}</b></div>`;
const win=(on)=>`<div style="position:absolute;inset:0;background:rgba(5,4,3,.72);z-index:4"></div>
<div class="bc" style="position:absolute;z-index:5;left:50%;top:50%;transform:translate(-50%,-50%);width:480px;padding:18px 20px;display:flex;flex-direction:column;gap:12px;box-shadow:0 10px 40px rgba(0,0,0,.7)">
 <div style="display:flex;align-items:center;gap:12px"><div class="frame" style="width:52px;height:52px;${on?'':'border-color:#8a6a2c'}">${I('worker2',44)}</div><div style="flex:1"><div style="font-size:22px;font-weight:800">Overtime</div><div class="dim" style="font-size:12px">Mining · 2 hired workers</div></div><div class="ib" style="width:32px;height:32px;align-self:flex-start">${I('icon_close',18)}</div></div>
 ${rule}
 <div style="font-size:13px;line-height:1.45">Pay your hired workers to work <b style="color:#f3cd75">+50% faster</b>. Shifts only run down while you train Mining (offline too).</div>
 <div class="well" style="flex-direction:column;align-items:stretch;padding:10px 12px;gap:6px">
  <div style="display:flex;justify-content:space-between;align-items:baseline"><span class="lbl">${on?'TIME LEFT':'NOT BOOKED'}</span><b style="font-size:20px;color:${on?'#f3cd75':'#6f6352'}">${on||'0h'}</b></div>
  <div class="bar" style="height:10px;border-color:${on?'#8a6a2c':'#3e342b'};position:relative"><i style="width:${on?71:0}%;background:#d9ad55"></i>${[1,2,3,4,5,6,7].map(h=>`<b style="position:absolute;top:0;bottom:0;left:${h/8*100}%;width:1px;background:rgba(13,11,9,.8)"></b>`).join('')}</div>
  <div style="display:flex;justify-content:space-between;font-size:9px;color:#6f6352;letter-spacing:1px"><span>0H</span><span>8H MAX</span></div></div>
 ${sec('CREW SPEED')}
 <div style="display:flex;flex-direction:column;gap:4px;margin-top:-4px">${row('You','×1.0')}${row('2 hired workers',on?'×2.0 → ×3.0':'×2.0',on?'color:#79a85a':'')}<div style="height:1px;background:#3e342b"></div>${row('<b>Crew</b>',on?'×4.0':'×3.0 <span class="dim" style="font-weight:400">(×4.0 with overtime)</span>','color:#f3cd75')}</div>
 <div class="dim" style="font-size:11px">Workers add items, not XP. 25% as fast while only the foreman uses it.</div>
 <div style="display:flex;justify-content:center;align-items:center;gap:16px;margin-top:4px"><span class="btn" style="background:transparent;border-color:#5a4b3c;color:#a8977e">${on?'Fill to 8h · 7.7K':'Max 8h · 26.4K'}</span>${ribS('+1H · 3.3K '+I('coins',13,'vertical-align:-2px'),170)}</div>
</div>`;
const grp=`<div class="bc dim" style="display:flex;align-items:center;gap:12px;padding:8px 14px;flex-shrink:0">${I('chevron_down',10)}<div class="frame" style="width:34px;height:34px;border-width:1px">${I('ore_copper',28)}</div><span style="font-size:16px;font-weight:800;letter-spacing:3px;color:#f3cd75">◆ CORE ORES ◆</span><i style="flex:1;height:1px;background:linear-gradient(90deg,#8a6a2c,transparent)"></i></div>`;
const card=(n,act,ot)=>`<div class="bc ${act?'':'dim'}" style="width:200px;display:flex;flex-direction:column;${act?'box-shadow:0 0 18px rgba(243,205,117,.25)':''}">
 <div style="height:90px;background:#0d0b09;border-bottom:2px solid #b9824e;display:flex;align-items:center;justify-content:center;position:relative">${I(n[0],68)}<span style="position:absolute;top:6px;left:6px">${tag('LV '+n[2],'d')}</span>${act?'<span style="position:absolute;bottom:5px;right:7px;font-size:9px;font-weight:800;letter-spacing:1.5px;color:#f3cd75"><span class="dia" style="width:5px;height:5px;margin-right:4px"></span>WORKING</span>':''}</div>
 <div style="padding:8px;display:flex;flex-direction:column;gap:6px"><b style="text-align:center;font-size:15px">${n[1]}</b>${timer(ot?'0.6s':'0.8s',7,act?62:0)}${lootBox()}</div></div>`;
const hover=`<div class="bc dim" style="position:absolute;z-index:7;left:330px;top:488px;width:270px;padding:10px 12px;background:rgba(24,20,17,.98);font-size:12px;display:flex;flex-direction:column;gap:5px;box-shadow:0 6px 20px rgba(0,0,0,.6)">
 <div class="lbl" style="color:#d9ad55">OVERTIME (HOVER)</div>
 <div style="display:flex;justify-content:space-between"><span>You</span><b>×1.0</b></div>
 <div style="display:flex;justify-content:space-between"><span>2 hired workers</span><b>×2.0 → <span style="color:#79a85a">×3.0</span></b></div>
 <div style="height:1px;background:#3e342b"></div>
 <div style="display:flex;justify-content:space-between"><b>Crew</b><b style="color:#f3cd75">×4.0</b></div>
 <div class="dim" style="font-size:11px">Workers add items, not XP. Only runs down while you train Mining (offline too); 25% as fast while only the foreman uses it.</div></div>`;
const body=(st,extra='')=>hd+scene(st=='on'?'5h 42m':'',st!='locked',st=='locked',st=='hl')+foreman+grp+`<div style="display:flex;gap:8px;justify-content:center">${N.map((n,i)=>card(n,i==0,st=='on')).join('')}</div>`+extra;
const S=[];
S.push(chrome('mining',body('hl')+newMark('◀ NEW: OVERTIME BUTTON (opens the window)','left:300px;top:322px')));
S.push(chrome('mining',body('on')));
S.push(chrome('mining',body('on',win('5h 42m'))));
S.push(chrome('mining',body('off',win(''))));
