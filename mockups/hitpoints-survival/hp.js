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

 // ---- Vitals: one compact row (HP bar first) ----
 const vital=(ic,label,val,sub,bonus,unit='')=>`<div class="box" style="flex:1;min-width:0;padding:6px 8px;display:flex;align-items:center;gap:8px;background:#1f1a15">
   <div class="well" style="width:32px;height:32px">${I(ic,24)}</div>
   <div style="min-width:0"><div class="lbl" style="font-size:9px">${label}</div><div style="font-size:16px;font-weight:800;color:#f3cd75;line-height:1.15;white-space:nowrap">${val}<span style="font-size:10px;color:#a8977e;font-weight:600">${unit}</span></div>
   <div style="font-size:10px;white-space:nowrap"><span class="dim">${sub}</span>${bonus?` <span style="color:${GOOD};font-weight:700">${bonus}</span>`:''}</div></div></div>`;
 const pct=cur/maxHp*100;
 const hpBox=`<div class="box" style="flex:1.7;min-width:0;padding:6px 10px;background:#1f1a15;display:flex;flex-direction:column;justify-content:center;gap:4px">
   <div style="display:flex;align-items:baseline;gap:6px"><span class="lbl" style="font-size:9px">HP</span><b style="font-size:16px;color:#f3cd75">${n(Math.round(cur))}</b><span class="dim" style="font-size:11px">/ ${n(maxHp)}</span><span class="dim" style="margin-left:auto;font-size:10px">${o.fight?'fighting':'full'}</span></div>
   <div style="position:relative;height:10px;background:#0d0b09;border:1px solid #8a6a2c"><i style="position:absolute;left:0;top:0;bottom:0;width:${pct}%;background:${pct<25?'#8a2a24':RED}"></i><i style="position:absolute;top:-2px;bottom:-2px;left:${eat}%;width:2px;background:#f3cd75"></i></div></div>`;
 const vitals=`<div class="bc" style="padding:10px 12px;flex-shrink:0;display:flex;gap:8px;align-items:stretch">
   <div style="writing-mode:vertical-rl;transform:rotate(180deg);font-size:10px;font-weight:700;letter-spacing:2px;color:#d9ad55;text-align:center">VITALS</div>
   ${hpBox}
   ${vital('regen','REGEN',regen.toFixed(1),'0.5%/s',r(1)?'+'+(15*r(1))+'%':'',' HP/s')}
   ${vital('steel_shield','DMG TAKEN',dmg?'−'+dmg+'%':'—','Hardy','')}
   ${vital('pike','FOOD HEALS',n(foodHeal),'Pike '+n(food),r(4)?'+'+(6*r(4))+'%':'')}
   ${vital('bread','AUTO-EAT',eat+'%','of max HP',r(5)?'+'+(3*r(5))+'%':'')}
   ${vital('icon_time','KNOCK-OUT',ko+'s','60s base',r(2)?'−'+(8*r(2))+'s':'')}
   ${vital('combat','COMBAT LV','+'+(o.lv*0.3).toFixed(1),'30% of HP lv','')}
  </div>`;

 // ---- Tree: node graph (root, gold branch lines, nodes, side sockets) + detail panel ----
 const VAL=[3,15,8,2,6,3,6,4,4];
 const sel=o.sel, nextPt=(Math.floor(o.lv/3)+1)*3;
 const W=770, X=[W/6,W/2,5*W/6], Y=[146,266,386], NS=60; // node centres
 const openN=i=>i<3||r(i-3)>=3, canN=i=>openN(i)&&r(i)<5&&free>0;
 const dias=(k,sz=5,g=4)=>[0,1,2,3,4].map(j=>`<span class="dia" style="width:${sz}px;height:${sz}px;margin:0 ${g/2}px;${j<k?'':'background:#3e342b'}"></span>`).join('');
 const node=i=>{const t=TREE[i],op=openN(i),x=X[i%3],y=Y[Math.floor(i/3)],isSel=i===sel,rk=r(i),mx=rk>=5;
  return `<div style="position:absolute;left:${x-NS/2}px;top:${y-NS/2}px;width:${NS}px;height:${NS}px;background:#0d0b09;border:2px solid ${isSel?'#f3cd75':op?(rk?'#d9ad55':'#8a6a2c'):'#3e342b'};${isSel?'outline:2px solid #8a6a2c;outline-offset:3px;':''}display:flex;align-items:center;justify-content:center">
    <span style="${op?'':'filter:grayscale(1) brightness(.45)'};display:flex">${I(t[0],46)}</span>
    ${op?'':`<span style="position:absolute;display:flex">${I('lock',18)}</span>`}
    ${canN(i)?`<span style="position:absolute;top:-8px;right:-8px;width:18px;height:18px;background:#d9ad55;border:1px solid #f3cd75;display:flex;align-items:center;justify-content:center">${I('icon_plus',12)}</span>`:''}
    ${mx?'<span class="dia" style="position:absolute;top:-5px;left:50%;margin-left:-4px;width:8px;height:8px"></span>':''}</div>
   <div style="position:absolute;left:${x-90}px;top:${y+NS/2+5}px;width:180px;text-align:center;font-size:13px;font-weight:700;color:${op?'#efe3cc':'#6f6352'}">${t[1]}</div>
   <div style="position:absolute;left:${x-60}px;top:${y+NS/2+25}px;width:120px;display:flex;justify-content:center">${dias(rk)}</div>`};
 const vline=(x,y1,y2,on)=>`<div style="position:absolute;left:${x-1}px;top:${y1}px;height:${y2-y1}px;width:0;border-left:2px ${on?'solid #d9ad55':'dashed #4a3f33'}"></div>`;
 const hline=(x1,x2,y,on)=>`<div style="position:absolute;left:${x1}px;top:${y-1}px;width:${x2-x1}px;height:0;border-top:2px ${on?'solid #d9ad55':'dashed #4a3f33'}"></div>`;
 const socket=(x,y)=>`<div style="position:absolute;left:${x-15}px;top:${y-15}px;width:30px;height:30px;border:2px dashed #5a4b3c;transform:rotate(45deg)"></div>`;
 let g='';
 // root and the bar across the branches
 g+=`<div style="position:absolute;left:${W/2-32}px;top:0;width:64px;height:64px;background:#0d0b09;border:2px solid ${RED};outline:1px solid #5a4b3c;outline-offset:3px;display:flex;align-items:center;justify-content:center">${I('hitpoints',46)}</div>`;
 g+=vline(W/2,68,82,1)+hline(X[0],X[2],82,1);
 for(let c=0;c<3;c++){g+=vline(X[c],82,Y[0]-NS/2,1);g+=`<div style="position:absolute;left:${X[c]+10}px;top:88px;font-size:10px;font-weight:700;letter-spacing:2px;color:#d9ad55">${BR[c]}</div>`;
  g+=vline(X[c],Y[0]+NS/2+38,Y[1]-NS/2,r(c)>=3)+vline(X[c],Y[1]+NS/2+38,Y[2]-NS/2,r(c+3)>=3);}
 // side sockets (later), as in the style trees
 [[0,0,-1],[1,1,1],[1,2,1],[2,0,-1],[2,1,-1]].forEach(([row,c,d])=>{const x=X[c],y=Y[row],sx=x+d*100;g+=(d<0?hline(sx+16,x-NS/2,y,0):hline(x+NS/2,sx-16,y,0))+socket(sx,y);});
 for(let i=0;i<9;i++)g+=node(i);
 const legend=`<div style="position:absolute;left:10px;bottom:0;display:flex;gap:18px;align-items:center;font-size:11px;color:#a8977e">
   <span style="display:flex;align-items:center;gap:6px"><span style="width:10px;height:10px;border:1px dashed #5a4b3c;transform:rotate(45deg)"></span>Side node socket (later)</span>
   <span style="display:flex;align-items:center;gap:6px"><i style="width:18px;height:3px;background:#d9ad55"></i>Open path</span>
   <span style="display:flex;align-items:center;gap:6px"><i style="width:18px;border-top:2px dashed #4a3f33"></i>Needs 3 ranks above</span></div>`;
 // detail panel for the selected node
 const t=TREE[sel],rk=r(sel),op=openN(sel),can=canN(sel),per=t[2],tot=k=>per.replace(/\d+/,VAL[sel]*k);
 const opensIdx=sel+3<9?sel+3:-1;
 const row=(a,b,c='#efe3cc')=>`<div style="display:flex;justify-content:space-between;font-size:13px;padding:5px 0"><span class="dim">${a}</span><b style="color:${c}">${b}</b></div>`;
 const detail=`<div class="bc" style="width:330px;flex-shrink:0;padding:18px 20px;display:flex;flex-direction:column;align-items:center">
   <div class="lbl" style="color:#d9ad55;letter-spacing:2px">${BR[sel%3]} · TIER ${Math.floor(sel/3)+1}</div>
   <div style="margin-top:14px;width:96px;height:96px;background:#0d0b09;border:2px solid #d9ad55;display:flex;align-items:center;justify-content:center;${op?'':'filter:grayscale(1) brightness(.6)'}">${I(t[0],72)}</div>
   <div style="margin-top:12px;font-size:22px;font-weight:800">${t[1]}</div>
   <div style="margin-top:8px;display:flex;align-items:center;gap:8px">${dias(rk,8,6)}<b style="font-size:13px;color:#a8977e">${rk} / 5</b></div>
   <div style="margin-top:8px;font-size:14px;text-align:center">${per.replace(/([+−]?\d+%?s?)/,'<b style="color:#f3cd75">$1</b>')} per rank</div>
   <div style="width:100%;margin:14px 0 8px">${rule}</div>
   <div style="width:100%">${row('Now',rk?tot(rk):tot(0))}${rk<5?row('Next rank',tot(rk+1),GOOD):row('Next rank','Maxed','#f3cd75')}${opensIdx>=0?row('Opens',TREE[opensIdx][1]+' at rank 3'):row('Opens','—')}
    ${op?'':row('Needs',TREE[sel-3][1]+' rank 3','#e0675e')}</div>
   <div style="margin-top:auto;display:flex;flex-direction:column;align-items:center;gap:8px">
    ${can?ribbon('+ RANK',260):`<span class="btn" style="width:240px;height:38px;font-size:13px;letter-spacing:2px;color:#6f6352;border-color:#3e342b">+ RANK</span>`}
    <span class="dim" style="font-size:12px">${free?free+' point'+(free>1?'s':'')+' to spend':op?'No points: next at level '+nextPt:'Needs '+TREE[sel-3][1]+' rank 3'}</span></div></div>`;
 const tree=`<div class="bc" style="flex:1;min-height:0;padding:14px 16px;display:flex;flex-direction:column">
   <div style="display:flex;align-items:center;gap:12px">${sec('SURVIVAL TREE').replace('margin:0 0 8px','margin:0')}</div>
   <div style="display:flex;align-items:center;gap:12px;margin:8px 0 6px"><span class="tag ${free?'':'d'}" style="font-size:12px;padding:2px 10px;${free?'':'color:#a8977e'}">${free?free:'NO'} POINT${free==1?'':'S'} TO SPEND</span><span class="dim" style="font-size:12px">${earned} earned · ${spent} spent · 1 point every 3 Hitpoints levels · click a node to see it</span><span class="btn" style="margin-left:auto;height:24px;font-size:11px;padding:0 10px;background:transparent">Reset</span></div>
   <div style="flex:1;display:flex;gap:14px;min-height:0">
    <div style="position:relative;width:${W}px;height:486px;flex-shrink:0">${g}${legend}</div>
    ${detail}</div></div>`;
 return headBlock+vitals+tree;
}

// 1: mid-game, out of a fight, 1 point free.
S.push(chrome('hitpoints',_st+page({lv:31,ranks:[3,3,0,2,1,0,0,0,0],sel:4}),null,['rock_copper','Mining · Copper Rock','#b9824e',62]));
// 2: in a fight, HP dropping, deeper tree.
S.push(chrome('hitpoints',_st+page({lv:52,ranks:[5,3,1,4,3,0,1,0,0],hp:1450,fight:1,sel:5}),null,['troll','Combat · Troll','#c2483f',55]));
