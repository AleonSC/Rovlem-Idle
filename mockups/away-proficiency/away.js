// Welcome back report + proficiency. Three ways to show the node proficiency (and the skill's average) gained while away.

const PB='rgba(90,130,190,.75)',PT='#9fc0ea',PE='#3e5a80';
const ptag=(t,up)=>`<span style="display:inline-flex;align-items:center;gap:4px;padding:1px 8px;font-size:11px;font-weight:700;letter-spacing:1px;background:#1c1815;border:1px solid ${up?'#5a82be':PE};color:${up?PT:'#a8977e'}">${I('icon_proficiency',11)}${t}</span>`;
const lv=(t,up)=>`<span style="padding:1px 8px;font-size:11px;font-weight:700;letter-spacing:1px;background:#1c1815;border:1px solid ${up?'#d9ad55':'#5a4b3c'};color:${up?'#f3cd75':'#a8977e'}">${t}</span>`;
const well=(ic,w=38,c='#8a6a2c')=>`<div style="width:${w}px;height:${w}px;flex-shrink:0;display:flex;align-items:center;justify-content:center;background:#0d0b09;border:1px solid ${c}">${I(ic,w-6)}</div>`;
const bar=(p,c,from,bc='#3e342b')=>`<div style="position:relative;height:8px;margin-top:6px;background:#0d0b09;border:1px solid ${bc}">${from!=null?`<i style="position:absolute;left:0;top:0;bottom:0;width:${from}%;background:${c};opacity:.55"></i><i style="position:absolute;left:${from}%;top:0;bottom:0;width:${p-from}%;background:${c};box-shadow:0 0 6px ${c}"></i>`:`<i style="position:absolute;left:0;top:0;bottom:0;width:${p}%;background:${c}"></i>`}</div>`;
const stat=(v,l,c,bt='#8a6a2c')=>`<div style="flex:1;margin:0 5px;padding:10px 12px;text-align:center;background:#26201b;border:1px solid #3e342b;border-top:2px solid ${bt}"><div style="font-size:22px;font-weight:700;color:${c}">${v}</div><div style="font-size:10px;letter-spacing:1.5px;font-weight:700;color:#a8977e;margin-top:2px">${l}</div></div>`;
const hl=(ic,kind,text,tone,detail)=>{const t={gold:['#312922','#8a6a2c','#f3cd75'],prof:['#18202c','#5a82be',PT]}[tone];return `<div style="flex:1 1 30%;min-width:200px;margin:0 5px 8px;padding:8px 10px;display:flex;align-items:center;gap:10px;background:${t[0]};border:1px solid ${t[1]}">${well(ic)}<div><div style="font-size:10px;letter-spacing:1px;font-weight:700;color:${t[2]}">${kind}</div><div style="font-size:14px;font-weight:700">${text}</div>${detail?`<div class="dim" style="font-size:12px">${detail}</div>`:''}</div></div>`};
const card=(inner)=>`<div style="padding:10px 12px;background:#26201b;border:1px solid #3e342b">${inner}</div>`;
const row=(...a)=>`<div style="display:flex;align-items:center;gap:8px">${a.join('')}</div>`;
const grow='<span style="flex:1"></span>';
const dim=(t,st='')=>`<span class="dim" style="font-size:12px;${st}">${t}</span>`;
const NEW=(t)=>`<span style="background:#c2483f;color:#fff;font-size:9px;font-weight:800;letter-spacing:1px;padding:1px 5px;border:1px solid #000;margin-left:6px">${t}</span>`;

const actionHead=row(well('rock_copper'),`<div style="flex:1;margin-left:2px"><div style="font-size:14px;font-weight:700">Mining · Copper Rock</div></div>`,`<span style="display:flex;align-items:center;gap:6px;font-size:12px;font-weight:700;color:#79a85a"><span class="dia" style="background:#79a85a"></span>Still running</span>`);
const xpRow=`<div style="margin-top:10px">${row(lv('LV 42 → 43',1),`<span style="font-size:12px;color:#79a85a">+31.2K xp</span>`,grow,dim('18% to 44'))}${bar(18,'#b9824e')}</div>`;
const loot=`<div>${sec('LOOT','3 items')}
 ${[['ore_copper','+1,174','Copper ore'],['coins','+2,340','Coins'],['diamond','+3','Diamond']].map((t,i)=>`<div style="display:flex;align-items:center;gap:8px;padding:6px 8px;margin-bottom:8px;background:${i==2?'#312922':'#26201b'};border:1px solid ${i==2?'#f3cd75':'#3e342b'}">${I(t[0],28)}<div><div style="font-size:15px;font-weight:700;color:${i==2?'#f3cd75':'#79a85a'}">${t[1]}</div><div class="dim" style="font-size:11px">${t[2]}</div></div></div>`).join('')}</div>`;

