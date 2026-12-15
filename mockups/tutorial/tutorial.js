// Tutorial mockup: the "First Day" starter quest and one-time tips.
const I=(n,w,st='')=>`<img src="${n}.png" style="width:${w}px;height:${w}px;${st}">`;
const ribbon=(t,w=220)=>`<div class="ribbon" style="width:${w}px"><img class="tl" src="tail_l.png"><img class="tr" src="tail_r.png"><button>${t}</button></div>`;
const ribS=(t,w=130)=>`<div class="rib-s" style="width:${w}px"><img class="tl" src="tail_l.png"><img class="tr" src="tail_r.png"><button>${t}</button></div>`;
const tag=(t,c='')=>`<span class="tag ${c}">${t}</span>`;
const sec=(t,n='')=>`<div class="sec">${t}${n?`<small>${n}</small>`:''}<i></i></div>`;
const kick=t=>`<div class="kick"><i></i>${t}<i></i></div>`;
const rule=`<div class="rule"><i></i><b></b><i></i></div>`;
const fold=(t,open)=>`<div class="fold"><img src="chevron_${open?'down':'right'}.png">${t}<i></i></div>`;
const WC='#79a85a';

// Trimmed sidebar: only what the player has met so far.
function chrome(body,act,extraSide='',revealed=['woodcutting']){
 const ent=(ic,n,c,s)=>`<div class="ent ${s?'sel':''}"><div class="tile">${I(ic,20)}</div><span>${n}</span><span class="chipx">${c}</span></div>`;
 const SK={woodcutting:['Woodcutting',WC],mining:['Mining','#b9824e'],smithing:['Smithing','#d0663c']};
 const sk=(id,lv,p,isNew)=>`<div class="ent sk ${id=='woodcutting'?'sel':''}"><div class="tile" style="border-color:${SK[id][1]}">${I(id,20)}</div><div class="col"><div class="ln"><span>${SK[id][0]}</span>${isNew?tag('NEW'):`<span style="display:flex;align-items:baseline;gap:3px"><span style="font-size:9px;letter-spacing:1px;color:#a8977e;font-weight:700">LV</span><b style="font-size:14px;color:#f3cd75">${lv}</b></span>`}</div><div class="xb"><i style="width:${p}%;background:${SK[id][1]}"></i></div></div></div>`;
 return `<div class="screen"><div class="top">
  <div class="brand"><img src="title_wordmark.png"></div>
  <div class="ib"><img src="food.png"></div><div class="ib"><img src="gear.png"></div><div class="ib"><img src="appearance.png"></div>
  <div class="action bc"><div class="well">${act?I(act[0],32):''}</div><div style="flex:1;min-width:0"><div class="nm">${act?act[1]:'<span class="dim">Nothing running</span>'}${act?'<span class="hint">click to work faster</span>':''}</div><div class="bar" style="margin-top:4px;height:6px"><i style="width:${act?act[2]:0}%;background:${WC}"></i></div></div>${act?'<span class="sbtn">Stop</span>':''}</div>
  <div class="ib"><img src="daily.png"></div><div class="ib"><img src="settings.png"></div>
  <div class="search" style="width:260px"><img src="wiki.png" style="width:18px;height:18px">Search the wiki…</div></div>
 <div class="mainrow"><div class="side" style="gap:1px;padding:10px 10px">
  <div style="display:flex;align-items:center;gap:6px;margin-bottom:4px"><div class="bc" style="flex:1;display:flex;align-items:center;gap:8px;padding:8px 8px"><div class="frame" style="width:40px;height:40px;border-width:1px">${I('player',36)}</div><div style="flex:1"><div style="font-weight:800;font-size:14px;color:#f3cd75">Wren</div><div class="dim" style="font-size:10px">Total level ${revealed.length>1?4:1}</div><div class="bar" style="height:4px;margin-top:3px"><i style="width:3%;background:#d9ad55"></i></div></div>${I('chevron_down',10)}</div><div class="chev" style="align-self:stretch;height:auto;width:22px">${I('chevron_left',12)}</div></div>
  ${fold('TOWN',1)}${ent('bank','Bank',revealed.length>1?'2':'0')}
  ${fold('GATHERING',1)}${sk('woodcutting',revealed.length>1?10:1,revealed.length>1?12:0)}${revealed.includes('mining')?sk('mining',1,0,1):''}
  <div class="dim" style="font-size:11px;font-style:italic;padding:8px 6px 0;display:flex;align-items:center;gap:6px">${I('lock',10)}More opens as you play</div>
  <div style="margin-top:auto;display:flex;flex-direction:column;gap:8px">${extraSide}</div>
 </div><div class="content">${body}</div></div></div>`;
}

