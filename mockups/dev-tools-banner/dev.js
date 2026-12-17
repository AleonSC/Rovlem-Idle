/* Dev tools in the banner style: one popup over the game, three tabs. */
const GB='#f3cd75',OK='#79a85a';
const ACT=['woodcutting','Idle: pick something to do','#79a85a',0];
const scrim=`<div style="position:absolute;inset:0;background:rgba(0,0,0,.62);z-index:8"></div>`;
const close=`<div class="chev" style="width:30px;height:30px">${I('icon_close',16)}</div>`;
const chipB=(t,s,c='')=>`<span class="bchip ${s?'sel':''} ${c}">${s?'<i class="dia" style="width:5px;height:5px;margin-right:2px"></i>':''}${t}</span>`;
const ff=['1m','10m','1h','8h','1d'];
function win(tab,body,foot){
 const tabs=['Items','Skills','Shortcuts'].map((t,i)=>`<span class="tab ${i==tab?'sel':''}" style="height:32px">${I(['bank','woodcutting','hall'][i],18)}${t.toUpperCase()}</span>`).join('');
 return `${scrim}<div class="bc" style="position:absolute;left:240px;top:76px;width:960px;height:810px;z-index:9;display:flex;flex-direction:column;box-shadow:0 0 40px rgba(0,0,0,.85)">
 <div style="display:flex;align-items:center;gap:12px;padding:14px 16px 4px">
  <div class="frame" style="width:44px;height:44px">${I('settings',34)}</div>
  <span class="tag" style="border-color:var(--danger);color:#ffb3a8;background:var(--dbg)">DEV BUILD</span>
  <div class="rule" style="flex:1"><i></i><b></b></div>${plank('◆ DEV TOOLS ◆',1)}<div class="rule" style="flex:1"><b></b><i></i></div>
  <span class="tag d">F1</span>${close}</div>
 <div class="dim" style="text-align:center;font-size:12px;margin-bottom:10px">Testing only. Spawns, skips and level changes never count toward records or achievements.</div>
 <div style="display:flex;align-items:center;gap:10px;margin:0 18px;padding:8px 10px" class="box">
  <span class="lbl" style="color:var(--gold)">${I('icon_time',14,'vertical-align:-2px;margin-right:4px')}FAST FORWARD</span>
  ${ff.map(t=>`<span class="btn" style="height:26px;padding:0 12px;font-size:11px">+${t}</span>`).join('')}
  <span class="dim" style="font-size:11px">like offline time · 24h cap</span>
  <span style="margin-left:auto;display:flex;align-items:center;gap:8px;font-size:12px;font-weight:700">Infinite resources
   <span class="seg" style="width:96px"><span>OFF</span><span class="sel">ON</span></span></span>
 </div>
 <div style="display:flex;gap:6px;margin:12px 18px 0;border-bottom:1px solid var(--gd);padding-bottom:10px">${tabs}</div>
 <div style="flex:1;min-height:0;padding:12px 18px;display:flex;flex-direction:column;gap:10px">${body}</div>
 ${foot||''}
 </div>`;
}

/* 1: Items */
const items=[['log_normal','Logs','9,947'],['log_oak','Oak logs','207'],['log_willow','Willow logs','100'],['log_maple','Maple logs','100'],['log_yew','Yew logs','100'],['log_ironwood','Ironwood logs','100'],['log_elderwood','Elderwood logs','100'],['bird_nest','Bird nest','143'],
 ['wish_orb_1','Pocket Lint Orb','100'],['wish_orb_2','Mild Wish Orb','100'],['wish_orb_3','Overdue Orb','100'],['wish_orb_4','Bit Cursed Orb','100'],['wish_orb_5','Tax Refund Orb','101'],['wish_orb_6','Offline Gains Orb','100'],['wish_orb_7','Lemon Orb','100'],['bark_birch','Birch bark','100'],
 ['bark_basic','Basic bark','514'],['bark_inscription','Inscription bark','100'],['bark_silver','Silverbark','100'],['ore_copper','Copper ore','2,585'],['ore_tin','Tin ore','1,315'],['ore_iron','Iron ore','955'],['coal','Coal','100'],['clay','Clay','118'],
 ['sand','Sand','0'],['ore_silver','Silver ore','0'],['ore_gold','Gold ore','0'],['soul','Souls','0']];
const tile=(it,i)=>`<div class="dtile ${i==21?'hov':''} ${it[2]=='0'?'none':''}"><div class="well" style="width:56px;height:56px">${I(it[0],44)}<span class="cnt-tag">${it[2]}</span></div><div class="nm">${it[1]}</div></div>`;
const cats=['All','Logs','Bark','Ores','Bars','Orbs','Food','Gear','Pets'];
const itemsBody=`
 <div style="display:flex;align-items:center;gap:10px">
  <div class="search" style="width:240px;height:32px">${I('magnifier',16)}Search items…</div>
  <div class="seg" style="width:150px"><span class="sel">${I('icon_plus',12)}ADD</span><span>${I('icon_minus',12)}REMOVE</span></div>
  <span class="lbl">AMOUNT</span>
  <div style="display:flex;gap:4px">${['1','10','100','1K','10K','100K','1M'].map(a=>chipB(a,a=='100')).join('')}</div>
 </div>
 <div style="display:flex;gap:4px">${cats.map(c=>chipB(c,c=='All','soft')).join('')}<span class="dim" style="margin-left:auto;font-size:11px;align-self:center">588 items · click a tile to add <b style="color:${GB}">100</b></span></div>
 <div class="box" style="flex:1;min-height:0;overflow:hidden;padding:10px;display:grid;grid-template-columns:repeat(8,1fr);gap:8px 6px;align-content:start;background:var(--panel)">${items.map(tile).join('')}</div>
 <div class="note" style="left:540px;top:640px">Count is a tag on the well, the name sits under it: no more overlap</div>`;
