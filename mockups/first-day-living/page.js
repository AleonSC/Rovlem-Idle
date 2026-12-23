// First Day in scenes. Every place is the game's own strip art (make.py), at 3x.
const D='../first-day-living/art/',R='../../Assets/Resources/Art/';
const IM=(p,w,c='')=>`<img class="${c}" src="${R}${p}.png" style="width:${w}px;height:${w}px">`;
const STEPS=[['logs','Skills/woodcutting','The forest','dawn'],['ore','Skills/mining','The mine','morning'],['bars','Skills/smithing','The forge','morning'],['food','Skills/fishing','The shore','noon'],
 ['sword','Items/copper_sword','The forge','afternoon'],['fight','Monsters/straw_dummy','Training Yard','evening'],['sell','Items/coins','The shop','evening'],['pen','Items/hen','Your pen','dusk'],['farewell','Quests/npc_hale','The camp','night']];
const plankT=t=>`<div class="plk"><span class="plank"><span>${t}</span></span></div>`;
const orb=n=>n?`<svg class="orb" viewBox="0 0 10 10" shape-rendering="crispEdges"><path fill="#b9c8ee" d="M3 1h3v1H5v1H4v4h1v1h1v1h3v0H8v1H3V9H2V8H1V3h1V2h1z"/></svg>`:`<svg class="orb" viewBox="0 0 10 10" shape-rendering="crispEdges"><path fill="#ffd66e" d="M3 2h4v1h1v4H7v1H3V7H2V3h1z"/><path fill="#d9ad55" d="M4 0h2v1H4zM4 9h2v1H4zM0 4h1v2H0zM9 4h1v2H9zM1 1h1v1H1zM8 1h1v1H8zM1 8h1v1H1zM8 8h1v1H8z"/></svg>`;
const trail=(now,all)=>`<div class="trail">${orb(0)}${STEPS.map((s,i)=>`${i?`<i class="ln ${!all&&i<=now?'done':''}"></i>`:''}<span class="st ${all?'all':i<now?'done':i==now?'now':''}">${IM(s[1],28,'ic')}</span>`).join('')}${orb(1)}</div>`;
const fig=(n,side,hush,f=0)=>`<div class="fig ${side} ${hush?'hush':''}" style="background-image:url(${D}${n}.png);background-position:-${f*144}px 0"></div>`;
const bgOf=(id,f)=>f==null?`background-image:url(${D}s_${id}.png)`:`background-image:url(${D}m_${id}.png);background-position:-${f*960}px 0;background-size:auto 216px`;
// o: id, hale, says ('hale'|'you'), extra, frame
const scene=o=>`<div class="scene"><div class="bg" style="${bgOf(o.id,o.frame)}"></div>${fig('hale_'+(o.hale||'ledger'),'l',o.says=='you',o.hb||0)}${o.alone?'':fig('you','r',o.says!='you',o.yb||0)}${o.extra||''}<div class="edge"></div><span class="place">${tag(o.place,'d')}</span></div>`;
const talk=(who,text,cnt,more=1)=>`<div class="talk ${who=='you'?'you':''}"><span class="ptrn"></span><span class="who">${who=='you'?'YOU':'FOREMAN HALE'}</span><p>${text}</p>${cnt?`<span class="cnt">${cnt}</span>`:''}${more?'<i class="more"></i>':''}</div>`;
const pay=(ic,b,t,op)=>`<div class="tile2 ${op?'op':''}">${IM(ic,30)}<b>${b}</b><span>${t}</span></div>`;
const goal=(ic,t,n,of,col)=>`<div class="goal ${n>=of?'met':''}"><div class="well">${IM(ic,40)}</div><div style="flex:1"><b>${t}</b><div class="bar"><i style="width:${100*n/of}%;background:${n>=of?'#79a85a':col}"></i></div></div><span class="n">${n} / ${of}</span></div>`;
const foot=(l,r,w)=>`<div class="foot"><span class="btn" style="color:#a8977e">${l}</span>${ribbon(r,w||270)}</div>`;
const win=(o)=>`<div class="fd bc">${plankT('FIRST DAY')}${o.noX?'':`<span class="x">${I('icon_close',14)}</span>`}${o.kick?`<div style="margin:9px 0 -2px">${kick(o.kick)}</div>`:''}${trail(o.now,o.all)}${scene(o)}${talk(o.says,o.text,o.cnt,o.more)}${o.rest||''}${o.foot}</div>`;

