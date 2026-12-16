// Option C: Seaworthiness. Each boat you own (skiff, ship) has a hull bar. Voyages wear it; your rank's upkeep chores
// fill it. Its band changes voyage speed.
S.length=0;
const BANDS=[[75,'SHIPSHAPE','+10%','#79a85a'],[50,'SOUND','+5%','#9fbf4e'],[25,'WORN','±0%','#d9ad55'],[0,'LEAKING','−10%','#c2483f']];
const band=v=>BANDS.find(b=>v>=b[0]);
const REST={chore_tar:2,chore_sails:2.5,chore_splice:3,chore_careen:2,chore_holystone:2.5,chore_watch:3};
const vessel=(ic,name,v,locked,hl)=>{const b=band(v);return `<div class="bc ${hl?'':'dim'}" style="flex:1;display:flex;align-items:center;gap:12px;padding:8px 12px;${locked?'opacity:.5':''}${hl?';box-shadow:0 0 14px rgba(194,72,63,.4);border-color:#c2483f':''}">
 <div class="frame" style="width:40px;height:40px;border-width:1px">${I(ic,34)}</div>
 <div style="flex:1"><div style="display:flex;align-items:center;gap:8px"><b style="font-size:14px">${name}</b>${locked?`<span class="tag d" style="font-size:10px">${I('lock',10)} CAPTAIN · LV 60</span>`:`<span class="tag" style="font-size:10px;border-color:${b[3]};color:${b[3]}">${b[1]}</span><span style="margin-left:auto;font-size:12px;font-weight:700;color:${b[3]}">Voyages ${b[2]} speed</span>`}</div>
 <div style="position:relative;margin-top:6px"><div class="bar" style="height:10px">${locked?'':`<i style="width:${v}%;background:${b[3]}"></i>`}</div>${[25,50,75].map(t=>`<span style="position:absolute;left:${t}%;top:-2px;width:1px;height:14px;background:#a8977e"></span>`).join('')}</div>
 <div class="dim" style="font-size:11px;margin-top:3px">${locked?'Build a ship (Crafting) to own one':`Hull <b style="color:#efe3cc">${v}%</b> · −0.25% per voyage · ${v>=75?'about '+Math.round((v-75)/0.25)+' voyages before it drops to Sound':'<b style="color:#79a85a">'+Math.ceil((75-v)/2)+' Tarring the Hull</b> to get back to Shipshape'}`}</div></div></div>`};
const hullPill=(v,hl)=>{const b=band(v);return `<div style="display:flex;align-items:center;gap:8px;border:1px solid ${hl?b[3]:'#5a4b3c'};background:#0d0b09;padding:3px 10px;${hl?'box-shadow:0 0 10px rgba(194,72,63,.45)':''}"><span class=lbl>SKIFF HULL</span><div class="bar" style="width:70px;height:6px;border:0"><i style="width:${v}%;background:${b[3]}"></i></div><b style="font-size:12px;color:${b[3]}">${v}% ${b[1]}</b><span style="font-size:11px;color:${b[3]}">${b[2]} speed</span></div>`};
const seaBox=(v,hl)=>`<div style="display:flex;gap:8px;align-items:stretch">${vessel('sail_coastal_run','Your Skiff',v,0,hl)}${vessel('sail_trade_route','Your Ship',0,1)}</div>`;
const schip=(t,c,bg)=>`<span style="display:inline-flex;align-items:center;gap:3px;padding:1px 6px;background:${bg||'#0d0b09'};border:1px solid ${c};color:${c};font-size:10px;font-weight:800;letter-spacing:.5px;white-space:nowrap">${t}</span>`;
// voyage card: [icon,name,lvl,sec,xp]
const VOY=[['sail_coastal_run','Coastal Run',40,4.5,24],['sail_island_hop','Island Hop',45,5.0,30],['sail_river_trade','River Trade',50,5.5,37]];
const vcard=(n,v,act)=>{const b=band(v),open=LV>=n[2],m={'+10%':1/1.1,'+5%':1/1.05,'±0%':1,'−10%':1/0.9}[b[2]];
 return `<div class="bc ${act?'':'dim'}" style="width:184px;padding:0;display:flex;flex-direction:column;${open?'':'opacity:.55;'}${act?'box-shadow:0 0 18px rgba(243,205,117,.25)':''}">
 <div style="height:76px;background:#0d0b09;border-bottom:2px solid #4e8fb0;display:flex;align-items:center;justify-content:center;position:relative">${I(n[0],60)}<span style="position:absolute;top:5px;left:5px">${open?tag('LV '+n[2],'d'):lockTag(n[2])}</span>${act?'<span style="position:absolute;bottom:4px;right:6px;font-size:9px;font-weight:800;letter-spacing:1.5px;color:#f3cd75"><span class="dia" style="width:5px;height:5px;margin-right:4px"></span>SAILING</span>':''}</div>
 <div style="padding:6px 7px;display:flex;flex-direction:column;gap:5px"><b style="text-align:center;font-size:13px">${n[1]}</b>${timer((n[3]*m).toFixed(1)+'s',n[4],act?40:0)}
 <div style="display:flex;gap:4px;justify-content:center">${schip(b[2]+' '+b[1].toLowerCase(),b[3])}</div></div></div>`};