// Woodcutting panel (first three trees).
const nodeCard=(ic,name,lv,t,xp,o={})=>`<div class="bc ${o.active?'':'dim'}" style="width:210px;padding:10px;display:flex;flex-direction:column;gap:8px;${o.locked?'opacity:.55':''}${o.active?';box-shadow:0 0 0 1px #d9ad55, 0 0 18px rgba(217,173,85,.35)':''}">
 ${o.quest?`<span style="position:absolute;top:-11px;left:50%;transform:translateX(-50%);z-index:2">${tag('◆ QUEST ◆')}</span>`:''}
 <div class="well" style="height:110px;background:url(node_soil.png) bottom/100% auto no-repeat,url(node_scene.png) center/cover;image-rendering:pixelated">
  ${I(o.locked?'lock':ic,o.locked?24:72)}
  <span style="position:absolute;top:4px;left:4px">${tag('LV '+lv,o.locked?'d':'')}</span></div>
 <div style="font-size:15px;font-weight:800;${o.locked?'color:#a8977e':''}">${name}</div>
 <div class="timer">${o.p?`<i style="width:${o.p}%"></i>`:''}<span>${I('icon_time',14)}${t}</span><span>${I('icon_xp',14)}+${xp} xp</span></div>
 ${o.locked?`<div class="btn" style="height:26px;font-size:11px;color:#a8977e">Needs Woodcutting ${lv}</div>`:o.active?`<span class="sbtn" style="height:26px">Stop</span>`:`<span class="sbtn pri" style="height:26px;font-size:11px">Chop</span>`}
</div>`;
const panel=(lv,xpPct,o={})=>`
 <div style="display:flex;align-items:center;gap:14px;flex-shrink:0"><div class="frame" style="width:52px;height:52px">${I('woodcutting',40)}</div>
  <div style="flex:1"><div style="display:flex;align-items:baseline;gap:10px"><span style="font-size:26px;font-weight:800">Woodcutting</span><span class="dim" style="font-size:13px">Level <b style="color:#f3cd75">${lv}</b></span></div>
  <div class="bar" style="margin-top:6px;height:10px;border-color:#8a6a2c;width:520px"><i style="width:${xpPct}%;background:${WC}"></i></div></div>
  <div style="display:flex;gap:10px">${o.hideIcons?'':`<div class="ib">${I('icon_about',24)}</div><div class="ib">${I('icon_proficiency',24)}</div>`}</div></div>
 <div class="bc" style="height:130px;padding:5px;flex-shrink:0"><div style="height:100%;background:url(node_scene.png) center/cover;image-rendering:pixelated;display:flex;align-items:flex-end;justify-content:center;gap:40px">${I('player',96)}${I('tree_normal',110)}</div></div>
 ${sec('TREES',o.questHint||'')}
 <div style="display:flex;gap:14px;padding-top:8px">
  ${nodeCard('tree_normal','Normal Tree',1,'2.0s',10,{quest:o.quest,active:o.active,p:o.p})}
  ${nodeCard('tree_oak','Oak Tree',15,'3.0s',25,{locked:1})}
  ${nodeCard('tree_willow','Willow Tree',30,'4.0s',45,{locked:1})}
 </div>`;

