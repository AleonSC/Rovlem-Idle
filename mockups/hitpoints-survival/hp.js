// Hitpoints page mockup: Vitals on top (what your Hitpoints level does for you right now), then a Survival skill tree
// (1 point per 3 Hitpoints levels, like the style trees). Icons in the tree are stand-ins from existing art.
const RED='#c2483f', GOOD='#79a85a';
combatSk[3][2]=31; // sidebar: Hitpoints 31
// Branches (columns) and talents: [icon, name, per-rank text, max rank]. Row 2 needs 3 ranks in the box above.
const BR=['ENDURANCE','RECOVERY','GRIT'];
const TREE=[
 ['hitpoints','Thick Hide','+3% max HP',5],          ['regen','Steady Breath','+15% HP regen',5],         ['icon_time','Shake It Off','−8s knock-out time',5],
 ['steel_shield','Hardy','−2% damage taken',5],      ['pike','Hearty Appetite','+6% healing from food',5], ['bread','Watchful','Auto-eat 3% sooner',5],
 ['titan_heart','Last Stand','−6% damage taken under 25% HP',5], ['salmon','Light Eater','4% chance a bite isn’t used',5], ['pet_hitpoints','Undying','4% to survive a killing blow, once a fight,',5],
];
const note=(t,st)=>`<div style="position:absolute;${st};z-index:6;pointer-events:none"><span style="background:${RED};color:#fff;font-size:10px;font-weight:800;letter-spacing:1px;padding:2px 6px;border:1px solid #000;white-space:nowrap">${t}</span></div>`;
const phead=t=>`<div style="display:flex;justify-content:center;margin-bottom:10px">${plank('◆ '+t+' ◆')}</div>`;
const _st=`<style>.ib.sm{width:32px;height:32px}.content{gap:12px}</style>`;
const n=v=>v.toLocaleString('en-US');