const scard=(n,act,glow)=>ccard(n,act).replace(/<div style="display:flex;gap:4px;justify-content:center">/,`<div style="display:flex;gap:4px;justify-content:center">${schip('+'+REST[n[0]]+'% hull','#79a85a','#16200f')}`).replace('class="bc','class="bc'+(glow?' glow':''));
const S_chores=CH.filter(c=>c[3]==1);
const fold1=(ic,t,n)=>folded(ic,t,n).replace('flex:1;','');
const body=(v,hl,actV)=>`${sailHead}
 ${grpHead('sail_coastal_run','Skipper','<b style="font-size:12px">2 / 3</b><span class=lbl>VOYAGES</span>',1,67).replace('<i style="flex:1;height:1px',hullPill(v,hl)+'<i style="flex:1;height:1px')}
 <div style="display:flex;gap:8px">${VOY.map((n,i)=>vcard(n,v,actV&&i==1)).join('')}</div>
 ${grpHead('chore_swab','Dock work','<b style="font-size:12px">8 / 12</b><span class=lbl>UNLOCKED</span>',1,67)}
 <div style="display:flex;align-items:center;gap:8px;margin:0 0 -4px"><span style="font-size:10px;font-weight:800;letter-spacing:2px;color:#d9ad55">SKIPPER CHORES</span><span class="dim" style="font-size:11px">mend your skiff's hull</span><i style="flex:1;height:1px;background:linear-gradient(90deg,#5a4b3c,transparent)"></i><span class="dim" style="font-size:11px">Deckhand chores: a wage only (not your boat) · Captain chores mend the ship</span></div>
 <div style="display:flex;gap:8px">${S_chores.map(c=>scard(c,!actV&&c[1]=='Tarring the Hull',hl&&c[1]=='Tarring the Hull')).join('')}</div>`;
const st=`<style>.glow{box-shadow:0 0 16px rgba(121,168,90,.6)!important;border-color:#79a85a!important}</style>`;
S.push(chrome('sailing',st+body(82,0,1),'',['sail_island_hop','Sailing · Island Hop','#4e8fb0',40]));
// ---- screen 2: left too long, the skiff leaks; hover card on the bar explains the bands ----
const hover=`<div class="bc" style="position:absolute;z-index:7;left:672px;top:244px;width:340px;padding:10px 12px;background:rgba(24,20,17,.98);box-shadow:0 6px 20px rgba(0,0,0,.7);font-size:12px;display:flex;flex-direction:column;gap:5px">
 <div class="lbl" style="color:#d9ad55">SEAWORTHINESS (HOVER)</div>
 ${BANDS.map(b=>`<div style="display:flex;align-items:center;gap:8px"><span style="width:64px;color:#a8977e">${b[0]}-${b[0]==75?100:b[0]+25}%</span><b style="color:${b[3]};width:86px">${b[1]}</b><span>Voyages <b style="color:${b[3]}">${b[2]}</b> speed</span></div>`).join('')}
 <div style="height:1px;background:#3e342b;margin:2px 0"></div>
 <div>Each voyage (yours or your First Mate's) wears the hull <b>0.25%</b>. Upkeep chores mend it <b style="color:#79a85a">2-3%</b> each, so about 1 chore per 10 voyages keeps it Shipshape.</div>
 <div class="dim">A new boat starts at 100%. Wear never stops a voyage; it only slows it.</div></div>`;
S.push(chrome('sailing',st+body(18,1,0)+hover,'',['chore_tar','Sailing · Tarring the Hull','#4e8fb0',30]));
