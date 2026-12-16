// Combat skill page (Melee / Ranged / Magic) layout rework. Two options:
//  A: two windows side by side, same height (Abilities wider, Skill tree narrower), ability cards with big icons.
//  B: one full-width window with Abilities / Skill tree tabs; ability cards are tall tiles with the biggest icons.
const PB='rgba(90,130,190,.75)', PBL='#9fc0ea', RED='#c2483f';
const SLOTLV=[1,1,20,50,90];
combatSk[0][2]=30; combatSk[1][2]=42; combatSk[2][2]=38;
// [id, name, icon, proficiency, cooldown s, what it does, rotation place (0 = off), ammo use, kind]
const STY={
 melee:{name:'Melee',col:'#c2483f',lv:30,prof:27,earned:10,spent:0,weapon:'iron_sword',plain:'Plain attack',
  ab:[['heavy','Heavy Strike','melee_heavy_strike',5,8,'Hits for <b>200%</b> of your max hit',1,'','STRIKE'],
      ['bash','Shield Bash','melee_shield_bash',15,15,'Stuns: the enemy <b>skips its next attack</b>',2,'','STUN'],
      ['rend','Rend','melee_rend',25,12,'Bleeds for <b>40%</b> of your max hit over 6s',0,'','BLEED'],
      ['whirl','Whirlwind','melee_whirlwind',30,20,'<b>3 quick hits</b> at 70% each',0,'','FLURRY'],
      ['riposte','Riposte','melee_riposte',45,10,'After you evade, <b>strikes back at 150%</b>',0,'','COUNTER'],
      ['exec','Execute','melee_execute',60,18,'<b>300%</b> max hit on an enemy under 25% HP',0,'','FINISHER'],
      ['cry','Battle Cry','melee_battle_cry',80,40,'<b>+20% damage and accuracy</b> for 10s',0,'','BUFF']],
  tree:[['maxhit','Might','+4% max hit per rank',0],['evasion','Iron Skin','+6% evasion per rank',0],['xp','Veteran','+2% XP per rank',0],
        ['accuracy','Weapon Proficiency','+5% accuracy per rank',0],['lifesteal','Bloodthirst','Heal 2% of damage dealt per rank',0],['loot','Plunder','3% chance of double loot per rank',0],
        ['speed','Frenzy','−2% attack time per rank',0],['regen','Second Wind','+25% HP regen per rank',0],['crit','Brutality','2% crit chance (150% hit) per rank',0]]},
 magic:{name:'Magic',col:'#5a82be',lv:38,prof:52,earned:12,spent:12,weapon:'staff_maple',plain:'Plain cast',ammo:'glyph_fire',
  ab:[['bolt','Arcane Bolt','ab_arcane_bolt',5,8,'Casts your spell at <b>200%</b>',1,'2 casts','STRIKE'],
      ['frost','Frost Bind','ab_frost_bind',15,15,'Freezes it: the enemy <b>skips its next attack</b>',4,'1 cast','STUN'],
      ['ignite','Ignite','ab_ignite',25,12,'Burns for <b>50%</b> of your max hit over 6s',2,'1 cast','BURN'],
      ['chain','Chain Lightning','ab_chain_lightning',30,20,'<b>3 bolts</b> at 70% each',3,'3 casts','FLURRY'],
      ['ward','Ward','ab_ward',45,30,'A ward <b>absorbs the next 2 hits</b> on you',0,'1 cast','SHIELD'],
      ['siphon','Soul Siphon','ab_soul_siphon',60,18,'Hits for 150% and <b>heals you half</b> the damage',0,'1 cast','DRAIN'],
      ['meteor','Meteor','ab_meteor',80,45,'Hits for <b>400%</b> of your max hit',0,'4 casts','STRIKE']],
  tree:[['maxhit','Arcane Power','+5% max hit per rank',5],['evasion','Mana Shield','+5% evasion per rank',3],['xp','Scholar','+2% XP per rank',0],
        ['accuracy','Focus','+5% accuracy per rank',3],['lifesteal','Drain Life','Heal 2% of damage dealt per rank',1],['loot','Transmute','3% chance of double loot per rank',0],
        ['speed','Quicken','−2% attack time per rank',0],['regen','Meditation','+20% HP regen per rank',0],['crit','Overload','2% crit chance per rank',0]]},
};
const slotsOf=p=>SLOTLV.filter(l=>p>=l).length;
const ptag=(t,locked)=>`<span class="tag" style="border-color:${locked?'#3e342b':'#5a82be'};color:${locked?'#6f6352':PBL};font-size:10px;padding:0 6px;background:#0d0b09">${t}</span>`;
const seg=(on,dis)=>`<span style="display:inline-flex;border:1px solid #5a4b3c;background:#0d0b09;${dis?'opacity:.45':''}">${['On','Off'].map((t,i)=>{const s=(i==0)==!!on;return `<span style="width:40px;height:24px;display:flex;align-items:center;justify-content:center;font-size:11px;font-weight:700;${s?`background:#312922;outline:1px solid #d9ad55;outline-offset:-1px;color:#f3cd75`:'color:#a8977e'}">${t}</span>`}).join('')}</span>`;
const note=(t,st)=>`<div style="position:absolute;${st};z-index:6;pointer-events:none"><span style="background:${RED};color:#fff;font-size:10px;font-weight:800;letter-spacing:1px;padding:2px 6px;border:1px solid #000;white-space:nowrap">${t}</span></div>`;
const phead=(t,sub)=>`<div style="display:flex;justify-content:center;align-items:center;gap:10px;flex-shrink:0">${plank('◆ '+t+' ◆')}</div>${sub?`<div class="dim" style="text-align:center;font-size:11px;margin-top:-2px;flex-shrink:0">${sub}</div>`:''}`;
const chipI=(ic,t,col='#efe3cc')=>`<span style="display:inline-flex;align-items:center;gap:5px;height:22px;padding:0 8px;background:#0d0b09;border:1px solid #3e342b;font-size:11px;font-weight:700;color:${col};white-space:nowrap">${I(ic,12)}${t}</span>`;
const _st=`<style>.ib.sm{width:32px;height:32px}.content{gap:12px}.desc b{color:#f3cd75}.kind{font-size:9px;font-weight:800;letter-spacing:1.5px;color:#a8977e}</style>`;

