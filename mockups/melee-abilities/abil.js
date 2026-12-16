// Melee rework mockup: the skill tree (points from Melee levels) beside Abilities (unlocked by Melee proficiency,
// switched on/off and ordered in a rotation). Screen 1: Melee page. Screen 2: a fight. Screen 3: proficiency window.
const PB='rgba(90,130,190,.75)', PBL='#9fc0ea', RED='#c2483f';
const LV=34, PROF=34, SLOTS=3;            // Melee level, Melee proficiency level, rotation slots open
const EARNED=Math.floor(LV/3), SPENT=9;
// [id, name, icon, proficiency, cooldown s, what it does, on?, rotation place]
const AB=[
 ['heavy','Heavy Strike','maxhit',5,8,'Hits for <b>200%</b> of your max hit',1,1],
 ['bash','Shield Bash','evasion',15,15,'Stuns: the enemy <b>skips its next attack</b>',1,2],
 ['rend','Rend','lifesteal',25,12,'Bleeds for <b>40%</b> of your max hit over 6s',1,3],
 ['whirl','Whirlwind','speed',30,20,'<b>3 quick hits</b> at 70% each',0,0],
 ['riposte','Riposte','accuracy',45,10,'After you evade, strikes back at <b>150%</b>',0,0],
 ['execute','Execute','crit',60,18,'<b>300%</b> max hit on an enemy under 25% HP',0,0],
 ['cry','Battle Cry','regen',80,40,'<b>+20%</b> damage and accuracy for 10s',0,0],
];
const SLOTLV=[[1,1],[2,1],[3,20],[4,50],[5,90]]; // rotation slot, proficiency it opens at
const nextAb=AB.find(a=>a[3]>PROF);
const ptag=(t,locked)=>`<span class="tag" style="border-color:${locked?'#3e342b':'#5a82be'};color:${locked?'#6f6352':PBL};font-size:10px;padding:0 6px">${t}</span>`;
const seg=(on,dis)=>`<span style="display:inline-flex;border:1px solid #5a4b3c;background:#0d0b09;${dis?'opacity:.45':''}">${['On','Off'].map((t,i)=>{const s=(i==0)==!!on;return `<span style="width:38px;height:22px;display:flex;align-items:center;justify-content:center;font-size:11px;font-weight:700;${s?`background:#312922;outline:1px solid #d9ad55;outline-offset:-1px;color:#f3cd75`:'color:#a8977e'}">${t}</span>`}).join('')}</span>`;
const note=(t,st)=>`<div style="position:absolute;${st};z-index:6;pointer-events:none"><span style="background:${RED};color:#fff;font-size:10px;font-weight:800;letter-spacing:1px;padding:2px 6px;border:1px solid #000;white-space:nowrap">${t}</span></div>`;
const phead=(title)=>`<div style="display:flex;justify-content:center;margin-bottom:10px">${plank('◆ '+title+' ◆')}</div>`;

// ---- header: XP bar (levels -> tree points) and the new proficiency bar (-> abilities) ----
const headBlock=`<div style="display:flex;gap:16px;align-items:center;flex-shrink:0">
 <div class="frame" style="width:96px;height:96px;border-color:${RED};margin:10px 0">${I('melee',76)}<span class="ft">${tag('LV '+LV)}</span><span style="position:absolute;bottom:-12px;left:50%;transform:translateX(-50%)"><span class="tag" style="font-size:12px;padding:1px 12px;letter-spacing:2px">MELEE</span></span></div>
 <div style="flex:1;display:flex;flex-direction:column;gap:4px">
  <div style="display:flex;gap:12px;font-size:12px;align-items:center">${I('icon_xp',12)}<b style="color:#f3cd75">8,210 / 11,805 XP</b><span class="dim">· next skill point at LV 36</span></div>
  <div class="bar" style="height:9px;border-color:#8a6a2c"><i style="width:44%;background:${RED}"></i></div>
  <div class="bar" style="height:9px;border-color:#3e5a80;margin-top:2px"><i style="width:62%;background:${PB}"></i></div>
  <div style="display:flex;gap:12px;font-size:12px;align-items:center">${I('icon_proficiency',12)}<b style="color:${PBL}">Melee proficiency ${PROF}</b><span class="dim">· from landing melee hits · next ability at ${nextAb[3]}: ${nextAb[1]}</span></div>
 </div>
 <div style="display:flex;gap:6px;align-self:flex-start;margin-top:14px"><div class="ib sm">${I('icon_about',20)}</div><div class="ib sm">${I('icon_proficiency',22)}</div></div>
</div>`;

