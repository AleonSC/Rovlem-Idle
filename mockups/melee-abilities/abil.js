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

const _st=`<style>.ib.sm{width:32px;height:32px}.content{gap:12px}</style>`;
S.push(chrome('melee',_st+headBlock+`<div style="display:flex;gap:12px;flex:1;min-height:0">${treeCard}${abCard}</div>`
 +note('◀ NEW: PROFICIENCY BAR','left:740px;top:96px')+note('◀ NEW','right:210px;top:160px'),null,['goblin','Combat · Goblin','#c2483f',40]));

// ---- screen 2: the fight, with the rotation playing out ----
const hp=(p,c)=>`<div class="bar" style="height:10px;border-color:#5a4b3c"><i style="width:${p}%;background:${c}"></i></div>`;
const cdSlot=(a,left,state)=>`<div style="display:flex;flex-direction:column;align-items:center;gap:4px;width:70px"><div class="frame" style="width:54px;height:54px;${state=='next'?'box-shadow:0 0 14px rgba(243,205,117,.6);border-color:#f3cd75':state=='cd'?'border-color:#8a6a2c':''}">${I(a[2],38,state=='cd'?'filter:brightness(.45)':'')}${state=='cd'?`<div style="position:absolute;left:0;right:0;bottom:0;height:${left/a[4]*100}%;background:rgba(0,0,0,.55)"></div><b style="position:absolute;font-size:15px;color:#efe3cc;text-shadow:0 1px 0 #000">${left}s</b>`:''}<span class="ft">${tag(a[7])}</span></div><span style="font-size:10px;font-weight:700;color:${state=='next'?'#f3cd75':'#a8977e'}">${state=='next'?'NEXT SWING':state=='cd'?a[1]:'READY'}</span></div>`;
const fighter=(img,name,lv,p,c,flip)=>`<div style="display:flex;flex-direction:column;align-items:center;gap:10px;width:250px"><div style="width:100%;background:rgba(13,11,9,.85);border:1px solid #8a6a2c;padding:6px 8px;display:flex;flex-direction:column;gap:4px"><div style="display:flex;align-items:center;gap:8px"><b style="font-size:14px">${name}</b>${tag(lv,'d')}<span style="margin-left:auto;font-size:11px;color:#a8977e">${p}% HP</span></div>${hp(p,c)}</div>${I(img,160,flip?'transform:scaleX(-1)':'')}</div>`;
const log=[['heavy','Heavy Strike','hit for <b style="color:#f3cd75">48</b>'],['steel_sword','Attack','hit for 21'],['bash','Shield Bash','<b style="color:#f3cd75">stunned</b> the Goblin'],['steel_sword','Attack','missed']];
const fightBody=`${phead('COMBAT')}<div class="bc" style="padding:6px;flex-shrink:0"><div style="height:400px;background:url(bg_melee.png) center bottom/cover;image-rendering:pixelated;display:flex;align-items:flex-end;justify-content:space-between;padding:0 90px 10px;position:relative">
 ${fighter('knight','You','LV 34',72,'#79a85a')}<div style="position:absolute;right:330px;top:290px;display:flex;flex-direction:column;align-items:center;gap:4px"><span class="tag" style="font-size:11px">HEAVY STRIKE</span><span style="font-size:30px;font-weight:800;color:#f3cd75;text-shadow:0 2px 0 #000,0 0 6px #000">48</span></div>${fighter('goblin','Goblin','LV 12',31,RED,1)}
 <div style="position:absolute;top:120px;right:96px">${tag('STUNNED · skips 1 attack','d')}</div></div></div>
 <div style="display:flex;gap:12px">
  <div class="bc" style="flex:1;padding:12px 14px"><div style="display:flex;align-items:center;gap:8px;margin-bottom:12px"><b style="font-size:11px;letter-spacing:2px;color:#d9ad55">ROTATION</b><span class="dim" style="font-size:11px">the first ready ability fires on your next swing</span><span class="btn" style="margin-left:auto;height:24px;font-size:11px;padding:0 10px">Edit</span></div>
   <div style="display:flex;gap:10px;align-items:flex-start">${cdSlot(AB[0],5,'cd')}${cdSlot(AB[1],13,'cd')}${cdSlot(AB[2],0,'next')}<div style="flex:1"></div>
   <div style="width:260px;display:flex;flex-direction:column;gap:4px;font-size:11px">${log.map(l=>`<div style="display:flex;align-items:center;gap:6px;padding:3px 6px;background:#161310;border:1px solid #3e342b">${I(abById(l[0])?abById(l[0])[2]:l[0],14)}<b>${l[1]}</b><span class="dim">${l[2]}</span></div>`).join('')}</div></div></div>
  <div class="bc dim" style="width:300px;padding:12px 14px;font-size:12px;display:flex;flex-direction:column;gap:6px"><b style="font-size:11px;letter-spacing:2px;color:#d9ad55">THIS FIGHT</b>
   <div style="display:flex;justify-content:space-between"><span>Swing</span><b>2.4s</b></div>
   <div style="display:flex;justify-content:space-between"><span>Max hit</span><b>24</b></div>
   <div style="display:flex;justify-content:space-between"><span>Abilities in DPS</span><b style="color:#f3cd75">+31%</b></div>
   <div style="display:flex;justify-content:space-between"><span>Proficiency</span><b style="color:${PBL}">+18 / hit</b></div>
   <div class="bar" style="height:6px;border-color:#3e5a80;margin-top:2px"><i style="width:62%;background:${PB}"></i></div></div></div>`;
S.push(chrome('melee',_st+fightBody+note('Rend fires next: Heavy Strike and Shield Bash are cooling down','left:20px;top:730px'),null,['goblin','Combat · Goblin','#c2483f',40]));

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