function headBlock(id){const s=STY[id],nx=s.ab.find(a=>a[3]>s.prof);
 return `<div style="display:flex;gap:16px;align-items:center;flex-shrink:0">
  <div class="frame" style="width:84px;height:84px;border-color:${s.col};margin:10px 0">${I(id,64)}<span class="ft">${tag('LV '+s.lv)}</span><span style="position:absolute;bottom:-12px;left:50%;transform:translateX(-50%)"><span class="tag" style="font-size:11px;padding:1px 10px;letter-spacing:2px">${s.name.toUpperCase()}</span></span></div>
  <div style="flex:1;display:flex;flex-direction:column;gap:4px">
   <div style="display:flex;gap:12px;font-size:12px;align-items:center">${I('icon_xp',12)}<b style="color:#f3cd75">13,662 / 14,833 XP</b><span class="dim">· 1,170 to LV ${s.lv+1} · next level in 7m 11s · 9,777 xp/h</span></div>
   <div class="bar" style="height:9px;border-color:#8a6a2c"><i style="width:44%;background:${s.col}"></i></div>
   <div class="bar" style="height:9px;border-color:#3e5a80;margin-top:2px"><i style="width:${id=='melee'?90:38}%;background:${PB}"></i></div>
   <div style="display:flex;gap:12px;font-size:12px;align-items:center">${I('icon_proficiency',12)}<b style="color:${PBL}">${s.name} proficiency ${s.prof}</b><span class="dim">· from landing ${id} hits · next ability at ${nx[3]}: ${nx[1]}</span></div>
  </div>
  <div style="display:flex;gap:6px;align-self:flex-start;margin-top:14px"><div class="ib sm">${I('icon_about',20)}</div><div class="ib sm">${I('icon_proficiency',22)}</div></div></div>`;}

