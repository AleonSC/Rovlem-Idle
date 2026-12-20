// UI tour mockup: offered by Hale right after First Day ends; Settings -> General -> "UI tour" replays it.
// Three steps, each a spotlight (rest of the screen dimmed) plus a small banner callout with Next / Skip.
// Spotlights are drawn after render: every element with data-hl="<step>" gets a hole in the dim layer.
const N=[['rock_copper','Copper Rock',1],['rock_tin','Tin Rock',1],['rock_iron','Iron Rock',10],['rock_silver','Silver Rock',20],['rock_coal','Coal Rock',30]];
const hd=`<div style="display:flex;align-items:center;gap:16px;flex-shrink:0">
  <div class="frame" style="width:104px;height:104px;border-color:#b9824e;margin:10px 0">${I('mining',84)}<span class="ft">${tag('LV 3')}</span><span style="position:absolute;bottom:-12px;left:50%;transform:translateX(-50%)"><span class="tag" style="font-size:12px;padding:1px 12px;letter-spacing:2px">MINING</span></span></div>
  <div style="flex:1"><div style="font-size:12px">${I('icon_xp',12,'vertical-align:-2px')} <b style="color:#f3cd75">212 / 276</b> XP · 64 to LV 4</div>
  <div class="bar" style="height:9px;border-color:#8a6a2c;margin-top:6px"><i style="width:77%;background:#b9824e"></i></div></div></div>`;
// the work scene ("animation bar"): you swinging at the rock you're mining
const scene=`<div class="bc" data-hl="scene" style="height:120px;padding:5px;flex-shrink:0"><div style="height:100%;position:relative;background:url(bg_mining.png) center/auto 100%;image-rendering:pixelated;display:flex;align-items:flex-end;justify-content:center;gap:0;padding-bottom:6px">
 ${I('player_swing',96,'margin-right:-22px')}${I('rock_copper',72)}</div></div>`;
const grp=`<div class="bc dim" style="display:flex;align-items:center;gap:12px;padding:8px 14px;flex-shrink:0">${I('chevron_down',10)}<div class="frame" style="width:34px;height:34px;border-width:1px">${I('ore_copper',28)}</div><span style="font-size:16px;font-weight:800;letter-spacing:3px;color:#f3cd75">◆ CORE ORES ◆</span><i style="flex:1;height:1px;background:linear-gradient(90deg,#8a6a2c,transparent)"></i></div>`;
const loot=`<div style="background:#26201b;border:1px solid #3e342b;display:flex;align-items:center;justify-content:center;gap:5px;padding:4px 6px;font-size:12px;font-weight:700">Loot</div>`;
const card=(n,act)=>`<div class="bc ${act?'':'dim'}" ${act?'data-hl="click"':''} style="width:200px;display:flex;flex-direction:column;${act?'box-shadow:0 0 18px rgba(243,205,117,.25)':''};${n[2]>3?'opacity:.55':''}">
 <div style="height:90px;background:#0d0b09;border-bottom:2px solid #b9824e;display:flex;align-items:center;justify-content:center;position:relative">${I(n[2]>3?'lock':n[0],n[2]>3?32:68)}<span style="position:absolute;top:6px;left:6px">${tag('LV '+n[2],'d')}</span>${act?'<span style="position:absolute;bottom:5px;right:7px;font-size:9px;font-weight:800;letter-spacing:1.5px;color:#f3cd75"><span class="dia" style="width:5px;height:5px;margin-right:4px"></span>WORKING</span>':''}</div>
 <div style="padding:8px;display:flex;flex-direction:column;gap:6px"><b style="text-align:center;font-size:15px">${n[1]}</b>${timer('2.4s',5,act?62:0)}${loot}</div></div>`;
const nodes=`<div data-hl="nodes" style="display:flex;gap:8px;justify-content:center;align-self:center;padding:2px">${N.map((n,i)=>card(n,i==0)).join('')}</div>`;
const skillPage=hd+scene+grp+nodes;

// small step callout: Hale's face, the line, step pips, Skip + Next
const pips=(k)=>[1,2,3].map(i=>`<span class="dia" style="width:7px;height:7px;${i==k?'':'background:#3e342b'}"></span>`).join('');
const callout=(k,text,pos,arrow)=>`<div class="bc tour-call" style="${pos}">
 ${arrow?`<span class="tour-arrow ${arrow}"></span>`:''}
 <div style="display:flex;gap:12px;align-items:center"><div class="frame" style="width:46px;height:46px;border-width:1px">${I('npc_hale',40)}</div>
 <div style="font-size:15px;line-height:1.4;flex:1">${text}</div></div>
 <div style="display:flex;align-items:center;gap:10px;margin-top:12px"><span style="display:flex;gap:7px">${pips(k)}</span><span class="dim" style="font-size:11px">${k} / 3</span>
 <span style="margin-left:auto" class="btn ghost">Skip</span>${ribS(k==3?'GOT IT':'NEXT',110)}</div></div>`;

