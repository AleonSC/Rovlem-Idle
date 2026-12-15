// Herblore mockup: the skill panel (potion recipes) and the top-bar Potion belt.
const HC='#7fbf6a'; // Herblore's skill colour
COL.smithing='#a0a0a8';COL.cooking='#d07a4a';COL.crafting='#c2a05a';COL.fletching='#9a7a50';COL.inscription='#7a8fd0';COL.herblore=HC;
gather.length=0;gather.push(['smithing','Smithing',40,40],['cooking','Cooking',47,70],['crafting','Crafting',36,25],['fletching','Fletching',28,60],['inscription','Inscription',22,35],['herblore','Herblore',34,45]);
// chrome() lists `gather` under GATHERING (open) and folds PROCESSING: swap the two labels, mark Herblore new,
// add the Potion belt to the top bar, and show potions in Gains.
function hchrome(body,beltHl){
 let h=chrome('herblore',body,'',['pot_thyme','Herblore · Thyme Haste',HC,48]);
 h=h.replace('GATHERING<i>','@@<i>').replace('PROCESSING<i>','GATHERING<i>').replace('@@<i>','PROCESSING<i>');
 h=h.replace('<span>Herblore</span>','<span>Herblore <span class="tag" style="font-size:8px;padding:0 4px;margin-left:3px;background:#c2483f;border-color:#000;color:#fff">NEW</span></span>');
 h=h.replace('<div class="ib"><img src="gear.png"></div>',`<div class="ib"><img src="gear.png"></div><div class="ib" style="${beltHl?'border-color:#d9ad55;box-shadow:0 0 12px rgba(243,205,117,.5)':''}"><img src="potions.png"><span class="tag" style="font-size:9px;padding:0 4px;position:absolute;bottom:-8px;left:50%;transform:translateX(-50%)">2</span></div>`);
 h=h.split('ore_copper').join('pot_thyme').replace('Copper ore','Thyme Haste').split('diamond.png').join('mint.png').replace("'Diamond'",'').replace('>Diamond<','>Mint<');
 return h.replace('<span>Diamond</span>','<span>Mint</span>');
}
const newMark=(t,st)=>`<div style="position:absolute;${st};z-index:6;pointer-events:none"><span style="background:#c2483f;color:#fff;font-size:10px;font-weight:800;letter-spacing:1px;padding:2px 6px;border:1px solid #000">${t}</span></div>`;

// [sprite, name, level, inputs [[icon,need,have]], effect, uses, seconds, xp, proficiency]
const COMBAT=[
 ['pot_nettle','Nettle Draught',1,[['weeds',3,412],['vial',1,86]],'+4% accuracy','300 attacks','4.2s',9,99],
 ['pot_berry','Berry Brawn',10,[['wild_berries',2,138],['bones',1,57],['vial',1,86]],'+4% max hit','300 attacks','5.0s',16,64],
 ['pot_bark','Barkskin Tonic',22,[['mushroom',1,40],['bark_basic',2,9],['vial',1,86]],'+6% defence','300 hits taken','6.1s',27,22],
 ['pot_mint','Mint Mending',40,[['mint',2,0],['vial',1,86]],'HP regen ×2','10 minutes','7.4s',44,1],
 ['pot_starbloom','Starbloom Elixir',85,[['starbloom',2,0],['drakefang',1,0],['vial',1,86]],'+6% acc, hit, def','500 attacks','12s',140,0],
];
const SKILL=[['pot_ash','Ashen Draught',8],['pot_sage','Sage Focus',30],['pot_thyme','Thyme Haste',48],['pot_moonleaf','Moonleaf Fortune',56]];
const PB='rgba(90,130,190,.55)';
const lvl=34;

const headBlock=`
 <div style="display:flex;align-items:center;gap:16px;flex-shrink:0;position:relative">
  <div class="frame" style="width:104px;height:104px;border-color:${HC};margin:10px 0">${I('herblore',84)}<span class="ft">${tag('LV '+lvl)}</span><span style="position:absolute;bottom:-12px;left:50%;transform:translateX(-50%)"><span class="tag" style="font-size:12px;padding:1px 12px;letter-spacing:2px">HERBLORE</span></span></div>
  <div style="flex:1;display:flex;flex-direction:column;justify-content:center">
   <div style="display:flex;gap:10px;font-size:12px"><span>${I('icon_xp',12,'vertical-align:-2px')} <b style="color:#f3cd75">2,140 / 4,750</b> XP · 2,610 to LV 35</span><span class="dim">Next level in 48m · 9.8K xp/h</span></div>
   <div style="margin-top:4px;display:flex;align-items:center;gap:10px"><div style="flex:1;display:flex;flex-direction:column;gap:3px">
    <div class="bar" style="height:9px;border-color:#8a6a2c"><i style="width:45%;background:${HC}"></i></div>
    <div class="bar" style="height:9px;border-color:#3e5a80"><i style="width:18%;background:rgba(90,130,190,.75)"></i></div></div>
    <div style="display:flex;gap:6px"><div class="ib sm">${I('icon_about',20)}</div><div class="ib sm">${I('herblore',20)}</div><div class="ib sm">${I('icon_proficiency',26)}</div></div></div>
   <div style="display:flex;gap:10px;margin-top:4px;font-size:12px;align-items:center"><span>${I('icon_proficiency',12,'vertical-align:-2px')} <b style="color:#9fc0ea">Herblore proficiency 18%</b></span><span class="dim">Next unlock at 25%</span></div>
  </div></div>`;
