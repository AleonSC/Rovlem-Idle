// Butchery mockup (Cooking): animals from the bank become raw meat, with a chance of double meat.
const CC='#d99a3f', LV=41;
// id, name, lv, meat, meatName, meatN, extras, secs, xp, held, dish, dishName, heal, cookXp, cookSecs, fish at that level
const AN=[
 ['hen','Hen',1,'raw_chicken','Raw Chicken',2,[['bones',1]],2.5,15,14,'roast_chicken','Roast Chicken',32,12,2.0,'Shrimp 28'],
 ['duck','Duck',10,'raw_duck','Raw Duck',2,[['bones',1]],2.8,24,6,'roast_duck','Roast Duck',50,18,2.2,'Perch 46'],
 ['rabbit','Rabbit',20,'raw_rabbit','Raw Rabbit',3,[['bones',1]],3.0,36,3,'rabbit_stew','Rabbit Stew',76,26,2.5,'Trout 70'],
 ['goat','Goat',40,'raw_goat','Raw Goat',4,[['bones',2]],3.5,70,2,'goat_curry','Goat Curry',130,40,3.0,'Salmon 120'],
 ['sheep','Sheep',46,'raw_mutton','Raw Mutton',5,[['bones',2]],3.6,85,0,'mutton_chop','Mutton Chop',150,46,3.1,'Pike 140'],
 ['pig','Pig',54,'raw_pork','Raw Pork',6,[['bones',2]],3.8,100,0,'pork_roast','Pork Roast',172,54,3.3,'Catfish 170'],
 ['cow','Cow',60,'raw_beef','Raw Beef',8,[['bones',3],['hide_leather',1]],4.2,140,0,'beef_steak','Beef Steak',196,60,3.5,'Glimmerfin 180'],
 ['yak','Yak',72,'raw_yak','Raw Yak',10,[['bones',3],['hide_tanned',1]],4.6,180,0,'yak_stew','Yak Stew',236,74,3.9,'Sturgeon 220'],
 ['golden_ram','Golden Ram',85,'raw_golden_mutton','Golden Mutton',6,[['bones',3],['golden_fleece',1]],5.0,260,0,'golden_roast','Golden Roast',340,90,4.2,'Fish Stew 330']];
const dbl=lv=>Math.min(30,Math.floor(10+0.5*Math.max(0,LV-lv))); // % chance of double meat
const lockTxt=lv=>`<span style="position:absolute;left:0;right:0;top:40px;text-align:center;font-size:13px;font-weight:800;color:#f3cd75">Requires level ${lv}</span>`;
const cardTop=(ic,lv,o)=>`<div class="well" style="height:100px;margin:5px 5px 0;border:0;border-bottom:3px solid ${CC};background:rgba(13,11,9,.75)">${I(ic,72,o.locked?'opacity:.6':'')}
  <div style="position:absolute;top:8px;left:8px;display:flex;flex-direction:column;gap:4px"><span class="tag d" style="width:64px;height:22px;justify-content:center;padding:0">LV ${lv}</span>${o.locked?'':'<span class="sbtn" style="width:64px;height:22px;padding:0">+ Queue</span>'}</div>
  ${o.badge?`<span style="position:absolute;bottom:6px;right:10px;font-size:10px;letter-spacing:1px;font-weight:800;color:#f3cd75">◆ ${o.badge}</span>`:''}
  ${o.count!=null?`<span style="position:absolute;top:8px;right:10px;font-size:11px;font-weight:800;color:${o.count?'#efe3cc':'#c2483f'}">×${o.count}</span>`:''}
  ${o.locked?lockTxt(lv):''}</div>`;
const tmr=(s,xp,p)=>`<div class="timer" style="height:22px;justify-content:center;gap:6px;font-size:11px">${p?`<i style="width:${p}%"></i>`:''}<span><img src="icon_time.png" style="width:12px;height:12px">${s.toFixed(1)}s</span><span style="color:#a8977e">/</span><span><img src="icon_xp.png" style="width:12px;height:12px">+${xp} xp</span></div>`;
const io=(ins,outs)=>`<div style="display:flex;align-items:center;gap:5px;background:#26201b;border:1px solid #3e342b;padding:3px 6px;font-size:11px">${ins.map(x=>I(x[0],18)+'<span>'+x[1]+'</span>').join('<span class="dim">+</span>')}<span class="dim" style="margin-left:auto">→</span>${outs.map(x=>I(x[0],18)+'<span>'+x[1]+'</span>').join('')}</div>`;
const card=(inner,o)=>`<div class="bc ${o.active?'':'dim'}" style="width:206px;padding:0;display:flex;flex-direction:column;${o.active?'box-shadow:0 0 18px rgba(243,205,117,.25)':''}${o.locked?';opacity:.5':''}">${inner}</div>`;
const butchCard=(a,o={})=>{o.count=o.locked?null:a[9];if(!o.locked&&!a[9])o.badge='';return card(cardTop(a[0],a[2],o)+`
 <div style="padding:9px 12px 12px;display:flex;flex-direction:column;gap:6px">
  <b style="font-size:15px;text-align:center">Butcher ${a[1]}</b>
  ${tmr(a[7],a[8],o.active?55:0)}
  ${io([[a[0],1]],[[a[3],a[5]],...a[6]])}
  <div style="font-size:11px;text-align:center;line-height:1.35;min-height:30px"><span style="color:#f3cd75">◆ ${o.locked?'10':dbl(a[2])}% chance of double meat</span><br><span class="dim">${o.locked?'rises 0.5% a level, up to 30%':a[9]?'rare variants always give double':'none in bank · breed or buy in Husbandry'}</span></div>
 </div>`,o);};
