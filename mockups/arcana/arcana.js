// Arcana mockup: non-combat magic. Wells (spells that store up a long-lasting charge for another skill) and Alchemy
// (pick a recipe, idle it in the circle).
const AC='#a98be8'; // Arcana's skill colour
const G='#d9ad55',GB='#f3cd75',OK='#79a85a',DIM='#a8977e';
Object.assign(COL,{smithing:'#a0a0a8',cooking:'#d07a4a',crafting:'#c2a05a',inscription:'#7a8fd0',herblore:'#7fbf6a',arcana:AC});
gather.length=0;gather.push(['smithing','Smithing',40,40],['cooking','Cooking',47,70],['crafting','Crafting',36,25],['inscription','Inscription',38,35],['herblore','Herblore',34,45],['arcana','Arcana',26,62]);
const lvl=26;
function achrome(body,act){
 let h=chrome('arcana',act,body,'');
 h=h.replace('GATHERING<i>','@@<i>').replace('PROCESSING<i>','GATHERING<i>').replace('@@<i>','PROCESSING<i>');
 h=h.replace('<span>Arcana</span>','<span>Arcana <span class="tag" style="font-size:8px;padding:0 4px;margin-left:3px;background:#c2483f;border-color:#000;color:#fff">NEW</span></span>');
 h=h.replace(/\['log_oak','\+38'\]/,'');
 return h.split('log_oak.png').join('glyph_water.png').replace('Oak logs','Water glyphs').split('>+38<').join('>−41<').replace('color:#79a85a">−41','color:#e0796f">−41');
}
const newMark=(t,st)=>`<div style="position:absolute;${st};z-index:6;pointer-events:none"><span style="background:#c2483f;color:#fff;font-size:10px;font-weight:800;letter-spacing:1px;padding:2px 6px;border:1px solid #000">${t}</span></div>`;

const headBlock=`
 <div style="display:flex;align-items:center;gap:16px;flex-shrink:0;position:relative">
  <div class="frame" style="width:104px;height:104px;border-color:${AC};margin:10px 0">${I('arcana',84)}<span class="ft">${tag('LV '+lvl)}</span><span style="position:absolute;bottom:-12px;left:50%;transform:translateX(-50%)"><span class="tag" style="font-size:12px;padding:1px 12px;letter-spacing:2px">ARCANA</span></span></div>
  <div style="flex:1;display:flex;flex-direction:column;justify-content:center">
   <div style="display:flex;gap:10px;font-size:12px"><span>${I('icon_xp',12,'vertical-align:-2px')} <b style="color:${GB}">5,880 / 9,500</b> XP · 3,620 to LV 27</span><span class="dim">Next level in 1h 10m · 3.1K xp/h</span></div>
   <div style="margin-top:4px;display:flex;align-items:center;gap:10px"><div style="flex:1;display:flex;flex-direction:column;gap:3px">
    <div class="bar" style="height:9px;border-color:#8a6a2c"><i style="width:62%;background:${AC}"></i></div>
    <div class="bar" style="height:9px;border-color:#3e5a80"><i style="width:12%;background:rgba(90,130,190,.75)"></i></div></div>
    <div style="display:flex;gap:6px"><div class="ib sm">${I('icon_about',20)}</div><div class="ib sm">${I('arcana',20)}</div><div class="ib sm">${I('icon_proficiency',26)}</div></div></div>
   <div style="display:flex;gap:10px;margin-top:4px;font-size:12px;align-items:center"><span>${I('icon_proficiency',12,'vertical-align:-2px')} <b style="color:#9fc0ea">Arcana proficiency 12%</b></span><span class="dim">Next unlock at 25%</span></div>
  </div></div>`;
