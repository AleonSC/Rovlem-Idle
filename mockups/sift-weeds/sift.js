// Sift Weeds mockup (Farming): 5 weeds per action, a chance at a seed you can plant.
const FC='#8fb04e', LV=44;
// seeds you can plant at Farming 44 (Farmer): id, name, crop level, % per sift
const SEEDS=[['potato_seed','Potato Seed',1,6],['onion_seed','Onion Seed',8,5],['cabbage_seed','Cabbage Seed',15,4],['wheat_seed','Wheat Seed',25,3.5],
 ['pumpkin_seed','Pumpkin Seed',33,2.5],['mint_seed','Mint Seed',40,2.5],['sage_seed','Sage Seed',44,1.5]];
const lockTxt=lv=>`<span style="position:absolute;left:0;right:0;top:40px;text-align:center;font-size:13px;font-weight:800;color:#f3cd75">Requires level ${lv}</span>`;
const cardTop=(ic,lv,o)=>`<div class="well" style="height:100px;margin:5px 5px 0;border:0;border-bottom:3px solid ${FC};background:rgba(13,11,9,.75)">${I(ic,72,o.locked?'opacity:.6':'')}
  <div style="position:absolute;top:8px;left:8px;display:flex;flex-direction:column;gap:4px"><span class="tag d" style="width:64px;height:22px;justify-content:center;padding:0">LV ${lv}</span>${o.locked?'':'<span class="sbtn" style="width:64px;height:22px;padding:0">+ Queue</span>'}</div>
  ${o.count!=null?`<span style="position:absolute;top:8px;right:10px;font-size:11px;font-weight:800;color:${o.count?'#efe3cc':'#c2483f'}">×${o.count}</span>`:''}
  ${o.isNew?`<span class="tag" style="position:absolute;bottom:6px;right:8px;font-size:9px;border-color:${FC};color:#b9d47a">NEW</span>`:''}</div>`;
const tmr=(s,xp,p)=>`<div class="timer" style="height:22px;justify-content:center;gap:6px;font-size:11px">${p?`<i style="width:${p}%"></i>`:''}<span><img src="icon_time.png" style="width:12px;height:12px">${s.toFixed(1)}s</span><span style="color:#a8977e">/</span><span><img src="icon_xp.png" style="width:12px;height:12px">+${xp} xp</span></div>`;
const io=(ins,outs)=>`<div style="display:flex;align-items:center;gap:5px;background:#26201b;border:1px solid #3e342b;padding:3px 6px;font-size:11px">${ins.map(x=>I(x[0],18)+'<span>'+x[1]+'</span>').join('<span class="dim">+</span>')}<span class="dim" style="margin-left:auto">→</span>${outs.map(x=>I(x[0],18)+'<span>'+x[1]+'</span>').join('<span class="dim" style="margin:0 2px">·</span>')}</div>`;
const card=(inner,o)=>`<div class="bc ${o.active?'':'dim'}" style="width:206px;padding:0;display:flex;flex-direction:column;position:relative;${o.active?'box-shadow:0 0 18px rgba(243,205,117,.25)':''}">${inner}</div>`;
const node=(ic,name,lv,s,xp,ins,outs,l1,l2,o={})=>card(cardTop(ic,lv,o)+`<div style="padding:9px 12px 12px;display:flex;flex-direction:column;gap:6px">
  <b style="font-size:15px;text-align:center">${name}</b>${tmr(s,xp,o.active?55:0)}${io(ins,outs)}
  <div style="font-size:11px;text-align:center;line-height:1.35;min-height:30px"><span style="color:${o.gold?'#f3cd75':'#efe3cc'}">${l1}</span><br><span class="dim">${l2}</span></div></div>`,o);
const groupHead=(ic,t,note,n,open)=>`<div class="bc dim" style="display:flex;align-items:center;gap:10px;padding:8px 12px;flex-shrink:0">${I(open?'chevron_down':'chevron_right',10)}${I(ic,24)}<b style="color:#d9ad55;font-size:14px">${t}</b><span class="dim" style="font-size:12px">${note}</span>${n?`<div style="margin-left:auto;display:flex;align-items:center;gap:8px;border:1px solid #5a4b3c;background:#0d0b09;padding:3px 10px"><b style="font-size:12px">${n}</b><span class=lbl>UNLOCKED</span></div>`:''}</div>`;
const header=`<div style="display:flex;align-items:center;gap:16px;flex-shrink:0">
  <div class="frame" style="width:70px;height:70px;margin-top:8px;border-color:${FC}">${I('farming',56)}<span class="ft">${tag('LV '+LV)}</span></div>
  <div style="flex:1;max-width:640px"><div style="display:flex;align-items:center;gap:12px"><span style="font-size:28px;font-weight:800">Farming</span>${tag('◆ FARMER ◆','d')}</div>
   <div class="bar" style="margin-top:6px;height:10px;border-color:#8a6a2c"><i style="width:35%;background:${FC}"></i></div>
   <div style="display:flex;gap:10px;margin-top:5px;font-size:12px"><span><img src="icon_xp.png" style="width:12px;height:12px;vertical-align:-2px"> <b style="color:#f3cd75">52,100 / 55,000</b> XP · 2,900 to LV 45</span><span class="dim">Grow crops for Cooking</span></div></div>
  <div style="margin-left:auto;display:flex;gap:10px;align-items:center"><div class="ib">${I('icon_about',24)}</div><div class="ib">${I('icon_proficiency',24)}</div></div></div>`;
