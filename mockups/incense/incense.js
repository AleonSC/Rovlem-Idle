// Incense mockup: builds on devotion.js (loaded first), then replaces its screens.
S.length=0;
const INC=[ // id, name, lv, herb, herbN, ashN, effect, burns
 ['ash','Ash Cone',5,null,0,4,'+10% favor per burn',25],
 ['sage','Sage Incense',25,'sage',1,2,'20% chance a burn spares its offering',25],
 ['thyme','Thyme Incense',40,'thyme',1,2,'Pyres burn 10% faster',25],
 ['lavender','Lavender Incense',50,'lavender',1,3,'+25% favor per burn',25],
 ['moonleaf','Moonleaf Incense',60,'moonleaf',1,3,'Relics found twice as often',25],
 ['glowcap','Glowcap Incense',80,'glowcap',1,4,'Each burn gives 10% of its favor to every other god',25],
 ['starbloom','Starbloom Incense',95,'starbloom',1,5,'+40% favor, 20% chance to spare the offering',30]];
const fix=s=>s.replace('<b style="color:#e0899a">640</b> / 1,000 favor','<b style="color:#e0899a">6,400</b> / 10,000 favor');
// censer strip: sits between the scene and the pyres, always visible while on Devotion
const censer=(o={})=>`<div class="bc" style="display:flex;align-items:center;gap:14px;padding:8px 14px;flex-shrink:0;border-color:#8a6a2c">
 <div class="frame" style="width:48px;height:48px">${I('censer',40)}</div>
 <div style="width:96px"><div class="lbl" style="color:#d9ad55">CENSER</div><div class="dim" style="font-size:11px">burns with the pyres</div></div>
 <div class="well" style="width:40px;height:40px">${I('inc_sage',32)}</div>
 <div style="flex:1;max-width:420px;display:flex;flex-direction:column;gap:4px">
  <div style="display:flex;align-items:baseline;gap:8px"><b style="font-size:14px">Sage Incense</b><span style="font-size:12px;color:#e0899a">◆ 20% chance a burn spares its offering</span></div>
  <div class="bar" style="height:6px"><i style="width:56%;background:#9fbf8a"></i></div>
  <div style="display:flex;justify-content:space-between;font-size:11px"><span><b>14</b> / 25 burns left on this stick</span><span class="dim">38 sticks in bank</span></div>
 </div>
 <div style="margin-left:auto;display:flex;align-items:center;gap:8px">
  <span class="seg" style="display:flex;border:1px solid #5a4b3c">${['Auto-light','Off'].map((t,i)=>`<span style="padding:5px 10px;font-size:11px;font-weight:700;${i==0?'background:#312922;color:#f3cd75;box-shadow:inset 0 0 0 1px #d9ad55':'color:#a8977e'}">${t}</span>`).join('')}</span>
  <span class="btn" style="height:28px;padding:0 14px;font-size:12px">Change</span>
 </div></div>`;
// panel 1: censer strip added, scene shows the censer smoking beside the pyre
let p1=fix(panel).replace('height:118px','height:96px')
 .replace('<img src="pyre_oak.png" style="width:72px;height:72px;margin-bottom:6px">','<img src="pyre_oak.png" style="width:72px;height:72px;margin-bottom:6px"><img src="censer.png" style="width:44px;height:44px;margin-left:16px;margin-bottom:8px">');
const PH='<div class="bc dim" style="display:flex;align-items:center;gap:10px;padding:8px 12px;flex-shrink:0">';
p1=p1.replace(PH,censer()+PH);
S.push(p1);
// panel 2: the Incense group (crafted in Devotion), pyres folded
const incCard=(r,o={})=>`<div class="bc ${o.active?'':'dim'}" style="width:206px;padding:0;display:flex;flex-direction:column;${o.active?'box-shadow:0 0 18px rgba(243,205,117,.25)':''}${o.locked?';opacity:.5':''}">
 <div class="well" style="height:96px;margin:5px 5px 0;border:0;border-bottom:3px solid ${RC};background:rgba(13,11,9,.75)">${I('inc_'+r[0],72,o.locked?'opacity:.6':'')}
  <div style="position:absolute;top:8px;left:8px;display:flex;flex-direction:column;gap:4px"><span class="tag d" style="width:64px;height:22px;justify-content:center;padding:0">LV ${r[2]}</span>${o.locked?'':'<span class="sbtn" style="width:64px;height:22px;padding:0">+ Queue</span>'}</div>
  ${o.lit?`<span style="position:absolute;bottom:6px;right:10px;font-size:10px;letter-spacing:1px;font-weight:800;color:#f3cd75">◆ IN CENSER</span>`:''}
  ${o.locked?`<span style="position:absolute;left:0;right:0;top:36px;text-align:center;font-size:13px;font-weight:800;color:#f3cd75">Requires level ${r[2]}</span>`:''}
 </div>
 <div style="padding:9px 12px 12px;display:flex;flex-direction:column;gap:6px">
  <b style="font-size:15px;text-align:center">${r[1]}</b>
  <div class="timer" style="height:22px;justify-content:center;gap:6px;font-size:11px">${o.active?'<i style="width:30%"></i>':''}<span><img src="icon_time.png" style="width:12px;height:12px">3.0s</span><span style="color:#a8977e">/</span><span><img src="icon_xp.png" style="width:12px;height:12px">+${Math.round(6+r[2]*0.6)} xp</span></div>
  <div style="display:flex;align-items:center;gap:6px;background:#26201b;border:1px solid #3e342b;padding:3px 6px;font-size:11px">${r[3]?I(r[3],18)+'<span>'+r[4]+'</span><span class="dim">+</span>':''}${I('ash',18)}<span>${r[5]}</span><span class="dim" style="margin-left:auto">→</span>${I('inc_'+r[0],18)}<span>1</span></div>
  <div style="font-size:11px;color:#e0899a;text-align:center;min-height:28px;line-height:1.3">◆ ${r[6]}<br><span class="dim">${r[7]} burns a stick</span></div>
 </div></div>`;