// ---- rotation strip (shared) ----
function rotation(id,big){const s=STY[id],AB=s.ab,SL=slotsOf(s.prof),used=AB.filter(a=>a[6]).length,w=big?64:54;
 const slot=n=>{const a=AB.find(x=>x[6]==n),lv=SLOTLV[n-1],open=s.prof>=lv;
  if(a)return `<div style="display:flex;flex-direction:column;align-items:center;gap:5px;width:${w+22}px"><div class="frame" style="width:${w}px;height:${w}px">${I(a[2],w-12)}<span class="ft">${tag(n)}</span></div><b style="font-size:11px;text-align:center;white-space:nowrap">${a[1]}</b></div>`;
  if(DRAG&&open&&n==3)return `<div style="display:flex;flex-direction:column;align-items:center;gap:5px;width:${w+22}px;position:relative"><div class="well" style="width:${w}px;height:${w}px;border:2px solid #f3cd75;background:#2b241e;box-shadow:0 0 18px 4px rgba(243,205,117,.55)"><span style="position:absolute;top:-10px;left:50%;transform:translateX(-50%)">${tag(n)}</span></div><b style="font-size:11px;color:#f3cd75;white-space:nowrap;margin-top:8px">Drop here</b><div style="position:absolute;left:20px;top:10px;transform:rotate(-6deg);z-index:9;filter:drop-shadow(0 6px 8px rgba(0,0,0,.8))"><div class="frame" style="width:${w}px;height:${w}px;opacity:.92">${I('melee_rend',w-12)}</div></div></div>`;
  return `<div style="display:flex;flex-direction:column;align-items:center;gap:5px;width:${w+22}px;opacity:.6"><div class="well" style="width:${w}px;height:${w}px;border-style:dashed;${open?'':'border-color:#3e342b'}">${open?'':I('lock',18)}<span style="position:absolute;top:-9px;left:50%;transform:translateX(-50%)">${open?tag(n,'d'):ptag('P '+lv,1)}</span></div><span class="dim" style="font-size:10px;white-space:nowrap">${open?'Empty':'Opens at '+lv}</span></div>`};
 const arrow=`<div style="margin-top:${w/2-6}px">${I('chevron_right',12)}</div>`;
 return `<div class="box" style="background:#161310;padding:10px 12px 8px;border-color:#5a4b3c;flex-shrink:0">
  <div style="display:flex;align-items:center;gap:8px;margin-bottom:12px"><b style="font-size:11px;letter-spacing:2px;color:#d9ad55">ROTATION</b><span class="dim" style="font-size:11px">drag an ability onto a slot · drag it off to remove · left fires first</span><span style="margin-left:auto;font-size:11px;font-weight:700;color:#f3cd75">${used} / ${SL} slots used</span></div>
  <div style="display:flex;align-items:flex-start;gap:4px;justify-content:center">${[1,2,3,4,5].map(slot).join(arrow)}${arrow}<div style="display:flex;flex-direction:column;align-items:center;gap:5px;width:${w+16}px"><div class="well" style="width:${w-10}px;height:${w-10}px;margin-top:5px">${I(s.weapon,w-22)}</div><span class="dim" style="font-size:10px;white-space:nowrap">${s.plain}</span></div></div></div>`;}

// state of one ability: on (in rotation), owned (unlocked, off), next (the next unlock), locked
function abState(s,a){const used=s.ab.filter(x=>x[6]).length,nx=s.ab.find(x=>x[3]>s.prof);
 return {on:!!a[6],got:s.prof>=a[3],next:a===nx,full:!a[6]&&used>=slotsOf(s.prof)};}
const progress=(s,a)=>`<div style="flex:1;display:flex;flex-direction:column;gap:3px"><div style="display:flex;justify-content:space-between;font-size:10px;font-weight:700"><span style="color:${PBL}">Proficiency ${s.prof} / ${a[3]}</span><span style="color:${PBL}">${a[3]-s.prof} to go</span></div><div class="bar" style="height:5px;border-color:#3e5a80"><i style="width:${s.prof/a[3]*100}%;background:${PB}"></i></div></div>`;