const backdrop=`<div class="bc" style="height:120px;padding:5px;flex-shrink:0"><div style="height:100%;background:url(bg_arcana.png) center/auto 100% no-repeat #1e1a28;image-rendering:pixelated"></div></div>`;
const grpHead=(ic,t,prog,open,p,note='')=>`<div class="bc dim" style="display:flex;align-items:center;gap:12px;padding:8px 14px;flex-shrink:0">${I(open?'chevron_down':'chevron_right',10)}
 <div class="frame" style="width:34px;height:34px;border-width:1px">${I(ic,28)}</div>
 <span style="font-size:16px;font-weight:800;letter-spacing:3px;color:${GB};text-transform:uppercase;text-shadow:0 1px 0 #000">◆ ${t} ◆</span>
 <div style="display:flex;align-items:center;gap:8px;border:1px solid #5a4b3c;background:#0d0b09;padding:3px 10px"><div class="bar" style="width:46px;height:4px;border:0"><i style="width:${p}%;background:${G}"></i></div>${prog}</div>
 ${note?`<span class="dim" style="font-size:12px;font-style:italic">${note}</span>`:''}
 <i style="flex:1;height:1px;background:linear-gradient(90deg,#8a6a2c,transparent)"></i>
 <div class="chev" style="width:34px;height:26px;flex-direction:column;gap:1px">${I('chevron_down',9)}${I('chevron_down',9)}</div><div class="chev" style="width:34px;height:26px;flex-direction:column;gap:1px">${I('chevron_up',9)}${I('chevron_up',9)}</div></div>`;
const need=n=>{const ok=n[2]>=n[1];return `<span style="display:inline-flex;align-items:center;gap:3px;padding:2px 5px;background:#0d0b09;border:1px solid ${ok?'#3e342b':'#5a201c'};font-size:11px;font-weight:700">${I(n[0],16)}<span style="color:${ok?'#efe3cc':'#e0796f'}">${n[1]}</span></span>`};
const effect=(e,u)=>`<div style="display:flex;align-items:center;justify-content:center;gap:6px;padding:3px 6px;background:#1a2a1a;border:1px solid #3f6a3a;font-size:11px;text-align:center"><b style="color:#a8dc8c">${e}</b>${u?`<span class="dim">· ${u}</span>`:''}</div>`;
const lvTag=l=>tag('LV '+l,'d');

/* ---- Wells: each cast adds to a big store that the other skill drinks from while it works ----
 [sprite, name, level, inputs, effect, for-skill, per cast, store now, cap, unit, drain text, time, xp, prof] */
const WELLS=[
 ['sp_hydrate','Hydrate Plots',1,[['glyph_water',1,412]],'Crops 20% faster, +10% harvest','farming',20,3420,6000,'water','4 plots growing · lasts 14h 15m','3.0s',8,61],
 ['sp_kindle','Kindle the Forge',12,[['glyph_fire',1,188],['coal',1,960]],'Smithing 10% faster','smithing',10,0,3000,'heat','1 heat per Smithing action','3.5s',14,9],
 ['sp_roots','Quicken Roots',22,[['glyph_mud',1,36]],'Herbs and trees 15% faster','farming',8,940,2000,'growth','2 herb plots · lasts 7h 50m','4.0s',22,2],
 ['sp_winds','Fair Winds',30,[['glyph_air',2,0]],'Voyages 15% shorter','sailing',5,0,1500,'wind','1 wind per minute at sea','4.2s',31,0],
 ['sp_scry','Scrying',45,[['glyph_storm',1,0]],'Surveys 15% faster','cartography',6,0,1200,'sight','1 sight per survey','5.0s',48,0],
];
const wellCard=(w,act)=>{const locked=w[2]>lvl,p=w[7]/w[8]*100;return `<div class="bc ${act?'':'dim'}" style="width:228px;padding:0;display:flex;flex-direction:column;${act?'box-shadow:0 0 18px rgba(169,139,232,.35)':''}${locked?';opacity:.55':''}">
 <div style="height:92px;background:#0d0b09;border-bottom:2px solid ${AC};display:flex;align-items:center;justify-content:center;position:relative">${I(w[0],68,locked?'filter:grayscale(1) brightness(.6)':'')}
  <span style="position:absolute;top:6px;left:6px;display:flex;flex-direction:column;gap:4px;align-items:flex-start">${lvTag(w[2])}${locked?'':'<span class="sbtn" style="height:20px">+ Queue</span>'}</span>
  <span style="position:absolute;top:6px;right:6px" class="well">${locked?I('lock',16):`<span style="display:flex;padding:3px">${I(w[5],20)}</span>`}</span>
  ${act?`<span style="position:absolute;bottom:5px;right:7px;font-size:9px;font-weight:800;letter-spacing:1.5px;color:${GB}"><span class="dia" style="width:5px;height:5px;margin-right:4px"></span>CASTING</span>`:''}</div>
 <div style="padding:8px;display:flex;flex-direction:column;gap:6px"><b style="text-align:center;font-size:15px">${w[1]}</b>
  ${effect(w[4])}
  <div style="position:relative;height:30px;background:#0d0b09;border:1px solid ${w[7]?'#4a6a9a':'#3e342b'};display:flex;flex-direction:column;align-items:center;justify-content:center">
   <i style="position:absolute;left:0;top:0;bottom:0;width:${p}%;background:rgba(90,150,220,.35)"></i>
   <span style="position:relative;font-size:12px;font-weight:800">${w[7].toLocaleString('en-US')} / ${w[8].toLocaleString('en-US')} ${w[9]}</span>
   <span style="position:relative;font-size:9px;color:${w[7]?'#9fc0ea':DIM}">${w[7]?w[10]:locked?'+'+w[6]+' '+w[9]+' a cast':'empty · +'+w[6]+' '+w[9]+' a cast'}</span></div>
  ${timer(w[11],w[12],act?55:0)}
  <div style="display:flex;gap:4px;justify-content:center;align-items:center"><span class="dim" style="font-size:10px">a cast:</span>${w[3].map(need).join('')}<span style="font-size:11px;color:#9fc0ea;font-weight:700">→ +${w[6]} ${w[9]}</span></div>
  <div class="mast" style="height:20px"><i style="width:${w[13]/99*100}%;background:rgba(90,130,190,.55)"></i><span>Proficiency ${w[13]} ${I('icon_proficiency',12)}</span></div></div></div>`};

