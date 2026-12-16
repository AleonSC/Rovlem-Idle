// Combat panel layout mockup: the scene on top (gear opens from an icon at its bottom left), then one long bar with
// your HP, food and rotation, then one long bar with the attack style and stance (spell for Magic), then the route.
const PBL='#9fc0ea', RED='#c2483f';
const note=(t,st)=>`<div style="position:absolute;${st};z-index:6;pointer-events:none"><span style="background:${RED};color:#fff;font-size:10px;font-weight:800;letter-spacing:1px;padding:2px 6px;border:1px solid #000;white-space:nowrap">${t}</span></div>`;
const vsep=`<i style="width:1px;align-self:stretch;margin:6px 4px;background:#3e342b;flex-shrink:0"></i>`;
const lbl=t=>`<b style="font-size:10px;letter-spacing:2px;color:#d9ad55;white-space:nowrap">${t}</b>`;

const STY={
 melee:{n:'Melee',lv:34,prof:34,weapon:'steel_sword',ab:[['melee_heavy_strike','Heavy Strike',8,5],['melee_shield_bash','Shield Bash',15,13],['melee_rend','Rend',12,0]],slots:3,
  monster:['g_idle','Goblin',18,32,'Goblin Woods'],pop:['HEAVY STRIKE','48'],enemyTag:'STUNNED · SKIPS 1 ATTACK',youTag:null,hp:[37,40],dps:'+31%'},
 magic:{n:'Magic',lv:38,prof:52,weapon:'staff_maple',ab:[['ab_arcane_bolt','Arcane Bolt',8,0],['ab_ignite','Ignite',12,7],['ab_chain_lightning','Chain Lightning',20,14],['ab_frost_bind','Frost Bind',15,2]],slots:4,
  monster:['skeleton','Skeleton',31,45,'Old Barrow'],pop:['CHAIN LIGHTNING','21'],enemyTag:'BURNING',youTag:'WARD · 2 HITS',hp:[58,62],dps:'+38%'},
};

// ---- the scene: enemy plate top right, the gear button bottom left ----
const gearBtn=(s,open)=>`<div style="position:absolute;left:10px;bottom:10px;display:flex;align-items:center;gap:8px;z-index:2">
 <div class="frame" style="width:54px;height:54px;background:rgba(13,11,9,.9);${open?'border-color:#f3cd75;box-shadow:0 0 14px rgba(243,205,117,.6)':''}">${I(s.weapon,38)}<span class="tag" style="position:absolute;bottom:-9px;left:50%;transform:translateX(-50%);font-size:9px;padding:0 5px">GEAR</span></div>
 <div style="background:rgba(13,11,9,.8);border:1px solid #5a4b3c;padding:3px 8px;font-size:11px"><b style="color:#f3cd75">${s.n} · Loadout 1</b><div class="dim" style="font-size:10px">24 max hit · 2.4s · +31 def</div></div></div>`;
