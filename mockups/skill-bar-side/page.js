const R=self.ART||(p=>'../../Assets/Resources/Art/'+p+'.png'),MINE=self.MINE||'mine.png';
const im=(p,a='')=>`<img src="${R(p)}" alt="" ${a}>`,bg=u=>`background-image:url(${u})`;
const cv=im('Ui/chevron_right','class="cv"');
// The game's sections, order and skill colours (GameScreen.BuildSidebar). [id, name, level or note, xp %, colour]
const NAV=[['Activity',[['bank','Bank','214'],['shop','Shop','3 new'],['daily','Daily tasks','2'],['trading','Trading Post',''],['home','Home',''],['hall',"Reaper's Hall",'']]],
['Combat',[['combat','Combat',''],['melee','Melee',52,45,'#c2483f'],['ranged','Archery',38,20,'#a8c24a'],['magic','Sorcery',41,70,'#6a6ae8'],['hitpoints','Hitpoints',50,35,'#c9566b']]],
['Exploration',[['sailing','Sailing',24,60,'#3f8fa8'],['cartography','Cartography',31,55,'#8a9bb0'],['questing','Questing',18,30,'#d6b45a']]],
['Gathering',[['woodcutting','Woodcutting',57,63,'#79a85a'],['mining','Mining',45,30,'#b07a4f'],['fishing','Fishing',38,55,'#4f97bd'],['foraging','Foraging',30,20,'#c97aa0'],['thieving','Thieving',21,80,'#9a72c4'],['farming','Farming',18,60,'#8db84a'],['husbandry','Husbandry',12,40,'#d39a5c']]],
['Processing',[['smithing','Smithing',44,25,'#d0663c'],['cooking','Cooking',36,70,'#d99a3f'],['crafting','Crafting',29,40,'#5fb0a0'],['fletching','Fletching',33,15,'#b89a5a'],['inscription','Inscription',16,50,'#6f86d6'],['devotion','Devotion',22,35,'#b8475e'],['herblore','Herblore',19,65,'#7fbf6a'],['arcana','Arcana',14,10,'#a98be8'],['construction','Construction',11,45,'#c2804a']]],
['Collection',[['pets','Pets','4/31'],['completion','Completion log','38%'],['achievements','Achievements','27/218'],['statistics','Statistics',''],['wiki','Wiki','']]]];
const S={side:'left',look:'A',w:1600,more:0,page:'settings',sec:3,shut:{Processing:1,Collection:1},...Object.fromEntries(new URLSearchParams(location.search))};S.w=+S.w;S.sec=+S.sec;S.more=+S.more;
// Stand-ins for skills to come, dealt out over the sections (index in NAV): mostly Gathering and Processing.
const DEAL=[4,3,4,3,2,4,3,1,4,3,2,4,3,4,3,2,1,4,3,2],HUE=['#6f9a8a','#9a8f6f','#8a6f9a','#6f869a','#9a6f76'];
const nav=()=>{const out=NAV.map(g=>[g[0],[...g[1]]]);for(let i=0;i<S.more;i++)out[DEAL[i%20]][1].push(['new'+i,'New skill',1,0,HUE[i%5]]);return out};
const skill=e=>typeof e[2]=='number',isNew=e=>/^new\d/.test(e[0]),tile=e=>`<span class="ti ${isNew(e)?'q':''}" style="${e[4]?'border-color:'+e[4]:''}">${isNew(e)?'?':im('Skills/'+e[0])}</span>`,xb=e=>`<span class="xb"><i style="width:${e[3]}%;background:${e[4]}"></i></span>`,on=e=>S.page==e[0]?'on':'';
const prof=`<button class="bc prof"><span class="face" style="flex:none">${im('Characters/player')}</span><span><b>Rovlem</b><small>Total level 709</small><span class="bar"><i style="width:34%;background:var(--gold)"></i></span></span></button>`;
const que=`<button class="que"><i></i>${im('Skills/queue')}<span>QUEUE</span><small>2h 14m · 3/5</small></button>`;
const gains=(n,c='')=>`<div class="bc dimc gains ${c}"><h6>GAINS ${cv}${im('Ui/lock')}</h6>${[['Items/ore_copper','Copper Ore','+38'],['Items/amethyst','Amethyst','+1'],['Items/clay','Clay','+12']].slice(0,n).map(g=>`<p>${im(g[0])}${g[1]}<b>${g[2]}</b></p>`).join('')}</div>`;
const item=e=>`<button class="it ${skill(e)?'sk':''} ${on(e)}" data-p="${e[0]}">${tile(e)}<span class="n">${e[1]}${skill(e)?xb(e):''}</span>${skill(e)?`<span class="lv"><small>LV</small><b>${e[2]}</b></span>`:`<small>${e[2]}</small>`}</button>`;
const side=()=>`<div class="side"><div class="sh">${prof}<button class="chev" aria-label="Hide the skill bar"><span style="${S.side=='left'?'transform:scaleX(-1)':''}">${cv}</span></button></div>${que}
<div class="nav">${nav().map(g=>`<button class="gh ${S.shut[g[0]]?'':'open'}" data-f="${g[0]}">${cv}${g[0].toUpperCase()}<i></i></button>${S.shut[g[0]]?'':g[1].map(item).join('')}`).join('')}</div>${gains(3)}</div>`;
const chevD=`<button class="chev" aria-label="Hide the skill bar">${cv}</button>`;
const footA=()=>`<div class="foot ${S.w>1800?'wide':''}"><button class="bc pa" title="Profile">${im('Characters/player')}</button><button class="qa" title="Queue"><i></i>${im('Skills/queue')}<span>2h 14m · 3/5</span></button>
<div class="icons">${nav().map(g=>`<div class="grp"><h6>${g[0].toUpperCase()}</h6><div style="--c:${Math.ceil(g[1].length/2)}">${g[1].map(e=>`<button class="ic ${on(e)}" data-p="${e[0]}" title="${e[1]}">${tile(e)}${skill(e)?xb(e)+`<b>${e[2]}</b>`:`<small class="${/new|^\d$/.test(e[2])?'c':''}">${e[2].replace(' new','<i> new</i>')}</small>`}</button>`).join('')}</div></div>`).join('')}</div>${chevD}</div>`;
const footB=()=>`<div class="foot b"><div class="pb">${prof}${que}</div><div class="mid"><div class="stabs">${nav().map((g,i)=>`<button class="${i==S.sec?'on':''}" data-s="${i}">${g[0].toUpperCase()}</button>`).join('')}</div>
<div class="cards" style="--c:${Math.ceil(Math.max(...nav().map(g=>g[1].length))/2)}">${nav()[S.sec][1].map(e=>`<button class="it ${on(e)}" data-p="${e[0]}">${tile(e)}<span class="n"><u>${e[1]}</u>${skill(e)?`<small>Lv <b>${e[2]}</b></small>${xb(e)}`:`<small>${e[2]}</small>`}</span></button>`).join('')}</div></div>${gains(1)}${chevD}</div>`;
const sw=(l,h,v)=>`<div class="row"><div><p>${l}</p><small>${h}</small></div><span class="sw ${v?'on':''}"></span></div>`;
const plank=t=>`<div class="plank px" style="${bg(R('Ui/plank_wood'))}"><i class="dia"></i>${t}<i class="dia"></i></div>`;
const settings=()=>`<div class="sp"><div class="hd"><div class="fr">${im('Skills/settings')}</div><div class="rl"><i></i><b class="dia"></b></div>${plank('SETTINGS')}<div class="rl"><b class="dia"></b><i></i></div><span class="x">${im('Ui/icon_close')}</span></div>
<div class="tabs"><span class="on">General</span><span>Graphics</span><span>Sound</span><span>Alerts</span><span>Saves</span><span>Help</span></div>
<div class="bc card"><div class="sec">GAME<i></i></div>${sw('Full numbers','12,345,678 instead of 12.3M',0)}
<div class="row"><div><p>Text size</p><small>Text, buttons and pictures together</small></div><span class="seg"><button>Small</button><button class="on">Normal</button><button>Large</button></span></div>
<div class="row"><div><p>Skill bar</p><small>Which side it sits on. Landscape only</small></div><span class="seg pic" data-k="side">${['left','right','bottom'].map(s=>`<button data-v="${s}" class="${S.side==s?'on':''}"><i class="scr ${s}"></i>${s[0].toUpperCase()+s.slice(1)}</button>`).join('')}</span></div>
${S.w>1800?sw('Portrait mode','Turns upright when you rotate your phone',1):''}${sw('Confirm "Sell all"','Asks once before selling everything unlocked',1)}</div></div>`;
const ND=[['copper','Copper Rock',1,'2.9s',6],['tin','Tin Rock',1,'2.9s',6],['clay','Clay Rock',1,'2.9s',6],['iron','Iron Rock',10,'5.8s',20],['sand','Sand Pit',10,'4.3s',13],['silver','Silver Rock',20,'5.8s',22],['coal','Coal Rock',30,'2.9s',7],['titanium','Titanium Rock',40,'9.4s',42],['gold','Gold Rock',45,'5.8s',28]];
const mining=()=>`<div class="back px" style="${bg(R('Backdrops/mining'))}"></div><div class="sk-h"><div class="big">${im('Skills/mining')}<span class="tag">LV 45</span><span class="tag">MINING</span></div><div><b>64,210 / 67,983</b> XP <span class="dim" style="margin-left:8px">Next level in 48m</span><span class="bar"><i style="width:30%;background:#b07a4f"></i></span></div></div>
<div class="bc strip"><div class="mine px" style="${bg(MINE)}"><div class="you px" style="${bg(R('Anim/player_mine_idle_iron'))}"></div>${im('Nodes/rock_copper')}<span class="plate">${im('Items/ore_copper')}2.0s</span></div></div>
<div class="bc dimc grph">${cv}<b>◆ CORE ORES ◆</b><i></i></div><div class="nodes">${ND.map((n,i)=>`<div class="nd ${i?'':'on'}"><div class="art">${im('Nodes/rock_'+n[0])}<span class="tag">LV ${n[2]}</span></div><h5>${n[1]}</h5><p><span>${im('Ui/icon_time')}${n[3]}</span><span>${im('Ui/icon_xp')}+${n[4]} xp</span></p><u>Loot</u></div>`).join('')}</div>`;
const other=()=>{const e=nav().flatMap(g=>g[1]).find(e=>e[0]==S.page)||NAV[0][1][0];return `<div class="hd"><div class="fr">${isNew(e)?'?':im('Skills/'+e[0])}</div><div class="rl"><i></i><b class="dia"></b></div>${plank(e[1].toUpperCase())}<div class="rl"><b class="dia"></b><i></i></div></div><p class="none">This page isn't drawn in the mockup.</p>`};
const app=document.getElementById('app'),stage=document.getElementById('stage');
let at=0,seen;
// The one rule for both bottom looks: a line while everything fits, a second line once it doesn't. B counts its fullest
// section, so the bar never changes height when you switch tabs. Past two full lines it scrolls sideways.
const CARD=124;
function fit(f){const i=f.querySelector('.icons'),c=f.querySelector('.cards');
 if(i)f.classList.toggle('two',i.scrollWidth>i.clientWidth+1);
 else f.classList.toggle('two',Math.max(...nav().map(g=>g[1].length))*(CARD+4)-4>c.clientWidth);}