const S=[],NAMES=[];
// 1. the offer, right after First Day's farewell
S.push(chrome('mining',skillPage+`<div class="tour-dim"></div>
<div class="bc tour-move" style="position:absolute;z-index:9;left:50%;top:46%;transform:translate(-50%,-50%);width:440px;padding:18px 20px 16px;display:flex;flex-direction:column;align-items:center;gap:12px;box-shadow:0 10px 40px rgba(0,0,0,.7)">
 ${plank('◆ UI TOUR ◆')}
 <div style="display:flex;gap:14px;align-items:center;margin-top:4px"><div class="frame" style="width:64px;height:64px">${I('npc_hale',56)}</div>
 <div><div class="lbl" style="color:#d9ad55">FOREMAN HALE</div><div style="font-size:17px;line-height:1.35;margin-top:3px">Want a tour? I'll make it quick, I promise.</div></div></div>
 <div style="display:flex;gap:18px;align-items:center;margin-top:4px"><span class="btn ghost">No thanks</span>${ribS('SURE',130)}</div>
 <div class="dim" style="font-size:11px">You can take it again any time: Settings → General.</div></div>`));
NAMES.push('tour-1-offer');
// 2. the animation bar
S.push(chrome('mining',skillPage+`<div class="tour-dim" data-step="scene"></div>`+callout(1,'This animation bar. Character do thing here.','left:290px;top:362px','up')));
NAMES.push('tour-2-animation-bar');
// 3. the nodes
S.push(chrome('mining',skillPage+`<div class="tour-dim" data-step="nodes"></div>`+callout(2,'These are nodes. Player click to do thing.','left:560px;top:618px','up')));
NAMES.push('tour-3-nodes');
// 4. the click-to-speed-up spots: the action bar up top, the rock in the scene, the node you're working
S.push(chrome('mining',skillPage+`<div class="tour-dim" data-step="click"></div>`+callout(3,'Player click to speed up node tasks.','left:560px;top:640px','')));
NAMES.push('tour-4-click-to-speed-up');
// 5. Settings -> General: replay it
const swRow=(t,on)=>`<div class="srow"><span>${t}</span><span class="sw ${on?'on':''}"><b></b></span></div>`;
const settings=`<div style="display:flex;align-items:center;gap:14px;flex-shrink:0"><div class="frame" style="width:52px;height:52px">${I('settings',40)}</div><div><div style="font-size:26px;font-weight:800;line-height:1.1">Settings</div><div class="dim" style="font-size:12px;margin-top:2px">Tap a setting to see what it does.</div></div></div>
<div style="display:flex;gap:6px;border-bottom:2px solid #8a6a2c;flex-shrink:0">${['General','Pop-ups','Effects','Sound','Data'].map((t,i)=>`<span class="stab ${i==0?'sel':''}">${t}</span>`).join('')}</div>
<div class="bc" style="padding:5px;max-width:900px">${swRow('Full numbers',0)}${swRow('Confirm "Sell all"',1)}
 <div class="srow" data-hl="replay"><span>UI tour</span><span style="display:flex;align-items:center;gap:10px;color:#a8977e;font-size:14px">take it again${I('chevron_right',12)}</span></div></div>
<div class="kick" style="max-width:900px;margin-top:4px;letter-spacing:.5px;font-weight:400;color:#a8977e"><span class="dia" style="width:6px;height:6px"></span>Shared by every profile on this device<span class="dia" style="width:6px;height:6px"></span></div>`;
S.push(chrome('settings',settings+`<div style="position:absolute;left:920px;top:236px;z-index:6;white-space:nowrap"><span style="background:#c2483f;color:#fff;font-size:10px;font-weight:800;letter-spacing:1px;padding:2px 6px;border:1px solid #000">◀ NEW ROW</span></div>`));
NAMES.push('tour-5-settings-replay');

// cut spotlight holes in each step's dim layer around its data-hl elements
function spot(){
 document.querySelectorAll('.tour-dim,.tour-call,.tour-move').forEach(e=>e.closest('.screen').appendChild(e));
 document.querySelectorAll('.tour-dim[data-step]').forEach(d=>{
  const scr=d.closest('.screen'),r0=scr.getBoundingClientRect(),key=d.dataset.step;
  const holes=[...scr.querySelectorAll(`[data-hl="${key}"]`)];
  if(key=='click')holes.push(scr.querySelector('.action'),scr.querySelector('[data-hl="scene"]'));
  const pad=6;let rects='';let rings='';
  holes.forEach(h=>{const r=h.getBoundingClientRect(),x=r.left-r0.left-pad,y=r.top-r0.top-pad,w=r.width+2*pad,hh=r.height+2*pad;
   rects+=`<rect x="${x}" y="${y}" width="${w}" height="${hh}" fill="#000"/>`;
   rings+=`<div class="tour-ring" style="left:${x}px;top:${y}px;width:${w}px;height:${hh}px">${key=='click'?`<span class="tour-tap" style="${y<20?'top:auto;bottom:-11px':''}">CLICK</span>`:''}</div>`;});
  d.innerHTML=`<svg width="1440" height="900"><mask id="m${key}"><rect width="1440" height="900" fill="#fff"/>${rects}</mask><rect width="1440" height="900" fill="rgba(5,4,3,.74)" mask="url(#m${key})"/></svg>`;
  d.insertAdjacentHTML('afterend',rings);
 });
}