// ---- Option A: ability card (icon left, text right) ----
function cardA(id,a){const s=STY[id],st=abState(s,a);
 const bord=st.on?'#d9ad55':st.next?'#5a82be':st.got?'#8a6a2c':'#3e342b', bg=st.on?'linear-gradient(#2b241e,#211b16)':st.got?'#1f1a15':'#161310';
 const foot=st.got?`${chipI('icon_time',a[4]+'s')}${a[7]?chipI(s.ammo,a[7]):''}<span style="margin-left:auto">${seg(st.on,st.full)}</span>`
  :st.next?progress(s,a):`<span style="display:flex;align-items:center;gap:6px;font-size:11px;color:#6f6352;font-weight:700">${I('lock',11)}Unlocks at proficiency ${a[3]}</span><span style="margin-left:auto">${chipI('icon_time',a[4]+'s','#6f6352')}</span>`;
 return `<div style="position:relative;display:flex;gap:12px;padding:10px 12px;background:${bg};border:1px solid ${bord};${st.on?'box-shadow:inset 0 0 0 1px #3e342b':''}">
  <div class="frame" style="width:72px;height:72px;align-self:center;border-color:${st.on?'#d9ad55':st.got?'#8a6a2c':'#3e342b'}">${I(a[2],60,st.got?'':'filter:grayscale(1) brightness(.55)')}${st.on?`<span class="ft">${tag('#'+a[6])}</span>`:''}${!st.got&&!st.next?`<span style="position:absolute">${I('lock',22)}</span>`:''}<span style="position:absolute;bottom:-9px;left:50%;transform:translateX(-50%)">${ptag('P '+a[3],!st.got)}</span></div>
  <div style="flex:1;min-width:0;display:flex;flex-direction:column;gap:4px">
   <div style="display:flex;align-items:baseline;gap:8px"><b style="font-size:15px;${st.got||st.next?'':'color:#a8977e'}">${a[1]}</b><span class="kind">${a[8]}</span></div>
   <div class="desc" style="font-size:13px;line-height:1.35;color:${st.got?'#efe3cc':'#a8977e'};flex:1">${a[5]}</div>
   <div style="display:flex;align-items:center;gap:6px">${foot}</div></div></div>`;}

// ---- Option A: skill tree node, fills its grid cell ----
function nodeA(s,t,i,big,ex=''){const r=t[3],open=i<3||s.tree[i-3][3]>=3,pts=s.earned-s.spent;
 return `<div class="${r?'bc':'bc dim'}" style="${ex}padding:${big?'12px':'9px 10px'};display:flex;flex-direction:column;gap:5px;${open?'':'opacity:.55'};${big?'align-items:center;text-align:center':''}">
  <div style="display:flex;align-items:center;gap:9px;${big?'flex-direction:column':''}"><div class="well" style="width:${big?56:40}px;height:${big?56:40}px;${r?'border-color:#d9ad55':''}">${I(t[0],big?46:32)}</div><b style="font-size:${big?14:12}px;line-height:1.15">${t[1]}</b></div>
  <div style="display:flex;gap:3px;align-items:center;${big?'justify-content:center':''}">${[0,1,2,3,4].map(k=>`<span class="dia" style="width:6px;height:6px;margin:2px;${k<r?'':'background:#3e342b'}"></span>`).join('')}<span style="margin-left:6px;font-size:10px;color:${r==5?'#f3cd75':'#a8977e'};font-weight:700">${r} / 5</span></div>
  <div class="desc" style="font-size:11px;line-height:1.3;color:#efe3cc">${t[2]}</div>
  <div style="margin-top:auto">${open?(pts>0&&r<5?`<span class="sbtn pri" style="height:20px">+ Rank</span>`:''):`<div style="font-size:10px;color:${RED};display:flex;align-items:center;gap:4px;${big?'justify-content:center':''}">${I('lock',9)}Needs ${s.tree[i-3][1]} 3</div>`}</div></div>`;}
const treeTop=s=>{const pts=s.earned-s.spent;return `<div style="display:flex;align-items:center;gap:10px;flex-shrink:0">${pts?`<span class="tag" style="font-size:12px;padding:2px 10px">${pts} POINTS TO SPEND</span>`:`<span class="tag d" style="font-size:12px;padding:2px 10px">NO POINTS TO SPEND</span>`}<span class="dim" style="font-size:11px">${s.earned} earned · ${s.spent} spent </span><span class="sbtn" style="margin-left:auto">Reset</span></div>`};

