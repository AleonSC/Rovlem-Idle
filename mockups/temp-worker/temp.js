// Temp worker mockup: a worker you rent by the hour from Practitioner (40) until you hire your first worker at Master (60).
// Mining 45, no hired workers. Same button and window as Overtime (approved), so there is one crew window.
// Proposed numbers: +1x items (like a hired worker, no XP), 15 coins x skill level per hour (Lv 45: 675/h), 8 h max,
// runs down only while you train the skill (offline too). Gone once the second worker is hired.
const LV=45,RATE=LV*15,fmt=n=>n>=1000?(n/1000).toFixed(1).replace('.0','')+'K':''+n;
const N=[['rock_copper','Copper Rock',1],['rock_tin','Tin Rock',1],['rock_iron','Iron Rock',10],['rock_silver','Silver Rock',20],['rock_coal','Coal Rock',30]];
const newMark=(t,st)=>`<div style="position:absolute;${st};z-index:6;pointer-events:none"><span style="background:#c2483f;color:#fff;font-size:10px;font-weight:800;letter-spacing:1px;padding:2px 6px;border:1px solid #000">${t}</span></div>`;
const hd=(lv,xp)=>`<div style="display:flex;align-items:center;gap:16px;flex-shrink:0">
  <div class="frame" style="width:104px;height:104px;border-color:#b9824e;margin:10px 0">${I('mining',84)}<span class="ft">${tag('LV '+lv)}</span><span style="position:absolute;bottom:-12px;left:50%;transform:translateX(-50%)"><span class="tag" style="font-size:12px;padding:1px 12px;letter-spacing:2px">MINING</span></span></div>
  <div style="flex:1"><div style="font-size:12px">${I('icon_xp',12,'vertical-align:-2px')} <b style="color:#f3cd75">${xp}</b> XP <span class="dim" style="margin-left:8px">Next level in 48m · 9.1K xp/h</span></div>
  <div class="bar" style="height:9px;border-color:#8a6a2c;margin-top:6px"><i style="width:36%;background:#b9824e"></i></div></div></div>`;
// The crew button, now shown from Practitioner. Off: dim. Booked: gold edge, clock pip, time-left tag.
const btn=(on,hl)=>`<div style="position:absolute;left:8px;bottom:8px;display:flex;align-items:center;gap:6px;z-index:2">
 <div class="ib" style="width:36px;height:36px;background:rgba(13,11,9,.85);${on?'border-color:#f3cd75;box-shadow:0 0 10px rgba(243,205,117,.5)':''}">${I('worker3',28)}${on?`<span style="position:absolute;right:-5px;top:-5px">${I('icon_time',14)}</span>`:''}</div>
 ${on?tag(on):''}</div>${hl?`<div style="position:absolute;left:2px;bottom:2px;width:48px;height:48px;border:2px dashed #c2483f"></div>`:''}`;
// Booked: the temp worker gets a lane of their own (a second rock), like a hired worker.
const scene=(on,hl)=>`<div class="bc" style="height:120px;padding:5px;flex-shrink:0"><div style="height:100%;position:relative;background:url(bg_mining.png) center/auto 100%;image-rendering:pixelated;display:flex;align-items:flex-end;justify-content:space-evenly;padding-bottom:6px">
 ${I('rock_copper',72)}${on?`<span style="position:relative">${I('rock_copper',72)}<span style="position:absolute;top:-14px;left:50%;transform:translateX(-50%)">${tag('TEMP','d')}</span></span>`:''}${btn(on,hl)}</div></div>`;
const row=(a,b,c='')=>`<div style="display:flex;justify-content:space-between;font-size:13px"><span>${a}</span><b style="${c}">${b}</b></div>`;
const bar=(on,pct)=>`<div class="well" style="flex-direction:column;align-items:stretch;padding:10px 12px;gap:6px">
  <div style="display:flex;justify-content:space-between;align-items:baseline"><span class="lbl">${on?'TIME LEFT':'NOT BOOKED'}</span><b style="font-size:20px;color:${on?'#f3cd75':'#6f6352'}">${on||'0h'}</b></div>
  <div class="bar" style="height:10px;border-color:${on?'#8a6a2c':'#3e342b'};position:relative"><i style="width:${on?pct:0}%;background:#d9ad55"></i>${[1,2,3,4,5,6,7].map(h=>`<b style="position:absolute;top:0;bottom:0;left:${h/8*100}%;width:1px;background:rgba(13,11,9,.8)"></b>`).join('')}</div>
  <div style="display:flex;justify-content:space-between;font-size:9px;color:#6f6352;letter-spacing:1px"><span>0H</span><span>8H MAX</span></div></div>`;
