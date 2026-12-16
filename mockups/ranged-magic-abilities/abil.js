// Ranged and Magic abilities mockup: the same system as Melee (proficiency from landing hits unlocks 7 abilities and
// rotation slots at 1/1/20/50/90; switch on and order them beside the skill tree). Each style gets its own flavour.
// Icons are drafts drawn with artgen's helpers (icons.py); Melee's are the real ones.
const PB='rgba(90,130,190,.75)', PBL='#9fc0ea', RED='#c2483f';
const SLOTLV=[1,1,20,50,90];
combatSk[1][2]=42; combatSk[2][2]=38; // the sidebar matches the pages
// [id, name, icon, proficiency, cooldown s, what it does, rotation place (0 = off), ammo use, new kind?]
const STY={
 ranged:{name:'Ranged',col:'#79a85a',lv:42,prof:31,earned:14,spent:12,weapon:'bow_willow',plain:'Plain shot',ammo:'arrows',
  ab:[['power','Power Shot','ab_power_shot',5,8,'Hits for <b>200%</b> of your max hit',1,'1 arrow'],
      ['pin','Pinning Shot','ab_pinning_shot',15,15,'Pins it: the enemy <b>skips its next attack</b>',2,'1 arrow'],
      ['volley','Volley','ab_volley',25,20,'<b>3 arrows</b> at 70% each, each rolled on its own',3,'3 arrows'],
      ['aimed','Aimed Shot','ab_aimed_shot',30,12,'<b>Can’t miss</b>, hits for 150%',0,'1 arrow','SURE HIT'],
      ['mark','Hunter’s Mark','ab_hunters_mark',45,30,'The enemy takes <b>+20% damage</b> from you for 10s',0,'none','MARK'],
      ['kill','Kill Shot','ab_kill_shot',60,18,'<b>300%</b> max hit on an enemy under 25% HP',0,'1 arrow'],
      ['barrage','Barrage','ab_barrage',80,40,'Your next <b>4 shots come 50% faster</b>',0,'1 per shot','HASTE']],
  tree:[['accuracy','Steady Aim','+6% accuracy per rank',5],['speed','Rapid Fire','−3% attack time per rank',4],['crit','Deadeye','2% crit chance per rank',2],
        ['evasion','Fleet Foot','+5% evasion per rank',1],['regen','Field Dressing','+20% HP regen per rank',0],['lifesteal','Leeching Shots','Heal 1.5% of damage dealt',0],
        ['xp','Marksman','+2% XP per rank',0],['loot','Scavenger','3% chance of double loot',0],['maxhit','Piercing Shots','+3% max hit per rank',0]]},
 magic:{name:'Magic',col:'#5a82be',lv:38,prof:52,earned:12,spent:12,weapon:'staff_maple',plain:'Plain cast',ammo:'glyphs',
  ab:[['bolt','Arcane Bolt','ab_arcane_bolt',5,8,'Casts your spell at <b>200%</b>',1,'2 casts'],
      ['frost','Frost Bind','ab_frost_bind',15,15,'Freezes it: the enemy <b>skips its next attack</b>',4,'1 cast'],
      ['ignite','Ignite','ab_ignite',25,12,'Burns for <b>50%</b> of your max hit over 6s',2,'1 cast'],
      ['chain','Chain Lightning','ab_chain_lightning',30,20,'<b>3 bolts</b> at 70% each',3,'3 casts'],
      ['ward','Ward','ab_ward',45,30,'A ward <b>absorbs the next 2 hits</b> on you',0,'1 cast','SHIELD'],
      ['siphon','Soul Siphon','ab_soul_siphon',60,18,'Hits for 150% and <b>heals you half</b> the damage',0,'1 cast','DRAIN'],
      ['meteor','Meteor','ab_meteor',80,45,'Hits for <b>400%</b> of your max hit',0,'4 casts']],
  tree:[['maxhit','Arcane Power','+5% max hit per rank',5],['accuracy','Focus','+5% accuracy per rank',3],['crit','Overload','2% crit chance per rank',1],
        ['evasion','Mana Shield','+5% evasion per rank',3],['lifesteal','Drain Life','Heal 2% of damage dealt',0],['regen','Meditation','+20% HP regen per rank',0],
        ['xp','Scholar','+2% XP per rank',0],['loot','Transmute','3% chance of double loot',0],['speed','Quicken','−2% attack time per rank',0]]},
};
const MELEE=[['Heavy Strike','melee_heavy_strike',5,'Strike'],['Shield Bash','melee_shield_bash',15,'Stun'],['Rend','melee_rend',25,'Bleed'],['Whirlwind','melee_whirlwind',30,'Flurry'],
 ['Riposte','melee_riposte',45,'Riposte'],['Execute','melee_execute',60,'Execute'],['Battle Cry','melee_battle_cry',80,'Battle Cry']];