const S=[];
const dim='<div style="position:absolute;inset:0;background:rgba(5,4,3,.70);z-index:4"></div>';
const steps=(cur)=>`<div style="display:flex;align-items:center;gap:6px">${[1,2,3,4,5,6,7].map(i=>`<span class="dia" style="width:9px;height:9px;${i<cur?'':i==cur?'box-shadow:0 0 0 2px #1c1815,0 0 0 3px #d9ad55':'background:#3e342b'}"></span>`).join('<i style="width:10px;height:1px;background:#5a4b3c"></i>')}</div>`;
const line=(who,ic,text,you)=>`<div style="display:flex;gap:12px;align-items:flex-start;${you?'flex-direction:row-reverse;text-align:right':''}">
 <div class="well" style="width:52px;height:52px">${I(ic,44)}</div>
 <div class="box" style="flex:1;padding:8px 12px;${you?'':'border-color:#8a6a2c'}"><div style="font-size:10px;font-weight:800;letter-spacing:2px;color:#d9ad55;margin-bottom:3px">${who}</div><div style="font-size:14px;line-height:1.45">${text}</div></div></div>`;

// ---- 1: the Foreman greets a brand-new profile
S.push(chrome(panel(1,0,{hideIcons:1}),null)+'');
S[0]=S[0].replace(/<\/div>$/,`${dim}<div class="bc" style="position:absolute;z-index:5;left:50%;top:50%;transform:translate(-50%,-50%);width:660px;padding:18px 22px 20px;display:flex;flex-direction:column;gap:14px;box-shadow:0 10px 40px rgba(0,0,0,.7)">
 <div style="display:flex;align-items:center;gap:14px"><div class="frame" style="width:52px;height:52px">${I('npc_guard',44)}</div>
  <div style="flex:1"><div style="font-size:26px;font-weight:800;line-height:1.1">First Day</div><div class="dim" style="font-size:12px;margin-top:2px">Foreman Hale · Camp foreman</div></div>
  <div style="display:flex;flex-direction:column;align-items:flex-end;gap:6px;align-self:flex-start"><div class="chev" style="width:30px;height:30px">${I('icon_close',16)}</div></div></div>
 <div style="display:flex;align-items:center;justify-content:space-between">${kick('STEP 1 OF 7')}${steps(1)}</div>
 ${rule}
 ${line('FOREMAN HALE','npc_guard','New face, eh? Good. We\'re short of hands, and those trees won\'t fell themselves.')}
 ${line('YOU','player','Where do I start?',1)}
 ${line('FOREMAN HALE','npc_guard','Pick a tree and swing. Once you start, you <b style="color:#f3cd75">keep going on your own</b>, even while you\'re away. Bring me ten logs.')}
 ${sec('OBJECTIVE')}
 <div style="display:flex;gap:10px;margin-top:-4px">
  <div class="box" style="flex:1;display:flex;align-items:center;gap:10px;padding:8px 10px;border-color:#8a6a2c"><div class="well" style="width:36px;height:36px">${I('log_normal',30)}</div><div style="flex:1"><b style="font-size:14px">Chop 10 Normal Logs</b><div class="bar" style="height:6px;margin-top:5px"><i style="width:0%;background:${WC}"></i></div></div><b style="color:#a8977e">0 / 10</b></div>
  <div class="box" style="width:180px;padding:8px 10px;display:flex;flex-direction:column;gap:4px"><span class="lbl">REWARD</span><span style="display:flex;align-items:center;gap:6px;font-size:13px">${I('coins',16)}<b style="color:#f3cd75">50</b> coins</span><span style="font-size:13px" class="dim">+ Mining opens</span></div></div>
 <div style="display:flex;align-items:center;justify-content:space-between;margin-top:4px">
  <span class="btn" style="color:#a8977e;border-color:#3e342b;background:transparent">Skip tutorial</span>
  ${ribbon('LET\'S GO',220)}</div>
</div></div>`);