const foot=`<div style="display:flex;align-items:center;gap:10px;padding:8px 18px;border-top:1px solid var(--border);font-size:11px" class="dim"><span class="lbl">DEBUG</span>sidebar carousel · list 391px · view 668px · offset 0 → 0 of 0 · wheel 0 · drags 0</div>`;
S.push(chrome('woodcutting',ACT,'',null).replace('<div class="content"></div>','<div class="content"></div>'+win(0,itemsBody)));

/* 2: Skills */
const skills=[['woodcutting','Woodcutting',45,'Journeyman'],['mining','Mining',42,'Apprentice'],['fishing','Fishing',38,''],['foraging','Foraging',30,''],['thieving','Thieving',21,''],['sailing','Sailing',12,''],['cartography','Cartography',9,'Surveyor'],['farming','Farming',18,''],
 ['cooking','Cooking',27,''],['smithing','Smithing',33,'Apprentice'],['crafting','Crafting',15,''],['fletching','Fletching',20,''],['herblore','Herblore',11,''],['inscription','Inscription',8,''],['melee','Melee',51,''],['ranged','Ranged',40,''],['magic','Magic',36,''],['hitpoints','Hitpoints',48,'']];
const srow=s=>`<div class="box" style="display:flex;align-items:center;gap:10px;padding:6px 8px">
 <div class="well" style="width:36px;height:36px">${I(s[0],28)}</div>
 <div style="flex:1;min-width:0"><b style="font-size:13px">${s[1]}</b><div class="dim" style="font-size:11px">${s[3]?'◆ '+s[3]:'no career'}</div></div>
 <div style="display:flex;align-items:center"><span class="stp">${I('icon_minus',10)}</span><span class="tag" style="height:24px;min-width:58px;justify-content:center">LV ${s[2]}</span><span class="stp">${I('icon_plus',10)}</span></div>
 <span class="sbtn">Max</span><span class="sbtn">Reset</span></div>`;
const skillsBody=`
 <div style="display:flex;align-items:center;gap:10px">${sec('EVERY SKILL','')}<span style="flex:1"></span>
  <div class="rib-s" style="width:150px;margin:0"><img class="tl" src="tail_l.png"><img class="tr" src="tail_r.png"><button>MAX ALL</button></div><span class="btn" style="height:28px">Reset all</span></div>
 <div style="display:grid;grid-template-columns:1fr 1fr;gap:6px;overflow:hidden">${skills.map(srow).join('')}</div>`;
S.push(chrome('woodcutting',ACT,'',null).replace('<div class="content"></div>','<div class="content"></div>'+win(1,skillsBody)));

/* 3: Shortcuts */
const sc=(ic,t,d,b,c='')=>`<div class="box" style="display:flex;align-items:center;gap:10px;padding:8px 10px"><div class="well" style="width:36px;height:36px">${I(ic,28)}</div><div style="flex:1"><b style="font-size:13px">${t}</b><div class="dim" style="font-size:11px">${d}</div></div><span class="sbtn ${c}" style="height:26px;padding:0 12px">${b}</span></div>`;
const grp=(t,sub,rows,dan)=>`<div class="bc ${dan?'':'dim'}" style="padding:12px 14px;display:flex;flex-direction:column;gap:6px;${dan?'border-color:var(--danger)':''}">${sec(t,sub)}${rows}</div>`;
const shortBody=`<div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;align-content:start">
 ${grp('◆ ECONOMY','resources',sc('coins','+1,000,000 coins','Straight into the bank.','Give','pri')+sc('bank','+100 of everything','Every item in the game.','Give')+sc('soul','+10,000 souls',"For the Reaper's Hall.",'Give'))}
 ${grp('◆ PROGRESS','unlocks',sc('cartography','Open all areas','Every map region and node.','Open')+sc('statistics','Master every skill','Level 120 and top rank in all.','Master')+sc('hall',"Open the Reaper's Hall",'Skips Beyond the Tear.','Open'))}
 ${grp('◆ TUTORIAL','guide steps',sc('questing','Restart tutorial','Back to the first step.','Restart')+sc('questing','Next step','Completes the current step.','Skip'))}
 ${grp('◆ DANGER','closes this window',sc('hitpoints','Instant death','The Reaper takes his piece.','Die','dan')+sc('melee','Instant Stature death','Needs Stature mode on.','Die','dan'),1)}
 <div class="bc dim" style="grid-column:1/3;padding:12px 14px">${sec('◆ DEBUG','live readouts')}<div class="box" style="padding:8px 10px;font-size:11px;font-family:monospace;color:var(--dim)">sidebar carousel · fits · list 391px · view 668px · offset 0 → 0 of 0 · wheel events 0 · drags 0</div></div>
 </div>`;
S.push(chrome('woodcutting',ACT,'',null).replace('<div class="content"></div>','<div class="content"></div>'+win(2,shortBody)));