const scene=(s,fight,open)=>{const m=s.monster;return `<div class="bc" style="height:230px;padding:5px;flex-shrink:0"><div style="position:relative;height:100%;background:url(bg_area_town_outskirts.png) center/auto 100%;image-rendering:pixelated;display:flex;align-items:flex-end;justify-content:space-around;padding:0 240px 10px">
 <div class="bc" style="position:absolute;top:10px;right:10px;width:230px;padding:7px 10px;background:rgba(28,24,21,.92)"><div style="display:flex;justify-content:space-between;font-size:13px;font-weight:700"><span>${fight?m[1]:'No enemy'}</span><span style="font-size:11px">${fight?m[2]+' / '+m[3]:''}</span></div><div class="bar" style="margin-top:4px"><i style="width:${fight?m[2]/m[3]*100:0}%;background:#c2483f"></i></div><div class="bar" style="margin-top:3px;height:3px;border:0"><i style="width:${fight?45:0}%;background:#d9ad55"></i></div>${fight&&s.enemyTag?`<div style="margin-top:6px">${tag(s.enemyTag,'d')}</div>`:''}</div>
 ${fight?`<span style="position:absolute;top:12px;left:50%;transform:translateX(-50%)">${tag('×12')}</span>`:''}
 <img src="p_fight.png" style="width:170px;height:170px">${fight?`<img src="${m[0]}.png" style="width:${m[0]=='g_idle'?170:110}px;height:${m[0]=='g_idle'?170:110}px;${m[0]=='g_idle'?'transform:scaleX(-1)':''}">`:'<div style="width:170px"></div>'}
 ${fight?`<div style="position:absolute;right:290px;top:60px;display:flex;flex-direction:column;align-items:center;gap:2px"><span class="tag" style="font-size:10px">${s.pop[0]}</span><span style="font-size:24px;font-weight:800;color:#f3cd75;text-shadow:0 2px 0 #000,0 0 4px #000">${s.pop[1]}</span></div>`:''}
 ${gearBtn(s,open)}
 <span style="position:absolute;bottom:8px;left:50%;transform:translateX(-50%);font-size:11px;color:#efe3cc;text-shadow:0 1px 2px #000">${fight?'3 kills · click to attack sooner':'Pick a foe on the route below'}</span></div></div>`};

// ---- bar 1: your HP and food, then the rotation ----
const rIcon=(id,w,left,cd,nx)=>`<div class="frame" style="width:${w}px;height:${w}px;border-width:1px;${nx?'border-color:#f3cd75;box-shadow:0 0 10px rgba(243,205,117,.6)':left?'border-color:#8a6a2c':''}">${I(id,Math.round(w*.74),left?'filter:brightness(.45)':'')}${left?`<div style="position:absolute;left:0;right:0;bottom:0;height:${left/cd*100}%;background:rgba(0,0,0,.5)"></div><b style="position:absolute;font-size:12px;text-shadow:0 1px 0 #000,0 0 3px #000">${left}s</b>`:''}</div>`;
const SLOTLV=[1,1,20,50,90];
const vitals=(s,fight)=>{const [hp,max]=fight?s.hp:[s.hp[1],s.hp[1]];const nx=fight?s.ab.find(a=>!a[3]):null;
 return `<div class="bc dim" style="flex-shrink:0;height:74px;padding:0 14px;display:flex;align-items:center;gap:12px">
 <div style="width:360px;flex-shrink:0"><div style="display:flex;align-items:baseline;gap:8px">${lbl('YOU')}<b style="font-size:13px">${hp} / ${max} HP</b>${fight&&s.youTag?`<span class="tag" style="font-size:9px;padding:0 5px;border-color:#5a82be;color:${PBL}">${s.youTag}</span>`:''}<span class="dim" style="margin-left:auto;font-size:10px">${fight?'next attack 1.2s':''}</span></div>
  <div class="bar" style="height:12px;margin-top:4px;position:relative"><i style="width:${hp/max*100}%;background:#c2483f"></i><b style="position:absolute;left:50%;top:-3px;width:2px;height:16px;background:#f3cd75" title="eats here"></b></div>
  <div class="bar" style="height:4px;margin-top:3px;border:0"><i style="width:${fight?55:0}%;background:#d9ad55"></i></div></div>
 <div style="display:flex;align-items:center;gap:8px;flex-shrink:0"><div class="well" style="width:44px;height:44px">${I('bread',34)}<span style="position:absolute;right:2px;bottom:0;font-size:10px;font-weight:700">×56</span></div>
  <div><div style="display:flex;align-items:center;gap:6px"><b style="font-size:12px">Bread</b>${tag('+12','d')}</div><div class="dim" style="font-size:10px;margin-top:2px">Eats below 50% · ~40 fights</div></div><span class="sbtn">Change</span></div>
 ${vsep}
 <div style="flex:1;min-width:0;display:flex;align-items:center;gap:6px">${lbl('ROTATION')}<span style="width:4px"></span>
  ${SLOTLV.map((lv,i)=>{const a=s.ab[i];if(a)return rIcon(a[0],40,fight?a[3]:0,a[2],a===nx);
    return i<s.slots?`<div class="well" style="width:40px;height:40px;border-style:dashed"></div>`:`<div class="well" style="width:40px;height:40px;border-style:dashed;border-color:#3e342b;opacity:.6;flex-direction:column">${I('lock',12)}<span style="font-size:8px;color:${PBL}">P${lv}</span></div>`}).join('')}
  <div style="margin-left:6px;display:flex;flex-direction:column;gap:2px;font-size:11px;min-width:0"><b style="color:#f3cd75;white-space:nowrap">${nx?nx[1]+' next':'Ready'}</b><span class="dim" style="white-space:nowrap">${s.dps} DPS · Prof ${s.prof}</span></div>
  <span class="btn" style="margin-left:auto;height:26px;font-size:11px;padding:0 10px">Edit</span></div></div>`};