let p2=fix(panel).replace('height:118px','height:96px');
const cut=p2.indexOf(PH);
const end=p2.lastIndexOf('</div></div></div>'); // close of content/mainrow/screen
const groupHead=(ic,t,note,n,open)=>`<div class="bc dim" style="display:flex;align-items:center;gap:10px;padding:8px 12px;flex-shrink:0">${I(open?'chevron_down':'chevron_right',10)}${I(ic,24)}<b style="color:#d9ad55;font-size:14px">${t}</b><span class="dim" style="font-size:12px">${note}</span><div style="margin-left:auto;display:flex;align-items:center;gap:8px;border:1px solid #5a4b3c;background:#0d0b09;padding:3px 10px"><b style="font-size:12px">${n}</b><span class=lbl>UNLOCKED</span></div></div>`;
p2=p2.slice(0,cut)+censer()+groupHead('log_oak','Pyres','burn a log + an offering for favor','3 / 7',0)
 +groupHead('inc_ash','Incense','herbs and Ash make sticks for the censer','2 / 7',1)
 +`<div style="display:flex;gap:8px;margin-top:-4px;justify-content:center;padding:0 12px;flex-wrap:wrap">${incCard(INC[0],{active:1})}${incCard(INC[1],{lit:1})}${incCard(INC[2],{locked:1})}${incCard(INC[3],{locked:1})}${incCard(INC[4],{locked:1})}</div>`
 +p2.slice(end);
p2=p2.replace('Devotion · Oak Pyre for Solenne','Devotion · Ash Cone').replace("act[0]",'act[0]');
S.push(p2.replace('<div class="well">'+I('pyre_oak',32),'<div class="well">'+I('inc_ash',32)));
// popup 3: pick the incense
const pick=(r,cnt,o={})=>`<div class="box" style="position:relative;display:flex;align-items:center;gap:12px;padding:7px 10px;${o.sel?'border-color:#d9ad55;background:#312922':''}${o.locked?';opacity:.45':''}">
 ${o.sel?'<span class="dia" style="position:absolute;left:-5px;top:50%;margin-top:-4px;width:9px;height:9px"></span>':''}
 <div class="well" style="width:36px;height:36px">${I('inc_'+r[0],30,o.locked?'filter:grayscale(1)':'')}</div>
 <div style="flex:1"><b style="font-size:13px;${o.sel?'color:#f3cd75':''}">${r[1]}</b><div style="font-size:11px;color:#e0899a">◆ ${r[6]}</div></div>
 ${o.locked?tag('LV '+r[2],'d'):`<span class="dim" style="font-size:11px;width:84px;text-align:right">${cnt} in bank</span>`}
 ${o.locked?'':o.sel?'<span class="sbtn" style="width:60px;opacity:.5">Lit</span>':'<span class="sbtn" style="width:60px">Light</span>'}</div>`;
S.push(p1.replace(/<\/div>$/,`<div style="position:absolute;inset:0;background:rgba(0,0,0,.62);display:flex;align-items:center;justify-content:center">
 <div class="bc" style="width:640px;padding:18px 22px 20px;display:flex;flex-direction:column;gap:12px">
  <div style="display:flex;align-items:center;gap:14px"><div class="frame" style="width:52px;height:52px">${I('censer',40)}</div><div><div style="font-size:26px;font-weight:800;line-height:1.1">Censer</div><div class="dim" style="font-size:12px">One stick burns at a time, one burn per pyre action, offline too</div></div>
   <div class="chev" style="margin-left:auto;align-self:flex-start;width:30px;height:30px">${I('icon_close',16)}</div></div>
  ${rule}
  <div class="box" style="display:flex;align-items:center;gap:14px;padding:10px 12px;border-color:#8a6a2c">
   <div class="well" style="width:48px;height:48px">${I('inc_sage',40)}</div>
   <div style="flex:1;display:flex;flex-direction:column;gap:4px"><div style="display:flex;justify-content:space-between"><b style="color:#f3cd75">Sage Incense</b><span style="font-size:12px"><b>14</b> / 25 burns left</span></div><div class="bar" style="height:6px"><i style="width:56%;background:#9fbf8a"></i></div>
    <div class="dim" style="font-size:11px">When it burns out, Auto-light takes the next Sage Incense from the bank.</div></div>
  </div>
  <div style="display:flex;align-items:center;gap:10px"><span class="lbl" style="color:#d9ad55">AUTO-LIGHT</span><span style="display:flex;border:1px solid #5a4b3c">${['Same incense','Off'].map((t,i)=>`<span style="padding:5px 12px;font-size:11px;font-weight:700;${i==0?'background:#312922;color:#f3cd75;box-shadow:inset 0 0 0 1px #d9ad55':'color:#a8977e'}">${t}</span>`).join('')}</span><span class="btn btn-ghost" style="margin-left:auto;height:26px;padding:0 12px;font-size:11px">Put out</span></div>
  ${sec('INCENSE','helps Devotion only; skilling potions still work alongside')}
  <div style="display:flex;flex-direction:column;gap:6px">${pick(INC[0],'212')}${pick(INC[1],'38',{sel:1})}${pick(INC[2],'',{locked:1})}${pick(INC[3],'',{locked:1})}${pick(INC[4],'',{locked:1})}${pick(INC[5],'',{locked:1})}${pick(INC[6],'',{locked:1})}</div>
 </div></div></div>`));