const dishCard=(a,o={})=>card(cardTop(a[10],a[2],o)+`
 <div style="padding:9px 12px 12px;display:flex;flex-direction:column;gap:6px">
  <b style="font-size:15px;text-align:center">${a[11]}</b>
  ${tmr(a[14],a[13],o.active?40:0)}
  ${io([[a[3],1]],[[a[10],1]])}
  <div style="font-size:11px;text-align:center;line-height:1.35;min-height:30px"><span style="color:#9fd07a">heals ${a[12]}</span><br><span class="dim">fish at this level: ${a[15]}</span></div>
 </div>`,o);
const groupHead=(ic,t,note,n,open)=>`<div class="bc dim" style="display:flex;align-items:center;gap:10px;padding:8px 12px;flex-shrink:0">${I(open?'chevron_down':'chevron_right',10)}${I(ic,24)}<b style="color:#d9ad55;font-size:14px">${t}</b><span class="dim" style="font-size:12px">${note}</span>${n?`<div style="margin-left:auto;display:flex;align-items:center;gap:8px;border:1px solid #5a4b3c;background:#0d0b09;padding:3px 10px"><b style="font-size:12px">${n}</b><span class=lbl>UNLOCKED</span></div>`:''}</div>`;
const header=`<div style="display:flex;align-items:center;gap:16px;flex-shrink:0">
  <div class="frame" style="width:70px;height:70px;margin-top:8px;border-color:${CC}">${I('cooking',56)}<span class="ft">${tag('LV '+LV)}</span></div>
  <div style="flex:1;max-width:640px"><div style="display:flex;align-items:center;gap:12px"><span style="font-size:28px;font-weight:800">Cooking</span>${tag('◆ COOK ◆','d')}</div>
   <div class="bar" style="margin-top:6px;height:10px;border-color:#8a6a2c"><i style="width:65%;background:${CC}"></i></div>
   <div style="display:flex;gap:10px;margin-top:5px;font-size:12px"><span><img src="icon_xp.png" style="width:12px;height:12px;vertical-align:-2px"> <b style="color:#f3cd75">36,400 / 41,200</b> XP · 4,800 to LV 42</span><span class="dim">Food that heals you in Combat</span></div></div>
  <div style="margin-left:auto;display:flex;gap:10px;align-items:center">${tag('×1.25 SPEED')}<div class="ib">${I('icon_about',24)}</div><div class="ib">${I('icon_proficiency',24)}</div></div></div>`;
const scene=(prop)=>`<div class="bc" style="height:96px;padding:5px;flex-shrink:0"><div style="height:100%;background:url(bg_cooking.png) center/auto 100%;image-rendering:pixelated;display:flex;align-items:flex-end;justify-content:center;padding-bottom:4px">
  <img src="player_none.png" style="width:80px;height:80px;margin-right:-6px">${prop}</div></div>`;
const page=(body,act)=>chrome('cooking',header+body,'',act);
const row=h=>`<div style="display:flex;gap:8px;margin-top:-4px;justify-content:center;padding:0 12px">${h}</div>`;
// 1: Butchery open
window.GAINS=[['duck','-1','Duck'],['raw_duck','+2','Raw Duck'],['bones','+1','Bones']];
S.push(page(scene(I('cleaver',40,'margin-bottom:22px')+I('duck',40,'margin-bottom:8px;margin-left:4px'))
 +groupHead('raw_perch','Fish','cook raw fish from Fishing','8 / 15',0)
 +groupHead('cleaver','Butchery','an animal from your bank becomes raw meat, bones and sometimes a hide','4 / 9',1)
 +row(butchCard(AN[0])+butchCard(AN[1],{active:1})+butchCard(AN[2])+butchCard(AN[3])+butchCard(AN[4],{locked:1}))
 +groupHead('raw_beef','Meat','cook butchered meat','4 / 9',0)+groupHead('shrimp','Teas &amp; dishes','','',0),
 ['duck','Cooking · Butcher Duck',CC,55]));
// 2: Meat open
window.GAINS=[['raw_duck','-1','Raw Duck'],['roast_duck','+1','Roast Duck']];
S.push(page(scene(I('roast_duck',36,'margin-bottom:22px'))
 +groupHead('raw_perch','Fish','cook raw fish from Fishing','8 / 15',0)
 +groupHead('cleaver','Butchery','an animal from your bank becomes raw meat, bones and sometimes a hide','4 / 9',0)
 +groupHead('raw_beef','Meat','cook butchered meat · heals a little more than fish of the same level','4 / 9',1)
 +row(dishCard(AN[0])+dishCard(AN[1],{active:1,badge:'COOKING'})+dishCard(AN[2])+dishCard(AN[3])+dishCard(AN[4],{locked:1}))
 +groupHead('shrimp','Teas &amp; dishes','','',0),
 ['raw_duck','Cooking · Roast Duck',CC,40]));