// ---- bar 2: attack style, then stance (Magic: spell), then the skill tree ----
const styleBtn=(ic,n,lv,sel)=>`<div style="display:flex;align-items:center;gap:7px;height:44px;padding:0 12px;border:1px solid ${sel?'#d9ad55':'#3e342b'};background:${sel?'#312922':'#1c1815'};${sel?'box-shadow:inset 0 -3px 0 #d9ad55':''}">${I(ic,24,sel?'':'opacity:.7')}<div><b style="font-size:12px;${sel?'color:#f3cd75':'color:#a8977e'}">${n}</b><div class="dim" style="font-size:10px">Lv ${lv}</div></div></div>`;
const optBtn=(ic,n,sub,sel,bad)=>`<div style="flex:1;min-width:0;display:flex;align-items:center;gap:8px;height:44px;padding:0 10px;border:1px solid ${sel?'#d9ad55':'#3e342b'};background:${sel?'#312922':'#26201b'}">${I(ic,24)}<div style="min-width:0"><b style="font-size:12px;${sel?'color:#f3cd75':''}">${n}</b><div style="font-size:10px;white-space:nowrap;${bad?'color:#e08078':'color:#a8977e'}">${sub}</div></div>${sel?'<span class="dia" style="width:6px;height:6px;margin-left:auto;flex-shrink:0"></span>':''}</div>`;
const styleBar=s=>`<div class="bc dim" style="flex-shrink:0;height:66px;padding:0 14px;display:flex;align-items:center;gap:8px">
 ${lbl('STYLE')}<span style="width:2px"></span>${styleBtn('melee','Melee',34,s.n=='Melee')}${styleBtn('ranged','Ranged',42,0)}${styleBtn('magic','Magic',38,s.n=='Magic')}
 ${vsep}${lbl(s.n=='Magic'?'SPELL':'STANCE')}<span style="width:2px"></span>
 ${s.n=='Magic'?optBtn('glyph_air','Air Bolt','×412 casts')+optBtn('glyph_water','Water Bolt','×180 casts',1)+optBtn('glyph_earth','Earth Bolt','Magic 40',0,1)
   :optBtn('speed','Faster','+20% speed · −20% dmg')+optBtn('maxhit','Stronger','+25% dmg · −25% speed',1)+optBtn('evasion','Cautious','+25% def · counters')}
 ${vsep}<span class="btn" style="position:relative;gap:6px;height:30px;font-size:11px;flex-shrink:0">${I(s.n.toLowerCase(),14)}Skill tree<span class="badge" style="background:#d9ad55;color:#1c1408">2</span></span></div>`;