function optionA(id){const s=STY[id];
 const ab=`<div class="bc" style="flex:1.65;min-width:0;padding:12px;display:flex;flex-direction:column;gap:10px">${phead('ABILITIES','from '+s.name+' proficiency · switch on to add to the rotation')}
  ${rotation(id)}
  <div style="flex:1;min-height:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));grid-auto-rows:1fr;gap:8px">${s.ab.map(a=>cardA(id,a)).join('')}
   <div style="display:flex;align-items:center;gap:12px;padding:10px 12px;border:1px dashed #3e342b;background:#161310"><div class="well" style="width:56px;height:56px;border-color:#3e342b">${I('lock',20)}</div><div><b style="font-size:13px;color:#a8977e">Slot ${slotsOf(s.prof)+1} at ${SLOTLV[slotsOf(s.prof)]}</b><div class="dim" style="font-size:11px;margin-top:2px">Proficiency ${SLOTLV[slotsOf(s.prof)]} opens rotation slot ${slotsOf(s.prof)+1}</div></div></div></div></div>`;
 const tree=`<div class="bc" style="flex:1;min-width:0;padding:12px;display:flex;flex-direction:column;gap:10px">${phead('SKILL TREE','passive bonuses · 1 point every 3 '+s.name+' levels')}
  ${treeTop(s)}
  <div style="flex:1;min-height:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));grid-auto-rows:1fr;gap:8px">${s.tree.map((t,i)=>nodeA(s,t,i)).join('')}</div>
  <div style="font-size:11px;color:#79a85a;display:flex;align-items:center;gap:6px;flex-shrink:0"><span class="dia" style="width:5px;height:5px;background:#79a85a"></span>Active: you are fighting with ${s.name}.</div></div>`;
 return headBlock(id)+`<div style="display:flex;gap:12px;flex:1;min-height:0">${ab}${tree}</div>`;}