function draw(){
 const was=app.querySelector(".nav");if(was)at=was.scrollTop;
 app.style.width=S.w+'px';const k=Math.min(1,innerWidth/S.w);app.style.transform=`scale(${k})`;stage.style.width=S.w*k+'px';stage.style.height=900*k+'px';
 app.innerHTML=`<div class="top"><img class="wm" src="${R('Ui/title_wordmark')}" alt="Lemrov"><span class="ib">${im('Skills/gear')}</span><span class="ib">${im('Skills/herblore')}</span><span class="ib coin">${im('Items/coins')}18.8K</span>
<div class="bc act"><span class="well">${im('Nodes/rock_copper')}</span><div style="flex:1"><b>Mining: Copper Rock</b><em>click to work faster</em><span class="bar"><i style="width:62%;background:#b07a4f"></i></span></div><span class="stop">Stop</span></div>
<span class="ib">${im('Skills/appearance')}</span><button class="ib ${S.page=='settings'?'on':''}" data-p="settings" aria-label="Settings">${im('Skills/settings')}</button><span class="srch">${im('Skills/wiki')}Search the wiki...</span></div>
<div class="body ${S.side}">${S.side!='bottom'?side():S.look=='A'?footA():footB()}<div class="content">${S.page=='settings'?settings():S.page=='mining'?mining():other()}${S.side=='bottom'&&S.look=='A'?gains(1,'fly'):''}</div></div>`;
 const foot=app.querySelector('.foot');if(foot)fit(foot);
 const list=app.querySelector('.nav');if(list){list.scrollTop=at;const it=list.querySelector('.it.on');if(it&&seen!=S.page+S.side){const y=it.offsetTop;if(y<list.scrollTop||y+40>list.scrollTop+list.clientHeight)list.scrollTop=y-list.clientHeight/2}}seen=S.page+S.side;
 document.querySelectorAll('#tools .seg button').forEach(b=>b.classList.toggle('on',b.parentNode.dataset.k&&String(S[b.parentNode.dataset.k])==b.dataset.v));
}
document.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;const d=b.dataset,k=b.parentNode.dataset.k;
 if(k){S[k]=k=='w'||k=='more'?+d.v:d.v;if(k=='look')S.side='bottom';if(k=='more'&&/^new/.test(S.page))S.page='mining'}
 else if(d.p){S.page=d.p;const i=nav().findIndex(g=>g[1].some(x=>x[0]==d.p));if(i>=0)S.sec=i}
 else if(d.f)S.shut[d.f]=!S.shut[d.f];else if(d.s)S.sec=+d.s;else return;draw()});
addEventListener('resize',draw);draw();
// ?sheet: the bottom bars alone, one under another, as skills are added
if('sheet' in S){removeEventListener('resize',draw);document.getElementById('tools').remove();S.page='mining';S.sec=4;const all=[];
 for(const l of ['A','B'])for(const [w,m] of [[1600,0],[1600,5],[1600,20],[1200,0]]){S.look=l;S.w=w;S.more=m;const d=document.createElement('div');d.className='lab';
  d.innerHTML=`<h2>${l} · ${w==1200?'4:3 tablet, today\'s skills':m?'+'+m+' skills':'today'}</h2><div style="width:${w}px">${l=='A'?footA():footB()}</div>`;all.push(d)}
 stage.style.cssText='width:1660px;height:auto;padding:14px 30px 30px;background:#080706';stage.replaceChildren(...all);
 all.forEach((d,n)=>{S.look=n<4?'A':'B';[S.w,S.more]=[[1600,0],[1600,5],[1600,20],[1200,0]][n%4];fit(d.querySelector('.foot'))})}