const ACT=['sp_hydrate','Arcana · Hydrate Plots',AC,55];
const panel1=`${headBlock}${backdrop}
 ${grpHead('res_water','Wells','<b style="font-size:12px">3 / 5</b><span class=lbl>UNLOCKED</span>',1,60,'Cast to fill a store; the skill it serves drinks from it while it works, offline too.')}
 <div style="display:flex;gap:8px;justify-content:center">${WELLS.map((w,i)=>wellCard(w,i==0)).join('')}</div>
 ${grpHead('sp_alchemy','Alchemy','<b style="font-size:12px">3 / 6</b><span class=lbl>UNLOCKED</span>',0,50)}`;
const _st=`<style>.ib.sm{width:32px;height:32px}</style>`;
S.push(achrome(_st+panel1,ACT));

/* ---- Alchemy: the circle holds one recipe; it idles like any node ----
 [in-sprite, out-sprite, name, level, inputs, output, time, xp, prof] */
const RECIPES=[
 ['ore_copper','ore_tin','Copper to Tin',20,[['ore_copper',3,1840],['glyph_earth',1,260]],'1 Tin ore','4.0s',18,44],
 ['sand','molten_glass','Sand to Glass',22,[['sand',2,610],['glyph_fire',1,188]],'1 Molten glass','4.2s',21,20],
 ['log_normal','coal','Logs to Coal',25,[['log_normal',3,29555],['glyph_fire',1,188]],'2 Coal','4.5s',24,6],
 ['bones','compost','Bones to Compost',28,[['bones',2,57],['glyph_mud',1,36]],'2 Compost','4.8s',27,0],
 ['ore_iron','ore_silver','Iron to Silver',40,[['ore_iron',4,0],['glyph_magma',1,0]],'1 Silver ore','6.0s',44,0],
 ['ore_silver','ore_gold','Silver to Gold',55,[['ore_silver',3,0],['glyph_soul',1,0]],'1 Gold ore','7.5s',66,0],
];
const sel=0,R=RECIPES[sel];
const circle=`<div class="bc" style="width:430px;flex-shrink:0;padding:0;display:flex;flex-direction:column;box-shadow:0 0 18px rgba(169,139,232,.35)">
 <div style="height:210px;background:radial-gradient(circle at 50% 55%,#3a2f55 0,#1a1624 60%,#0d0b09 100%);border-bottom:2px solid ${AC};position:relative;display:flex;align-items:center;justify-content:center">
  <div style="position:absolute;width:170px;height:170px;border:2px solid ${AC};border-radius:50%;opacity:.8"></div>
  <div style="position:absolute;width:130px;height:130px;border:1px dashed #cdb6ff;border-radius:50%;opacity:.6"></div>
  <div style="display:flex;align-items:center;gap:18px;position:relative">${I(R[0],64)}<span style="font-size:26px;color:#cdb6ff;font-weight:800">»</span>${I(R[1],64)}</div>
  <span style="position:absolute;top:8px;left:8px">${tag('ALCHEMY CIRCLE')}</span>
  <span style="position:absolute;bottom:8px;right:10px;font-size:10px;font-weight:800;letter-spacing:1.5px;color:${GB}"><span class="dia" style="width:5px;height:5px;margin-right:4px"></span>TRANSMUTING</span></div>
 <div style="padding:12px 14px;display:flex;flex-direction:column;gap:8px">
  <div style="display:flex;align-items:center;justify-content:space-between"><b style="font-size:20px">${R[2]}</b>${lvTag(R[3])}</div>
  ${timer(R[6],R[7],70)}
  <div style="display:flex;gap:6px;align-items:center;justify-content:center">${R[4].map(need).join('')}<span style="font-weight:800;color:#cdb6ff">→</span><span style="display:inline-flex;align-items:center;gap:4px;padding:2px 6px;background:#1a2a1a;border:1px solid #3f6a3a;font-size:11px;font-weight:700;color:#a8dc8c">${I(R[1],16)}${R[5]}</span></div>
  <div style="display:flex;justify-content:space-between;font-size:11px"><span class="dim">Runs until you run out:</span><b>613 casts left · 40m 52s</b></div>
  <div class="mast" style="height:20px"><i style="width:${R[8]/99*100}%;background:rgba(90,130,190,.55)"></i><span>Proficiency ${R[8]} ${I('icon_proficiency',12)}</span></div>
  <div style="display:flex;gap:8px;margin-top:2px"><span class="sbtn" style="flex:1;height:30px;font-size:12px">+ Queue</span><span class="sbtn" style="flex:1;height:30px;font-size:12px;background:#312922;border-color:${G};color:${GB}">Stop</span></div></div></div>`;
