// The Completion log, three looks. #look (a album, b notices, c cabinet)|state (going, new)|kind (wide, tall-list, tall-entry)
const [LOOK,STATE,KIND]=decodeURIComponent(location.hash.slice(1)||'a|going|wide').split('|'),TALL=KIND!='wide',NEW=STATE=='new';
const CH=[['Materials','Items/ore_gold','#7a5a24'],['Food','Items/apple','#41602f'],['Weapons','Skills/melee','#7a2f27'],['Armour','Skills/gear','#2f5670'],['Skilling','Items/outfit_woodcutting','#80602a'],['Magic','Skills/magic','#5b4279'],['Home','Skills/home','#885555'],['Curios','Items/bird_nest','#4a4a46'],['Pets','Skills/pets','#3f5f5c'],['Monsters','Skills/combat','#6b2c3a']];
const TITLE={Food:'Food and potions',Skilling:'Skilling gear',Home:'Home and works',Magic:'Magic and relics'};
if(NEW)for(const k in DATA.ch)DATA.ch[k].forEach(e=>e[2]=0);
const got=k=>DATA.ch[k].filter(e=>e[2]).length,all=k=>DATA.ch[k].length,pc=(a,b)=>a/b*100<1&&a?'<1%':Math.floor(a/b*100)+'%';
const T=CH.reduce((s,c)=>s+all(c[0]),0),G=CH.reduce((s,c)=>s+got(c[0]),0),OPEN='Materials',MISS=KIND=='tall-entry'&&LOOK!='b',P=MISS?DATA.miss:DATA.pick;
const im=(p,w,c='')=>`<img class="${c}" src="${A+p}.png" style="width:${w}px;height:${w}px">`;
const art=(k,id)=>(k=='Pets'?'Pets/':k=='Monsters'?'Monsters/':'Items/')+id;
const N=(LOOK=='c'?{wide:50,t:36}:LOOK=='b'?{wide:48,t:40}:{wide:49,t:48})[TALL?'t':'wide'],SPR=LOOK=='c'&&!TALL?64:48;
const from=NEW?0:Math.floor(DATA.ch[OPEN].findIndex(e=>e[0]==P.id)/N)*N,pages=Math.ceil(all(OPEN)/N),page=from/N+1;
const tiles=()=>DATA.ch[OPEN].slice(from,from+N).map(e=>`<div class="tile ${e[2]?'found':''} ${!NEW&&e[0]==P.id?'pick':''}">${im(art(OPEN,e[0]),SPR)}</div>`).join('');
const bar=(k,c='')=>`<div class="bar ${c}"><i style="width:${got(k)/all(k)*100}%"></i></div>`;
const chev=(d,c='')=>`<span class="cv ${c}" style="-webkit-mask-image:url(${A}Ui/chevron_${d}.png)"></span>`;
const turn=`<div class="turn"><div class="bt ${page<2?'off':''}">${chev('left')}Back</div><b>Page ${page} of ${pages}</b><div class="bt ${page==pages?'off':''}">Next${chev('right')}</div></div>`;
const hd=(t,n='')=>`<div class="hd">${t.toUpperCase()}${n?`<small>${n}</small>`:''}<i></i></div>`;
const chapHead=`<div class="ch"><div class="hd">${(TITLE[OPEN]||OPEN).toUpperCase()}<small>${got(OPEN)} / ${all(OPEN)}</small><i></i><span class="bt sm">Missing only</span></div>${bar(OPEN)}</div>`;
const easy=[...P.src].sort((a,b)=>a[2]-b[2]);
const entry=n=>`<div class="spec ${MISS?'miss':''}"><div class="card">${im('Items/'+P.id,LOOK=='a'&&!TALL?128:96)}</div><span class="stamp">${MISS?'NOT YET':'LOGGED'}</span></div><h1>${MISS?'???':P.name}</h1>${MISS?'':`<p class="fl">${P.desc}</p>
<div class="facts"><div><small>FOUND</small><b>214</b></div><div><small>IN BANK</small><b>31</b></div><div><small>SELLS FOR</small><b>${P.sell}g</b></div></div>`}
${hd('Where to get it',P.ways+' ways')}<div class="ways">${easy.slice(0,n).map(s=>`<div class="way">${im('Nodes/'+s[0],32)}<b>${s[1].split(': ')[1]}</b><span>${s[1].split(': ')[0]} Lv ${s[2]}</span>${chev('right','red')}</div>`).join('')}<div class="more">+${P.ways-n} more in the wiki</div></div>${MISS?'':'<div class="bt wide">Open in wiki</div>'}`;
// Nothing picked: a contents page in place of "Select an entry".
const contents=`<h1 style="margin-top:4px">${pc(G,T)} complete</h1><p class="fl">${G} of ${T} logged. ${NEW?'Everything you find gets a place in here.':''}</p>${hd('Contents')}<div class="cont">${CH.map(c=>`<div class="cr">${im(c[1],32)}<b>${TITLE[c[0]]||c[0]}</b><i></i><span>${got(c[0])} / ${all(c[0])}</span>${chev('right','red')}</div>`).join('')}</div>`;
const plank=(t,s='')=>`<div class="plank ${s}"><b>${t}</b></div>`;
const tabs=`<div class="tabs">${CH.map(c=>`<div class="tab ${c[0]==OPEN?'on':''}" style="background:${c[2]}">${im(c[1],24)}<div><b>${c[0]}</b><small>${got(c[0])} / ${all(c[0])}</small></div></div>`).join('')}</div>`;
const slips=`<div class="slips">${CH.map((c,i)=>`<div class="slip ${c[0]==OPEN&&KIND!='tall-list'?'on':''}"><img class="pin" src="${A}Ui/note_pin_${i%3}.png">
 <div class="well">${im(c[1],32)}</div><div class="st"><div><b>${TITLE[c[0]]||c[0]}</b><span>${got(c[0])} / ${all(c[0])}</span></div>${bar(c[0])}</div></div>`).join('')}</div>`;