// ---- 2: working the step; tracker in the sidebar, quest tag on the node
const tracker=`<div class="bc" style="padding:10px 10px 10px;cursor:pointer">
 <div style="display:flex;align-items:center;gap:8px"><div class="well" style="width:30px;height:30px">${I('npc_guard',26)}</div><div style="flex:1"><div style="font-size:10px;font-weight:800;letter-spacing:2px;color:#d9ad55">FIRST DAY · 1/7</div><div style="font-size:12px;font-weight:700;margin-top:1px">Chop 10 Normal Logs</div></div></div>
 <div class="bar" style="height:6px;margin-top:8px"><i style="width:60%;background:${WC}"></i></div>
 <div style="display:flex;justify-content:space-between;font-size:11px;margin-top:4px"><span class="dim">Then talk to Hale</span><b style="color:#f3cd75">6 / 10</b></div></div>`;
const gains=`<div class="bc dim" style="padding:8px 10px"><div style="display:flex;align-items:center;justify-content:space-between"><span class="lbl" style="color:#d9ad55">GAINS</span><span style="display:flex;gap:6px">${I('chevron_down',10)}${I('lock',10)}</span></div><div style="display:flex;align-items:center;gap:6px;margin-top:5px;font-size:12px">${I('log_normal',18)}<span>Normal Log</span><b style="margin-left:auto;color:#79a85a">+6</b></div></div>`;
const toast=`<div class="bc" style="position:absolute;right:24px;top:18px;z-index:3;width:330px;padding:10px 12px;display:flex;gap:10px;align-items:center;box-shadow:0 6px 20px rgba(0,0,0,.6)"><div class="well" style="width:40px;height:40px">${I('npc_guard',34)}</div><div style="flex:1"><div style="font-size:10px;font-weight:800;letter-spacing:2px;color:#d9ad55">FOREMAN HALE</div><div style="font-size:13px;line-height:1.4">"That's it. Keep at it, I'll be by the fire."</div></div></div>`;
S.push(chrome(panel(1,40,{quest:1,active:1,p:55,questHint:'the ◆ QUEST tag marks what the tutorial wants'})+toast,['tree_normal','Woodcutting · Normal Tree',55],tracker+gains));

// ---- 3: a one-time tip the first time a system appears (here: first proficiency milestone)
S.push(chrome(panel(10,12,{active:1,p:30}),['tree_normal','Woodcutting · Normal Tree',30],gains,['woodcutting','mining']));
S[2]=S[2].replace(/<\/div>$/,`${dim}<div class="bc" style="position:absolute;z-index:5;left:50%;top:50%;transform:translate(-50%,-50%);width:520px;padding:18px 22px 20px;display:flex;flex-direction:column;gap:12px;box-shadow:0 10px 40px rgba(0,0,0,.7)">
 <div style="display:flex;align-items:center;gap:14px"><div class="frame" style="width:52px;height:52px">${I('icon_proficiency',36)}</div>
  <div style="flex:1"><div style="font-size:10px;font-weight:800;letter-spacing:3px;color:#d9ad55">◆ NEW TO YOU ◆</div><div style="font-size:24px;font-weight:800;line-height:1.15">Proficiency</div></div>
  <div class="chev" style="width:30px;height:30px;align-self:flex-start">${I('icon_close',16)}</div></div>
 ${rule}
 <div style="font-size:14px;line-height:1.55">Every node you work gets better on its own, up to <b style="color:#f3cd75">99</b>. The higher it is, the better your chance of <b style="color:#f3cd75">extra resources</b> from that node (up to +50% at 99).</div>
 <div class="box" style="display:flex;align-items:center;gap:10px;padding:8px 10px;border-color:#8a6a2c"><div class="well" style="width:40px;height:40px">${I('tree_normal',34)}</div>
  <div style="flex:1"><div style="display:flex;justify-content:space-between;font-size:13px"><b>Normal Tree</b><span><b style="color:#9fc0ea">10</b><span class="dim"> / 99</span></span></div>
  <div class="bar" style="height:6px;margin-top:5px"><i style="width:10%;background:#5a82be"></i></div>
  <div class="dim" style="font-size:11px;margin-top:4px">+5% extra logs chance · next milestone at 25</div></div></div>
 <div style="display:flex;align-items:center;justify-content:space-between;margin-top:2px">
  <span class="btn">${I('wiki',16,'margin-right:6px')}Read more</span>
  ${ribbon('GOT IT',180)}</div>
 <div class="dim" style="font-size:11px;text-align:center">Each tip shows once. Turn tips off in Settings → Pop-ups.</div>
</div></div>`);

