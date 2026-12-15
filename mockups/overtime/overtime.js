// Overtime mockup: book overtime from the skill panel, in a strip under the work scene (next to the foreman bar).
// Mining 72: you + 2 hired workers (2nd 10K, 3rd 100K) -> a shift is 3% of 110K = 3.3K, workers +50%.
const N=[['rock_copper','Copper Rock',1],['rock_tin','Tin Rock',1],['rock_iron','Iron Rock',10],['rock_silver','Silver Rock',20],['rock_coal','Coal Rock',30]];
const newMark=(t,st)=>`<div style="position:absolute;${st};z-index:6;pointer-events:none"><span style="background:#c2483f;color:#fff;font-size:10px;font-weight:800;letter-spacing:1px;padding:2px 6px;border:1px solid #000">${t}</span></div>`;
const hd=`<div style="display:flex;align-items:center;gap:16px;flex-shrink:0">
  <div class="frame" style="width:104px;height:104px;border-color:#b9824e;margin:10px 0">${I('mining',84)}<span class="ft">${tag('LV 72')}</span><span style="position:absolute;bottom:-12px;left:50%;transform:translateX(-50%)"><span class="tag" style="font-size:12px;padding:1px 12px;letter-spacing:2px">MINING</span></span></div>
  <div style="flex:1"><div style="font-size:12px">${I('icon_xp',12,'vertical-align:-2px')} <b style="color:#f3cd75">41,220 / 98,500</b> XP · 57,280 to LV 73 <span class="dim" style="margin-left:8px">Next level in 2h 05m · 27.4K xp/h</span></div>
  <div class="bar" style="height:9px;border-color:#8a6a2c;margin-top:6px"><i style="width:42%;background:#b9824e"></i></div></div></div>`;
// the work scene: you + workers at their rocks; a tag + lantern glow while overtime runs
const scene=(ot,crew)=>`<div class="bc" style="height:120px;padding:5px;flex-shrink:0;${ot?'border-color:#f3cd75;box-shadow:0 0 16px rgba(243,205,117,.25)':''}"><div style="height:100%;position:relative;background:url(bg_mining.png) center/auto 100%;image-rendering:pixelated;display:flex;align-items:flex-end;justify-content:space-evenly;padding-bottom:6px">
 ${I('rock_copper',72)}${crew?I('rock_copper',72)+I('rock_copper',72):''}
 ${ot?`<div style="position:absolute;inset:0;background:radial-gradient(ellipse at center,rgba(243,180,80,.18),transparent 70%)"></div><span style="position:absolute;top:6px;right:8px">${tag('<span class="dia" style="width:5px;height:5px"></span> OVERTIME · +50% <span class="dia" style="width:5px;height:5px"></span>')}</span>`:''}</div></div>`;
// the foreman strip (exists today, folded) so the overtime strip reads as its sibling
const foreman=`<div class="bc dim" style="display:flex;align-items:center;gap:10px;padding:7px 12px;flex-shrink:0">${I('chevron_right',10)}<div class="well" style="width:30px;height:30px">${I('foreman',24)}</div><div><b style="font-size:13px">Pit Boss</b><div class="dim" style="font-size:11px">Working Iron Rock while you're away</div></div></div>`;
// state: off | on | full | locked
const strip=(st,left,pct)=>{
 const on=st=='on'||st=='full', lk=st=='locked';
 const btn=lk?`<span class="btn" style="opacity:.55">${I('lock',12)}&nbsp;+1H</span>`
  :st=='full'?`<span class="btn" style="opacity:.55">Booked full</span>`
  :ribS('+1H · 3.3K '+I('coins',13,'vertical-align:-2px'),150);
 const max=lk||st=='full'?'':`<span class="btn" style="height:28px;font-size:11px;background:transparent;border-color:#5a4b3c;color:#a8977e">${on?'Fill to 8h · 7.7K':'Max 8h · 26.4K'}</span>`;
 return `<div class="bc ${on?'':'dim'}" style="display:flex;align-items:center;gap:14px;padding:8px 14px;flex-shrink:0;${on?'box-shadow:0 0 14px rgba(243,205,117,.18)':''};${lk?'opacity:.75':''}">
  <div class="well" style="width:42px;height:42px;${on?'border-color:#d9ad55':''}">${I('worker2',34)}${on?`<span style="position:absolute;right:-4px;bottom:-4px">${I('icon_time',14)}</span>`:''}</div>
  <div style="width:300px"><div style="display:flex;align-items:center;gap:8px"><b style="font-size:14px">Overtime</b>${on?tag('ACTIVE'):lk?tag('LV 60','d'):tag('+50%','d')}</div>
   <div class="dim" style="font-size:11px;margin-top:2px">${lk?'Hire a worker in the Shop to offer overtime':'Hired workers +50% faster · runs while you train'}</div></div>
  <div style="flex:1;display:flex;flex-direction:column;gap:4px">
   <div style="display:flex;justify-content:space-between;font-size:12px"><span>${lk?'<span class="dim">No hired workers</span>':on?`<b style="color:#f3cd75">${left}</b> left`:'<span class="dim">Not booked</span>'}</span>
    <span class="dim">${lk?'':on?`Crew speed <b style="color:#efe3cc">×3.0</b> → <b style="color:#79a85a">×4.0</b>`:'Crew speed <b style="color:#efe3cc">×3.0</b> → ×4.0 with overtime'}</span></div>
   <div class="bar" style="height:10px;border-color:${on?'#8a6a2c':'#3e342b'};position:relative"><i style="width:${pct}%;background:${on?'#d9ad55':'#5a4b3c'}"></i>${[1,2,3,4,5,6,7].map(h=>`<b style="position:absolute;top:0;bottom:0;left:${h/8*100}%;width:1px;background:rgba(13,11,9,.8)"></b>`).join('')}</div>
   <div style="display:flex;justify-content:space-between;font-size:9px;color:#6f6352;letter-spacing:1px"><span>0H</span><span>8H MAX</span></div></div>
  <div style="display:flex;align-items:center;gap:16px">${max}${btn}</div></div>`};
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
const body=(st,left,pct,extra='')=>hd+scene(st=='on'||st=='full',st!='locked')+foreman+strip(st,left,pct)+grp+`<div style="display:flex;gap:8px;justify-content:center">${N.map((n,i)=>card(n,i==0,st=='on'||st=='full')).join('')}</div>`+extra;
const S=[];
S.push(chrome('mining',body('off','',0)+newMark('▼ NEW: OVERTIME STRIP (under the foreman bar)','left:300px;top:322px')));
S.push(chrome('mining',body('on','5h 42m',71,hover)));
S.push(chrome('mining',body('full','8h 00m',100)));
S.push(chrome('mining',body('locked','',0)));
