// The Husbandry page with TEND ALL (chrome from ../ui-tour, the rest after skills.uss and banner.uss).
// page.html#page: the whole page. #states: the head in every state. #phone: held upright.
const V=location.hash.slice(1)||'page',A='../../Assets/Resources/Art/',C='#c08a5a';
const P=(p,w)=>`<img src="${A}${p}.png" style="width:${w}px;height:${w}px">`;
const rib=(t,off)=>`<div class="rb ${off?'off':''}"><u class="l"></u><u class="r"></u><span>${t}</span></div>`;
const pens=(o)=>`<div class="bc dim ph pf"><img class="chv" src="chevron_down.png"><div class="fr">${P('Items/hen',24)}</div><h3>YOUR PENS</h3>
<div class="cnt"><i></i><b>14 / 14</b><span>SLOTS OPEN</span></div>${V=='phone'?'<div class="br2"></div>':'<div class="gt">HARVEST IN 5M 54S</div>'}${o.red?`<div class="gt red">${o.red}</div>`:''}<div class="rl"></div>${V=='phone'?'<div class="br2"></div>':''}
<div class="q ${o.noq?'off':''}">+ QUEUE</div>${rib(o.t,o.off)}</div>`;
const S={ready:{red:'3 NEED CARE',t:'TEND ALL'},fine:{t:'TEND ALL'},busy:{red:'2 NEED CARE',t:'5 TO GO',off:1},done:{t:'ALL HAPPY',off:1}};
const nd=(n,v,c,on)=>`<div class="nd ${on?'on':''} ${v>=100?'m':''}"><span>${n}</span><div class="br"><i style="width:${v}%;background:${v>=100?'#f3cd75':v<35?'#ff7a6e':c}"></i></div>${v>=100?'<div class="mx">MAX</div>':`<em>${v}</em>`}</div>`;
const pen=(n,i)=>{const h=Math.round((n[2]+n[3]+n[4])/3);return `<div class="bc dim pc ${n[6]?'t':''}"><div class="hd"><span class="dia"></span>SLOT ${i+1}<small>${n[0]}</small></div>
<div class="art"><i style="background-image:url(${A}Ui/node_scene.png)"></i><b style="background-image:url(${A}Ui/node_soil.png)"></b>${P('Items/'+n[1],72)}<span class="hp ${h<50?'u':''}">${h}% HAPPY</span></div>
${nd('Fed',n[2],'#d9ad55',n[6]==1)}${nd('Fun',n[3],'#e7a2a8',n[6]==2)}${nd('Clean',n[4],'#7fb8e0',n[6]==3)}<div class="pr">${n[5]}</div><div class="ft2"><b>TEND</b><b>BACK TO STOCK</b></div></div>`;};
const empty=`<div class="bc dim pc"><div class="hd"><span class="dia"></span>SLOT 4<small>Empty</small></div><div class="art"><i style="background-image:url(${A}Ui/node_scene.png)"></i><b style="background-image:url(${A}Ui/node_soil.png)"></b></div><div class="ce">CHOOSE AN ANIMAL</div></div>`;
let out='';
if(V=='page'){
  gather.splice(5,3,['../'+A+'Skills/farming','Farming',38,12],['../'+A+'Skills/husbandry','Husbandry',62,57]);
  gather.forEach(g=>{g[0]=g[0].replace('../','');COL[g[0]]=COL[g[0].split('/').pop()]||C;});
  const PENS=[['Goat','goat',82,66,74,'Next harvest: 5 / 8 Milk'],['Pig','pig',91,72,28,'Next harvest: 1 / 2 Truffle'],['Golden Ram','golden_ram',58,70,61,'Next harvest: 24 / 36 Wool']];
  const skill=`<div style="display:flex;align-items:center;gap:16px;flex-shrink:0"><div class="frame" style="width:88px;height:88px;border-color:${C};margin:8px 0">${P('Skills/husbandry',70)}<span class="ft">${tag('LV 62')}</span></div>
<div style="flex:1"><div style="font-size:12px"><b style="color:#f3cd75">HUSBANDRY</b></div><div class="bar" style="height:9px;border-color:#8a6a2c;margin-top:6px"><i style="width:57%;background:${C}"></i></div></div></div>`;
  const strip=`<div style="height:143px;flex-shrink:0;background:url(../pen-strip/6-built.png) -22px -205px/1207px auto;"></div>`;
  const tabs=[['Small pen','44% PRODUCE'],['Medium pen','67% PRODUCE',1],['Large pen','58% PRODUCE'],['Breeding pen','BABY 5H']].map(t=>`<div class="tb ${t[2]?'s':''}">${t[0]}<div class="gt">${t[1]}</div></div>`).join('');
  const bar=`<div class="bc dim pb pf">HAPPINESS 67%<span class="dia"></span>PRODUCE ×0.67<div class="ck"><i style="width:41%"></i><img src="icon_time.png" style="width:12px"><span>Next harvest in 5m 54s</span></div></div>`;
  out=chrome(A+'Skills/husbandry',skill+strip+`<div>${pens(S.ready)}<div class="tabs">${tabs}</div>${bar}<div style="display:flex;justify-content:center">${PENS.map(pen).join('')}${empty}</div></div>`,'',['../'+A.slice(3)+'Nodes/carry_hay','Husbandry · Carrying Hay',C,62]);
}else{
  const L=V=='phone'?[['ready','Ready'],['busy','On its way round'],['done','Nothing left to do']]:[['ready','<b>Ready.</b> A red tag counts animals under 50% happy. One click tends them all, the unhappiest first.'],['busy','<b>On its way round.</b> The button counts down. Stop is in the bar at the top, as for any action.'],['done','<b>Nothing left to do.</b> Every animal is maxed. + Queue still works, for a later round.']];
  out=`<div class="${V=='phone'?'phone':'sheet'}">${L.map(l=>`<div class="cap2">${l[1]}</div>${pens(S[l[0]])}`).join('')}</div>`;
}
document.getElementById('out').innerHTML=out;
