// The Reaper's Hall: a souls store, opened by Beyond the Tear. Souls: 1 per kill x the monster's armour tier.
const G='#d9ad55',GB='#f3cd75',OK='#79a85a',SOULC='#7ff0e0',RED='#ff7a6e';
window.HALL='1,284';
window.GAINS=[['soul','+286','Souls'],['rift_ring','+0','Riftwalker\'s Ring']].slice(0,1);
const ACT=['rift_stalker','Combat · Rift Stalker','#c2483f',48];
const sv=(v,big)=>`<span style="display:inline-flex;align-items:center;gap:4px;font-weight:800;color:${SOULC};font-size:${big?18:13}px">${I('soul',big?22:16)}${v}</span>`;
const soulBox=v=>`<div class="bc" style="display:flex;align-items:center;gap:8px;padding:8px 14px">${sv(v,1)}<span class="dim" style="font-size:11px">souls</span></div>`;
const hd=head('reaper',"The Reaper's Hall",'Past the tear in the sky. He trades in souls, not coins.',soulBox('1,284'));

/* left: the Reaper himself, how souls come in, and selling them */
const keeper=`<div class="bc" style="width:270px;flex-shrink:0;padding:16px;display:flex;flex-direction:column;gap:12px">
 <div style="display:flex;justify-content:center"><div class="frame" style="width:150px;height:150px;background:#0d0b09;box-shadow:inset 0 0 30px rgba(122,74,216,.45)">${I('reaper',136)}</div></div>
 <div style="display:flex;justify-content:center;margin-top:-4px">${plank('THE REAPER')}</div>
 <div style="font-size:13px;font-style:italic;text-align:center;line-height:1.45">"Souls, please. Coins are for the living."</div>
 ${rule}
 ${sec('SOULS','where they come from')}
 <div style="font-size:12px;line-height:1.55">Every kill sends one soul per <b>armour tier</b> of the monster.<br>
  <span class="dim">Goblin</span> 1 · <span class="dim">Wraith</span> 5 · <span class="dim">Rift Stalker</span> <b style="color:${SOULC}">7</b></div>
 <div class="box" style="display:flex;justify-content:space-between;align-items:center;padding:8px 10px;font-size:12px"><span class="dim">Last hour of fighting</span>${sv('+286')}</div>
 <div style="margin-top:auto">${sec('TRADE BACK')}
  <div style="display:flex;align-items:center;gap:10px"><div style="flex:1;font-size:12px">${sv('1')} <span class="dim">=</span> <b style="color:${GB}">40</b> <span class="dim">coins</span><div class="dim" style="font-size:11px">a poor rate: he'd rather keep them</div></div><span class="sbtn" style="height:28px;padding:0 12px">Sell souls</span></div></div>
</div>`;

const btnBuy=(t,ok,w=104)=>ok?ribS(t,w):`<span class="sbtn" style="height:26px;width:${w-12}px;color:#a8977e">${t}</span>`;
const price=(v,ok)=>`<span style="display:inline-flex;align-items:center;gap:3px;font-size:12px;font-weight:800;color:${ok?SOULC:RED}">${I('soul',14)}${v}</span>`;
/* one offer row: art well, name, effect, state, price + action */
const row=(ic,n,eff,o={})=>`<div style="display:flex;align-items:center;gap:10px;padding:8px 0;border-top:1px solid #3e342b">
 <div class="well" style="width:44px;height:44px">${I(ic,36)}</div>
 <div style="flex:1;min-width:0"><div style="display:flex;align-items:center;gap:6px"><b style="font-size:13px">${n}</b>${o.tag||''}</div><div class="dim" style="font-size:11px;line-height:1.35">${eff}</div>${o.extra||''}</div>
 <div style="display:flex;flex-direction:column;align-items:flex-end;gap:5px;flex-shrink:0">${o.p?price(o.p,o.ok!==false):''}${o.btn||btnBuy(o.b||'Buy',o.ok!==false)}</div></div>`;
const colHead=(t,n)=>`<div style="flex-shrink:0;height:44px;padding:0 12px;display:flex;align-items:center;gap:8px;border-bottom:1px solid #8a6a2c;background:#26201b"><span class="dia" style="width:6px;height:6px"></span><span style="font-size:13px;font-weight:800;letter-spacing:2px;color:${G}">${t}</span></div><div class="dim" style="flex-shrink:0;height:30px;display:flex;align-items:center;padding:0 12px;font-size:11px">${n}</div>`;
const col=(t,n,rows,st='')=>`<div class="bc" style="flex:1;min-width:0;display:flex;flex-direction:column;${st}">${colHead(t,n)}<div style="padding:0 12px 10px">${rows}</div></div>`;
const prog=(have,need)=>`<div style="display:flex;align-items:center;gap:6px;margin-top:4px"><div class="bar" style="flex:1;height:6px"><i style="width:${Math.min(100,have/need*100)}%;background:${SOULC}"></i></div><span class="dim" style="font-size:10px">${Math.round(have/need*100)}%</span></div>`;

