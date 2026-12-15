// Altar mockup: builds on devotion.js + incense.js (loaded first), then replaces their screens.
S.length=0;
const AN=[ // id, name, favor, rite (label), rite minutes, held, husbandry lv
 ['hen','Hen',250,'15m',15,6,1],['duck','Duck',500,'30m',30,2,10],['rabbit','Rabbit',800,'45m',45,3,20],
 ['goat','Goat',1500,'1h',60,1,40],['sheep','Sheep',2000,'1h 30m',90,0,46],['pig','Pig',2500,'2h',120,1,54],
 ['cow','Cow',3500,'3h',180,0,60],['yak','Yak',4500,'4h',240,0,72],['golden_ram','Golden Ram',7500,'8h',480,1,85]];
const GOLD='#d9ad55';
// The Rite banner: shown while a rite runs. The blessing works at Tier III for the god it was dedicated to.
const rite=(left,pct)=>`<div class="bc" style="display:flex;align-items:center;gap:14px;padding:8px 14px;flex-shrink:0;border-color:${GOLD};box-shadow:0 0 16px rgba(243,205,117,.22)">
 <div class="frame" style="width:48px;height:48px">${I('altar',40)}</div>
 <div style="width:118px"><div class="lbl" style="color:#f3cd75">◆ RITE ◆</div><div class="dim" style="font-size:11px">for Solenne</div></div>
 <div style="flex:1;max-width:520px;display:flex;flex-direction:column;gap:4px">
  <div style="display:flex;align-items:baseline;gap:8px"><b style="font-size:14px">Blessing at Tier III</b><span style="font-size:12px;color:#f3cd75">◆ +10% extra resource chance in Farming &amp; Foraging</span></div>
  <div class="bar" style="height:8px;border-color:#8a6a2c"><i style="width:${pct}%;background:${GOLD}"></i></div>
  <div style="display:flex;justify-content:space-between;font-size:11px"><span><b>${left}</b> left · runs offline too</span><span class="dim">your favor (Tier II) takes over when it ends</span></div>
 </div>
 <div style="margin-left:auto;text-align:right;font-size:11px" class="dim">Dedicate another animal<br>to add its time (up to 12h)</div></div>`;
const animal=(a,o={})=>{const has=a[5]>0;return `<div class="bc ${has?'':'dim'}" style="width:118px;padding:0;display:flex;flex-direction:column;${o.sel?'border-color:#f3cd75;box-shadow:0 0 14px rgba(243,205,117,.3)':''}">
 <div class="well" style="height:70px;margin:4px 4px 0;border:0;border-bottom:3px solid ${RC};background:rgba(13,11,9,.75)">${I(a[0],56,has?'':'filter:grayscale(1);opacity:.5')}
  <span style="position:absolute;top:4px;right:5px;font-size:10px;font-weight:800;color:${has?'#efe3cc':'#a8977e'}">×${a[5]}</span></div>
 <div style="padding:6px 6px 8px;display:flex;flex-direction:column;align-items:center;gap:3px">
  <b style="font-size:13px;${has?'':'color:#a8977e'}">${a[1]}</b>
  <span style="font-size:11px;color:#e0899a;font-weight:700">+${a[2].toLocaleString('en')} favor</span>
  <span style="font-size:11px;color:#f3cd75">◆ ${a[3]} rite</span>
  ${has?`<span class="sbtn ${o.sel?'dan':''}" style="width:88px;margin-top:3px">Dedicate</span>`:`<span class="dim" style="font-size:10px;margin-top:5px">buy in the Shop</span>`}
 </div></div>`;};
