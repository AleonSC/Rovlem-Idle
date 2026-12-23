// The Questing page (chrome from ../ui-tour in the owner's blue), the quest list and the picked quest on parchment.
// #look (a b c)|state(ready doing locked)|wide or tall-list or tall-quest
const [LOOK,STATE,KIND]=decodeURIComponent(location.hash.slice(1)||'a|ready|wide').split('|'),TALL=KIND!='wide';
const A='../../Assets/Resources/Art/',P=(p,w,c='')=>`<img class="${c}" src="${A}${p}.png" style="width:${w}px;height:${w}px">`;
const LIST=STATE=='doing'?['doing','locked','ready','done']:STATE=='ready'?['ready','locked','locked','locked']:['done','locked','ready','locked'];
const Q=[['hen_thief','The Hen Thief'],['the_hollow_star','The Hollow Star'],['beyond_the_tear','Beyond the Tear'],['lantern_in_the_reeds','The Lantern in the Reeds']];
const WORD={ready:'READY',doing:'IN PROGRESS',locked:'LOCKED',done:'DONE'},SEAL={ready:'red',doing:'gold',locked:'grey',done:'green'},DONE=LIST.filter(x=>x=='done').length;
const PICK=STATE=='locked'?1:0;
const rib=(t,off)=>`<div class="rb ${off?'off':''}"><b>${t}</b></div>`;
const close=`<div class="x">${P('Ui/icon_close',14)}</div>`;
const list=()=>Q.map((q,i)=>`<div class="q ${LIST[i]} ${i==PICK&&KIND!='tall-list'?'pick':''}" data-i="${i}"><div class="w">${P('Quests/'+q[0],TALL?40:36)}</div><div class="t"><b>${q[1]}</b><span class="s">${WORD[LIST[i]]}</span></div></div>`).join('');
const head2=(t,n='')=>`<div class="h">${t}${n?`<small>${n}</small>`:''}</div>`;
const req=(ok,t,have='')=>`<div class="r ${ok?'ok':'no'}"><i></i>${t}${have?`<small>(you: ${have})</small>`:''}</div>`;
const rew=(ic,t,c='')=>`<div class="g ${c}">${P(ic,20)}${t}</div>`;
const say=(who,ic,t)=>`<div class="l ${who=='YOU'?'you':''}"><div class="w">${P(ic,32)}</div><div><b>${who}</b><p>${t}</p></div></div>`;
const D=STATE=='locked'?{n:'The Hollow Star',by:'Seren Ashby, Stargazer',at:'Astral Rift',ic:'the_hollow_star',s:"Every night the rift above the Spire is a little wider, and a little more of the sky is missing. Seren Ashby thinks she knows why."}
 :{n:'The Hen Thief',by:'Odda Brisk, Farmer',at:'Lemrov Outskirts',ic:'hen_thief',s:"Something keeps stealing Farmer Odda's hens. Six gone this week, and nobody's seen a thing."};
const body=STATE=='doing'?`${head2('JOURNAL')}<div class="j">Farmer Odda has lost six hens. Feathers by the fence, small muddy footprints. I said I'd find the thief.</div>
 ${head2('NOW','step 2 of 7')}<div class="o">Follow the feathers (Foraging)</div>${say('ODDA BRISK','Quests/npc_odda','They go off toward the old mill. Mind the nettles.')}
 <div class="k"><div class="w big">${P('Nodes/quest_follow_feathers',64)}<em>1</em></div><div style="flex:1"><div class="kn">Follow the Feathers<span>FORAGING</span></div><div class="tm"><i style="width:62%"></i><span>${P('Ui/icon_time',14)}3.0s</span><span>${P('Ui/icon_xp',14)}+10 xp</span></div><div class="pb"><i style="width:40%"></i></div><small>24 / 60 &nbsp;·&nbsp; working</small></div></div>
 <div class="bt">${rib('WORKING…',1)}<u>Open Foraging</u></div>`
 :`<div class="two"><div>${head2('REQUIREMENTS')}${STATE=='locked'?req(1,'Astral Rift opened')+req(0,'Cartography 70','22')+req(0,'Mining 85','38')+req(0,'Inscription 80','1')+req(0,'Smithing 90','3')+req(0,'Combat level 90','14'):req(1,'Lemrov Outskirts opened')+req(1,'Foraging 5')}</div>
 <div>${head2('REWARDS')}${STATE=='locked'?rew('Ui/icon_xp','27,500 Questing XP')+rew('Ui/icon_proficiency','+6% Questing proficiency','p')+rew('Items/coins','25,000 coins')+rew('Nodes/rock_rift_vein','New Mining node: Rift Vein'):rew('Ui/icon_xp','1,500 Questing XP')+rew('Ui/icon_proficiency','+2% Questing proficiency','p')+rew('Items/coins','300 coins')+rew('Nodes/henhouse','New Foraging node: Henhouse')+'<small class="m">+ more, depending on a choice you make</small>'}</div></div>
 <div class="bt">${rib('START QUEST',STATE=='locked')}</div>`;