const recipeRow=(r,i)=>{const locked=r[3]>lvl,on=i==sel;return `<div style="display:flex;align-items:center;gap:10px;height:58px;padding:0 12px;background:${on?'#312922':'#26201b'};border:1px solid ${on?G:'#3e342b'};${on?'border-left:3px solid '+G+';':''}${locked?'opacity:.5;':''}">
 <div class="well" style="width:40px;height:40px">${I(r[0],32,locked?'filter:grayscale(1)':'')}</div><span style="color:#cdb6ff;font-weight:800">»</span><div class="well" style="width:40px;height:40px">${I(r[1],32,locked?'filter:grayscale(1)':'')}</div>
 <div style="width:150px"><b style="font-size:14px;${on?'color:'+GB:''}">${r[2]}</b><div style="display:flex;gap:4px;margin-top:3px">${r[4].map(need).join('')}</div></div>
 <span style="font-size:12px;color:#a8dc8c;font-weight:700;width:110px">→ ${r[5]}</span>
 <span class="dim" style="font-size:11px;width:90px">${r[6]} · +${r[7]} xp</span>
 <span style="margin-left:auto">${locked?tag(I('lock',12)+'LV '+r[3],'d'):on?tag('IN THE CIRCLE'):'<span class="sbtn" style="height:24px;width:64px">Choose</span>'}</span></div>`};
const panel2=`${headBlock}${backdrop}
 ${grpHead('res_water','Wells','<b style="font-size:12px">3 / 5</b><span class=lbl>UNLOCKED</span>',0,60)}
 ${grpHead('sp_alchemy','Alchemy','<b style="font-size:12px">3 / 6</b><span class=lbl>UNLOCKED</span>',1,50,'Pick a recipe for the circle; it keeps transmuting until a material runs out.')}
 <div style="display:flex;gap:14px;min-height:0">${circle}
  <div style="flex:1;display:flex;flex-direction:column;gap:6px">${sec('RECIPES','one in the circle at a time')}${RECIPES.map(recipeRow).join('')}</div></div>`;