// ---- skill tree (unchanged rules, banner look) ----
const T=[['maxhit','Might','+4% max hit per rank',5,null],['evasion','Iron Skin','+6% evasion per rank',3,null],['xp','Veteran','+2% XP per rank',1,null],
 ['accuracy','Weapon Proficiency','+5% accuracy per rank',0,'Might 3'],['lifesteal','Bloodthirst','Heal 2% of damage dealt',0,'Iron Skin 3'],['loot','Plunder','3% chance of double loot',0,'Veteran 3'],
 ['speed','Frenzy','−2% attack time per rank',0,'Weapon Prof. 3'],['regen','Second Wind','+25% HP regen per rank',0,'Bloodthirst 3'],['crit','Brutality','2% crit chance per rank',0,'Plunder 3']];
// what's been bought: Might 5, Iron Skin 3, Veteran 1 => 9 spent; Weapon Proficiency/Bloodthirst open, Plunder locked
const tBox=(t,i)=>{const r=t[3],open=!t[4]||(i==3)||(i==4),can=open&&r<5&&EARNED-SPENT>0;return `<div class="${r?'bc':'bc dim'}" style="padding:7px 8px;display:flex;flex-direction:column;gap:3px;${open?'':'opacity:.55'};${can?'box-shadow:0 0 10px rgba(243,205,117,.2)':''}">
 <div style="display:flex;align-items:center;gap:7px"><div class="well" style="width:30px;height:30px">${I(t[0],24)}</div><b style="font-size:12px;flex:1;line-height:1.15">${t[1]}</b></div>
 <div style="display:flex;gap:3px">${[0,1,2,3,4].map(k=>`<span class="dia" style="width:6px;height:6px;margin:2px;${k<r?'':'background:#3e342b'}"></span>`).join('')}<span style="margin-left:auto;font-size:10px;color:${r==5?'#f3cd75':'#a8977e'};font-weight:700">${r}/5</span></div>
 <div class="dim" style="font-size:10px;line-height:1.25">${t[2]}</div>
 ${t[4]&&!open?`<div style="font-size:10px;color:${RED};display:flex;align-items:center;gap:4px">${I('lock',9)}Needs ${t[4]}</div>`:can?`<span class="sbtn pri" style="height:18px;align-self:flex-start">+1 rank</span>`:''}</div>`};
const treeCard=`<div class="bc" style="width:470px;flex-shrink:0;padding:12px;display:flex;flex-direction:column">
 ${phead('SKILL TREE')}
 <div style="display:flex;align-items:center;gap:10px;margin-bottom:10px"><span class="tag" style="font-size:12px;padding:2px 10px">◆ ${EARNED-SPENT} POINTS TO SPEND</span><span class="dim" style="font-size:11px">${EARNED} earned (1 per 3 Melee levels) · ${SPENT} spent</span><span class="btn" style="margin-left:auto;height:24px;font-size:11px;padding:0 10px">Reset</span></div>
 <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:8px">${T.map(tBox).join('')}</div>
 <div class="dim" style="font-size:11px;margin-top:auto;padding-top:10px;display:flex;align-items:center;gap:6px"><span class="dia" style="width:5px;height:5px"></span>Passive bonuses. Levels give points; proficiency gives abilities.</div></div>`;

// ---- rotation + abilities ----
const abById=id=>AB.find(a=>a[0]==id);
const rotSlot=(n)=>{const a=AB.find(x=>x[7]==n),lv=SLOTLV[n-1][1],open=PROF>=lv;
 if(a)return `<div style="display:flex;flex-direction:column;align-items:center;gap:5px;width:82px"><div class="frame" style="width:64px;height:64px">${I(a[2],44)}<span class="ft">${tag(n)}</span><span style="position:absolute;bottom:-1px;right:-1px;background:#0d0b09;border:1px solid #5a4b3c;font-size:9px;font-weight:700;padding:0 3px;color:#a8977e">${a[4]}s</span></div><b style="font-size:11px;text-align:center">${a[1]}</b></div>`;
 return `<div style="display:flex;flex-direction:column;align-items:center;gap:5px;width:82px;opacity:.6"><div class="well" style="width:64px;height:64px;border-style:dashed;${open?'':'border-color:#3e342b'}">${open?I('icon_plus',20):I('lock',20)}<span style="position:absolute;top:-9px;left:50%;transform:translateX(-50%)">${open?tag(n,'d'):ptag('P '+lv,1)}</span></div><span class="dim" style="font-size:10px;text-align:center">${open?'Empty':'Slot '+n+' at '+lv}</span></div>`};
const arrow=`<div style="color:#8a6a2c;font-size:18px;font-weight:800;margin-bottom:18px">${I('chevron_right',12)}</div>`;
const rotation=`<div class="box" style="background:#161310;padding:12px 12px 8px;border-color:#5a4b3c">
 <div style="display:flex;align-items:center;gap:8px;margin-bottom:12px"><b style="font-size:11px;letter-spacing:2px;color:#d9ad55">ROTATION</b><span class="dim" style="font-size:11px">left first · each fires on your next swing once ready, else a plain attack · drag to reorder</span><span style="margin-left:auto;font-size:11px;font-weight:700;color:#f3cd75">${SLOTS} / ${SLOTS} slots used</span></div>
 <div style="display:flex;align-items:flex-start;gap:6px;justify-content:center">${[1,2,3,4,5].map(rotSlot).join(arrow)}${arrow}<div style="display:flex;flex-direction:column;align-items:center;gap:5px;width:70px"><div class="well" style="width:48px;height:48px;margin-top:8px">${I('steel_sword',34)}</div><span class="dim" style="font-size:10px">Plain attack</span></div></div></div>`;
