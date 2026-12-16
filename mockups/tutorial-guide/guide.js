// Guided tutorial: one gold ring at a time on what to click next (sidebar entry, node, button, tracker).
const MN='#b9824e';
const ptr=(text,arrow,style)=>`<div class="ptr ${arrow=='up'?'down':''}" style="${style}">${arrow=='left'?I('chevron_left',22,'').replace('<img','<img class="arr"'):''}${arrow=='up'?I('chevron_up',22,'').replace('<img','<img class="arr"'):''}<span class="lab">◆ ${text}</span></div>`;
const trackG=(obj,list,count,pct,done)=>`<div class="bc ${done?'guide':''}" style="padding:10px;${done?'border-color:#f3cd75;background:#312922':''}">
 <div style="display:flex;align-items:center;gap:8px"><div class="well" style="width:30px;height:30px">${I('npc_hale',26)}</div><div style="flex:1"><div style="font-size:10px;font-weight:800;letter-spacing:2px;color:#d9ad55">FIRST DAY · 2/8</div><div style="font-size:12px;font-weight:700;margin-top:1px">${obj}</div></div></div>
 <div class="step-list">${list.map(([c,t])=>`<div class="${c}"><i class="d"></i>${t}</div>`).join('')}</div>
 <div class="bar" style="height:6px;margin-top:8px"><i style="width:${pct}%;background:${done?'#d9ad55':MN}"></i></div>
 <div style="display:flex;justify-content:space-between;font-size:11px;margin-top:4px">${done?'<b style="color:#f3cd75">Done! Talk to Hale</b>':'<span class="dim">Then talk to Hale</span>'}<b style="color:#f3cd75">${count}</b></div></div>`;

const rockCard=(ic,name,o={})=>`<div class="bc ${o.guide?'guide':''}" style="width:210px;padding:10px;display:flex;flex-direction:column;gap:8px">
 ${o.quest?`<span style="position:absolute;top:-11px;left:50%;transform:translateX(-50%);z-index:4">${tag('◆ QUEST ◆')}</span>`:''}
 <div class="well" style="height:110px;background:url(node_soil.png) bottom/100% auto no-repeat,url(node_scene.png) center/cover;image-rendering:pixelated">${I(ic,72)}<span style="position:absolute;top:4px;left:4px">${tag('LV 1')}</span></div>
 <div style="font-size:15px;font-weight:800">${name}</div>
 <div class="timer">${o.p?`<i style="width:${o.p}%"></i>`:''}<span>${I('icon_time',14)}2.0s</span><span>${I('icon_xp',14)}+7 xp</span></div>
 ${o.active?`<span class="sbtn" style="height:26px">Stop</span>`:`<span class="sbtn pri" style="height:26px;font-size:11px">Mine</span>`}
</div>`;
const mining=(o)=>`
 <div style="display:flex;align-items:center;gap:14px;flex-shrink:0"><div class="frame" style="width:52px;height:52px">${I('mining',40)}</div>
  <div style="flex:1"><div style="display:flex;align-items:baseline;gap:10px"><span style="font-size:26px;font-weight:800">Mining</span><span class="dim" style="font-size:13px">Level <b style="color:#f3cd75">1</b></span></div>
  <div class="bar" style="margin-top:6px;height:10px;border-color:#8a6a2c;width:520px"><i style="width:${o.xp}%;background:${MN}"></i></div></div></div>
 <div class="bc" style="height:130px;padding:5px;flex-shrink:0"><div style="height:100%;background:url(node_scene.png) center/cover;image-rendering:pixelated;display:flex;align-items:flex-end;justify-content:center;gap:40px">${I('player',96)}${I(o.scene,100)}</div></div>
 ${sec('ROCKS')}
 <div style="display:flex;gap:14px;padding-top:8px;position:relative">
  ${rockCard('rock_copper','Copper Rock',o.copper)}${rockCard('rock_tin','Tin Rock',o.tin)}
  ${o.ptr||''}
 </div>`;

// Mark the sidebar's Mining entry and swap the selection.
const sideMining=(h,guide,sel)=>{
 const parts=h.split('<div class="ent sk ');
 for(let i=1;i<parts.length;i++){
  const isMin=parts[i].includes('<span>Mining</span>');
  parts[i]=parts[i].replace(/^(sel)?/,isMin?((sel?'sel':'')+(guide?' guide':'')):(sel?'':'$1'));
 }
 return parts.join('<div class="ent sk ');
};
const G=[];const noOld=h=>h.split(';box-shadow:0 0 0 1px #d9ad55, 0 0 18px rgba(217,173,85,.35)').join('');
// ---- 1: step 2 accepted; still on Woodcutting. The guide rings Mining in the sidebar.
let h=chrome(panel(5,40,{active:1,p:55}),['tree_normal','Woodcutting · Normal Tree',55],
 trackG('Mine 5 Copper and 5 Tin',[['now','Open Mining'],['todo','Mine Copper Ore 0/5'],['todo','Mine Tin Ore 0/5']],'0 / 10',0),['woodcutting','mining']);
h=sideMining(h,1,0);
h=h.replace(/<\/div>$/,ptr('OPEN MINING','left','left:236px;top:254px')+'</div>');
G.push(noOld(h));

// ---- 2: on Mining. The guide moves to the Copper Rock's Mine button.
h=chrome(mining({xp:0,scene:'rock_copper',copper:{quest:1,guide:1},tin:{quest:1},
 ptr:ptr('START HERE','up','left:50px;top:262px')}),['tree_normal','Woodcutting · Normal Tree',70],
 trackG('Mine 5 Copper and 5 Tin',[['ok','Open Mining'],['now','Mine Copper Ore 0/5'],['todo','Mine Tin Ore 0/5']],'0 / 10',0),['woodcutting','mining']);
G.push(sideMining(h,0,1));

// ---- 3: copper done: the guide jumps to Tin, and the running Copper card goes quiet.
h=chrome(mining({xp:35,scene:'rock_copper',copper:{active:1,p:40},tin:{quest:1,guide:1},
 ptr:ptr('NOW TIN','up','left:274px;top:262px')}),['rock_copper','Mining · Copper Rock',40],
 trackG('Mine 5 Copper and 5 Tin',[['ok','Open Mining'],['ok','Mine Copper Ore 5/5'],['now','Mine Tin Ore 0/5']],'5 / 10',50),['woodcutting','mining']);
G.push(sideMining(h,0,1));

// ---- 4: all goals met: the guide rings the tracker (hand in to Hale).
h=chrome(mining({xp:70,scene:'rock_tin',copper:{},tin:{active:1,p:60}}),['rock_tin','Mining · Tin Rock',60],
 trackG('Mine 5 Copper and 5 Tin',[['ok','Open Mining'],['ok','Mine Copper Ore 5/5'],['ok','Mine Tin Ore 5/5']],'10 / 10',100,1),['woodcutting','mining']);
h=sideMining(h,0,1).replace(/<\/div>$/,ptr('TALK TO HALE','left','left:236px;top:806px')+'</div>');
G.push(noOld(h));