const title=`<div class="tt">${D.n.toUpperCase()}</div>`,meta=`<div class="by">${D.by}<i></i>${D.at}</div>`,rl='<div class="ru"><i></i><b></b><i></i></div>';
const sum=LOOK=='c'?`<div class="su cs"><span class="cap">${D.s[0]}</span><p>${D.s.slice(1)}</p></div>`:`<p class="su">${D.s}</p>`;
const quest=`<div class="d">${close}<div class="hd"><div class="w hi">${P('Quests/'+D.ic,64)}</div><div>${title}${meta}</div></div>${rl}${sum}${body}</div>`;
const log=`<div class="log"><div class="lh"><img src="${A}Ui/chevron_down.png">QUEST LOG<small>${DONE} / 4 done</small><i></i></div><div class="qs">${list()}</div></div>`;
if(TALL){document.body.className='tall';document.getElementById('out').innerHTML=`<div id="scr" class="look-${LOOK} ${KIND}"><div id="bd" style="background-image:url(../questing-fancy/new-tall.png)"></div>${log}${KIND=='tall-quest'?`<div class="veil"></div>${quest}`:''}</div>`}
else{const C='#c9a040';gather.splice(0,99,['../'+A+'Skills/sailing','Sailing',24,30],['../'+A+'Skills/cartography','Cartography',6,85],['../'+A+'Skills/questing','Questing',1,0]);gather.forEach(g=>{g[0]=g[0].slice(3);COL[g[0]]='#5fa8c0'});
 const hd=`<div style="display:flex;align-items:center;gap:18px;flex-shrink:0"><div class="frame" style="width:104px;height:104px;border-color:#d9ad55;margin:8px 0 10px">${P('Skills/questing',80)}<span class="ft">${tag('LV 1')}</span><span class="ft" style="top:auto;bottom:-11px">${tag('QUESTING')}</span></div><div style="flex:1;display:flex;flex-direction:column;gap:9px"><div style="font-size:13px;display:flex;gap:6px;align-items:center">${P('Ui/icon_xp',14)}<b>0 / 83</b> XP &nbsp;·&nbsp; 83 to LV 2</div><div style="display:flex;gap:14px;align-items:center"><div style="flex:1"><div class="bar" style="height:10px"></div><div class="bar" style="height:10px;margin-top:4px"></div></div>${['about','proficiency'].map(i=>`<div class="ib">${P('Ui/icon_'+i,26)}</div>`).join('')}</div><div style="font-size:14px;color:#6d92c0;font-weight:700;display:flex;gap:6px;align-items:center">${P('Ui/icon_proficiency',14)}Questing proficiency 0%</div></div></div>`;
 document.getElementById('out').innerHTML=chrome(A+'Skills/questing',hd+`<div id="area"><div id="bd" style="background-image:url(../questing-fancy/new.png)"></div><div id="cols" class="look-${LOOK}">${log}<div class="side-d">${quest}</div></div></div>`,'').replace('GATHERING','EXPLORATION').replace(/(<div class="fold">(?:(?!<div class="fold">).)*?)QUESTS/,'$1PROCESSING').replace('>PROCESSING','>GATHERING').replace(/#f3cd75|#d9ad55(?=">LV)/g,'#d8d8d8')}
const tint=(img,col,w,h)=>{const c=canvas(img.width,img.height),g=c.getContext('2d');g.drawImage(img,0,0);g.globalCompositeOperation='multiply';g.fillStyle=col;g.fillRect(0,0,c.width,c.height);g.globalCompositeOperation='destination-in';g.drawImage(img,0,0);return c};
const put=(el,c,x=0,y=0,z=PX)=>{c.style.cssText=`position:absolute;left:${x}px;top:${y}px;width:${c.width*z}px;height:${c.height*z}px;z-index:-1`;el.prepend(c);return c};
const load=s=>new Promise(r=>{const i=new Image();i.onload=()=>r(i);i.onerror=()=>{console.error('missing '+s);r(i)};i.src=A+'Ui/'+s+'.png'});
window.ready=(async()=>{await Promise.all([...document.images].map(i=>i.decode().catch(()=>console.error('missing '+i.src))));
 const roller=await load('ribbon_roll_small');
 document.querySelectorAll('.rb').forEach(e=>{const off=e.classList.contains('off'),w=e.offsetWidth;const l=put(e,tint(roller,off?'#9a7448':'#d9ad55'),-5,0,2),r=put(e,tint(roller,off?'#9a7448':'#d9ad55'),w-9,0,2);r.style.transform='scaleX(-1)';l.style.zIndex=r.style.zIndex=1});
 const px=v=>Math.round(v/PX);
 const d=document.querySelector('.d');
 if(d){const w=px(d.offsetWidth),h=px(d.offsetHeight);
  if(LOOK=='a'){put(d,sheet(w,h,11,{corner:9,tear:[1,2,2,1]}));for(const[k,x]of[[0,14]]){const i=new Image();i.src=A+`Ui/note_pin_${k}.png`;i.className='px';i.style.cssText=`position:absolute;left:${x}px;top:8px;width:12px;height:15px`;d.append(i)}}
  if(LOOK=='b'){put(d,sheet(w-14,h-10,12,{curlY:1,tear:[0,2,0,2],shadow:3}),7*PX,5*PX);for(const y of[0,h-12])put(d,roll(w,11,y+3,{gold:1,plain:1,knob:6}),0,y*PX).style.zIndex=0}
  if(LOOK=='c'){put(d,sheet(w,h,13,{tear:[1,1,1,1],shadow:2}));d.insertAdjacentHTML('beforeend','<div class="fr"></div><div class="fr in"></div>'+['tl','tr','bl','br'].map(c=>`<div class="co ${c}"></div>`).join(''));
   if(STATE!='doing'){const s=seal(STATE=='locked'?'grey':'red',15);const b=document.createElement('div');b.className='ws '+STATE;b.innerHTML='<i></i><i></i>';d.append(b);put(b,s,0,0,4).style.zIndex=1}}}
 document.querySelectorAll('.q').forEach((q,i)=>{const w=px(q.offsetWidth),h=px(q.offsetHeight),st=LIST[i],pk=q.classList.contains('pick');
  if(LOOK=='a'){put(q,sheet(w,h,20+i,{corner:6,tear:[1,1,1,1],dark:st=='locked'&&!pk?.75:0}));const p=new Image();p.src=A+`Ui/note_pin_${[0,1,2,1][i]}.png`;p.className='px';p.style.cssText=`position:absolute;left:${q.offsetWidth/2-6}px;top:3px;width:12px;height:15px`;q.append(p)}
  if(LOOK=='b'){put(q,roll(w,h,30+i,{gold:pk,dark:st=='locked'&&!pk?.35:0,knob:5}));const b=document.createElement('div');b.className='bd '+st;q.append(b);put(b,seal(SEAL[st]),-9,q.offsetHeight/2-18).style.zIndex=1}
  if(LOOK=='c'){const b=document.createElement('div');b.className='sl';q.append(b);put(b,seal(SEAL[st]),0,0,2).style.zIndex=1}});
 if(LOOK=='c'){const l=document.querySelector('.log');put(l,sheet(px(l.offsetWidth),px(l.offsetHeight),40,{tear:[1,1,2,1],shadow:2}));l.insertAdjacentHTML('beforeend','<div class="fr"></div>')}
 await Promise.all([...document.images].map(i=>i.decode().catch(()=>0)))})();