function page(o){
 combatSk[3][2]=o.lv;
 // o: {lv, ranks[9], hp, fight}
 const earned=Math.floor(o.lv/3), spent=o.ranks.reduce((a,b)=>a+b,0), free=earned-spent;
 const r=i=>o.ranks[i];
 const baseHp=o.lv*100, maxHp=Math.round(baseHp*(1+0.03*r(0)));
 const regenMul=1+0.15*r(1), regen=maxHp*0.005*regenMul;
 const dmg=2*r(3), food=1150, foodHeal=Math.round(food*(1+0.06*r(4))), eat=40+3*r(5), ko=60-8*r(2);
 const cur=o.hp==null?maxHp:o.hp;

 const headBlock=`<div style="display:flex;gap:16px;align-items:center;flex-shrink:0">
  <div class="frame" style="width:96px;height:96px;border-color:${COL.hitpoints};margin:10px 0">${I('hitpoints',76)}<span class="ft">${tag('LV '+o.lv)}</span><span style="position:absolute;bottom:-12px;left:50%;transform:translateX(-50%)"><span class="tag" style="font-size:12px;padding:1px 12px;letter-spacing:2px">HITPOINTS</span></span></div>
  <div style="flex:1;display:flex;flex-direction:column;gap:5px">
   <div style="display:flex;gap:12px;font-size:12px;align-items:center">${I('icon_xp',12)}<b style="color:#f3cd75">${n(o.lv*190)} / ${n(o.lv*260)} XP</b><span class="dim">· next skill point at LV ${(Math.floor(o.lv/3)+1)*3}</span></div>
   <div class="bar" style="height:9px;border-color:#8a6a2c"><i style="width:44%;background:${COL.hitpoints}"></i></div>
   <div class="dim" style="font-size:12px">Trains while you fight: half the XP your style gets, from every point of damage you deal.</div>
  </div>
  <div style="display:flex;gap:6px;align-self:flex-start;margin-top:14px"><div class="ib sm">${I('icon_about',20)}</div></div></div>`;

 // ---- Vitals ----
 const vital=(ic,label,val,base,bonus,unit='')=>`<div class="box" style="flex:1;min-width:0;padding:8px 10px;display:flex;align-items:center;gap:10px;background:#1f1a15">
   <div class="well" style="width:36px;height:36px">${I(ic,28)}</div>
   <div style="min-width:0"><div class="lbl">${label}</div><div style="font-size:18px;font-weight:800;color:#f3cd75;line-height:1.15">${val}<span style="font-size:11px;color:#a8977e;font-weight:600">${unit}</span></div>
   <div style="font-size:10px;white-space:nowrap"><span class="dim">${base}</span>${bonus?` <span style="color:${GOOD};font-weight:700">${bonus}</span>`:''}</div></div></div>`;
 const pct=cur/maxHp*100;
 const vitals=`<div class="bc" style="padding:14px 18px;flex-shrink:0">${sec('VITALS')}
  <div style="display:flex;align-items:center;gap:10px;margin:-2px 0 10px">
   ${I('hitpoints',20)}<div style="flex:1;position:relative;height:22px;background:#0d0b09;border:1px solid #8a6a2c"><i style="position:absolute;left:0;top:0;bottom:0;width:${pct}%;background:${pct<25?'#8a2a24':RED}"></i>
    ${pct<100?`<i style="position:absolute;top:0;bottom:0;left:${eat}%;width:2px;background:#f3cd75"></i>`:''}
    <span style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-size:12px;font-weight:800;text-shadow:0 1px 0 #000">${n(Math.round(cur))} / ${n(maxHp)} HP</span></div>
   <span class="dim" style="font-size:11px;width:150px">${o.fight?`<span style="color:#f3cd75">▏</span>auto-eats at ${eat}%`:'Full · not fighting'}</span></div>
  <div style="display:flex;gap:8px">
   ${vital('hitpoints','MAX HP',n(maxHp),n(baseHp)+' base',r(0)?'+'+(3*r(0))+'%':'')}
   ${vital('regen','REGEN',regen.toFixed(1),'0.5% of max/s',r(1)?'+'+(15*r(1))+'%':'',' HP/s')}
   ${vital('steel_shield','DMG TAKEN',dmg?'−'+dmg+'%':'—','from Hardy','')}
   ${vital('pike','FOOD HEALS',n(foodHeal),'Pike '+n(food),r(4)?'+'+(6*r(4))+'%':'',' HP')}
   ${vital('bread','AUTO-EAT AT',eat+'%','of max HP',r(5)?'+'+(3*r(5))+'%':'')}
   ${vital('icon_time','KNOCK-OUT',ko+'s','60s base',r(2)?'−'+(8*r(2))+'s':'')}
   ${vital('combat','COMBAT LV','+'+(o.lv*0.3).toFixed(1),'30% of Hitpoints','')}
  </div></div>`;

 // ---- Tree: the in-game SkillTree layout (SkillTree.cs + modal.uss .talent) ----
 const VAL=[3,15,8,2,6,3,6,4,4];
 const tot=(i,k)=>TREE[i][2].replace(/\d+/,VAL[i]*k);
 const tile=(i)=>{const t=TREE[i],rk=r(i),need=i>=3?i-3:-1,open=need<0||r(need)>=3,can=open&&rk<t[3]&&free>0,max=rk>=t[3];
  const edge=max?'#f3cd75':can?'#d9ad55':rk?'#8a6a2c':'#3e342b';
  return `<div style="position:relative;box-sizing:border-box;height:104px;padding:7px 10px 8px;border:1px solid ${edge};background:${max?'#312922':'#26201b'};${open?'':'opacity:.55'}">
   ${max?'<span class="dia" style="position:absolute;top:-4px;left:50%;margin-left:-4px;width:8px;height:8px"></span>':''}
   <div style="display:flex;align-items:center;justify-content:space-between"><div class="well" style="width:40px;height:40px;${max?'border-color:#d9ad55':''}">${I(t[0],32)}</div>
    <span class="tag ${rk?'':'d'}" style="font-size:10px;padding:0 6px;${rk?'':'color:#a8977e;border-color:#3e342b'}">${rk} / ${t[3]}</span></div>
   <div style="margin-top:4px;font-size:13px;font-weight:700">${t[1]}</div>
   <div style="margin-top:2px;font-size:11px;color:${rk?'#a9c3e0':'rgba(239,227,204,.6)'}">${rk?tot(i,rk):t[2]+' per rank'}</div>
   ${open?'':`<div style="margin-top:4px;font-size:11px;color:#e0675e">Needs ${TREE[need][1]} 3</div>`}</div>`};
 const link=(on)=>`<div style="height:14px;position:relative;display:flex;align-items:center;justify-content:center"><i style="position:absolute;top:0;bottom:0;left:50%;width:2px;margin-left:-1px;background:${on?'#8a6a2c':'#3e342b'}"></i><span style="width:6px;height:6px;transform:rotate(45deg);background:${on?'#8a6a2c':'#3e342b'};position:relative"></span></div>`;
 const col=c=>`<div style="width:31%;display:flex;flex-direction:column"><div class="lbl" style="text-align:center;color:#d9ad55;letter-spacing:2px;margin-bottom:6px">${BR[c]}</div>${tile(c)}${link(r(c)>=3)}${tile(c+3)}${link(r(c+3)>=3)}${tile(c+6)}</div>`;
 const nextPt=(Math.floor(o.lv/3)+1)*3;
 const tree=`<div class="bc" style="flex:1;padding:14px 18px;display:flex;flex-direction:column">${sec('SKILL TREE')}
  <div style="display:flex;align-items:center;margin-top:4px">
   <div class="frame" style="width:52px;height:52px">${I('hitpoints',40)}</div>
   <div style="flex:1;margin-left:14px"><span class="tag ${free?'':'d'}" style="${free?'':'color:#a8977e'}">${free?free:'NO'} POINT${free==1?'':'S'} TO SPEND</span>
    <div class="dim" style="font-size:12px;margin-top:5px">Level ${o.lv}  ·  ${spent} spent  ·  next point at level ${nextPt}</div></div>
   <span class="btn" style="height:24px;font-size:11px;padding:0 10px;background:transparent">Reset</span></div>
  <div style="display:flex;align-items:center;margin:8px 0 8px"><span class="dia" style="width:6px;height:6px;margin:0 8px 0 1px;background:#79a85a"></span><span style="font-size:12px;color:#79a85a">Active: works whichever style you fight with.</span></div>
  <div style="display:flex;justify-content:space-between">${[0,1,2].map(col).join('')}</div></div>`;
 return headBlock+vitals+`<div style="display:flex;gap:12px;flex:1;min-height:0">${tree}</div>`;
}

// 1: mid-game, out of a fight, 1 point free.
S.push(chrome('hitpoints',_st+page({lv:31,ranks:[3,3,0,2,1,0,0,0,0]}),null,['rock_copper','Mining · Copper Rock','#b9824e',62]));
// 2: in a fight, HP dropping, deeper tree.
S.push(chrome('hitpoints',_st+page({lv:52,ranks:[5,3,1,4,3,0,1,0,0],hp:1450,fight:1}),null,['troll','Combat · Troll','#c2483f',55]));