const scene=`<div class="bc" style="height:96px;padding:5px;flex-shrink:0"><div style="height:100%;background:url(bg_farming.png) center/auto 100%;image-rendering:pixelated;display:flex;align-items:flex-end;justify-content:center;padding-bottom:4px">
  <img src="player_none.png" style="width:80px;height:80px;margin-right:-6px">${I('sieve',44,'margin-bottom:14px')}${I('weeds',30,'margin-bottom:6px;margin-left:4px')}</div></div>`;
const row=h=>`<div style="display:flex;gap:8px;margin-top:-4px;justify-content:center;padding:0 12px">${h}</div>`;
const total=SEEDS.reduce((a,s)=>a+s[3],0);
const cards=row(
 node('pull_weeds','Pulling Weeds',1,2.5,6,[],[['weeds','1–2'],['potato_seed','5%']],'a farmhand\'s chore','weeds for the bin and the sieve')+
 node('sieve','Sift Weeds',3,3.0,10,[['weeds',5]],[['potato_seed','?']],`◆ ${total}% chance of a seed`,'one you can plant · 7 kinds',{active:1,count:143,gold:1,isNew:1})+
 node('till_soil','Tilling Soil',5,3.0,9,[],[['coins','1–3'],['onion_seed','5%']],'a coin wage','')+
 node('gather_water','Gathering Water',12,3.5,14,[],[['coins','2–4'],['cabbage_seed','5%']],'a coin wage','')+
 node('plant_seeds','Planting Seeds',20,4.0,20,[],[['coins','2–5'],['wheat_seed','6%']],'a coin wage',''));
const groups=(c)=>groupHead('potato','Your field','5 / 15 plots open · 2 ripe','',0)+groupHead('pull_weeds','Farm chores','work on other people\'s farms; sift the weeds for seeds','6 / 6',1)+c+groupHead('potato','Vegetables','','8 / 8',0)+groupHead('mint_seed','Herbs','','2 / 5',0);
window.GAINS=[['weeds','-5','Weeds'],['onion_seed','+1','Onion Seed']];
S.push(chrome('farming',header+scene+groups(cards),'',['sieve','Farming · Sift Weeds',FC,55]));
// 2: the loot table on hover
const loot=`<div class="bc" style="position:absolute;left:560px;top:430px;width:330px;padding:12px 14px;z-index:6;box-shadow:0 8px 30px rgba(0,0,0,.7)">
 <div style="display:flex;align-items:center;gap:10px">${I('sieve',36)}<div><b style="font-size:15px">Sift Weeds</b><div class="dim" style="font-size:11px">Farming · level 3 · 5 Weeds a sift</div></div></div>
 <div class="sec" style="margin:10px 0 6px">LOOT<small>per sift, for you (Farming 44)</small><i></i></div>
 ${SEEDS.map(s=>`<div style="display:flex;align-items:center;gap:8px;font-size:12px;padding:3px 0">${I(s[0],20)}<span>${s[1]}</span><span class="dim" style="font-size:10px">crop lv ${s[2]}</span><b style="margin-left:auto;color:#f3cd75">${s[3]}%</b></div>`).join('')}
 <div style="display:flex;align-items:center;gap:8px;font-size:12px;padding:3px 0;border-top:1px solid #3e342b;margin-top:4px">${I('weeds',20)}<span class="dim">Nothing (the weeds are used up)</span><b style="margin-left:auto;color:#a8977e">${100-total}%</b></div>
 <div class="dim" style="font-size:11px;line-height:1.4;margin-top:8px">Only seeds for plots you've reached; higher crops are rarer. New crops join the list as you level. Tree saplings never come from weeds.</div></div>`;
S.push(chrome('farming',header+scene+groups(cards)+loot,'',['sieve','Farming · Sift Weeds',FC,55]));