const W={
 offer:(p,f)=>win({id:'camp',place:'HALE\'S CAMP · DAWN',hale:'wave',says:'hale',alone:0,noX:1,all:1,now:-1,kick:'A QUEST IS OFFERED',frame:f,more:0,
  text:'New face, eh? I\'m short of hands. Help me out today and I\'ll show you how the camp works, and <b style="color:#f3cd75">pay you for it.</b>',
  rest:`<div class="pays">${kick('REWARDS')}</div><div class="keeps">${pay('Items/coins','1,000','coins')}${pay('Items/log_normal','10','Logs')}${pay('Items/bar_copper','4','Copper Bars')}${pay('Items/copper_sword','1','Copper Sword')}${pay('Items/shrimp','9','Shrimp')}${pay('Items/burnt_food','1','Burnt Food')}${pay('Items/hen','1','Hen')}</div>`,
  foot:foot('Decline tutorial',p?'ACCEPT':'ACCEPT QUEST',p?190:270)}),
 step:(p,f)=>win({id:'logs',place:'THE FOREST · DAWN',hale:'point',says:'hale',now:0,frame:f,cnt:'5 of 5',more:0,
  text:'Pick a tree and swing. Once you start, you keep going on your own, even while you\'re away. Bring me ten logs.',
  rest:`<div class="job">${goal('Items/log_normal','Chop Normal Logs',0,10,'#79a85a')}<div class="pay">${pay('Items/coins','50','coins')}${pay('Skills/mining','Mining','opens',1)}</div></div>`,
  foot:foot('Skip tutorial',"LET'S GO",p?190:270)}),
 hand:p=>win({id:'food',place:'THE SHORE · NOON',hale:'take',says:'hale',now:3,cnt:'2 of 2',more:0,
  extra:[[290,112,'shrimp'],[346,84,'shrimp'],[402,96,'shrimp']].map(([x,y,n],i)=>`<img class="fly" src="${R}Items/${n}.png" style="left:${p?x-184:x}px;top:${y}px;transform:rotate(${i*30-30}deg)">`).join(''),
  text:'Burnt the first, eh? Everyone does. Keep the good ones on you.',
  rest:`<div class="job"><div style="flex:1;display:flex;flex-direction:column;gap:6px">${goal('Items/raw_shrimp','Catch Raw Shrimp',10,10)}${goal('Items/shrimp','Cook Shrimp',10,10)}</div><div class="pay">${pay('Items/coins','75','coins')}${pay('Skills/combat','Combat','opens',1)}</div></div>`,
  foot:foot('Skip tutorial','SHOW HIM',p?190:270)}),
 end:(p,f)=>win({id:'farewell',place:'THE CAMP · NIGHT',hale:'point',says:'hale',now:8,frame:f,cnt:'5 of 11',more:1,
  text:'And look up. See that tear in the sky, past the Spire? Things climb down out of it. Nobody who\'s gone up has come back.',
  foot:foot('Skip tutorial','NEXT',p?170:220)}),
};
const track=(id,i,ob,p,l,r,wait)=>`<div class="trk ${wait?'wait':''}"><div class="sc" style="background-image:url(${D}s_${id}.png)"><span class="f" style="left:20px;background-image:url(${D}hale_${wait?'wave':'ledger'}.png)"></span><span class="k" style="left:auto;right:6px">FIRST DAY ${i}/9</span></div><div class="bd"><div class="ob">${ob}</div><div class="bar" style="height:6px;margin-top:6px"><i style="width:${p}%;background:#d9ad55"></i></div><div class="ft"><span>${l}</span><b>${r}</b></div></div></div>`;
const trk0=track('logs',1,'Chop 10 Normal Logs',0,'Then talk to Hale','0 / 10');
const page=(w,side='')=>chrome(panel(1,0,{hideIcons:1}),null,side,['woodcutting']).replace(/<\/div>$/,`<div class="veil">${w}</div></div>`);
const phone=w=>`<div class="phone"><div class="veil">${w}</div></div>`;
const LINES={logs:'New face, eh? Welcome to Lemrov.',ore:'Now the rocks. One job at a time.',bars:'Ore\'s no use in a pile.',food:'Nobody fights on an empty stomach.',sword:'You\'ll want a blade.',fight:'Let\'s see your sword arm.',sell:'Spare goods are coins.',pen:'A happy hen lays eggs.',farewell:'It\'s all yours now.'};
const POSE={logs:'point',ore:'ledger',bars:'ledger',food:'point',sword:'ledger',fight:'point',sell:'ledger',pen:'point',farewell:'wave'};
const out={
 '1-offer':page(W.offer()),'2-a-step':page(W.step(),trk0),'3-hand-in':page(W.hand(),track('food',4,'Catch and cook 10 Shrimp',100,'Done! Talk to Hale','20 / 20',1)),'4-farewell':page(W.end(),track('farewell',9,'Talk to Hale',100,'Talk to Hale','',1)),
 '5-every-step':`<div class="sheet"><h2>THE DAY, STEP BY STEP</h2><div style="display:grid;grid-template-columns:repeat(3,448px);gap:20px">${STEPS.map((s,i)=>`<div class="bc" style="padding:5px;width:448px"><div class="scene" style="margin:0;height:144px;border-top:0"><div style="position:absolute;left:-100px;top:0;width:640px;height:144px;transform:none;image-rendering:pixelated;background:url(${D}s_${s[0]}.png) center/auto 144px"></div>${['hale_'+POSE[s[0]],'you'].map((n,k)=>`<div style="position:absolute;width:96px;height:96px;top:30px;${k?'right':'left'}:76px;${k?'transform:scaleX(-1);':''}image-rendering:pixelated;background:url(${D}${n}.png) 0 0/192px 96px"></div>`).join('')}<span class="place" style="left:8px;top:8px">${tag((i+1)+' · '+s[2].toUpperCase()+' · '+s[3].toUpperCase(),'d')}</span></div><div style="padding:8px 10px;font-size:13px"><b style="color:#d9ad55">Hale:</b> ${LINES[s[0]]}</div></div>`).join('')}</div></div>`,
 '6-tracker':`<div class="sheet" style="width:760px"><h2>THE SIDEBAR CARD: TODAY, THEN WORKING, THEN DONE</h2><div style="display:flex;gap:36px;align-items:flex-start"><div style="width:206px">${trackerDone.replace('1/7','1/9')}</div>${track('logs',1,'Chop 10 Normal Logs',60,'Then talk to Hale','6 / 10')}${track('logs',1,'Chop 10 Normal Logs',100,'Done! Talk to Hale','10 / 10',1)}</div></div>`,
 '7-phones':`<div class="sheet" style="width:1290px;display:flex;gap:32px">${phone(W.offer(1))}${phone(W.step(1))}${phone(W.end(1))}</div>`,
};
document.getElementById('out').innerHTML=Object.entries(out).map(([k,v])=>`<div id="s${k}" style="width:max-content">${v}</div>`).join('')+'<div id="gif" style="width:812px;height:660px;background:#0b0907;display:flex;align-items:center;justify-content:center"></div>';
// The gif: the offer, the first step typing itself out, the farewell.
window.gif=i=>{const g=document.getElementById('gif'),f=i%24,b=i%12<6?0:1;let h;
 if(i<30)h=W.offer(0,f);else if(i<84)h=W.step(0,f);else h=W.end(0,f);
 g.innerHTML=h;const st=i<30?0:i<84?30:84,p=g.querySelector('.talk p'),n=(i-st)*4;
 const full=p.textContent;if(n<full.length)p.innerHTML=full.slice(0,n)+`<span style="opacity:0">${full.slice(n)}</span>`;
 const l=g.querySelector('.fig.l');l.style.backgroundPosition=(n<full.length?b*-144:0)+'px 0';};