const head=`<div class="head"><div class="hi">${im('Skills/completion',TALL?28:36)}</div><i></i><u></u>${plank('COMPLETION LOG',TALL?'s':'')}<u></u><i class="r"></i></div><div class="tot"><div class="bar"><i style="width:${G/T*100}%"></i></div><span>${pc(G,T)} complete &nbsp;·&nbsp; ${G} / ${T}</span></div>`;
const pin=(n=0)=>`<img class="pin" src="${A}Ui/note_pin_${n}.png">`,X=`<div class="x"><span class="cv" style="-webkit-mask-image:url(${A}Ui/icon_close.png);width:14px;height:14px"></span></div>`;
const drawers=`<div class="drawers">${CH.map(c=>`<div class="drawer ${c[0]==OPEN?'on':''}"><div class="lab">${im(c[1],28)}<div><b>${c[0]}</b><small>${got(c[0])} / ${all(c[0])}</small></div></div></div>`).join('')}</div>`;
const V={
 a:()=>TALL?`${tabs}${plank('COMPLETION LOG','s')}<div class="leaf page">${KIND=='tall-entry'?`<div class="bt back">${chev('left')}Back to the list</div>${entry(5)}`:`${chapHead}<div class="grid">${tiles()}</div>${turn}`}</div><div class="mark"><b>${pc(G,T)}</b></div>`
  :`<div class="book"><div class="leaf l">${chapHead}<div class="grid">${tiles()}</div>${turn}</div><div class="leaf r">${NEW?contents:entry(3)}</div></div>${tabs}${plank('COMPLETION LOG')}<div class="mark"><b>${pc(G,T)}</b><small>of all</small></div>`,
 b:()=>{const sheet=`<div class="sheet main">${pin()}${TALL?X:''}<div class="sh"><div class="well">${im(CH[0][1],TALL?40:48)}</div><div><h2>${OPEN.toUpperCase()}</h2><small>${got(OPEN)} of ${all(OPEN)} found</small></div>${TALL?'':'<span class="bt sm">Missing only</span>'}</div>${bar(OPEN)}<div class="grid">${tiles()}</div>${turn}</div>`;
  return `<div class="bd"></div><div class="in">${head}<div class="cols">${slips}${TALL?'':sheet+`<div class="sheet side">${pin(1)}${X}${entry(3)}</div>`}</div></div>${KIND=='tall-entry'?`<div class="veil"></div><div class="pop">${sheet}</div>`:''}`},
 c:()=>`<div class="bd"></div><div class="cab"><div class="shelves">${tiles()}</div>${plank('COMPLETION LOG',TALL?'s':'')}<div class="plate">${pc(G,T)} &nbsp;·&nbsp; ${G} / ${T}</div><div class="turn2"><div class="bt">${chev('left')}Back</div><b>${(TITLE[OPEN]||OPEN).toUpperCase()} &nbsp;·&nbsp; PAGE ${page} OF ${pages}</b>${TALL?'':'<div class="bt mo">Missing only</div>'}<div class="bt">Next${chev('right')}</div></div>${drawers}</div>
  ${KIND=='tall-list'?'':`${TALL?'<div class="veil"></div>':''}<div class="sheet side">${pin()}${X}${entry(TALL?4:3)}</div>`}`};