// The window: "Temp Worker" while you have no hired worker (it becomes Overtime once you do).
const win=(on,master,lv=LV,pct=62,fill=3)=>{const r=lv*15;return `<div style="position:absolute;inset:0;background:rgba(5,4,3,.72);z-index:4"></div>
<div class="bc" style="position:absolute;z-index:5;left:50%;top:50%;transform:translate(-50%,-50%);width:480px;padding:18px 20px;display:flex;flex-direction:column;gap:12px;box-shadow:0 10px 40px rgba(0,0,0,.7)">
 <div style="display:flex;align-items:center;gap:12px"><div class="frame" style="width:52px;height:52px;${on?'':'border-color:#8a6a2c'}">${I('worker3',44)}</div><div style="flex:1"><div style="font-size:22px;font-weight:800">Temp Worker</div><div class="dim" style="font-size:12px">Mining · rented by the hour</div></div><div class="ib" style="width:32px;height:32px;align-self:flex-start">${I('icon_close',18)}</div></div>
 ${rule}
 <div style="font-size:13px;line-height:1.45">Rent a temp worker to work beside you: <b style="color:#f3cd75">+1× Mining items</b>. Time only runs down while you train Mining (offline too).</div>
 ${bar(on,pct)}
 ${sec('CREW SPEED')}
 <div style="display:flex;flex-direction:column;gap:4px;margin-top:-4px">${row('You','×1.0')}${row('Temp worker',on?'×1.0':'—',on?'color:#79a85a':'color:#6f6352')}<div style="height:1px;background:#3e342b"></div>${row('<b>Crew</b>',on?'×2.0':'×1.0 <span class="dim" style="font-weight:400">(×2.0 with a temp worker)</span>','color:#f3cd75')}</div>
 <div class="dim" style="font-size:11px">Temp workers add items, not XP. ${fmt(r)} an hour at Mining ${lv} (15 per level).</div>
 ${master?`<div class="box" style="display:flex;align-items:center;gap:10px;padding:8px 10px;border-color:#8a6a2c">${I('shop',24)}<div style="font-size:12px;line-height:1.4">You're a <b style="color:#f3cd75">Master Miner</b>: hire a worker for good in the Shop (50K). It replaces the temp worker, and any time left is refunded.</div></div>`
 :`<div class="dim" style="font-size:11px;display:flex;align-items:center;gap:6px">${I('lock',12)} Hire workers for good at the Master rank (Mining 60).</div>`}
 <div style="display:flex;justify-content:center;align-items:center;gap:16px;margin-top:4px"><span class="btn" style="background:transparent;border-color:#5a4b3c;color:#a8977e">${on?'Fill to 8h · '+fmt(r*fill):'Max 8h · '+fmt(r*8)}</span>${ribS('+1H · '+fmt(r)+' '+I('coins',13,'vertical-align:-2px'),170)}</div>
</div>`;};
const grp=`<div class="bc dim" style="display:flex;align-items:center;gap:12px;padding:8px 14px;flex-shrink:0">${I('chevron_down',10)}<div class="frame" style="width:34px;height:34px;border-width:1px">${I('ore_copper',28)}</div><span style="font-size:16px;font-weight:800;letter-spacing:3px;color:#f3cd75">◆ CORE ORES ◆</span><i style="flex:1;height:1px;background:linear-gradient(90deg,#8a6a2c,transparent)"></i></div>`;
const card=(n,act)=>`<div class="bc ${act?'':'dim'}" style="width:200px;display:flex;flex-direction:column;${act?'box-shadow:0 0 18px rgba(243,205,117,.25)':''}">
 <div style="height:90px;background:#0d0b09;border-bottom:2px solid #b9824e;display:flex;align-items:center;justify-content:center;position:relative">${I(n[0],68)}<span style="position:absolute;top:6px;left:6px">${tag('LV '+n[2],'d')}</span>${act?'<span style="position:absolute;bottom:5px;right:7px;font-size:9px;font-weight:800;letter-spacing:1.5px;color:#f3cd75"><span class="dia" style="width:5px;height:5px;margin-right:4px"></span>WORKING</span>':''}</div>
 <div style="padding:8px;display:flex;flex-direction:column;gap:6px"><b style="text-align:center;font-size:15px">${n[1]}</b>${timer('1.2s',7,act?62:0)}${lootBox()}</div></div>`;
const body=(on,hl,lv=45,xp='64,210 / 67,983',extra='')=>hd(lv,xp)+scene(on,hl)+grp+`<div style="display:flex;gap:8px;justify-content:center">${N.map((n,i)=>card(n,i==0)).join('')}</div>`+extra;
const S=[];
S.push(chrome('mining',body('',true)+newMark('◀ NEW: CREW BUTTON FROM PRACTITIONER (40), opens Temp Worker','left:312px;top:302px')));
S.push(chrome('mining',body('4h 58m')));
S.push(chrome('mining',body('4h 58m',false,45,'64,210 / 67,983',win('4h 58m'))));
S.push(chrome('mining',body('',false,45,'64,210 / 67,983',win(''))));
gather[1][2]=60;S.push(chrome('mining',body('2h 10m',false,60,'273,742 / 302,288',win('2h 10m',true,60,27,6))));