function report(body,note){
 return `<div style="position:absolute;inset:0;background:rgba(5,4,3,.74);z-index:4"></div>
 <div class="bc" style="position:absolute;z-index:5;left:50%;top:50%;transform:translate(-50%,-50%);width:880px;padding:0;box-shadow:0 10px 40px rgba(0,0,0,.7)">
  <div style="display:flex;flex-direction:column;align-items:center;padding:22px 24px 0">${kick('WELCOME BACK')}<div style="margin-top:8px">${plank('GOD',1)}</div>
   <div class="dim" style="font-size:13px;margin-top:10px">You kept mining while you were away.</div>
   <div style="margin-top:10px">${tag(I('icon_time',12)+'4h 12m away','d')}</div><div style="align-self:stretch;margin:16px -6px 0">${rule}</div></div>
  <div style="padding:16px 24px 2px">${body}</div>
  <div style="display:flex;justify-content:center;margin:0 5px 5px;padding:14px 24px 16px;border-top:1px solid #3e342b">${ribbon('COLLECT',260)}</div>
 </div>
 <div style="position:absolute;z-index:6;left:12px;top:12px;max-width:300px;background:rgba(0,0,0,.88);border:1px solid #8a6a2c;color:#f3cd75;font-size:13px;line-height:1.45;padding:8px 12px">${note}</div>`;
}
const totals=(extra='')=>`<div style="display:flex;margin:0 -5px 14px">${stat('+1','LEVEL','#f3cd75')}${stat('31.2K','XP EARNED','#efe3cc')}${stat('+1,177','ITEMS GAINED','#79a85a')}${extra}</div>`;
const cols=(l,r)=>`<div style="display:flex;gap:20px;margin-bottom:14px"><div style="flex:1;min-width:0">${l}</div><div style="flex:1;min-width:0">${r}</div></div>`;

// ---- A: inline, in "Your action" under the XP bar ----
const profRow=`<div style="margin-top:10px;padding-top:10px;border-top:1px dashed #3e342b">${row(ptag('P 41 → 44',1),`<span style="font-size:12px;color:${PT}">Copper Rock +3</span>`,grow,dim('62% to 45'))}${bar(62,PB,null,PE)}
 <div style="display:flex;gap:12px;margin-top:6px;font-size:11px" class="dim"><span>Speed <b style="color:${PT}">−8.4% → −8.9%</b></span><span>Extra ore <b style="color:${PT}">+4.1% → +4.4%</b></span></div>
 <div style="display:flex;align-items:center;gap:8px;margin-top:8px">${I('mining',16)}<span style="font-size:12px">Mining proficiency <b style="color:${PT}">31% → 32%</b></span>${grow}${dim('next unlock at 40%')}</div></div>`;
S.push(report(`${totals()}<div style="display:flex;margin:0 -5px 6px">${hl('mining','LEVEL UP','Mining 42 → 43','gold')}</div>
 ${cols(`${sec('YOUR ACTION')}${card(actionHead+xpRow+profRow)}`,loot)}`,
 '<b>A · Inline.</b> The node\'s proficiency sits under the XP bar in "Your action": level before → after, its blue bar, what it changed, and the skill\'s average. Smallest change.'));

// ---- B: its own section, one row per node (a queue that ran three rocks), with the skill average meter ----
const UN=[5,10,25,40,50,75,90,100];
const avgMeter=(from,to)=>`<div style="position:relative;height:10px;margin:8px 0 14px;background:#0d0b09;border:1px solid ${PE}"><i style="position:absolute;left:0;top:0;bottom:0;width:${from}%;background:${PB};opacity:.55"></i><i style="position:absolute;left:${from}%;top:0;bottom:0;width:${to-from}%;background:${PB};box-shadow:0 0 6px ${PB}"></i>
 ${UN.map(u=>`<span style="position:absolute;left:${u}%;top:50%;width:7px;height:7px;transform:translate(-50%,-50%) rotate(45deg);background:${u<=to?'#d9ad55':'#26201b'};border:1px solid ${u<=to?'#f3cd75':'#5a4b3c'}"></span>`).join('')}
 <span style="position:absolute;left:40%;top:12px;transform:translateX(-50%);font-size:9px;color:#a8977e;white-space:nowrap">40%</span></div>`;