const slotsOf=p=>SLOTLV.filter(l=>p>=l).length;
const ptag=(t,locked)=>`<span class="tag" style="border-color:${locked?'#3e342b':'#5a82be'};color:${locked?'#6f6352':PBL};font-size:10px;padding:0 6px">${t}</span>`;
const seg=(on,dis)=>`<span style="display:inline-flex;border:1px solid #5a4b3c;background:#0d0b09;${dis?'opacity:.45':''}">${['On','Off'].map((t,i)=>{const s=(i==0)==!!on;return `<span style="width:38px;height:22px;display:flex;align-items:center;justify-content:center;font-size:11px;font-weight:700;${s?`background:#312922;outline:1px solid #d9ad55;outline-offset:-1px;color:#f3cd75`:'color:#a8977e'}">${t}</span>`}).join('')}</span>`;
const note=(t,st)=>`<div style="position:absolute;${st};z-index:6;pointer-events:none"><span style="background:${RED};color:#fff;font-size:10px;font-weight:800;letter-spacing:1px;padding:2px 6px;border:1px solid #000;white-space:nowrap">${t}</span></div>`;
const phead=(title)=>`<div style="display:flex;justify-content:center;margin-bottom:10px">${plank('◆ '+title+' ◆')}</div>`;
const newKind=k=>`<span style="font-size:9px;font-weight:800;letter-spacing:1px;padding:0 5px;border:1px solid ${RED};color:#ffb0a8;background:#2a1412">NEW · ${k}</span>`;
const _st=`<style>.ib.sm{width:32px;height:32px}.content{gap:12px}</style>`;