// ---- Option B tree tab: a real tree (root -> 3 branches), side-node sockets, a details card ----
function treeView(s){
 const W=780,H=560,X=[150,390,630],Y=[150,310,470],RY=42,BR=['OFFENSE','DEFENCE','FORTUNE'],pts=s.earned-s.spent,SEL=0;
 const gold='#d9ad55',dimL='#3e342b',mid='#8a6a2c';
 const L=(x1,y1,x2,y2,c,w=3,dash)=>x1==x2?`<i style="position:absolute;left:${x1-w/2}px;top:${Math.min(y1,y2)}px;width:${w}px;height:${Math.abs(y2-y1)}px;${dash?`border-left:${w}px dashed ${c}`:`background:${c}`}"></i>`
   :`<i style="position:absolute;top:${y1-w/2}px;left:${Math.min(x1,x2)}px;height:${w}px;width:${Math.abs(x2-x1)}px;${dash?`border-top:${w}px dashed ${c}`:`background:${c}`}"></i>`;
 const open=i=>i<3||s.tree[i-3][3]>=3;
 let g='';
 // root -> branches
 g+=L(W/2,RY+30,W/2,92,gold)+L(X[0],92,X[2],92,gold);
 X.forEach((x,c)=>{g+=L(x,92,x,Y[0]-30,gold);
  [0,1].forEach(r=>{const i=(r+1)*3+c;g+=L(x,Y[r]+30,x,Y[r+1]-30,open(i)?gold:dimL,open(i)?3:2,!open(i))});});
 // side-node sockets: a short dashed stub off a trunk node to an empty diamond
 const SIDE=[[0,0,-1],[1,1,1],[1,2,1],[2,0,-1],[2,2,-1]]; // [tier, branch, side]
 SIDE.forEach(([r,c,d])=>{const x=X[c]+d*88,y=Y[r];g+=L(Math.min(X[c]+d*30,x),y,Math.max(X[c]+d*30,x),y,'#5a4b3c',2,1);
  g+=`<div style="position:absolute;left:${x-15}px;top:${y-15}px;width:30px;height:30px;transform:rotate(45deg);border:2px dashed #5a4b3c;background:#161310"></div>`;});
 // nodes
 const node=(t,i)=>{const c=i%3,r=Math.floor(i/3),x=X[c],y=Y[r],rk=t[3],op=open(i),can=op&&pts>0&&rk<5,sel=i==SEL;
  return `<div style="position:absolute;left:${x-70}px;top:${y-30}px;width:140px;display:flex;flex-direction:column;align-items:center;gap:4px;text-align:center;${op?'':'opacity:.5'}">
   <div class="frame" style="width:60px;height:60px;border-color:${sel?'#f3cd75':rk?gold:op?mid:dimL};${sel?'box-shadow:0 0 0 3px #1c1815,0 0 0 4px #f3cd75,0 0 16px rgba(243,205,117,.35)':''}">${I(t[0],48,op?'':'filter:grayscale(1)')}
    ${can?`<span style="position:absolute;right:-8px;top:-8px;width:18px;height:18px;background:#d9ad55;border:1px solid #000;display:flex;align-items:center;justify-content:center">${I('icon_plus',12)}</span>`:''}
    ${op?'':`<span style="position:absolute">${I('lock',20)}</span>`}</div>
   <b style="font-size:12px;line-height:1.1;${op?'':'color:#a8977e'}">${t[1]}</b>
   <div style="display:flex;gap:2px;align-items:center">${[0,1,2,3,4].map(k=>`<span class="dia" style="width:5px;height:5px;margin:2px;${k<rk?'':'background:#3e342b'}"></span>`).join('')}</div></div>`};
 g+=s.tree.map(node).join('');
 // root + branch labels
 g+=`<div style="position:absolute;left:${W/2-34}px;top:${RY-30}px"><div class="frame" style="width:68px;height:68px;border-color:${s.col};box-shadow:0 0 0 3px #1c1815,0 0 0 4px ${mid}">${I(STY_ID,52)}</div></div>`;
 X.forEach((x,c)=>{g+=`<div style="position:absolute;left:${x+12}px;top:${(92+Y[0]-30)/2-8}px;font-size:9px;font-weight:800;letter-spacing:2px;color:#a8977e;background:#1c1815;padding:0 4px">${BR[c]}</div>`});
 const tree=`<div style="position:relative;width:${W}px;height:${H}px;flex-shrink:0;background:radial-gradient(ellipse at 50% 40%,#231d18,#1c1815 70%)">${g}
  <div style="position:absolute;left:8px;bottom:6px;display:flex;gap:14px;font-size:10px;color:#a8977e;align-items:center">
   <span style="display:flex;align-items:center;gap:6px"><i style="width:10px;height:10px;transform:rotate(45deg);border:2px dashed #5a4b3c"></i>Side node socket (later)</span>
   <span style="display:flex;align-items:center;gap:6px"><i style="width:16px;height:3px;background:${gold}"></i>Open path</span>
   <span style="display:flex;align-items:center;gap:6px"><i style="width:16px;border-top:2px dashed ${dimL}"></i>Needs 3 ranks above</span></div></div>`;
 const t=s.tree[SEL];
 const det=`<div class="bc" style="flex:1;min-width:0;padding:16px;display:flex;flex-direction:column;align-items:center;gap:10px;text-align:center">
  <div class="kind">${BR[SEL%3]} · TIER ${Math.floor(SEL/3)+1}</div>
  <div class="frame" style="width:96px;height:96px;margin-top:4px">${I(t[0],80)}</div>
  <b style="font-size:18px">${t[1]}</b>
  <div style="display:flex;gap:3px;align-items:center">${[0,1,2,3,4].map(k=>`<span class="dia" style="width:8px;height:8px;margin:3px;${k<t[3]?'':'background:#3e342b'}"></span>`).join('')}<span style="margin-left:6px;font-size:12px;font-weight:700;color:#a8977e">${t[3]} / 5</span></div>
  <div class="desc" style="font-size:14px;line-height:1.4">${t[2].replace(/([+−]?\d+%)/,'<b>$1</b>')}</div>
  <div style="width:100%">${rule}</div>
  <div style="width:100%;display:flex;justify-content:space-between;font-size:12px"><span class="dim">Now</span><b>+0% max hit</b></div>
  <div style="width:100%;display:flex;justify-content:space-between;font-size:12px"><span class="dim">Next rank</span><b style="color:#79a85a">+4% max hit</b></div>
  <div style="width:100%;display:flex;justify-content:space-between;font-size:12px"><span class="dim">Opens</span><b>Weapon Proficiency at rank 3</b></div>
  <div style="margin-top:auto;display:flex;flex-direction:column;align-items:center;gap:8px">${ribbon('+ RANK',200)}<span class="dim" style="font-size:11px">${pts} points to spend</span></div></div>`;
 return `<div style="display:flex;align-items:center;gap:10px;flex-shrink:0"><span class="tag" style="font-size:12px;padding:2px 10px">${pts} POINTS TO SPEND</span><span class="dim" style="font-size:11px">${s.earned} earned · ${s.spent} spent · 1 point every 3 ${s.name} levels · click a node to see it</span><span class="sbtn" style="margin-left:auto">Reset</span></div>
  <div style="flex:1;min-height:0;display:flex;gap:12px;align-items:stretch">${tree}${det}</div>`;}