const nodeRow=(ic,n,a,b,p,eff)=>`<div style="padding:7px 0;border-bottom:1px solid #312922">${row(well(ic,34,'#5a82be'),`<div style="flex:1;min-width:0"><div style="display:flex;align-items:center;gap:8px"><span style="font-size:13px;font-weight:700">${n}</span>${ptag('P '+a+' → '+b,1)}${grow}${dim(p+'% to '+(b+1))}</div>${bar(p,PB,null,PE).replace('margin-top:6px','margin-top:5px')}<div class="dim" style="font-size:11px;margin-top:4px">${eff}</div></div>`)}</div>`;
const profSec=`${sec('PROFICIENCY'+NEW('NEW'),'3 nodes')}${card(
 nodeRow('rock_copper','Copper Rock',41,44,62,'Speed −8.9% · extra ore +4.4%')+
 nodeRow('rock_tin','Tin Rock',38,40,15,'Speed −8.1% · extra ore +4.0%')+
 nodeRow('rock_iron','Iron Rock',12,19,40,'Speed −3.7% · extra ore +1.9%')+
 `<div style="margin-top:10px">${row(I('mining',18),`<span style="font-size:13px;font-weight:700">Mining proficiency</span>`,`<b style="font-size:13px;color:${PT}">31% → 34%</b>`,grow,dim('6% to <b style="color:#f3cd75">+5% skill XP</b>'))}${avgMeter(31,34)}</div>`)}`;
const actB=card(row(well('queue'),`<div style="flex:1"><div style="font-size:14px;font-weight:700">Queue · 3 Mining tasks</div><div class="dim" style="font-size:12px">Copper → Tin → Iron</div></div>`,`<span style="display:flex;align-items:center;gap:6px;font-size:12px;font-weight:700;color:#79a85a"><span class="dia" style="background:#79a85a"></span>Still running</span>`)+xpRow);
S.push(report(`${totals()}${cols(`${sec('YOUR ACTION')}${actB}<div style="height:14px"></div>${profSec}`,loot.replace('Copper ore','Ores (copper, tin, iron)'))}`,
 '<b>B · Own section.</b> A "Proficiency" block under your action: one row per node you worked (here a queue ran three rocks), then the skill\'s average on a meter with the unlock ◆ marks and what the next one gives.'));

// ---- C: headline: a blue total, an unlock highlight when one is crossed, and a one-line chip in the action ----
const chipC=`<div style="margin-top:10px;display:flex;align-items:center;gap:8px;padding:4px 8px;background:#0d0b09;border:1px solid ${PE}">${I('icon_proficiency',14)}<span style="font-size:12px">Copper Rock</span>${ptag('P 41 → 44',1)}${grow}<span style="font-size:12px;color:${PT}">Mining 24% → 25%</span></div>`;
S.push(report(`${totals(stat('+3','PROFICIENCY',PT,'#5a82be'))}<div style="display:flex;margin:0 -5px 6px">${hl('mining','LEVEL UP','Mining 42 → 43','gold')}${hl('icon_proficiency','MINING PROFICIENCY 25%','−5% action time on every node','prof','Unlocked after 3h 40m')}</div>
 ${cols(`${sec('YOUR ACTION')}${card(actionHead+xpRow+chipC)}`,loot)}`,
 '<b>C · Headline.</b> Proficiency gets a blue total next to XP, and crossing a skill unlock (here 25%) gets its own highlight card like a level-up. The action card only keeps a one-line chip.'));

// ---- D: one strip under the level-up card: a chip per node that gained proficiency, nothing else ----
const pchipD=(ic,n,a,b,p)=>`<div style="flex:1;min-width:0;display:flex;align-items:center;gap:8px;padding:6px 8px;background:#18202c;border:1px solid #5a82be">${well(ic,30,'#5a82be')}<div style="flex:1;min-width:0"><div style="display:flex;align-items:center;justify-content:space-between;gap:6px"><span style="font-size:12px;font-weight:700;white-space:nowrap">${n}</span><span style="font-size:11px;font-weight:700;color:${PT};white-space:nowrap">${I('icon_proficiency',11,'vertical-align:-1px')} ${a} → ${b}</span></div><div style="height:4px;margin-top:5px;background:#0d0b09"><i style="display:block;height:100%;width:${p}%;background:${PB}"></i></div></div></div>`;
const strip=`<div style="display:flex;gap:10px;margin:0 0 14px">${pchipD('rock_copper','Copper Rock',41,44,62)}${pchipD('rock_tin','Tin Rock',38,40,15)}${pchipD('rock_iron','Iron Rock',12,19,40)}</div>`;
const actD=card(row(well('queue'),`<div style="flex:1"><div style="font-size:14px;font-weight:700">Queue · 3 Mining tasks</div><div class="dim" style="font-size:12px">Copper → Tin → Iron</div></div>`,`<span style="display:flex;align-items:center;gap:6px;font-size:12px;font-weight:700;color:#79a85a"><span class="dia" style="background:#79a85a"></span>Still running</span>`)+xpRow);
S.push(report(`${totals()}<div style="display:flex;margin:0 -5px 2px">${hl('mining','LEVEL UP','Mining 42 → 43','gold')}</div>${strip}
 ${cols(`${sec('YOUR ACTION')}${actD}`,loot.replace('Copper ore','Ores (copper, tin, iron)'))}`,
 '<b>D · Strip.</b> One row under the level-up card: a chip for each node that gained proficiency (level before → after, bar to the next). Nothing else changes.'));