// ---- 4: hand-in: the goals are met, the step waits for Hale (tracker gold, dialog = the hand-in)
const trackerDone=`<div class="bc" style="padding:10px;border-color:#f3cd75;background:#312922">
 <div style="display:flex;align-items:center;gap:8px"><div class="well" style="width:30px;height:30px">${I('npc_hale',26)}</div><div style="flex:1"><div style="font-size:10px;font-weight:800;letter-spacing:2px;color:#d9ad55">FIRST DAY · 1/7</div><div style="font-size:12px;font-weight:700;margin-top:1px">Chop 10 Normal Logs</div></div></div>
 <div class="bar" style="height:6px;margin-top:8px"><i style="width:100%;background:#d9ad55"></i></div>
 <div style="display:flex;justify-content:space-between;font-size:11px;margin-top:4px"><b style="color:#f3cd75">Done! Talk to Hale</b><b style="color:#f3cd75">10 / 10</b></div></div>`;
const gains10=gains.replace('+6','+10');
S.push(chrome(panel(1,90,{active:1,p:40}),['tree_normal','Woodcutting · Normal Tree',40],trackerDone+gains10));
S[3]=S[3].replace(/<\/div>$/,`${dim}<div class="bc" style="position:absolute;z-index:5;left:50%;top:50%;transform:translate(-50%,-50%);width:660px;padding:18px 22px 20px;display:flex;flex-direction:column;gap:14px;box-shadow:0 10px 40px rgba(0,0,0,.7)">
 <div style="display:flex;align-items:center;gap:14px"><div class="frame" style="width:52px;height:52px">${I('npc_hale',44)}</div>
  <div style="flex:1"><div style="font-size:26px;font-weight:800;line-height:1.1">First Day</div><div class="dim" style="font-size:12px;margin-top:2px">Foreman Hale · Camp foreman</div></div>
  <div class="chev" style="width:30px;height:30px;align-self:flex-start">${I('icon_close',16)}</div></div>
 <div style="display:flex;align-items:center;justify-content:space-between">${kick('STEP 1 OF 7')}${steps(1)}</div>
 ${rule}
 ${line('YOU','player','Ten logs, as asked.',1)}
 ${line('FOREMAN HALE','npc_hale','Let\'s see... straight and dry. They\'ll do.')}
 ${sec('OBJECTIVE')}
 <div style="display:flex;gap:10px;margin-top:-4px">
  <div class="box" style="flex:1;display:flex;align-items:center;gap:10px;padding:8px 10px;border-color:#79a85a"><div class="well" style="width:36px;height:36px">${I('log_normal',30)}</div><div style="flex:1"><b style="font-size:14px">Chop Normal Logs</b><div class="bar" style="height:6px;margin-top:5px"><i style="width:100%;background:${WC}"></i></div></div><b style="color:#79a85a">10 / 10</b></div>
  <div class="box" style="width:180px;padding:8px 10px;display:flex;flex-direction:column;gap:4px"><span class="lbl">REWARD</span><span style="display:flex;align-items:center;gap:6px;font-size:13px">${I('coins',16)}<b style="color:#f3cd75">50</b> coins</span><span style="font-size:13px" class="dim">+ Mining opens</span></div></div>
 <div style="display:flex;align-items:center;justify-content:space-between;margin-top:4px">
  <span class="btn" style="color:#a8977e;border-color:#3e342b;background:transparent;height:24px;font-size:11px">Skip tutorial</span>
  ${ribbon('HAND THEM OVER',240)}</div>
</div></div>`);