const grpHead=(ic,t,prog,open,p)=>`<div class="bc dim" style="display:flex;align-items:center;gap:12px;padding:8px 14px;flex-shrink:0">${I(open?'chevron_down':'chevron_right',10)}
 <div class="frame" style="width:34px;height:34px;border-width:1px">${I(ic,28)}</div>
 <span style="font-size:16px;font-weight:800;letter-spacing:3px;color:#f3cd75;text-transform:uppercase;text-shadow:0 1px 0 #000">◆ ${t} ◆</span>
 <div style="display:flex;align-items:center;gap:8px;border:1px solid #5a4b3c;background:#0d0b09;padding:3px 10px"><div class="bar" style="width:46px;height:4px;border:0"><i style="width:${p}%;background:#d9ad55"></i></div>${prog}</div>
 <i style="flex:1;height:1px;background:linear-gradient(90deg,#8a6a2c,transparent)"></i>
 <div class="chev" style="width:34px;height:26px;flex-direction:column;gap:1px">${I('chevron_down',9)}${I('chevron_down',9)}</div><div class="chev" style="width:34px;height:26px;flex-direction:column;gap:1px">${I('chevron_up',9)}${I('chevron_up',9)}</div></div>`;
const need=n=>{const ok=n[2]>=n[1];return `<span style="display:inline-flex;align-items:center;gap:3px;padding:2px 5px;background:#0d0b09;border:1px solid ${ok?'#3e342b':'#5a201c'};font-size:11px;font-weight:700">${I(n[0],16)}<span style="color:${ok?'#efe3cc':'#e0796f'}">${n[1]}</span></span>`};
const effect=(e,u)=>`<div style="display:flex;align-items:center;justify-content:center;gap:6px;padding:3px 6px;background:#1a2a1a;border:1px solid #3f6a3a;font-size:11px"><b style="color:#a8dc8c">${e}</b><span class="dim">· ${u}</span></div>`;
const card=(n,act)=>{const locked=n[2]>lvl;return `<div class="bc ${act?'':'dim'}" style="width:210px;padding:0;display:flex;flex-direction:column;${act?'box-shadow:0 0 18px rgba(243,205,117,.25)':''}${locked?';opacity:.55':''}">
 <div style="height:96px;background:#0d0b09;border-bottom:2px solid ${HC};display:flex;align-items:center;justify-content:center;position:relative">${I(n[0],72,locked?'filter:grayscale(1) brightness(.6)':'')}
  <span style="position:absolute;top:6px;left:6px;display:flex;flex-direction:column;gap:4px;align-items:flex-start">${tag('LV '+n[2],'d')}${locked?'':'<span class="sbtn" style="height:20px">+ Queue</span>'}</span>
  ${locked?`<span style="position:absolute;top:8px;right:8px">${I('lock',16)}</span>`:`<div class="chev" style="position:absolute;top:6px;right:6px;width:22px;height:22px">${I('chevron_up',10)}</div>`}
  ${act?'<span style="position:absolute;bottom:5px;right:7px;font-size:9px;font-weight:800;letter-spacing:1.5px;color:#f3cd75"><span class="dia" style="width:5px;height:5px;margin-right:4px"></span>BREWING</span>':''}</div>
 <div style="padding:8px;display:flex;flex-direction:column;gap:6px"><b style="text-align:center;font-size:15px">${n[1]}</b>
  ${effect(n[4],n[5])}
  ${timer(n[6],n[7],act?48:0)}
  <div style="display:flex;gap:4px;justify-content:center;flex-wrap:wrap">${n[3].map(need).join('')}</div>
  <div class="mast" style="height:20px"><i style="width:${n[8]/99*100}%;background:${PB}"></i><span>Proficiency ${n[8]} ${I('icon_proficiency',12)}</span></div></div></div>`};

const panel=`${headBlock}
 <div class="bc" style="height:120px;padding:5px;flex-shrink:0"><div style="height:100%;background:url(bg_herblore.png) center/auto 100% no-repeat #221e24;image-rendering:pixelated"></div></div>
 ${grpHead('vial','Glassware','<b style="font-size:12px">1 / 1</b><span class=lbl>UNLOCKED</span>',0,100)}
 ${grpHead('pot_berry','Combat Potions','<b style="font-size:12px">3 / 7</b><span class=lbl>UNLOCKED</span>',1,43)}
 <div style="display:flex;gap:8px;justify-content:center">${COMBAT.map((n,i)=>card(n,false)).join('')}</div>
 ${grpHead('pot_thyme','Skilling Potions','<b style="font-size:12px">2 / 4</b><span class=lbl>UNLOCKED</span>',0,50)}`;