const altarHead=`<div class="bc dim" style="display:flex;align-items:center;gap:10px;padding:8px 12px;flex-shrink:0">${I('chevron_down',10)}${I('altar',24)}<b style="color:#d9ad55;font-size:14px">Altar</b><span class="dim" style="font-size:12px">dedicate an animal from your bank: a burst of favor and a Rite · animals in your pens stay put</span><div style="margin-left:auto;display:flex;align-items:center;gap:8px;border:1px solid #5a4b3c;background:#0d0b09;padding:3px 10px"><b style="font-size:12px">LV 20</b><span class=lbl>UNLOCKED</span></div></div>`;
const foldHead=(ic,t,note,n)=>`<div class="bc dim" style="display:flex;align-items:center;gap:10px;padding:8px 12px;flex-shrink:0">${I('chevron_right',10)}${I(ic,24)}<b style="color:#d9ad55;font-size:14px">${t}</b><span class="dim" style="font-size:12px">${note}</span><div style="margin-left:auto;display:flex;align-items:center;gap:8px;border:1px solid #5a4b3c;background:#0d0b09;padding:3px 10px"><b style="font-size:12px">${n}</b><span class=lbl>UNLOCKED</span></div></div>`;
function build(riteHtml,sel){
 let p=fix(panel).replace('height:118px','height:84px')
  .replace('<img src="pyre_oak.png" style="width:72px;height:72px;margin-bottom:6px">','<img src="altar.png" style="width:64px;height:64px;margin-bottom:4px;margin-right:18px"><img src="pyre_oak.png" style="width:72px;height:72px;margin-bottom:6px">');
 const cut=p.indexOf(PH), end=p.lastIndexOf('</div></div></div>');
 if(riteHtml) p=p.replace('Blessing <b style="color:#f3cd75">Tier II</b>: <b>+5%</b>','Blessing <b style="color:#f3cd75">Tier III</b> <span style="font-size:10px;letter-spacing:1px;color:#f3cd75;border:1px solid #d9ad55;padding:0 4px">RITE</span>: <b>+10%</b>');
 return p.slice(0,cut)+(riteHtml||'')+altarHead
  +`<div style="display:flex;gap:8px;margin-top:-4px;justify-content:center;padding:0 4px">${AN.map(a=>animal(a,{sel:sel==a[0]})).join('')}</div>`
  +foldHead('log_oak','Pyres','burn a log + an offering for favor','3 / 7')+foldHead('inc_ash','Incense','herbs and Ash make sticks for the censer','2 / 7')
  +p.slice(end);
}
// 1: a rite running
S.push(build(rite('5h 42m',71)));
// 2: no rite yet (patron card shows Tier II, altar ready)
S.push(build(''));
// 3: dedicate popup for the Golden Ram
const before=6400, after=Math.min(10000,before+7500);
const bars=`<div style="position:relative;height:14px;background:#0d0b09;border:1px solid #8a6a2c">
 <i style="position:absolute;left:0;top:0;bottom:0;width:${before/100}%;background:${RC}"></i>
 <i style="position:absolute;left:${before/100}%;top:0;bottom:0;width:${(after-before)/100}%;background:rgba(224,137,154,.45)"></i>
 ${[25,50].map(p=>`<b style="position:absolute;left:${p}%;top:-2px;bottom:-2px;width:1px;background:#d9ad55"></b>`).join('')}</div>`;
S.push(build(rite('5h 42m',71),'golden_ram').replace(/<\/div>$/,`<div style="position:absolute;inset:0;background:rgba(0,0,0,.62);display:flex;align-items:center;justify-content:center">
 <div class="bc" style="width:600px;padding:18px 22px 20px;display:flex;flex-direction:column;gap:12px">
  <div style="display:flex;align-items:center;gap:14px"><div class="frame" style="width:52px;height:52px">${I('altar',40)}</div><div><div style="font-size:26px;font-weight:800;line-height:1.1">Dedicate to Solenne</div><div class="dim" style="font-size:12px">The animal goes to her temple grounds for good</div></div>
   <div class="chev" style="margin-left:auto;align-self:flex-start;width:30px;height:30px">${I('icon_close',16)}</div></div>
  ${rule}
  <div style="display:flex;gap:18px;align-items:center">
   <div class="frame" style="width:112px;height:112px;margin-top:8px;flex-shrink:0">${I('golden_ram',96)}<span class="ft">${tag('×1 HELD')}</span></div>
   <div style="flex:1;display:flex;flex-direction:column;gap:8px">
    ${plank('GOLDEN RAM')}
    ${sec('FAVOR','+7,500')}
    ${bars}
    <div style="display:flex;justify-content:space-between;font-size:12px"><span><b style="color:#e0899a">6,400</b> → <b style="color:#e0899a">10,000</b> favor</span><span style="color:#f3cd75">Tier II → Tier III</span></div>
    <div class="dim" style="font-size:11px">Favor past the full bar is lost (3,900 here).</div>
    ${sec('RITE','+8h')}
    <div style="display:flex;justify-content:space-between;font-size:12px"><span><b>5h 42m</b> → <b style="color:#f3cd75">12h</b> <span class="dim">(capped; 1h 42m lost)</span></span><span class="dim">blessing at Tier III</span></div>
   </div>
  </div>
  <div style="display:flex;justify-content:center;gap:12px;margin-top:4px">
   <span class="btn btn-danger" style="height:34px;padding:0 26px;font-size:13px;background:#4a1f1a;border-color:#c0473a;color:#ffd9d4">Dedicate Golden Ram</span>
  </div>
  <div class="dim" style="font-size:11px;text-align:center">+1,150 Devotion XP · no relic roll</div>
 </div></div></div>`));