// The game round it, as in the owner's screenshot.
const sk=(id,n,c)=>`<div class="sk"><div class="tl" style="border-color:${c}">${im('Skills/'+id,18)}</div><div><span>${n}</span><i></i></div><em>LV<b>1</b></em></div>`,fold=t=>`<div class="fold">${chev('down','g')}${t}<i></i></div>`;
const chrome=b=>`<div class="top"><img class="logo" src="${A}Ui/title_wordmark.png">${['gear','herblore'].map(i=>`<div class="ib">${im('Skills/'+i,26)}</div>`).join('')}<div class="ib coins">${im('Items/coins',26)}<b>0</b></div><div class="act"><div></div><span>Idle: pick something to do<i></i></span></div>${['appearance','settings','feedback'].map(i=>`<div class="ib">${im('Skills/'+i,26)}</div>`).join('')}<div class="find">${im('Skills/wiki',18)}</div></div>
<div class="mid"><div class="nav"><div class="prof"><div>${im('Characters/player',32)}</div><span><b>ROVLEM</b><small>Total level 23</small><i></i></span></div><div class="queue">${im('Skills/queue',18)}QUEUE</div>
${sk('fishing','Fishing','#5a9ec2')}${sk('foraging','Foraging','#9fbf4e')}${sk('thieving','Thieving','#8a6fb0')}${sk('farming','Farming','#8fb04e')}${sk('husbandry','Husbandry','#c2a05a')}${fold('PROCESSING')}${sk('smithing','Smithing','#b9824e')}${sk('cooking','Cooking','#c2703f')}${sk('crafting','Crafting','#5fa8a0')}${sk('fletching','Fletching','#8fb04e')}${sk('inscription','Inscription','#5a7ec2')}${sk('devotion','Devotion','#c2483f')}${sk('herblore','Herblore','#6fa35a')}${sk('arcana','Arcana','#8a72d0')}${fold('COLLECTION')}
<div class="nv on">${im('Skills/completion',18)}Completion log<small>${pc(G,T)}</small></div><div class="nv">${im('Skills/statistics',18)}Statistics</div><div class="nv">${im('Skills/wiki',18)}Wiki</div><div class="gains"><b>GAINS</b><small>Items you gain show here</small></div></div><div class="area look-${LOOK}">${b}</div></div>`;
document.body.className=TALL?'tall '+KIND:'wide';
document.getElementById('out').innerHTML=TALL?`<div class="phone look-${LOOK}">${V[LOOK]()}</div>`:`<div class="screen">${chrome(V[LOOK]())}</div>`;
window.ready=(async()=>{const $=s=>[...document.querySelectorAll(s)];await Promise.all([...document.images].map(i=>i.decode().catch(()=>console.error('missing '+i.src))));
 const ui=async n=>load(A+'Ui/'+n+'.png');
 for(const[s,n,q]of[['.leaf.l','book_left',[14,14,26,16]],['.leaf.r','book_right',[26,14,14,16]],['.leaf.page','book_page',[26,14,14,16]]])for(const e of $(s))slice(e,dye(await ui(n)),q);
 for(const e of $('.sheet'))slice(e,await ui('parchment'),[10,10,12,12]);
 for(const e of $('.slip'))slice(e,await ui('parchment_slip'),[10,10,12,12]);
 if(LOOK!='c')$('.tile').forEach(e=>paintOn(e,mount(e.offsetWidth,e.offsetHeight,e.classList.contains('found'))));
 $('.spec .card').forEach(e=>paintOn(e,mount(e.offsetWidth,e.offsetHeight,!MISS)));$('.mark').forEach(ribbon);
 $('.cab').forEach(e=>cabinet(e,TALL?{top:22,shelf:24,rows:6}:{top:25,shelf:29,rows:5}));$('.drawer').forEach(e=>drawer(e,e.classList.contains('on')));
 // what is cut off or leaves its paper
 const bad=[];$('b,small,span,h1,h2,p').forEach(e=>{if(e.scrollWidth>e.clientWidth+1&&getComputedStyle(e).display!='inline')bad.push('cut: '+e.textContent.trim().slice(0,30))});
 $('.leaf,.sheet,.slip,.cab,.drawer').forEach(p=>{const a=p.getBoundingClientRect(),m=p.matches('.leaf')?26:6;p.querySelectorAll('*').forEach(e=>{const b=e.getBoundingClientRect();if(b.width&&(b.right>a.right-m+1||b.bottom>a.bottom-m+1))bad.push(`past ${p.className}: ${e.className||e.tagName} ${e.textContent.trim().slice(0,24)} ${Math.round(b.bottom-a.bottom)}`)})});return[...new Set(bad)].slice(0,8)})();