let STY_ID='melee',DRAG=0;
// ---- Option B: one window, tabs ----
const tabB=(t,sub,sel)=>`<div class="tab" style="flex:1;display:flex;align-items:center;justify-content:center;gap:10px;height:40px;border:1px solid ${sel?'#d9ad55':'#3e342b'};background:${sel?'#312922':'#1c1815'};${sel?'box-shadow:inset 0 -3px 0 #d9ad55':''}"><b style="font-size:13px;letter-spacing:2px;color:${sel?'#f3cd75':'#a8977e'}">${t}</b><span style="font-size:11px;color:${sel?'#efe3cc':'#6f6352'}">${sub}</span></div>`;
function cardB(id,a){const s=STY[id],st=abState(s,a);
 const bord=st.on?'#d9ad55':st.next?'#5a82be':st.got?'#8a6a2c':'#3e342b', bg=st.on?'linear-gradient(#2b241e,#1c1815)':st.got?'#1f1a15':'#161310';
 const foot=st.got?`<div style="display:flex;align-items:center;gap:6px;justify-content:center;flex-wrap:wrap">${chipI('icon_time',a[4]+'s')}${a[7]?chipI(s.ammo,a[7]):''}</div><div style="display:flex;justify-content:center">${seg(st.on,st.full)}</div>`
  :st.next?progress(s,a):`<div style="display:flex;align-items:center;justify-content:center;gap:6px;font-size:11px;color:#6f6352;font-weight:700">${I('lock',11)}Proficiency ${a[3]}</div>`;
 return `<div style="position:relative;display:flex;flex-direction:column;align-items:center;gap:6px;padding:12px 10px 10px;background:${bg};border:1px solid ${bord};text-align:center">
  ${st.on?`<span style="position:absolute;top:8px;left:8px">${tag('#'+a[6])}</span>`:''}<span style="position:absolute;top:8px;right:8px">${ptag('P '+a[3],!st.got)}</span>
  <div class="frame" style="${DRAG&&a[0]=='rend'?'opacity:.35;border-style:dashed;':''}width:84px;height:84px;border-color:${st.on?'#d9ad55':st.got?'#8a6a2c':'#3e342b'};${st.on?'box-shadow:0 0 14px rgba(217,173,85,.25)':''}">${I(a[2],72,st.got?'':'filter:grayscale(1) brightness(.55)')}${!st.got&&!st.next?`<span style="position:absolute">${I('lock',28)}</span>`:''}</div>
  <div><b style="font-size:16px;${st.got||st.next?'':'color:#a8977e'}">${a[1]}</b><div class="kind" style="margin-top:2px">${a[8]}</div></div>
  <div class="desc" style="font-size:13px;line-height:1.35;color:${st.got?'#efe3cc':'#a8977e'};flex:1">${a[5]}</div>
  <div style="width:100%;display:flex;flex-direction:column;gap:6px">${foot}</div></div>`;}
function optionB(id,which){const s=STY[id],used=s.ab.filter(a=>a[6]).length,pts=s.earned-s.spent;
 const tabs=`<div style="display:flex;gap:6px;flex-shrink:0">${tabB('ABILITIES',used+' / '+slotsOf(s.prof)+' in rotation',which=='ab')}${tabB('SKILL TREE',pts?pts+' points to spend':'all points spent',which=='tree')}</div>`;
 let body;
 if(which=='ab') body=rotation(id)+`<div style="flex:1;min-height:0;display:grid;grid-template-columns:repeat(4,1fr);grid-auto-rows:1fr;gap:8px">${s.ab.map(a=>cardB(id,a)).join('')}
  <div style="display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px;border:1px dashed #3e342b;background:#161310;text-align:center;padding:12px"><div class="well" style="width:72px;height:72px;border-color:#3e342b">${I('lock',24)}</div><b style="font-size:14px;color:#a8977e">Slot 5 at 90</b><div class="dim" style="font-size:11px">Proficiency 50 and 90 open the 4th and 5th rotation slots</div></div></div>`;
 else body=treeView(s);
 return headBlock(id)+`<div class="bc" style="flex:1;min-height:0;padding:12px;display:flex;flex-direction:column;gap:12px">${tabs}${body}</div>`;}

S.push(chrome('melee',_st+optionB('melee','ab'),null,['goblin','Combat · Goblin','#c2483f',40]));
S.push(chrome('melee',_st+optionB('melee','tree'),null,['goblin','Combat · Goblin','#c2483f',40]));
S.push(chrome('melee',_st+(DRAG=1,optionB('melee','ab'))+note('DRAGGING REND ONTO SLOT 3 · DROP ON A FULL SLOT TO SWAP','right:34px;top:78px'),null,['goblin','Combat · Goblin','#c2483f',40]));