S.push(achrome(_st+panel2,['sp_alchemy','Arcana · Copper to Tin',AC,70]));

/* ---- Farming with the water store: the plots show they're watered ---- */
const plot=(crop,name,left,pct,wet)=>`<div class="bc ${wet?'':'dim'}" style="width:250px;padding:0;display:flex;flex-direction:column">
 <div style="height:120px;background:${wet?'linear-gradient(#1a1a14,#2a2216)':'#14110e'};border-bottom:2px solid ${COL.farming};display:flex;align-items:flex-end;justify-content:center;position:relative;padding-bottom:10px">
  <div style="position:absolute;left:20px;right:20px;bottom:8px;height:26px;background:${wet?'#3d2a1a':'#5a4330'};border:1px solid #000;box-shadow:inset 0 3px 0 ${wet?'#2c1f14':'#6e5440'}"></div>
  ${wet?'<div style="position:absolute;left:30px;bottom:14px;width:40px;height:6px;background:rgba(90,160,230,.45)"></div><div style="position:absolute;right:40px;bottom:20px;width:28px;height:5px;background:rgba(90,160,230,.45)"></div>':''}
  ${I(crop,64,'position:relative')}
  ${wet?`<span style="position:absolute;top:6px;right:6px">${tag(I('res_water',12)+'WATERED')}</span>`:`<span style="position:absolute;top:6px;right:6px">${tag('DRY','d')}</span>`}</div>
 <div style="padding:8px;display:flex;flex-direction:column;gap:6px"><b style="text-align:center;font-size:15px">${name}</b>
  ${wet?effect('20% faster · +10% harvest'):`<div class="dim" style="font-size:11px;text-align:center;padding:3px">The water store is for your own plots</div>`}
  <div class="timer"><i style="width:${pct}%;background:rgba(121,168,90,.35)"></i><span>${I('icon_time',14)}Ripe in ${left}</span><span>${wet?'<s class="dim" style="font-weight:400">'+(wet)+'</s>':''}</span></div></div></div>`;
const res=`<div class="bc" style="display:flex;align-items:center;gap:14px;padding:10px 16px;flex-shrink:0">
 <div class="frame" style="width:48px;height:48px">${I('sp_hydrate',40)}</div>
 <div style="width:260px"><div style="font-size:16px;font-weight:800">Water store</div><div class="dim" style="font-size:12px">From Arcana's Hydrate Plots. Each growing plot drinks 1 water a minute.</div></div>
 <div style="flex:1"><div style="display:flex;justify-content:space-between;font-size:12px;margin-bottom:4px"><b>3,420 / 6,000 water</b><span style="color:#9fc0ea">4 plots growing · runs dry in 14h 15m</span></div>
  <div class="bar" style="height:12px;border-color:#4a6a9a"><i style="width:57%;background:rgba(90,150,220,.75)"></i></div></div>
 <span class="sbtn" style="height:30px;padding:0 12px;font-size:12px">${I('arcana',16,'margin-right:6px')}Go to Arcana</span></div>`;
const farmHead=`<div style="display:flex;align-items:center;gap:14px;flex-shrink:0"><div class="frame" style="width:64px;height:64px;border-color:${COL.farming}">${I('farming',52)}</div><div><div style="font-size:26px;font-weight:800">Farming</div><div class="dim" style="font-size:12px">LV 41 · Vegetable beds</div></div></div>`;
S.push(achrome(_st+farmHead+res+sec('YOUR PLOTS','watered')+`<div style="display:flex;gap:12px">${plot('cabbage','Cabbage','1h 12m',64,'1h 30m')}${plot('potato','Potato','2h 40m',30,'3h 12m')}${plot('mint','Mint','48m',72,'58m')}${plot('cabbage','Cabbage','3h 05m',8,'3h 42m')}</div>`,ACT).replace('<div class="ent sk sel"','<div class="ent sk"'));