const _st=`<style>.ib.sm{width:32px;height:32px}</style>`;
S.push(hchrome(_st+panel+newMark('NEW: GREEN LINE = WHAT THE POTION DOES','left:820px;top:361px;white-space:nowrap')+newMark('▲ NEW: POTION BELT','left:520px;top:-2px'),true));

// ---- Potion belt popup ----
const slot=(kind,p,name,eff,left,max,auto,stock)=>`<div class="bc" style="flex:1;padding:12px;display:flex;flex-direction:column;gap:8px">
 <div style="display:flex;align-items:center;justify-content:space-between"><span class="lbl" style="color:#d9ad55;letter-spacing:2px">◆ ${kind}</span>
  <span style="display:flex"><span class="seg ${auto?'selected':''}">Auto-drink</span><span class="seg ${auto?'':'selected'}">Off</span></span></div>
 <div style="display:flex;align-items:center;gap:12px"><div class="frame" style="width:64px;height:64px;border-color:${p?'#d9ad55':'#5a4b3c'}">${p?I(p,56):''}</div>
  <div style="flex:1"><div style="font-size:16px;font-weight:800">${name}</div>${p?`<div style="font-size:12px;color:#a8dc8c;font-weight:700;margin-top:2px">${eff}</div>`:`<div class="dim" style="font-size:12px">Pick a potion below</div>`}</div></div>
 ${p?`<div style="position:relative;height:22px;background:#0d0b09;border:1px solid #3f6a3a;display:flex;align-items:center;justify-content:center;font-size:11px;font-weight:700"><i style="position:absolute;left:0;top:0;bottom:0;width:${left/max*100}%;background:rgba(127,191,106,.35)"></i><span style="position:relative">${left} / ${max} left</span></div>
 <div class="dim" style="font-size:11px">Next dose from the bank when it runs out: <b style="color:#efe3cc">${stock} left</b></div>`:''}
</div>`;
const tile=(p,n,c,kind,sel)=>`<div style="display:flex;align-items:center;gap:8px;padding:6px 8px;background:${sel?'#312922':'#26201b'};border:1px solid ${sel?'#d9ad55':'#3e342b'}${c?'':';opacity:.45'}">
 <div class="well" style="width:36px;height:36px">${I(p,32)}</div><div style="flex:1;min-width:0"><div style="font-size:12px;font-weight:700">${n}</div><div class="dim" style="font-size:10px">${kind}</div></div>
 <b style="font-size:13px;color:${c?'#f3cd75':'#6f6352'}">${c}</b>${c&&!sel?'<span class="sbtn">Use</span>':sel?'<span class="tag" style="font-size:9px">IN BELT</span>':''}</div>`;
const belt=`<div style="position:absolute;inset:0;background:rgba(5,4,3,.72);z-index:4"></div>
<div class="bc" style="position:absolute;z-index:5;left:50%;top:50%;transform:translate(-50%,-50%);width:680px;padding:18px 20px;display:flex;flex-direction:column;gap:12px;box-shadow:0 10px 40px rgba(0,0,0,.7)">
 <div style="display:flex;align-items:center;gap:12px"><div class="frame" style="width:46px;height:46px">${I('potions',36)}</div><div style="flex:1"><div style="font-size:22px;font-weight:800">Potion belt</div><div class="dim" style="font-size:12px">One combat and one skilling potion at a time. Doses count down as you fight or work, offline too.</div></div><div class="ib" style="width:32px;height:32px;align-self:flex-start">${I('icon_close',18)}</div></div>
 ${rule}
 <div style="display:flex;gap:10px">${slot('COMBAT','pot_berry','Berry Brawn','+4% max hit',142,300,1,23)}${slot('SKILLING','pot_thyme','Thyme Haste','−8% action time',61,200,1,18)}</div>
 ${sec('IN YOUR BANK','click Use to put one in its slot')}
 <div style="display:grid;grid-template-columns:repeat(2,1fr);gap:6px;margin-top:-4px">
  ${tile('pot_nettle','Nettle Draught',57,'Combat · +4% accuracy')}${tile('pot_ash','Ashen Draught',12,'Skilling · +5% keep materials')}
  ${tile('pot_berry','Berry Brawn',23,'Combat · +4% max hit',1)}${tile('pot_sage','Sage Focus',40,'Skilling · +5% XP')}
  ${tile('pot_bark','Barkskin Tonic',9,'Combat · +6% defence')}${tile('pot_thyme','Thyme Haste',18,'Skilling · −8% action time',1)}
  ${tile('pot_mint','Mint Mending',0,'Combat · HP regen ×2')}${tile('pot_moonleaf','Moonleaf Fortune',0,'Skilling · +10% extra resource')}
 </div></div>`;
S.push(hchrome(_st+panel+belt,true));