const abRow=a=>{const got=PROF>=a[3],nx=a===nextAb;return `<div style="display:flex;align-items:center;gap:10px;padding:6px 10px;background:${a[6]?'#26201b':got?'#1f1a15':'#161310'};border:1px solid ${a[6]?'#8a6a2c':nx?'#5a82be':'#3e342b'};${got||nx?'':'opacity:.55'}">
 <div class="well" style="width:40px;height:40px;${got?'':'filter:grayscale(1)'}">${I(a[2],32)}<span style="position:absolute;bottom:-6px;left:50%;transform:translateX(-50%)">${ptag('P '+a[3],!got)}</span></div>
 <div style="flex:1;min-width:0"><div style="display:flex;align-items:center;gap:8px"><b style="font-size:13px">${a[1]}</b>${a[6]?`<span class="tag" style="font-size:9px;padding:0 5px">#${a[7]}</span>`:''}</div><div class="dim" style="font-size:11px;margin-top:1px">${a[5]}</div></div>
 <span style="display:flex;align-items:center;gap:4px;font-size:11px;color:#a8977e;width:56px">${I('icon_time',12)}${a[4]}s cd</span>
 <div style="width:80px;display:flex;justify-content:flex-end">${got?seg(a[6],!a[6]&&true):nx?`<span style="font-size:11px;font-weight:700;color:${PBL}">${a[3]-PROF} to go</span>`:I('lock',14)}</div></div>`};
const abCard=`<div class="bc" style="flex:1;min-width:0;padding:12px;display:flex;flex-direction:column;gap:10px">
 ${phead('ABILITIES')}
 <div style="margin-top:-4px">${rotation}</div>
 <div style="display:flex;flex-direction:column;gap:5px">${AB.map(abRow).join('')}</div>
 <div class="dim" style="font-size:11px;text-align:center">Whirlwind is unlocked but the rotation is full: switch one off, or reach proficiency 50 for slot 4.</div></div>`;

const _st=`<style>.strip>.chev{top:14px!important}.ib.sm{width:32px;height:32px}.content{gap:12px}</style>`;
S.push(chrome('melee',_st+headBlock+`<div style="display:flex;gap:12px;flex:1;min-height:0">${treeCard}${abCard}</div>`
 +note('◀ NEW: PROFICIENCY BAR','left:740px;top:96px')+note('◀ NEW','right:210px;top:160px'),null,['goblin','Combat · Goblin','#c2483f',40]));

// ---- screen 2: the Combat panel as in game (short scene), rotation in the scene and in the Attack style card ----
const plate=(n,hp,max,right,extra='')=>`<div class="bc" style="position:absolute;top:10px;${right?'right':'left'}:10px;width:220px;padding:7px 10px;background:rgba(28,24,21,.92)"><div style="display:flex;justify-content:space-between;font-size:13px;font-weight:700"><span>${n}</span><span style="font-size:11px">${hp} / ${max}</span></div><div class="bar" style="margin-top:4px"><i style="width:${hp/max*100}%;background:#c2483f"></i></div><div class="bar" style="margin-top:3px;height:3px;border:0"><i style="width:${right?40:70}%;background:#d9ad55"></i></div>${extra}</div>`;
// one rotation icon: size, seconds left (0 = ready), next?
const rIcon=(a,w,left,nx)=>`<div class="frame" style="width:${w}px;height:${w}px;border-width:${w<40?1:2}px;${nx?'border-color:#f3cd75;box-shadow:0 0 10px rgba(243,205,117,.6)':left?'border-color:#8a6a2c':''}">${I(a[2],Math.round(w*.72),left?'filter:brightness(.45)':'')}${left?`<div style="position:absolute;left:0;right:0;bottom:0;height:${left/a[4]*100}%;background:rgba(0,0,0,.5)"></div><b style="position:absolute;font-size:${w<40?11:14}px;text-shadow:0 1px 0 #000,0 0 3px #000">${left}s</b>`:''}</div>`;
const CD=[5,13,0]; // Heavy Strike, Shield Bash cooling; Rend fires next
const miniRot=`<div style="display:flex;gap:4px;margin-top:7px;align-items:center">${AB.slice(0,3).map((a,i)=>rIcon(a,28,CD[i],i==2)).join('')}<span style="font-size:10px;color:#f3cd75;font-weight:700;margin-left:4px">Rend next</span></div>`;
const scene=`<div class="bc" style="height:180px;padding:5px;flex-shrink:0"><div style="position:relative;height:100%;background:url(bg_area_town_outskirts.png) center/auto 100%;image-rendering:pixelated;display:flex;align-items:flex-end;justify-content:space-around;padding:0 260px 6px">
 ${plate('You',37,40,0,miniRot)}${plate('Goblin',18,32,1,`<div style="margin-top:7px">${tag('STUNNED · skips 1 attack','d')}</div>`)}<span style="position:absolute;top:12px;left:50%;transform:translateX(-50%)">${tag('×12')}</span>
 <img src="p_fight.png" style="width:144px;height:144px"><img src="g_idle.png" style="width:144px;height:144px;transform:scaleX(-1)">
 <div style="position:absolute;right:300px;top:46px;display:flex;flex-direction:column;align-items:center;gap:2px"><span class="tag" style="font-size:10px">HEAVY STRIKE</span><span style="font-size:24px;font-weight:800;color:#f3cd75;text-shadow:0 2px 0 #000,0 0 4px #000">48</span></div>
 <span style="position:absolute;bottom:8px;left:50%;transform:translateX(-50%);font-size:11px;color:#efe3cc;text-shadow:0 1px 2px #000">3 kills · click to attack sooner</span></div></div>`;
const minB=open=>`<div class="chev" style="position:absolute;top:8px;right:8px;width:22px;height:22px;z-index:2">${I(open?'chevron_up':'chevron_down',10)}</div>`;
const foodCard=` <div class="bc dim" style="flex:1;padding:12px 14px">${minB(1)}${sec('FOOD','Eats below 50% HP')}<div style="display:flex;align-items:center;gap:12px"><div class="well" style="width:56px;height:56px">${I('bread',42)}<span style="position:absolute;right:3px;bottom:1px;font-size:11px;font-weight:700">×56</span></div><div style="flex:1"><div style="display:flex;gap:8px;align-items:center"><b>Bread</b>${tag('HEALS +12','d')}</div><div class="dim" style="font-size:11px;margin-top:2px">~40 fights left vs Goblin</div><div class="bar" style="margin-top:6px;position:relative"><i style="width:92%;background:#c2483f"></i><b style="position:absolute;left:50%;top:-3px;width:2px;height:12px;background:#f3cd75"></b></div></div><span class="btn">Change</span></div></div>
`;
// ---- Equipment card = the Gear window locked to the Combat set: loadout tabs, stat boxes, doll, click a slot to pick from the bank ----
const LO=[['steel_sword','Loadout 1',1],['iron_sword','Loadout 2',0],[null,'Loadout 3',0]]; // Melee's 3: [weapon, name, worn]
const loTab=(l,sel)=>`<div style="display:flex;align-items:center;gap:6px;height:30px;padding:0 12px;border:1px solid ${sel?'#d9ad55':'#3e342b'};background:${sel?'#312922':'#161310'};font-size:12px;font-weight:700;color:${sel?'#f3cd75':'#a8977e'}">${l[0]?I(l[0],18):I('slot_weapon',18,'opacity:.3')}${l[1]}${l[2]?'<span class="dia" style="width:6px;height:6px;margin-left:2px"></span>':''}</div>`;
const statBox=(l,v)=>`<div style="width:84px;padding:5px 0;background:linear-gradient(#2b241e,#211b16);border:1px solid #5a4b3c;text-align:center"><div class="lbl" style="font-size:9px">${l}</div><b style="font-size:15px;color:#f3cd75">${v}</b></div>`;
const gslot=(it,sl,st='')=>`<div class="well" style="width:50px;height:50px;background:linear-gradient(#2b241e,#161310);${st}">${it?I(it,40):I('slot_'+sl,30,'opacity:.22')}${['top:-1px;left:-1px;border-width:2px 0 0 2px','top:-1px;right:-1px;border-width:2px 2px 0 0','bottom:-1px;left:-1px;border-width:0 0 2px 2px','bottom:-1px;right:-1px;border-width:0 2px 2px 0'].map(c=>`<i style="position:absolute;${c};width:7px;height:7px;border-style:solid;border-color:#d9ad55"></i>`).join('')}</div>`;
const DOLL1={cape:0,head:'steel_helmet',amulet:'iron_amulet',weapon:'steel_sword',body:'steel_platebody',shield:'steel_shield',gloves:'eelskin_gloves',legs:'steel_platelegs',ring:'gold_ring',ammo:0,boots:0,pocket:0};
const DOLL2={cape:0,head:'steel_helmet',amulet:'iron_amulet',weapon:'iron_sword',body:'iron_platebody',shield:'steel_shield',gloves:'eelskin_gloves',legs:'steel_platelegs',ring:0,ammo:0,boots:0,pocket:0};
const ORDER=[['cape','head','amulet'],['weapon','body','shield'],['gloves','legs','ring'],['ammo','boots','pocket']];
const doll=(d,pick)=>`<div style="display:grid;grid-template-columns:repeat(3,50px);gap:6px;justify-content:center;padding:8px 16px;background:#0d0b09;border:1px solid #3e342b;align-self:center">${ORDER.flat().map(sl=>gslot(d[sl],sl,sl==pick?'border-color:#f3cd75;box-shadow:0 0 12px rgba(243,205,117,.55)':'')).join('')}</div>`;
const gearCardOf=(edit,d,pick,stats)=>`<div class="bc dim" style="flex:1;min-width:0;padding:12px 14px;display:flex;flex-direction:column;gap:9px;position:relative">${minB(1)}
 <div style="text-align:center;font-size:11px;font-weight:700;letter-spacing:2px;color:#d9ad55">EQUIPMENT</div><div style="margin:-6px 60px 0">${rule}</div>
 <div style="display:flex;align-items:center;justify-content:center;gap:8px;margin-top:-2px">${I('melee',16)}<b style="font-size:12px;letter-spacing:1.5px;color:#f3cd75">MELEE LOADOUTS</b><span class="dim" style="font-size:11px">· 3 per style, follows the Attack style tab</span></div>
 <div style="display:flex;gap:6px;justify-content:center">${LO.map((l,i)=>loTab(l,i==edit)).join('')}</div>
 <div style="text-align:center;font-size:11px;${LO[edit][2]?'color:#a8977e':'color:#f3cd75'}">${LO[edit][2]?'Wearing Melee '+LO[edit][1]+' · worn when you fight Melee':'Editing Melee '+LO[edit][1]+' · you wear Loadout 1'}${LO[edit][2]?'':' <span class="sbtn" style="margin-left:6px">Wear</span>'}</div>
 <div style="display:flex;gap:6px;justify-content:center">${stats.map(x=>statBox(x[0],x[1])).join('')}</div>
 ${doll(d,pick)}
 <div style="display:flex;align-items:center;gap:10px;padding:6px 8px;background:#161310;border:1px solid #3e342b"><div class="well" style="width:36px;height:36px">${I('bread',28)}<span style="position:absolute;right:1px;bottom:-1px;font-size:9px;font-weight:700">×56</span></div><div style="flex:1"><div style="display:flex;align-items:center;gap:6px"><b style="font-size:12px">Food: Bread</b>${tag('HEALS +12','d')}</div><div class="dim" style="font-size:10px;margin-top:2px">Eats below 50% HP · ~40 fights left</div></div><span class="btn" style="height:24px;font-size:11px;padding:0 10px">Change</span></div></div>`;
const gearCard=gearCardOf(0,DOLL1,null,[['MAX HIT',24],['SPEED','2.4s'],['ACCURACY','+24'],['DEFENCE','+31']]);
const stance=(ic,n,t,sel)=>`<div class="box" style="flex:1;display:flex;align-items:center;gap:7px;padding:5px 8px;${sel?'border-color:#d9ad55;background:#312922':''}">${I(ic,22)}<div><b style="font-size:12px;${sel?'color:#f3cd75':''}">${n}</b><div class="dim" style="font-size:10px">${t}</div></div></div>`;
const bigSlot=(n)=>{const a=AB.find(x=>x[7]==n);if(a){const left=CD[n-1];return `<div style="display:flex;flex-direction:column;align-items:center;gap:4px;width:66px">${rIcon(a,46,left,!left)}<span style="font-size:10px;font-weight:700;color:${left?'#a8977e':'#f3cd75'};white-space:nowrap">${left?a[1]:'NEXT SWING'}</span></div>`}
 const lv=SLOTLV[n-1][1];return `<div style="display:flex;flex-direction:column;align-items:center;gap:4px;width:66px;opacity:.55"><div class="well" style="width:46px;height:46px;border-style:dashed;border-color:#3e342b">${I('lock',16)}</div><span style="font-size:10px;color:${PBL}">Prof ${lv}</span></div>`};
const styleTab=(ic,n,lv,sel,pts)=>`<div style="flex:1;display:flex;align-items:center;gap:8px;height:40px;padding:0 14px;border:1px solid ${sel?'#d9ad55':'#3e342b'};background:${sel?'#312922':'#1c1815'};${sel?'box-shadow:inset 0 -3px 0 #d9ad55':''};position:relative">${I(ic,24,sel?'':'opacity:.7')}<div><b style="font-size:13px;${sel?'color:#f3cd75':'color:#a8977e'}">${n}</b><div class="dim" style="font-size:10px">Level ${lv}</div></div>${pts?`<span class="badge" style="background:#d9ad55;color:#1c1408;top:-7px;right:-7px">${pts}</span>`:''}</div>`;
const stanceV=(ic,n,t,sel)=>`<div class="box" style="display:flex;align-items:center;gap:8px;padding:6px 10px;${sel?'border-color:#d9ad55;background:#312922':''}">${I(ic,22)}<b style="font-size:12px;width:70px;${sel?'color:#f3cd75':''}">${n}</b><span class="dim" style="font-size:11px">${t}</span>${sel?'<span class="dia" style="width:6px;height:6px;margin-left:auto"></span>':''}</div>`;
const tabsRow=`<div style="display:flex;align-items:center;gap:6px">${styleTab('melee','Melee',LV,1)}${styleTab('ranged','Ranged',12,0)}${styleTab('magic','Magic',9,0,1)}</div>`;
const treeBtn=`<span class="btn" style="position:relative;gap:6px;height:26px;font-size:11px">${I('melee',14)}Skill tree<span class="badge" style="background:#d9ad55;color:#1c1408">${EARNED-SPENT}</span></span>`;
const atkCard=`<div class="bc dim" style="flex:1;min-width:0;padding:12px 14px;position:relative;display:flex;flex-direction:column;gap:10px">${minB(1)}
 <div style="text-align:center;font-size:11px;font-weight:700;letter-spacing:2px;color:#d9ad55">ATTACK STYLE</div><div style="margin:-6px 60px 0">${rule}</div>
 <div style="display:flex;gap:6px">${styleTab('melee','Melee',LV,1)}${styleTab('ranged','Ranged',12,0)}${styleTab('magic','Magic',9,0,1)}</div>
 <div style="display:flex;align-items:center;gap:8px"><span class="dim" style="font-size:11px">${I('steel_sword',14,'vertical-align:-3px')} Wearing Melee Loadout 1 · a tab puts on that style's loadout</span><span style="margin-left:auto">${treeBtn}</span></div>
 <div><b style="font-size:11px;letter-spacing:2px;color:#d9ad55">STANCE</b><div style="display:flex;gap:6px;margin-top:6px">${stance('speed','Faster','+20% speed')}${stance('maxhit','Stronger','+25% damage',1)}${stance('evasion','Cautious','+25% defence')}</div></div>
 <div><div style="display:flex;align-items:center;gap:8px;margin-bottom:8px"><b style="font-size:11px;letter-spacing:2px;color:#d9ad55">ROTATION</b><span class="dim" style="font-size:11px">first ready fires next swing</span><span class="btn" style="margin-left:auto;height:24px;font-size:11px;padding:0 10px">Edit abilities</span></div>
  <div style="display:flex;gap:6px;align-items:flex-start;justify-content:space-between">${[1,2,3,4,5].map(bigSlot).join('')}</div></div>
 <div style="margin-top:auto;display:flex;justify-content:space-between;font-size:11px;padding-top:8px;border-top:1px solid #3e342b"><span class="dim">Abilities this fight <b style="color:#f3cd75">+31% DPS</b></span><span style="color:${PBL}">Proficiency ${PROF} · +18 / hit</span></div></div>`;
const headC=`<div style="display:flex;align-items:center;gap:14px;flex-shrink:0"><div class="frame" style="width:52px;height:52px">${I('combat',40)}</div><div><div style="font-size:26px;font-weight:800;line-height:1.1">Combat</div><div class="dim" style="font-size:12px;margin-top:2px">Combat 34 · Melee ${LV} · Ranged 12 · Magic 9 · Hitpoints 31</div></div></div>
 `;
const routeC=`${sec('ROUTE FROM TOWN')}<div style="display:flex;gap:40px;margin-top:-4px">${[['chicken','Town Outskirts'],['goblin','Goblin Woods'],['skeleton','Old Barrow'],['lock','Bandit Camp']].map((x,i)=>`<div style="display:flex;flex-direction:column;align-items:center;gap:4px;width:110px"><div class="well" style="width:48px;height:48px;${i==0?'border-color:#f3cd75':''}">${I(x[0],x[0]=='lock'?22:40)}</div><b style="font-size:12px">${x[1]}</b></div>`).join('')}</div>`;
const combatBody=headC+`${scene}<div style="display:flex;gap:14px;flex-shrink:0">${gearCard}${atkCard}</div>`+routeC;
S.push(chrome('combat',_st+combatBody+note('◀ NEW: rotation','left:262px;top:148px')+note('Food moved into Equipment; Food | Combat style cards gone · two even cards','left:20px;top:770px'),null,['goblin','Combat · Goblin','#c2483f',40]));


// ---- screen 3: every card collapsed: four even strips, two per row, same height, each with a one-line summary ----
const strip=(title,sum)=>`<div class="bc dim strip" style="flex:1;min-width:0;height:52px;padding:0 40px 0 14px;display:flex;align-items:center;gap:12px">${minB(0)}<b style="font-size:11px;letter-spacing:2px;color:#d9ad55;white-space:nowrap;width:118px">${title}</b><i style="width:1px;align-self:stretch;margin:12px 0;background:#3e342b"></i><div style="flex:1;min-width:0;display:flex;align-items:center;gap:8px;font-size:12px;white-space:nowrap;overflow:hidden">${sum}</div></div>`;
const sFood=`${I('bread',22)}<b>Bread</b><span class="dim">×56</span><div class="bar" style="width:110px;margin-left:8px"><i style="width:92%;background:#c2483f"></i></div><span class="dim" style="font-size:11px">37 / 40</span>`;
const sAtkFull=`${['melee','ranged','magic'].map((x,i)=>`<div class="well" style="width:30px;height:30px;${i?'opacity:.5':'border-color:#d9ad55'}">${I(x,22)}</div>`).join('')}<b style="color:#f3cd75;margin-left:4px">Melee</b><span class="dim">Level ${LV}</span><i style="width:1px;height:20px;background:#3e342b;margin:0 6px"></i>${I('maxhit',22)}<b>Stronger</b><i style="width:1px;height:20px;background:#3e342b;margin:0 6px"></i>${AB.slice(0,3).map((a,i)=>rIcon(a,30,CD[i],i==2)).join('')}<span style="font-size:10px;color:#f3cd75;font-weight:700">Rend next</span><span class="tag" style="font-size:10px;padding:0 6px;margin-left:auto">◆ ${EARNED-SPENT} PTS</span>`;
const sGear=`${LO.map((l,i)=>`<div class="well" style="width:30px;height:30px;${i?'opacity:.5':'border-color:#d9ad55'}">${l[0]?I(l[0],22):''}</div>`).join('')}<b style="margin-left:4px">Melee · Loadout 1</b><i style="width:1px;height:20px;background:#3e342b;margin:0 4px"></i>${I('bread',20)}<span class="dim">×56</span><div class="bar" style="width:70px"><i style="width:92%;background:#c2483f"></i></div>`;
const sAtkC=`${['melee','ranged','magic'].map((x,i)=>`<div class="well" style="width:30px;height:30px;${i?'opacity:.5':'border-color:#d9ad55'}">${I(x,22)}</div>`).join('')}<i style="width:1px;height:20px;background:#3e342b;margin:0 4px"></i>${I('maxhit',20)}${AB.slice(0,3).map((a,i)=>rIcon(a,30,CD[i],i==2)).join('')}<span class="tag" style="font-size:10px;padding:0 6px;margin-left:auto">◆ ${EARNED-SPENT}</span>`;
const sStyle=`${I('melee',22)}<b style="color:#f3cd75">Melee</b><span class="dim">Level ${LV}</span><span class="tag" style="font-size:10px;padding:0 6px;margin-left:auto">◆ ${EARNED-SPENT} PTS</span>`;
const sGear0=`${LO.map((l,i)=>`<div class="well" style="width:30px;height:30px;${i?'opacity:.5':'border-color:#d9ad55'}">${I(l[0],22)}</div>`).join('')}<b style="margin-left:4px">Loadout 1</b><span class="dim">Acc <b style="color:#efe3cc">+24</b> · Str <b style="color:#efe3cc">+18</b> · Def <b style="color:#efe3cc">+31</b></span>`;
const sAtk=`${I('maxhit',22)}<b style="color:#f3cd75">Stronger</b><i style="width:1px;height:20px;background:#3e342b;margin:0 4px"></i>${AB.slice(0,3).map((a,i)=>rIcon(a,30,CD[i],i==2)).join('')}<span style="font-size:10px;color:#f3cd75;font-weight:700">Rend next</span>`;
const collBody=headC+`${scene}<div style="display:flex;gap:14px;flex-shrink:0">${strip('EQUIPMENT',sGear)}${strip('ATTACK STYLE',sAtkC)}</div>`+routeC;
S.push(chrome('combat',_st+collBody+note('Both collapsed: two even strips · Equipment keeps loadout + food, Attack style keeps style, stance, cooldowns','left:20px;top:560px'),null,['goblin','Combat · Goblin','#c2483f',40]));

// ---- screen 4: editing Loadout 2 (bow) from the Combat panel; the weapon slot's picker lists the bank's weapons ----
const delta=(v,up)=>`<span style="font-size:10px;font-weight:700;padding:0 5px;border:1px solid ${up?'#4f6b3a':'#6b2e2a'};color:${up?'#9fd07a':'#e08078'};background:#0d0b09">${v}</span>`;
const pRow=(ic,n,sub,tags,btn,cur)=>`<div style="display:flex;align-items:center;gap:10px;padding:6px 8px;background:${cur?'#312922':'#26201b'};border:1px solid ${cur?'#d9ad55':'#3e342b'}"><div class="well" style="width:40px;height:40px">${I(ic,32)}</div><div style="flex:1;min-width:0"><b style="font-size:13px">${n}</b><div style="display:flex;gap:4px;margin-top:3px;align-items:center">${tags}<span class="dim" style="font-size:10px;margin-left:4px">${sub}</span></div></div>${btn}</div>`;
const picker=`<div class="bc" style="position:absolute;z-index:8;left:420px;top:230px;width:430px;padding:12px;display:flex;flex-direction:column;gap:6px;box-shadow:0 10px 40px rgba(0,0,0,.8)">
 <div style="display:flex;align-items:center;gap:8px"><b style="font-size:11px;letter-spacing:2px;color:#d9ad55">WEAPON</b><span class="dim" style="font-size:11px">Melee Loadout 2 · swords from your bank</span><div class="ib" style="width:26px;height:26px;margin-left:auto">${I('icon_close',14)}</div></div>
 ${pRow('iron_sword','Iron sword','in this loadout','','<span class="sbtn dan">Remove</span>',1)}
 ${pRow('steel_sword','Steel sword','in Melee Loadout 1 · shared',`${delta('Acc +4',1)}${delta('Str +4',1)}`,'<span class="sbtn">Equip</span>')}
 ${pRow('bronze_sword','Bronze sword','×1 in bank',`${delta('Acc −5')}${delta('Str −3')}`,'<span class="sbtn">Equip</span>')}
 <div class="dim" style="font-size:11px;text-align:center;margin-top:2px">Bows and staves go in the Ranged and Magic loadouts</div></div>`;
const gear2=gearCardOf(1,DOLL2,'weapon',[['MAX HIT',19],['SPEED','2.0s'],['ACCURACY','+30'],['DEFENCE','+22']]);
const pickBody=headC+`${scene}<div style="display:flex;gap:14px;flex-shrink:0">${gear2}${atkCard}</div>`+routeC;
S.push(chrome('combat',_st+`<div style="margin-top:-300px;display:flex;flex-direction:column;gap:12px">${pickBody}</div>`+picker+note('Scrolled down · editing Melee Loadout 2 (not worn): the picker only lists swords','left:20px;top:770px'),null,['goblin','Combat · Goblin','#c2483f',40]));

// ---- screen 3: proficiency window ----
const mRow=(lv,txt,ic)=>{const got=PROF>=lv,nx=!got&&lv==nextAb[3];return `<div style="display:flex;align-items:center;gap:12px;padding:6px 12px;background:${nx?'#312922':got?'#1f1a15':'#161310'};border:1px solid ${nx?'#d9ad55':got?'#5a4b3c':'#3e342b'};${got||nx?'':'opacity:.6'}">
 <span style="width:46px;display:flex;justify-content:center">${ptag(lv,!got&&!nx)}</span>${I(ic,22)}
 <span style="flex:1;font-size:13px;font-weight:${got||nx?700:500};color:${got?'#efe3cc':nx?'#f3cd75':'#a8977e'}">${txt}</span>
 ${got?`<span style="display:flex;align-items:center;gap:6px;font-size:10px;font-weight:800;letter-spacing:1.5px;color:#79a85a"><span class="dia" style="background:#79a85a"></span>UNLOCKED</span>`:nx?`<span style="font-size:11px;color:#f3cd75;font-weight:700">${lv-PROF} to go</span>`:I('lock',14)}</div>`};
const MS=[...AB.map(a=>[a[3],'Ability: '+a[1],a[2]]),[20,'Rotation slot 3','icon_plus'],[50,'Rotation slot 4','icon_plus'],[90,'Rotation slot 5','icon_plus'],[99,'Melee proficiency cape','melee']].sort((a,b)=>a[0]-b[0]);
const win=`<div style="position:absolute;inset:0;background:rgba(5,4,3,.72);z-index:4"></div>
<div class="bc" style="position:absolute;z-index:5;left:50%;top:50%;transform:translate(-50%,-50%);width:620px;padding:0 0 16px;display:flex;flex-direction:column;gap:10px;box-shadow:0 10px 40px rgba(0,0,0,.7)">
 <div style="display:flex;align-items:center;justify-content:center;position:relative;padding:12px 0 2px">${plank('◆ MELEE PROFICIENCY ◆')}<div class="ib" style="width:30px;height:30px;position:absolute;right:12px;top:14px">${I('icon_close',16)}</div></div>
 <div style="padding:0 20px;display:flex;flex-direction:column;gap:10px">
 <div style="display:flex;align-items:center;gap:14px"><div class="frame" style="width:60px;height:60px;border-color:#5a82be"><b style="font-size:24px;color:${PBL}">${PROF}</b></div>
  <div style="flex:1"><div class="bar" style="height:10px;border-color:#3e5a80"><i style="width:62%;background:${PB}"></i></div>
  <div style="display:flex;justify-content:space-between;font-size:12px;margin-top:5px"><span>Every melee hit that lands gives proficiency (more vs stronger enemies)</span><span class="dim">99 max</span></div></div></div>
 ${sec('UNLOCKS','abilities and rotation slots')}
 <div style="display:flex;flex-direction:column;gap:4px;margin-top:-4px">${MS.map(m=>mRow(m[0],m[1],m[2])).join('')}</div></div></div>`;
S.push(chrome('melee',_st+headBlock+`<div style="display:flex;gap:12px;flex:1;min-height:0">${treeCard}${abCard}</div>`+win,null,['goblin','Combat · Goblin','#c2483f',40]));