// ---- the route and the area's monsters ----
const route=`<div>${sec('ROUTE FROM TOWN')}<div style="display:flex;align-items:center;gap:0;margin-top:-2px">${[['chicken','Town Outskirts','20/20'],['goblin','Goblin Woods','25/25',1],['skeleton','Old Barrow','12/25'],['lock','Troll Hills','0/25'],['lock','Wyvern Crags','0/25'],['lock','Deep Quarry','0/25'],['lock','Hollow Marsh','0/25']].map((x,i)=>`${i?'<i style="width:34px;height:2px;background:#8a6a2c;margin-bottom:28px"></i>':''}<div style="display:flex;flex-direction:column;align-items:center;gap:3px;width:104px"><div class="well" style="width:46px;height:46px;${x[3]?'border-color:#f3cd75;box-shadow:0 0 10px rgba(243,205,117,.4)':''}">${I(x[0],x[0]=='lock'?20:38)}</div><b style="font-size:11px">${x[1]}</b><span class="dim" style="font-size:10px">${x[2]}</span></div>`).join('')}</div></div>`;
const mCard=(ic,n,lv,hp,t,xp,fight)=>`<div class="bc dim" style="flex:1;padding:10px 12px;display:flex;flex-direction:column;gap:7px;${fight?'border-color:#f3cd75':''}"><div style="display:flex;gap:10px;align-items:center"><div class="well" style="width:46px;height:46px">${I(ic,38)}</div><div style="flex:1"><b style="font-size:14px">${n}</b><div style="display:flex;gap:4px;margin-top:3px">${tag('LV '+lv,'d')}${tag('EASY','d')}</div></div><span class="sbtn">+ Queue</span></div>
 <div class="dim" style="font-size:11px">${hp} HP · per kill ${t} · +${xp} xp</div><div style="display:flex;gap:8px;align-items:center">${lootBox('width:80px')}<span style="margin-left:auto">${fight?'<span class="sbtn dan" style="height:28px;padding:0 18px">Stop</span>':ribS('FIGHT',120)}</span></div></div>`;
const area=(fight,name)=>`<div style="display:flex;flex-direction:column;gap:8px"><div style="display:flex;align-items:baseline;gap:8px"><b style="font-size:15px">${name}</b><span class="dim" style="font-size:11px">Goblins and their shamans, an hour from town.</span></div>
 <div style="display:flex;gap:10px">${mCard('goblin','Goblin',12,32,'14.0s',38,fight=='Goblin')}${mCard('skeleton','Skeleton',18,45,'21.5s',52,fight=='Skeleton')}${mCard('troll','Troll',24,80,'38.0s',90,0)}</div></div>`;
const headC=`<div style="display:flex;flex-direction:column;align-items:center;gap:3px;flex-shrink:0;margin-top:-6px">${plank('◆ COMBAT ◆')}<span class="dim" style="font-size:11px">Combat 34 · Melee 34 · Ranged 42 · Magic 38 · Hitpoints 31</span></div>`;

const body=(s,fight,open)=>headC+scene(s,fight,open)+vitals(s,fight)+styleBar(s)+route+area(fight?s.monster[1]:null,fight?s.monster[4]:'Goblin Woods');

const M=STY.melee, G=STY.magic;
S.push(chrome('combat',`<div style="display:flex;flex-direction:column;gap:10px;height:100%">${body(M,1)}</div>`
 +note('GEAR ICON · OPENS THE LOADOUT WINDOW','left:340px;top:343px')+note('BAR 1 · YOU, FOOD, ROTATION','right:30px;top:366px')+note('BAR 2 · STYLE AND STANCE','right:30px;top:452px'),null,['goblin','Combat · Goblin','#c2483f',40]));
S.push(chrome('combat',`<div style="display:flex;flex-direction:column;gap:10px;height:100%">${body(G,1)}</div>`+note('MAGIC · SPELL IN PLACE OF STANCE','right:30px;top:452px'),null,['skeleton','Combat · Skeleton','#5a82be',40]));