function page(id){
 const s=STY[id],AB=s.ab,PROF=s.prof,SL=slotsOf(PROF),nextAb=AB.find(a=>a[3]>PROF),used=AB.filter(a=>a[6]).length;
 const headBlock=`<div style="display:flex;gap:16px;align-items:center;flex-shrink:0">
  <div class="frame" style="width:96px;height:96px;border-color:${s.col};margin:10px 0">${I(id,76)}<span class="ft">${tag('LV '+s.lv)}</span><span style="position:absolute;bottom:-12px;left:50%;transform:translateX(-50%)"><span class="tag" style="font-size:12px;padding:1px 12px;letter-spacing:2px">${s.name.toUpperCase()}</span></span></div>
  <div style="flex:1;display:flex;flex-direction:column;gap:4px">
   <div style="display:flex;gap:12px;font-size:12px;align-items:center">${I('icon_xp',12)}<b style="color:#f3cd75">${(s.lv*190).toLocaleString()} / ${(s.lv*260).toLocaleString()} XP</b><span class="dim">· next skill point at LV ${Math.ceil((s.lv+1)/3)*3}</span></div>
   <div class="bar" style="height:9px;border-color:#8a6a2c"><i style="width:44%;background:${s.col}"></i></div>
   <div class="bar" style="height:9px;border-color:#3e5a80;margin-top:2px"><i style="width:38%;background:${PB}"></i></div>
   <div style="display:flex;gap:12px;font-size:12px;align-items:center">${I('icon_proficiency',12)}<b style="color:${PBL}">${s.name} proficiency ${PROF}</b><span class="dim">· from landing ${id} hits · next ability at ${nextAb[3]}: ${nextAb[1]}</span></div>
  </div>
  <div style="display:flex;gap:6px;align-self:flex-start;margin-top:14px"><div class="ib sm">${I('icon_about',20)}</div><div class="ib sm">${I('icon_proficiency',22)}</div></div></div>`;
 const tBox=(t,i)=>{const r=t[3],open=i<3||(i<6&&s.tree[i-3][3]>=3),can=open&&r<5&&s.earned-s.spent>0;return `<div class="${r?'bc':'bc dim'}" style="padding:7px 8px;display:flex;flex-direction:column;gap:3px;${open?'':'opacity:.55'}">
  <div style="display:flex;align-items:center;gap:7px"><div class="well" style="width:30px;height:30px">${I(t[0],24)}</div><b style="font-size:12px;flex:1;line-height:1.15">${t[1]}</b></div>
  <div style="display:flex;gap:3px">${[0,1,2,3,4].map(k=>`<span class="dia" style="width:6px;height:6px;margin:2px;${k<r?'':'background:#3e342b'}"></span>`).join('')}<span style="margin-left:auto;font-size:10px;color:${r==5?'#f3cd75':'#a8977e'};font-weight:700">${r}/5</span></div>
  <div class="dim" style="font-size:10px;line-height:1.25">${t[2]}</div>${open?'':`<div style="font-size:10px;color:${RED};display:flex;align-items:center;gap:4px">${I('lock',9)}Needs ${s.tree[i-3][1]} 3</div>`}</div>`};
 const treeCard=`<div class="bc" style="width:470px;flex-shrink:0;padding:12px;display:flex;flex-direction:column">${phead('SKILL TREE')}
  <div style="display:flex;align-items:center;gap:10px;margin-bottom:10px"><span class="tag d" style="font-size:12px;padding:2px 10px">NO POINTS TO SPEND</span><span class="dim" style="font-size:11px">${s.earned} earned · ${s.spent} spent</span><span class="btn" style="margin-left:auto;height:24px;font-size:11px;padding:0 10px">Reset</span></div>
  <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:8px">${s.tree.map(tBox).join('')}</div>
  <div class="dim" style="font-size:11px;margin-top:auto;padding-top:10px;display:flex;align-items:center;gap:6px"><span class="dia" style="width:5px;height:5px"></span>Unchanged: passive bonuses from ${s.name} levels.</div></div>`;
 const rotSlot=n=>{const a=AB.find(x=>x[6]==n),lv=SLOTLV[n-1],open=PROF>=lv;
  if(a)return `<div style="display:flex;flex-direction:column;align-items:center;gap:5px;width:82px"><div class="frame" style="width:64px;height:64px">${I(a[2],48)}<span class="ft">${tag(n)}</span><span style="position:absolute;bottom:-1px;right:-1px;background:#0d0b09;border:1px solid #5a4b3c;font-size:9px;font-weight:700;padding:0 3px;color:#a8977e">${a[4]}s</span></div><b style="font-size:11px;text-align:center">${a[1]}</b></div>`;
  return `<div style="display:flex;flex-direction:column;align-items:center;gap:5px;width:82px;opacity:.6"><div class="well" style="width:64px;height:64px;border-style:dashed;${open?'':'border-color:#3e342b'}">${open?'':I('lock',20)}<span style="position:absolute;top:-9px;left:50%;transform:translateX(-50%)">${open?tag(n,'d'):ptag('P '+lv,1)}</span></div><span class="dim" style="font-size:10px;text-align:center">${open?'Empty':'Slot '+n+' at '+lv}</span></div>`};
 const arrow=`<div style="margin-bottom:18px">${I('chevron_right',12)}</div>`;
 const rotation=`<div class="box" style="background:#161310;padding:12px 12px 8px;border-color:#5a4b3c">
  <div style="display:flex;align-items:center;gap:8px;margin-bottom:12px"><b style="font-size:11px;letter-spacing:2px;color:#d9ad55">ROTATION</b><span class="dim" style="font-size:11px">left first · click one to move it earlier</span><span style="margin-left:auto;font-size:11px;font-weight:700;color:#f3cd75">${used} / ${SL} slots used</span></div>
  <div style="display:flex;align-items:flex-start;gap:6px;justify-content:center">${[1,2,3,4,5].map(rotSlot).join(arrow)}${arrow}<div style="display:flex;flex-direction:column;align-items:center;gap:5px;width:70px"><div class="well" style="width:48px;height:48px;margin-top:8px">${I(s.weapon,34)}</div><span class="dim" style="font-size:10px">${s.plain}</span></div></div></div>`;
 const abRow=a=>{const got=PROF>=a[3],nx=a===nextAb,full=!a[6]&&used>=SL;return `<div style="display:flex;align-items:center;gap:10px;padding:5px 10px;background:${a[6]?'#26201b':got?'#1f1a15':'#161310'};border:1px solid ${a[6]?'#8a6a2c':nx?'#5a82be':'#3e342b'};${got||nx?'':'opacity:.55'}">
  <div class="well" style="width:40px;height:40px;${got?'':'filter:grayscale(1)'}">${I(a[2],32)}<span style="position:absolute;bottom:-6px;left:50%;transform:translateX(-50%)">${ptag('P '+a[3],!got)}</span></div>
  <div style="flex:1;min-width:0"><div style="display:flex;align-items:center;gap:8px"><b style="font-size:13px">${a[1]}</b>${a[6]?`<span class="tag" style="font-size:9px;padding:0 5px">#${a[6]}</span>`:''}${a[8]?newKind(a[8]):''}</div><div class="dim" style="font-size:11px;margin-top:1px">${a[5]}</div></div>
  <span style="font-size:10px;color:#a8977e;width:62px;text-align:right">${I(id=='ranged'?'arrow_steel':'glyph_air',12,'vertical-align:-2px')} ${a[7]}</span>
  <span style="display:flex;align-items:center;gap:4px;font-size:11px;color:#a8977e;width:56px">${I('icon_time',12)}${a[4]}s cd</span>
  <div style="width:80px;display:flex;justify-content:flex-end">${got?seg(a[6],full):nx?`<span style="font-size:11px;font-weight:700;color:${PBL}">${a[3]-PROF} to go</span>`:I('lock',14)}</div></div>`};
 const hint=id=='ranged'?'Aimed Shot is unlocked but the rotation is full: switch one off, or reach proficiency 50 for slot 4.'
  :'Each ability casts your picked spell and uses its glyphs (Meteor 4 casts’ worth). Out of glyphs, it waits.';
 const abCard=`<div class="bc" style="flex:1;min-width:0;padding:12px;display:flex;flex-direction:column;gap:8px">${phead('ABILITIES')}
  <div style="margin-top:-4px">${rotation}</div><div style="display:flex;flex-direction:column;gap:4px">${AB.map(abRow).join('')}</div>
  <div class="dim" style="font-size:11px;text-align:center">${hint}</div></div>`;
 return headBlock+`<div style="display:flex;gap:12px;flex:1;min-height:0">${treeCard}${abCard}</div>`;
}
S.push(chrome('ranged',_st+page('ranged')+note('NEW · = a new kind of effect (fight code work)','right:40px;top:150px'),null,['bandit','Combat · Bandit','#79a85a',40]));
S.push(chrome('magic',_st+page('magic'),null,['skeleton','Combat · Skeleton','#5a82be',40]));

// ---- screen 3: a Magic fight: Attack style on the Magic tab (Spell instead of Stance), rotation, Ward on your plate ----
const M=STY.magic;
const plate=(n,hp,max,right,extra='')=>`<div class="bc" style="position:absolute;top:10px;${right?'right':'left'}:10px;width:230px;padding:7px 10px;background:rgba(28,24,21,.92)"><div style="display:flex;justify-content:space-between;font-size:13px;font-weight:700"><span>${n}</span><span style="font-size:11px">${hp} / ${max}</span></div><div class="bar" style="margin-top:4px"><i style="width:${hp/max*100}%;background:#c2483f"></i></div><div class="bar" style="margin-top:3px;height:3px;border:0"><i style="width:${right?40:70}%;background:#d9ad55"></i></div>${extra}</div>`;
const rIcon=(a,w,left,nx)=>`<div class="frame" style="width:${w}px;height:${w}px;border-width:${w<40?1:2}px;${nx?'border-color:#f3cd75;box-shadow:0 0 10px rgba(243,205,117,.6)':left?'border-color:#8a6a2c':''}">${I(a[2],Math.round(w*.8),left?'filter:brightness(.45)':'')}${left?`<b style="position:absolute;font-size:${w<40?11:14}px;text-shadow:0 1px 0 #000,0 0 3px #000">${left}s</b>`:''}</div>`;
const ROT=[1,2,3,4].map(n=>M.ab.find(a=>a[6]==n)), CD=[6,0,14,9];
const miniRot=`<div style="display:flex;gap:4px;margin-top:7px;align-items:center">${ROT.map((a,i)=>rIcon(a,28,CD[i],i==1)).join('')}<span style="font-size:10px;color:#f3cd75;font-weight:700;margin-left:4px">Ignite next</span></div>`;
const scene=`<div class="bc" style="height:180px;padding:5px;flex-shrink:0"><div style="position:relative;height:100%;background:url(bg_area_town_outskirts.png) center/auto 100%;image-rendering:pixelated;display:flex;align-items:flex-end;justify-content:space-around;padding:0 260px 6px">
 ${plate('You',41,52,0,miniRot)}${plate('Skeleton',22,60,1,`<div style="margin-top:7px;display:flex;gap:4px">${tag('BURNING · 6 / s','d')}</div>`)}<span style="position:absolute;top:12px;left:50%;transform:translateX(-50%)">${tag('×7')}</span>
 <img src="p_fight.png" style="width:144px;height:144px"><img src="skeleton.png" style="width:120px;height:120px;transform:scaleX(-1)">
 <div style="position:absolute;right:420px;top:18px;display:flex;flex-direction:column;align-items:center;gap:2px"><span class="tag" style="font-size:10px">CHAIN LIGHTNING</span><span style="font-size:20px;font-weight:800;color:#f3cd75;text-shadow:0 2px 0 #000,0 0 4px #000">14 · 11 · 16</span></div>
 <span style="position:absolute;bottom:8px;left:50%;transform:translateX(-50%);font-size:11px;color:#efe3cc;text-shadow:0 1px 2px #000">click to attack sooner</span></div></div>`;
const minB=`<div class="chev" style="position:absolute;top:8px;right:8px;width:22px;height:22px;z-index:2">${I('chevron_up',10)}</div>`;
const styleTab=(ic,n,lv,sel)=>`<div style="flex:1;display:flex;align-items:center;gap:8px;height:40px;padding:0 14px;border:1px solid ${sel?'#d9ad55':'#3e342b'};background:${sel?'#312922':'#1c1815'};${sel?'box-shadow:inset 0 -3px 0 #d9ad55':''}">${I(ic,24,sel?'':'opacity:.7')}<div><b style="font-size:13px;${sel?'color:#f3cd75':'color:#a8977e'}">${n}</b><div class="dim" style="font-size:10px">Level ${lv}</div></div></div>`;
const spell=(g,n,c,sel)=>`<div class="box" style="flex:1;display:flex;align-items:center;gap:7px;padding:5px 8px;${sel?'border-color:#d9ad55;background:#312922':''}">${I(g,22)}<div><b style="font-size:12px;${sel?'color:#f3cd75':''}">${n}</b><div class="dim" style="font-size:10px">${c}</div></div></div>`;
const bigSlot=n=>{const a=ROT[n-1];if(a){const left=CD[n-1];return `<div style="display:flex;flex-direction:column;align-items:center;gap:4px;width:70px">${rIcon(a,46,left,!left)}<span style="font-size:10px;font-weight:700;color:${left?'#a8977e':'#f3cd75'};white-space:nowrap">${left?a[1]:'NEXT CAST'}</span></div>`}
 return `<div style="display:flex;flex-direction:column;align-items:center;gap:4px;width:70px;opacity:.55"><div class="well" style="width:46px;height:46px;border-style:dashed;border-color:#3e342b">${I('lock',16)}</div><span style="font-size:10px;color:${PBL}">Prof 90</span></div>`};
const atkCard=`<div class="bc dim" style="flex:1;min-width:0;padding:12px 14px;position:relative;display:flex;flex-direction:column;gap:10px">${minB}
 <div style="text-align:center;font-size:11px;font-weight:700;letter-spacing:2px;color:#d9ad55">ATTACK STYLE</div><div style="margin:-6px 60px 0">${rule}</div>
 <div style="display:flex;gap:6px">${styleTab('melee','Melee',34,0)}${styleTab('ranged','Ranged',42,0)}${styleTab('magic','Magic',38,1)}</div>
 <div class="dim" style="font-size:11px">${I('staff_maple',14,'vertical-align:-3px')} Wearing Magic Loadout 1 · a tab puts on that style's loadout</div>
 <div><b style="font-size:11px;letter-spacing:2px;color:#d9ad55">SPELL</b><div style="display:flex;gap:6px;margin-top:6px">${spell('glyph_water','Water Bolt','312 casts')}${spell('glyph_fire','Fire Bolt','188 casts',1)}${spell('glyph_storm','Storm Bolt','Magic 45')}</div></div>
 <div><div style="display:flex;align-items:center;gap:8px;margin-bottom:8px"><b style="font-size:11px;letter-spacing:2px;color:#d9ad55">ROTATION</b><span class="dim" style="font-size:11px">first ready fires next cast</span><span class="btn" style="margin-left:auto;height:24px;font-size:11px;padding:0 10px">Edit abilities</span></div>
  <div style="display:flex;gap:6px;align-items:flex-start;justify-content:space-between">${[1,2,3,4,5].map(bigSlot).join('')}</div></div>
 <div style="margin-top:auto;display:flex;justify-content:space-between;font-size:11px;padding-top:8px;border-top:1px solid #3e342b"><span class="dim">Abilities this fight <b style="color:#f3cd75">+38% DPS</b> · <b style="color:#efe3cc">+0.6 glyphs</b> / attack</span><span style="color:${PBL}">Proficiency 52 · Ward at 45 is off</span></div></div>`;
const gslot=(it,sl)=>`<div class="well" style="width:50px;height:50px;background:linear-gradient(#2b241e,#161310)">${it?I(it,40):I('slot_'+sl,30,'opacity:.22')}</div>`;
const D={cape:0,head:0,amulet:'iron_amulet',weapon:'staff_maple',body:'mystic_robe_top',shield:0,gloves:0,legs:'mystic_robe_bottom',ring:'gold_ring',ammo:0,boots:0,pocket:0};
const ORDER=['cape','head','amulet','weapon','body','shield','gloves','legs','ring','ammo','boots','pocket'];
const statBox=(l,v)=>`<div style="width:80px;padding:5px 0;background:linear-gradient(#2b241e,#211b16);border:1px solid #5a4b3c;text-align:center"><div class="lbl" style="font-size:9px">${l}</div><b style="font-size:15px;color:#f3cd75">${v}</b></div>`;
const gearCard=`<div class="bc dim" style="flex:1;min-width:0;padding:12px 14px;display:flex;flex-direction:column;gap:9px;position:relative">${minB}
 <div style="text-align:center;font-size:11px;font-weight:700;letter-spacing:2px;color:#d9ad55">EQUIPMENT</div><div style="margin:-6px 60px 0">${rule}</div>
 <div style="display:flex;align-items:center;justify-content:center;gap:8px">${I('magic',16)}<b style="font-size:12px;letter-spacing:1.5px;color:#f3cd75">MAGIC LOADOUTS</b><span class="dim" style="font-size:11px">· 3 per style</span></div>
 <div class="dim" style="text-align:center;font-size:11px">Wearing Magic Loadout 1 · worn when you fight Magic</div>
 <div style="display:flex;gap:6px;justify-content:center">${statBox('MAX HIT',31)}${statBox('SPEED','3.0s')}${statBox('ACCURACY','+28')}${statBox('DEFENCE','+12')}</div>
 <div style="display:grid;grid-template-columns:repeat(3,50px);gap:6px;justify-content:center;padding:8px 16px;background:#0d0b09;border:1px solid #3e342b;align-self:center">${ORDER.map(sl=>gslot(D[sl],sl)).join('')}</div></div>`;
const headC=`<div style="display:flex;align-items:center;gap:14px;flex-shrink:0"><div class="frame" style="width:52px;height:52px">${I('combat',40)}</div><div><div style="font-size:26px;font-weight:800;line-height:1.1">Combat</div><div class="dim" style="font-size:12px;margin-top:2px">Combat 41 · Melee 34 · Ranged 42 · Magic 38 · Hitpoints 52</div></div></div>`;
S.push(chrome('combat',_st+headC+scene+`<div style="display:flex;gap:14px;flex-shrink:0">${gearCard}${atkCard}</div>`
 +note('Magic: SPELL in place of Stance · abilities cast the picked spell and use its glyphs','right:40px;top:750px')+note('▲ burn tag (like Melee\'s STUNNED)','right:40px;top:262px'),null,['skeleton','Combat · Skeleton','#5a82be',40]));

// ---- screen 4: the three styles side by side: same 7 unlock levels, each with its own flavour ----
const cell=(ic,n,k,isNew)=>`<div style="display:flex;align-items:center;gap:8px;padding:5px 8px;background:#1f1a15;border:1px solid ${isNew?'#6b2e2a':'#3e342b'}">${I(ic,30)}<div style="min-width:0"><b style="font-size:12px">${n}</b><div style="font-size:10px;color:${isNew?'#ffb0a8':'#a8977e'}">${k}</div></div></div>`;
const KIND={power:'Strike',pin:'Stun',volley:'Flurry',aimed:'Sure hit (new)',mark:'Mark (new)',kill:'Execute',barrage:'Haste (new)',
 bolt:'Strike',frost:'Stun',ignite:'Bleed (burn)',chain:'Flurry',ward:'Shield (new)',siphon:'Drain (new)',meteor:'Strike'};
const rows=[0,1,2,3,4,5,6].map(i=>`<div style="display:grid;grid-template-columns:60px 1fr 1fr 1fr;gap:8px;align-items:center"><span style="display:flex;justify-content:center">${ptag('P '+MELEE[i][2])}</span>
 ${cell(MELEE[i][1],MELEE[i][0],MELEE[i][3])}${cell(STY.ranged.ab[i][2],STY.ranged.ab[i][1],KIND[STY.ranged.ab[i][0]],/new/.test(KIND[STY.ranged.ab[i][0]]))}${cell(STY.magic.ab[i][2],STY.magic.ab[i][1],KIND[STY.magic.ab[i][0]],/new/.test(KIND[STY.magic.ab[i][0]]))}</div>`).join('');
const overview=`<div class="bc" style="padding:14px 18px;display:flex;flex-direction:column;gap:8px">${phead('ABILITIES BY STYLE')}
 <div style="display:grid;grid-template-columns:60px 1fr 1fr 1fr;gap:8px;font-size:11px;font-weight:700;letter-spacing:2px;color:#d9ad55"><span></span>${['melee','ranged','magic'].map(x=>`<span style="display:flex;align-items:center;gap:6px">${I(x,18)}${x.toUpperCase()}</span>`).join('')}</div>
 ${rows}
 <div style="display:grid;grid-template-columns:60px 1fr 1fr 1fr;gap:8px;font-size:11px;margin-top:4px"><span class="dim">Identity</span><span class="dim">Stuns, bleeds and big hits; no ammo</span><span class="dim">Precision and tempo; abilities fire arrows (Volley 3)</span><span class="dim">Burns, wards and healing; abilities cast your spell (Meteor 4 casts)</span></div>
 <div class="dim" style="font-size:11px;text-align:center;margin-top:4px">Same proficiency (1-99 from landing hits), same slots (2, then 20 / 50 / 90). Red = a new effect kind the fight code needs (5 in all).</div></div>`;
S.push(chrome('combat',_st+overview,null,['skeleton','Combat · Skeleton','#5a82be',40]));