const boons=col('BOONS','used up as you fight',
 row('mark','Mark for Death','Pick a monster: its rare drops are twice as likely for your next 100 kills of it.',{p:'500',b:'Mark…',
   extra:`<div style="font-size:11px;margin-top:3px;color:${GB}">Marked: Rift Stalker · 64 kills left</div>`})+
 row('hunger',"Reaper's Hunger",'+10% combat XP for 1 hour of fighting.',{p:'300'})+
 row('hourglass','Borrowed Time','Live through one killing blow on 1 HP. Hold up to 3.',{p:'250',tag:tag('1 / 3','d')}));

const protect=col('PROTECTION','for when you come back to him',
 row('ward','Soul Ward','Your next death, he takes nothing. Hold one at a time.',{btn:`<span class="tag d" style="height:26px">HELD</span>`})+
 row('astralite_platebody','Buy back: Astralite Platebody','Taken at your last death, 2h ago. (Or 25% of its value in coins, as now.)',{p:'420',b:'Buy back'})+
 `<div class="dim" style="font-size:11px;padding:8px 0 0;border-top:1px solid #3e342b;line-height:1.45">Nothing else taken. Wearing nothing still means −50% combat XP for 10 minutes: souls can't buy that off.</div>`);

const relics=col('RELICS','one of each, for good',
 row('scythe',"Reaper's Scythe",'Two-handed Melee weapon, worn at 95. Hits harder than astralite.',{p:'20,000',ok:false,b:'Buy',extra:prog(1284,20000)})+
 row('hood','Gravecloth Hood','Cosmetic hood: your face in shadow, two pale eyes.',{p:'6,000',ok:false,extra:prog(1284,6000)})+
 row('frame_grave','Hall portrait frame','Cosmetic frame for your profile portrait.',{btn:`<span class="tag d" style="height:26px">OWNED</span>`})+
 row('pet_shade','Lantern Shade','Pet: +3% combat XP in every style.',{p:'30,000',ok:false,extra:prog(1284,30000)}));

const hall=`${hd}<div style="display:flex;gap:14px;flex:1;min-height:0">${keeper}<div style="flex:1;display:flex;gap:12px;min-width:0"><div style="flex:1;display:flex;flex-direction:column;gap:12px;min-width:0">${boons}${protect}</div>${relics}</div></div>`;
S.push(chrome('hall',ACT,hall,''));

/* 2: Mark for Death, the picker popup */
const mon=(ic,n,tier,rare,rc,base,o={})=>`<div class="${o.sel?'bc':'box'}" style="display:flex;align-items:center;gap:12px;padding:8px 12px;${o.sel?'background:#312922;box-shadow:0 0 12px rgba(243,205,117,.2)':''}${o.dim?';opacity:.5':''}">
 <div class="well" style="width:48px;height:48px">${I(ic,42)}</div>
 <div style="flex:1"><b style="font-size:14px;${o.sel?'color:'+GB:''}">${n}</b><div class="dim" style="font-size:11px">Tier ${tier} · ${o.kills||'0'} kills</div></div>
 <div style="display:flex;align-items:center;gap:8px;width:250px"><div class="well" style="width:34px;height:34px">${I(rc,28)}</div><div style="font-size:12px"><b>${rare}</b><div style="font-size:11px"><span class="dim" style="text-decoration:line-through">${base}</span> <span style="color:${OK};font-weight:700">to ${o.x2}</span></div></div></div></div>`;
const pop=`<div style="position:absolute;inset:0;background:rgba(0,0,0,.6);z-index:8"></div>
<div class="bc" style="position:absolute;left:330px;top:110px;width:700px;z-index:9;padding:0 0 16px;box-shadow:0 0 40px rgba(0,0,0,.8)">
 <div style="display:flex;align-items:center;justify-content:center;position:relative;padding:14px 16px 10px">${plank('◆ MARK FOR DEATH ◆')}<div class="chev" style="position:absolute;right:14px;top:16px;width:30px;height:30px">${I('icon_close',16)}</div></div>
 <div style="padding:0 18px;display:flex;flex-direction:column;gap:8px">
  <div class="dim" style="font-size:12px;text-align:center">Pick one monster. For your next <b style="color:${GB}">100 kills</b> of it, its rare drops are twice as likely. One mark at a time.</div>
  ${sec('MONSTERS YOU HAVE FOUGHT','its rarest drop')}
  ${mon('astral_titan','Astral Titan',7,"Titan's Heart",'titan_heart','0.4%',{sel:1,x2:'0.8%',kills:'1,912'})}
  ${mon('rift_stalker','Rift Stalker',7,"Riftwalker's Ring",'rift_ring','0.5%',{x2:'1.0%',kills:'2,406'})}
  ${mon('elder_drake','Elder Drake',6,'Drakefang','drakefang','0.5%',{x2:'1.0%',kills:'3,120'})}
  ${mon('frost_giant','Frost Giant',5,'Frostplate Body','frostplate','0.6%',{x2:'1.2%',kills:'1,544'})}
  ${mon('wraith','Wraith',5,'Wraith Blade','wraith_blade','0.7%',{x2:'1.4%',kills:'980'})}
  <div style="display:flex;align-items:center;gap:12px;margin-top:6px"><div class="dim" style="font-size:11px;flex:1">Replaces your mark on the Rift Stalker (64 kills left).</div>${price('500',1)}${ribbon('MARK',180)}</div>
 </div></div>`;
S.push(chrome('hall',ACT,hall+pop,''));