// ---- the gear window, opened from the scene's icon ----
const ORDER=[['cape','head','amulet'],['weapon','body','shield'],['gloves','legs','ring'],['ammo','boots','pocket']];
const D={head:'steel_helmet',body:'steel_platebody',legs:'steel_platelegs',weapon:'steel_sword',shield:'steel_shield',amulet:'iron_amulet',ring:'gold_ring',gloves:'eelskin_gloves'};
const gslot=(it,sl)=>`<div style="display:flex;flex-direction:column;align-items:center;gap:3px"><div class="well" style="width:56px;height:56px;background:linear-gradient(#2b241e,#161310)">${it?I(it,44):I('slot_'+sl,32,'opacity:.22')}${['top:-1px;left:-1px;border-width:2px 0 0 2px','top:-1px;right:-1px;border-width:2px 2px 0 0','bottom:-1px;left:-1px;border-width:0 0 2px 2px','bottom:-1px;right:-1px;border-width:0 2px 2px 0'].map(c=>`<i style="position:absolute;${c};width:7px;height:7px;border-style:solid;border-color:#d9ad55"></i>`).join('')}</div><span style="font-size:9px;letter-spacing:1px;color:#a8977e;font-weight:700">${sl.toUpperCase()}</span></div>`;
const loTab=(w,n,sel,worn)=>`<div style="display:flex;align-items:center;gap:6px;height:32px;padding:0 14px;border:1px solid ${sel?'#d9ad55':'#3e342b'};background:${sel?'#312922':'#161310'};font-size:12px;font-weight:700;color:${sel?'#f3cd75':'#a8977e'}">${w?I(w,18):I('slot_weapon',18,'opacity:.3')}${n}${worn?'<span class="dia" style="width:6px;height:6px;margin-left:2px"></span>':''}</div>`;
const statBox=(l,v)=>`<div style="width:96px;padding:5px 0;background:linear-gradient(#2b241e,#211b16);border:1px solid #5a4b3c;text-align:center"><div class="lbl" style="font-size:9px">${l}</div><b style="font-size:15px;color:#f3cd75">${v}</b></div>`;
const gearWin=`<div style="position:absolute;inset:0;background:rgba(5,4,3,.7);z-index:4"></div>
<div class="bc" style="position:absolute;z-index:5;left:300px;top:150px;width:520px;padding:0 0 16px;display:flex;flex-direction:column;gap:10px;box-shadow:0 10px 40px rgba(0,0,0,.7)">
 <div style="display:flex;align-items:center;justify-content:center;position:relative;padding:12px 0 2px">${plank('◆ MELEE GEAR ◆')}<div class="ib" style="width:30px;height:30px;position:absolute;right:12px;top:14px">${I('icon_close',16)}</div></div>
 <div style="padding:0 20px;display:flex;flex-direction:column;gap:10px;align-items:center">
  <div class="dim" style="font-size:11px">3 loadouts per style · the style bar picks the style</div>
  <div style="display:flex;gap:6px">${loTab('steel_sword','Loadout 1',1,1)}${loTab('iron_sword','Loadout 2')}${loTab(null,'Loadout 3')}</div>
  <div style="font-size:11px;color:#a8977e">Wearing Loadout 1 · click a slot to pick gear from the bank</div>
  <div style="display:flex;gap:6px">${statBox('MAX HIT',24)}${statBox('SPEED','2.4s')}${statBox('ACCURACY','+24')}${statBox('DEFENCE','+31')}</div>
  <div style="display:grid;grid-template-columns:repeat(3,64px);gap:8px;justify-content:center;padding:10px 20px;background:#0d0b09;border:1px solid #3e342b">${ORDER.flat().map(sl=>gslot(D[sl],sl)).join('')}</div>
 </div></div>`;
S.push(chrome('combat',`<div style="display:flex;flex-direction:column;gap:10px;height:100%">${body(M,1,1)}</div>`+gearWin,null,['goblin','Combat · Goblin','#c2483f',40]));
S.push(chrome('combat',`<div style="display:flex;flex-direction:column;gap:10px;height:100%">${body(M,0)}</div>`,null,['g_idle','Idle: pick something to do','#5a4b3c',0]));
