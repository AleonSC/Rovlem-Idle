// The Divination page, laid out with the game's own USS (read from Assets, turned into CSS, in a shadow root), as SkillPanel.cs builds a skill page.
// Made from the Hunter mockup's page.js; what's new is in divination.css. Run by shot.js.
(()=>{
const UI='/Assets/Resources/UI/',ART='/Assets/Resources/Art/';
async function uss(){const l=(await(await fetch(UI+'Styles/order.txt')).text()).split('\n').filter(l=>l&&l[0]!='#');return(await Promise.all(l.map(async f=>(await(await fetch(UI+'Styles/'+f+'.uss')).text()).replace(/\/\*[\s\S]*?\*\//g,'')))).join('\n')}
const css=s=>s.replace(/:root/g,':host').replace(/(^|[\s,}])Label(?=[\s,{])/g,'$1.lb').replace(/resource\("([^"]+)"\)/g,'url("/Assets/Resources/$1.png")').replace(/-unity-font-style:\s*bold/g,'font-weight:700').replace(/-unity-font-style:\s*normal/g,'font-weight:400').replace(/-unity-font-style:\s*italic/g,'font-style:italic')
 .replace(/-unity-text-align:\s*middle-(left|center|right)/g,'text-align:$1;align-content:center').replace(/-unity-text-align:\s*\w+-(left|center|right)/g,'text-align:$1').replace(/-unity-background-image-tint-color/g,'--tint').replace(/-unity-slice-(left|top|right|bottom|scale)/g,'--s-$1')
 .replace(/-unity-background-scale-mode:\s*scale-and-crop/g,'background-size:cover;background-position:center').replace(/-unity-background-scale-mode:\s*stretch-to-fill/g,'background-size:100% 100%').replace(/-unity-background-scale-mode:\s*scale-to-fit/g,'background-size:contain;background-repeat:no-repeat;background-position:center').replace(/background-repeat:\s*repeat repeat/g,'background-repeat:repeat');
const BASE='div{display:flex;flex-direction:column;box-sizing:border-box;position:relative;flex-shrink:1;min-width:0;min-height:0;border:0 solid transparent;--tint:none;--s-left:0;--s-top:0;--s-right:0;--s-bottom:0;--s-scale:1;background-repeat:no-repeat;image-rendering:pixelated;transition:none!important}.btn{justify-content:center}.btn-text{text-align:center}.icon-small{width:24px;height:24px;flex-shrink:0}.lb{display:block;line-height:1.21}';
const el=(c,...k)=>{const e=document.createElement('div');e.className=c;k.flat(9).forEach(x=>x&&e.append(x));return e},tx=(t,c='')=>{const e=el('lb '+c);e.innerHTML=t;return e},st=(e,s)=>{Object.assign(e.style,s);return e};
const src=p=>p[0]=='@'?`/mockups/divination/art/${p.slice(1)}.png`:ART+p+'.png',pic=(p,c='')=>st(el('sprite '+c),{backgroundImage:`url("${src(p)}")`});
const card=(c,...k)=>el('banner-card '+c,el('banner-card-frame'),...k),frame=(p,c)=>el('banner-frame '+c,pic(p,'banner-frame-sprite')),tag=(t,c='')=>tx(t,'gold-tag '+c),gem=c=>el('banner-gem '+c);
const btn=(k,c)=>el('btn '+c,typeof k=='string'?tx(k,'btn-text'):k),bar=(p,c,col,...k)=>{const f=el('bar-fill');f.style.width=p*100+'%';if(col)f.style.backgroundColor=col;return el('bar '+c,f,...k)};
const plank=(t,c)=>el('wood-plank small '+c,tx(t,'wood-plank-text'));
const COLOR='#4fb3ae';
// ---- made-up save: Divination 72, drawing from a Magma Wisp while Ember surges ----
// The four energies: name, art, held, the wisps' home, its scene (borrowed from Foraging and Combat) and how far down the scene looks
const D=[['Vital','@energy_vital',2140,'ForageBackdrops/mushroom_ring','LIVING GROVE',96],['Ember','@energy_ember',1284,'CombatBackdrops/drakes_spire','FIRE VENTS',92],['Shade','@energy_shade',866,'CombatBackdrops/old_barrow','OLD BARROWS',92],['Astral','@energy_astral',0,'CombatBackdrops/astral_rift','THE RIFT',98]];
const KEY=['vital','ember','shade','astral'],SURGE=1,NEXT=2;
// id, name, energy, level, seconds, xp, energy a draw, proficiency
const B=[['dew','Dew Wisp',0,1,6,17,'1',44],['fern','Fern Wisp',0,25,8,42,'1–2',38],['heart','Heartwood Wisp',0,54,11,83,'2–4',26],
['cinder','Cinder Wisp',1,8,6.5,24,'1',35],['vent','Vent Wisp',1,34,9,53,'1–2',30],['magma','Magma Wisp',1,62,12,95,'3–4',17],
['gloom','Gloom Wisp',2,16,7,32,'1',29],['grave','Grave Wisp',2,43,10,67,'2',21],['veil','Veil Wisp',2,70,13,107,'3–5',4],
['rift','Rift Wisp',3,80,15,131,'1–2',1],['star','Star Wisp',3,90,16,149,'2–3',1],['first','First Light',3,99,18,181,'3–5',1]]
.map(a=>({id:a[0],n:a[1],p:a[2],lv:a[3],s:a[4],xp:a[5],get:a[6],prof:a[7]}));
const LV=72,by=id=>B.find(b=>b.id==id);
// ---- omens: id, name, level, energy a reading [which, how many], readings, xp a reading, what comes true, what it waits for, read so far ----
const OM=[['plenty','Omen of Plenty',10,[[0,3]],40,36,'Your next farm harvest gives double.','your next harvest',40],['vein','Omen of the Vein',22,[[1,3]],50,46,'The next gem you mine is ten gems.','your next gem',0],['unseen','Omen of the Unseen',36,[[2,4]],60,55,"You can't be caught for your next 50 thefts.",'your next theft',60],
['beast','Omen of the Beast',50,[[0,2],[2,2]],70,66,'Your next 100 catches are 5 times as likely to bring a rare find.','your next catch',0],['ill','Ill Omen',65,[[1,3],[2,3]],80,74,'The next monster you meet is a giant: 5 times the health, 50 times the loot.','your next monster',31],['star','Omen of the Star',85,[[3,3]],100,83,'Your next dungeon chest opens twice.','your next dungeon',0]]
.map(a=>({id:a[0],n:a[1],lv:a[2],use:a[3],of:a[4],xp:a[5],does:a[6],wait:a[7],got:a[8]})),READ=8,omenBy=id=>OM.find(m=>m.id==id),READY=OM.filter(m=>m.got==m.of),HELD='unseen';
// ---- SkillPanel.BuildHeader ----
const iconBtn=(p,c='header-icon')=>btn([pic(p,c)],'btn-ghost header-icon-btn');
const header=up=>el('panel-header skill-header',el('row skill-header-main min-body',
 st(el('framed-portrait skill-badge',pic('@skill','framed-portrait-sprite'),el('framed-portrait-tag-row',tag('LV '+LV,'framed-portrait-tag')),el('framed-portrait-tag-row skill-badge-name-row',tag('DIVINATION','skill-badge-name'))),{borderColor:COLOR}),
 el('header-col',el('row skill-xp-row',pic('Ui/icon_xp','skill-xp-icon'),tx('940,000 / 992,895','skill-xp-nums'),tx('XP','skill-xp-word'),tx('·','skill-xp-sep'),tx('52,895','skill-xp-to'),tx('to LV 73','skill-xp-next'),tx('Next level in 1h 52m','skill-xp-eta')),
  el('row skill-bars-row',el('skill-bars',bar(.44,'bar-xp',COLOR),bar(.22,'bar-skill-prof')),el('skill-header-icons',iconBtn('Ui/icon_about'),iconBtn('@skill','header-icon header-rank-icon'),iconBtn('Ui/icon_proficiency','header-icon header-prof-icon'))),
  el('row skill-prof-row',pic('Ui/icon_proficiency','skill-prof-icon'),tx('Divination proficiency 22%','skill-prof-text')))),
 btn([pic('Ui/chevron_up','header-fold-icon')],'btn-ghost square-fold-btn header-fold-btn'));
// ---- the work scene: you hide behind a bush with the rope, the beast comes to the trap ----
const size={};const load=p=>size[p]?Promise.resolve():new Promise(r=>{const i=new Image();i.onload=()=>{size[p]=[i.width,i.height];r()};i.onerror=()=>{console.log('missing '+p);size[p]=[1,1];r()};i.src=src(p)});
const put=(p,x,b,k,o={})=>{const[w,h]=size[p];return st(pic(p,'hunt-art'),Object.assign({left:x+'px',bottom:b+'px',width:w*k+'px',height:h*k+'px'},o))};
/** One diviner: k the scale, x the lane's left, who the sheet, b the wisp. The wand draws light out of the wisp and into the jar. */
function lane(k,x,floor,who,b,plate){const f=st(el('hunt-art'),{left:x+'px',bottom:floor-2*k+'px',width:48*k+'px',height:48*k+'px',backgroundImage:`url("${src('Anim/'+who+'_cast_strip')}")`,backgroundSize:`${26*48*k}px ${48*k}px`,backgroundPosition:`-${24*48*k}px 0`});
 const wx=x+82*k,wy=floor+6*k,tip=[x+47*k,floor+21*k],from=[wx+16*k,wy+20*k],jar=[x+59*k,floor+15*k],col={vital:'#8ce86c',ember:'#ffb84c',shade:'#dcb4fc',astral:'#a4e8ff'}[KEY[b.p]],dots=[];
 const arc=(a,z,lift,n,big)=>{for(let i=0;i<=n;i++){const t=i/n,q=Math.round((a[0]+(z[0]-a[0])*t)/k)*k,w=Math.round((a[1]+(z[1]-a[1])*t+lift*k*4*t*(1-t)+Math.sin(t*9)*k*1.3)/k)*k,sz=(big&&i%3==0?2:1)*k;dots.push(st(el('hunt-art'),{left:q+'px',bottom:w+'px',width:sz+'px',height:sz+'px',background:i%4==1?'#fff':col,opacity:.55+.45*(1-Math.abs(t-.5))}))}};
 arc(from,tip,4,k>2?26:20,1);arc(tip,jar,5,k>2?9:7,0);
 return[st(el('wisp-light'),{left:wx-20*k+'px',bottom:wy-18*k+'px',width:84*k+'px',height:80*k+'px',background:`radial-gradient(closest-side,${col}66,transparent)`}),f,put('@jar_'+KEY[b.p],x+50*k,floor-2*k,k),...dots,put('@wisp_'+b.id,wx,wy,k),
  plate&&st(el('hunt-plate',st(el('hunt-plate-fill'),{width:plate+'%'}),pic(D[b.p][1],'')),{left:x+4*k+'px',bottom:floor-24+'px',width:72+'px'})]}
const PLATE=e=>{e.querySelectorAll('.hunt-plate .sprite').forEach(i=>st(i,{width:'16px',height:'16px',position:'relative'}));return e};
function scene(w,b,o={}){const s=el('work-scene',st(el('div-bg'),{backgroundImage:`url("${src(D[b.p][3])}")`,backgroundPosition:`50% ${D[b.p][5]}%`}),el('div-shade'));
 const you=w>700?(o.crew?w*.1:w/2-190):w/2-190;
 if(o.crew)s.append(...lane(2,w*.47,28,'worker2',b,35).filter(Boolean),...lane(2,w*.725,28,'worker3',b,70).filter(Boolean));
 s.append(...lane(3,you,12,'player',b).filter(Boolean));
 s.append(el('scene-caption hunt-caption div-caption',gem(''),tx(b.n.toUpperCase())));return PLATE(s)}
// ---- the surge strip: what you hold of each energy, which one surges now and which is next ----
const surge=up=>card('muted surge-card',el('surge-tiles',D.map((e,i)=>{const lock=!B.some(b=>b.p==i&&b.lv<=LV),on=i==SURGE;return el(`surge-tile ${on?'on':''} ${lock?'locked':''}`,pic(e[1],'surge-icon'),el('surge-words',el('row surge-line',tx(e[0],'surge-name'),tx(e[2].toLocaleString('en-US'),'surge-held')),
  tx(on?'+50% FOR 1h 42m':lock?'FROM LEVEL 80':i==NEXT?'NEXT, IN 1h 42m':'CALM','surge-state')),on&&el('banner-gem surge-gem'))})),
 el('row bait-row on follow-row',el('bait-check',pic('Ui/icon_success','bait-tick')),el('follow-words',tx('Follow the surge','bait-name'),tx('moves you to your best wisp of it','follow-sub'))));
/** Reading an omen: you on the hill at night, wand up, the bowl, and the omen's sign rising out of it (its lines fill in as you read). */
function readLane(k,x,floor,who,m,plate){const P='Anim/'+who+'_cast_strip',col={plenty:'#8ce86c',vein:'#ffb84c',unseen:'#dcb4fc',beast:'#8ce86c',ill:'#fc9c6c',star:'#a4e8ff'}[m.id],bx=x+58*k,vx=bx,vy=floor+(k>2?11:13)*k,dots=[];
 for(let i=0;i<9;i++){const a=i*2.4,q=(6+i*1.4)*k;dots.push(st(el('hunt-art'),{left:Math.round((bx+18*k+Math.cos(a)*q)/k)*k+'px',bottom:floor+(20+i*2.2)*k+'px',width:k+'px',height:k+'px',background:i%3?col:'#fff',opacity:1-i*.07}))}
 return[st(el('wisp-light'),{left:bx-22*k+'px',bottom:floor-8*k+'px',width:80*k+'px',height:72*k+'px',background:`radial-gradient(closest-side,${col}55,transparent)`}),
  st(el('hunt-art'),{left:x+'px',bottom:floor-2*k+'px',width:48*k+'px',height:48*k+'px',backgroundImage:`url("${src(P)}")`,backgroundSize:`${26*48*k}px ${48*k}px`,backgroundPosition:`-${17*48*k}px 0`}),put('@bowl_'+m.id,bx,floor-2*k,k),...dots,put('@sign_'+m.id,vx,vy,k),
  plate&&st(el('hunt-plate',st(el('hunt-plate-fill'),{width:plate+'%'}),pic('@omen_'+m.id,'')),{left:x+4*k+'px',bottom:floor-24+'px',width:'72px'})].filter(Boolean)}
function readScene(w,m,crew){const s=el('work-scene',st(el('div-bg'),{backgroundImage:`url("${src('@night')}")`,backgroundPosition:'50% 100%'}));
 if(crew)s.append(...readLane(2,w*.47,28,'worker2',m,35),...readLane(2,w*.725,28,'worker3',m,70));s.append(...readLane(3,crew?w*.1:w/2-170,12,'player',m),el('scene-caption hunt-caption div-caption',gem(''),tx(m.n.toUpperCase())));return PLATE(s)}
// ---- the Omens group: what waits to come true (three at most), then a card per omen ----
const needs=m=>m.use.map(([k,n])=>el('row omen-need',pic(D[k][1],'omen-need-icon'),tx('x '+n,'omen-need-n')));
const waits=()=>el('omen-waits',[0,1,2].map(i=>{const m=READY[i],held=m&&m.id==HELD;return m?el('row omen-wait '+(held?'held':''),pic('@omen_'+m.id,'omen-wait-icon'),el('omen-wait-words',tx(m.n.replace('Omen of the','The').replace('Omen of ',''),'omen-wait-name'),tx(held?'HELD BACK':m.wait.toUpperCase(),'omen-wait-state')),btn(held?'Let it come':'Hold','btn-ghost btn-small omen-hold')):el('row omen-wait empty',el('omen-wait-ring'),tx('Room for one more omen','omen-wait-none'))}));
function omenCard(m,w,o){const lock=m.lv>LV,act=o.read==m.id,done=m.got==m.of,left=(m.of-m.got)*READ;
 const c=card(`card node-card omen-card ${act?'active':''} ${lock?'locked':''}`,st(el('omen-art',st(el('omen-sky'),{backgroundImage:`url("${src('@night')}")`}),pic('@omen_'+m.id,'omen-sprite'),el('node-corner',tx('LV '+m.lv,'level-badge'))),{borderRightColor:COLOR}),
  el('omen-body',el('row omen-title-row',tx(m.n,'omen-title'),act?el('row node-status omen-status',gem('node-status-gem'),tx('READING','node-status-text')):!lock&&!done&&btn('+ Queue','btn-ghost btn-small omen-queue')),tx(m.does,'omen-does'),
   el('row omen-cost',needs(m),el('omen-gap'),el('action-timer-stat',pic('Ui/icon_time','action-timer-icon icon-time'),tx(READ+'s','action-timer-time')),el('action-timer-stat omen-xp',pic('Ui/icon_xp','action-timer-icon icon-xp'),tx(`+${m.xp} xp`,'action-timer-xp'))),
   bar(m.got/m.of,'omen-bar '+(done?'done':''),'',el('row omen-bar-row',tx(lock?'REQUIRES LEVEL '+m.lv:done?'CHARGED':`${m.got} / ${m.of} READINGS`,'omen-bar-text'),!done&&!lock&&tx(`${left>=60?Math.floor(left/60)+'m ':''}${left%60?left%60+'s':''}`+(m.got?' left':''),'omen-bar-left'))))
  );if(w)c.style.width=w;return c}
function omenGroup(grid,o){return el(`node-group ${o.omens?'open':''} ${o.read?'active':''}`,card('muted row node-group-head',pic('Ui/chevron_right','node-group-caret'),frame('@omen_star','node-group-frame'),tx('OMENS','node-group-title'),
  el('row node-group-count',el('node-group-count-bar',st(el('node-group-count-fill'),{width:READY.length/3*100+'%'})),tx(READY.length+' / 3','node-group-count-nums'),tx('WAITING','node-group-count-word')),!o.omens&&grid&&el('row omen-head-signs',READY.map(m=>pic('@omen_'+m.id,'omen-head-sign'))),el('node-group-rule')),
  el('node-group-grid omen-grid',waits(),el('omen-cards',OM.map(m=>omenCard(m,grid?`calc(${100/(grid>1000?3:2)}% - 10px)`:0,o)))))}
const sceneCard=(...a)=>card('scene-card',scene(...a));
// ---- NodeCard ----
function node(b,w,o={}){const lock=!o.all&&b.lv>LV,act=o.on==b.id,up=!o.all&&b.p==SURGE&&!lock;
 const c=card(`card node-card ${act?'active':''} ${lock?'locked':''}`,
  st(el('node-art',st(el('node-place'),{backgroundImage:`url("${src(D[b.p][3])}")`}),st(pic('@node_'+b.id,'node-sprite'),{width:108+'px',height:108+'px',margin:'auto'}),
   el('node-corner',tx('LV '+b.lv,'level-badge'),!lock&&btn('+ Queue','btn-ghost btn-small queue-add')),
   act&&el('row node-status',gem('node-status-gem'),tx('DRAWING','node-status-text'))),{borderBottomColor:COLOR}),
  el('node-body',el('row node-title-row',tx(b.n,'node-title'),bar(act?.45:0,'action-timer-inline action-timer','',el('action-timer-row',el('action-timer-stat',pic('Ui/icon_time','action-timer-icon icon-time'),tx(b.s+'s','action-timer-time')),tx('/','action-timer-sep'),el('action-timer-stat',pic('Ui/icon_xp','action-timer-icon icon-xp'),tx(`+${b.xp} xp`,'action-timer-xp'))))),
   el('row draw-row'+(up?' on':''),pic(D[b.p][1],'draw-icon'),tx(D[b.p][0]+' Energy','draw-name'),tx('x '+b.get,'draw-count'),up&&tx('+50%','draw-surge')),
   bar(b.prof/99,'bar-proficiency proficiency-bar','',el('row proficiency-row',tx('Proficiency '+b.prof,'proficiency-text'),pic('Ui/icon_proficiency','proficiency-tree-btn')))),
  lock&&tx('Requires level '+b.lv,'lock-text'),el('node-fold',pic('Ui/chevron_up','node-fold-icon')));
 if(w)c.style.width=w+'px';return c}
const foldPair=()=>el('row group-fold-btns',['chevron_down','chevron_up'].map(k=>btn([pic('Ui/'+k,'group-fold-icon'),pic('Ui/'+k,'group-fold-icon')],'btn-ghost group-fold-btn square-fold-btn')));
function group(i,w,o){const l=B.filter(b=>b.p==i),open=l.filter(b=>o.all||b.lv<=LV).length,lock=!open,shut=o.shut&&o.shut.includes(i);
 return el(`node-group ${shut?'':'open'} ${l.some(b=>b.id==o.on)?'active':''} ${lock?'locked':''}`,card('muted row node-group-head',pic('Ui/chevron_right','node-group-caret'),frame(D[i][1],'node-group-frame'),tx(D[i][0].toUpperCase(),'node-group-title'),
  el('row node-group-count',lock?null:el('node-group-count-bar',st(el('node-group-count-fill'),{width:open/l.length*100+'%'})),lock?null:tx(`${open} / ${l.length}`,'node-group-count-nums'),tx(lock?'FROM LEVEL '+l[0].lv:'UNLOCKED','node-group-count-word')),i==SURGE&&!o.all&&tag(w?'SURGING +50%':'+50%','surge-tag'),el('node-group-rule'),foldPair()),
  el('card-grid node-group-grid',l.map(b=>node(b,w,o))))}
const app=(host,w,h,up,...k)=>{const a=el('app theme_stone '+(up?'portrait':''),st(el('content',...k),{width:w+'px',height:h+'px',flexGrow:0,flexShrink:0,overflow:'hidden'}));a.style.cssText='position:relative;font:400 15px/1.21 Inter,sans-serif;color:var(--text)';host.replaceChildren(a);return a};
const strip=()=>el('fold-all-strip',['chevron_down','chevron_up'].map((k,i)=>btn([pic('Ui/'+k,'fold-all-icon'),pic('Ui/'+k,'fold-all-icon')],'btn-ghost fold-all-btn square-fold-btn '+(i?'':'fold-all-btn-first'))));
/** The page in w x h (h 0: as tall as it needs). o: on (the beast), crew, order (group order), open (loot shown), shut (folded groups). */
function divination(host,w,h,up,o){const b=by(o.on)||B[1],pad=up?20:48,inner=w-pad,grid=inner-(up?0:38+48),cols=Math.max(1,Math.floor((grid+.5)/222)),cw=up?0:Math.floor(grid/cols-10),order=o.order||[0,1,2,3];
 const a=app(host,w,h||4000,up,el('panel skill-panel',o.all?null:[header(up),o.read?card('scene-card',readScene(inner-(up?8:12),omenBy(o.read),o.crew)):sceneCard(inner-(up?8:12),b,o),surge(up)],
  el('row node-area themed',st(el('node-backdrop'),{opacity:o.all?.16:.45,backgroundImage:`url("${src(o.read?'@night':D[b.p][3])}")`}),el('carousel panel-scroll',el('carousel-track',!o.all&&omenGroup(up?0:grid,o),order.map(i=>group(i,cw,o)))),o.all?null:strip())));
 return a}
/** An omen coming true, three ways: in play (a giant monster), as a notice, and in the Welcome back report. */
function cameTrue(host){const hl=(m,big,sub)=>el('away-highlight tone-omen',el('away-well',pic('@omen_'+m,'away-icon')),el('away-grow',tx('OMEN CAME TRUE','away-highlight-kind'),tx(big,'away-highlight-text'),tx(sub,'away-dim'))),
  toast=(m,sub)=>el('toast toast-in toast-levelup omen-toast',el('lvl-icon lvl-icon-pop',pic('@omen_'+m,'lvl-icon-sprite')),el('lvl-col',tx('OMEN CAME TRUE','lvl-label'),tx(omenBy(m).n,'omen-toast-name'),tx(sub,'omen-toast-sub'))),
  kick=t=>el('kicker',el('kicker-line'),tx(t,'kicker-text'),el('kicker-line right')),stat=(v,l)=>el('away-stat',tx(v,'away-stat-value'),tx(l,'away-stat-label'));
 const strip=(p,n,k,x,b,flip,f=0)=>st(el('hunt-art'),{left:x+'px',bottom:b+'px',width:n*k+'px',height:n*k+'px',backgroundImage:`url("${src(p)}")`,backgroundSize:`auto ${n*k}px`,backgroundPosition:`-${f*n*k}px 0`,transform:flip?'scaleX(-1)':'none'});
 const fight=el('omen-fight',st(el('div-bg'),{backgroundImage:`url("${src('CombatBackdrops/troll_hills')}")`,backgroundSize:'864px auto',backgroundPosition:'40% 100%'}),st(el('div-shade'),{opacity:.4}),st(el('wisp-light'),{left:'300px',bottom:'-30px',width:'380px',height:'330px',background:'radial-gradient(closest-side,#e0483c88,transparent)'}),
  strip('Anim/player_cast_strip',48,2,190,16,0,24),st(el('hunt-art'),{left:'318px',bottom:'14px',width:'280px',height:'248px',backgroundImage:`url("${src('Anim/troll_idle')}")`,backgroundSize:'2240px 248px',backgroundPosition:'0 0'}),put('@sign_ill',322,170,2),
  el('omen-foe',el('row omen-foe-row',tag('ILL OMEN','omen-foe-tag'),tx('Giant Troll','omen-foe-name')),bar(.7,'omen-foe-bar','#c8412f',tx('1,050 / 1,500','omen-foe-hp'))));
 return app(host,1370,10,false,el('omen-true',
  el('omen-true-col',kick('WHILE YOU PLAY'),card('omen-fight-card',fight),el('row omen-toasts',toast('plenty','168 potatoes, not 84'),toast('vein','10 rubies from one rock'))),
  el('omen-true-col',kick('WHEN YOU COME BACK'),card('away-modal away-report',el('away-header',kick('AWAY FOR 6H 12M'),el('wood-plank away-plank',tx('WELCOME BACK','wood-plank-text')),tx('Your character kept going while you were out.','away-subtitle')),
   el('away-body',el('away-totals',stat('+41,200','XP'),stat('3','LEVELS'),stat('2,310','ITEMS')),el('away-highlights',hl('ill','You killed a Giant Troll','50 trolls\' worth of loot'),hl('unseen','50 thefts, never caught','Pickpocket Farmer'),hl('plenty','Double potato harvest','168 potatoes, not 84'),el('away-highlight tone-omen omen-ready',el('away-well',pic('@omen_beast','away-icon')),el('away-grow',tx('NEW OMEN READY','away-highlight-kind'),tx('Omen of the Beast','away-highlight-text'),tx('Waits for your next catch','away-dim'))))),
   el('away-footer',el('ribbon away-ribbon',el('ribbon-roll left'),el('ribbon-roll right'),btn('Collect','btn-primary')))))))}
/** Tinted and sliced backgrounds drawn once per element, as Unity draws them (slayer/built.js). */
const cache={};
async function paint(root){const ld=u=>cache[u]=cache[u]||new Promise(r=>{const i=new Image();i.onload=()=>r(i);i.src=u}),probe=document.createElement('div');probe.style.display='none';root.append(probe);
 for(const e of root.querySelectorAll('div')){const c=getComputedStyle(e),u=/url\("([^"]+)"\)/.exec(c.backgroundImage),t=c.getPropertyValue('--tint').trim(),v=n=>parseFloat(c.getPropertyValue('--s-'+n))||0,sl=v('left')+v('top');if(!u||!(t&&t!='none'||sl))continue;
  const i=await ld(u[1]),cv=document.createElement('canvas'),w=e.clientWidth,h=e.clientHeight,k=v('scale')||1;if(!w||!h)continue;cv.width=sl?w:i.width;cv.height=sl?h:i.height;const x=cv.getContext('2d');x.imageSmoothingEnabled=false;
  if(!sl)x.drawImage(i,0,0);else{const[l,T,r,b]=[v('left'),v('top'),v('right'),v('bottom')],X=[[0,l,0,l*k],[l,i.width-l-r,l*k,w-(l+r)*k],[i.width-r,r,w-r*k,r*k]],Y=[[0,T,0,T*k],[T,i.height-T-b,T*k,h-(T+b)*k],[i.height-b,b,h-b*k,b*k]];
   for(const a of X)for(const q of Y)if(a[1]&&q[1])for(let p=0;p<a[3];p+=a[1]*k){const cw=Math.min(a[1],(a[3]-p)/k);x.drawImage(i,a[0],q[0],cw,q[1],a[2]+p,q[2],cw*k,q[3])}}
  const mask=document.createElement('canvas');mask.width=cv.width;mask.height=cv.height;mask.getContext('2d').drawImage(cv,0,0);
  if(t&&t!='none'){probe.style.color=t;x.globalCompositeOperation='multiply';x.fillStyle=getComputedStyle(probe).color;x.fillRect(0,0,cv.width,cv.height);x.globalCompositeOperation='destination-in';x.drawImage(mask,0,0)}
  e.style.backgroundImage=`url(${cv.toDataURL()})`;if(sl)e.style.backgroundSize='100% 100%'}probe.remove()}
async function mount(at){await Promise.all(B.flatMap(b=>['@wisp_'+b.id,'@node_'+b.id]).concat(KEY.map(k=>'@jar_'+k),OM.flatMap(m=>['@sign_','@omen_','@bowl_'].map(p=>p+m.id))).map(load));const sh=at.attachShadow({mode:'open'}),s=document.createElement('style'),host=document.createElement('div');
 s.textContent=BASE+(window._css=window._css||css(await uss()))+'.lb{white-space:normal}.wood-plank-text,.gold-tag,.node-title,.draw-name,.draw-count,.omen-title,.omen-does,.omen-wait-name,.omen-wait-state,.omen-need-n,.omen-bar-text,.omen-bar-left,.surge-state,.surge-name,.bait-name,.follow-sub,.skill-xp-row .lb,.node-group-title,.node-group-count .lb{white-space:nowrap}'+(await(await fetch('/mockups/divination/divination.css')).text());sh.append(s,host);return host}
/** Labels cut off, and boxes whose contents stick out of them or the page. */
function misfits(a){const out=[],r=e=>e.getBoundingClientRect(),c=r(a.querySelector('.content')),q=s=>[...a.querySelectorAll(s)];
 q('.lb').forEach(e=>{if(!r(e).width)return;if(e.scrollWidth>e.clientWidth+1&&!e.matches('.wood-plank-text'))out.push('cut: '+e.textContent);if(r(e).right>c.right+.5||r(e).left<c.left-.5)out.push('past the page: '+e.textContent)});
 q('.banner-card,.btn,.node-body,.bait-row,.draw-row,.surge-tile,.omen-body,.omen-wait,.omen-bar,.toast,.away-highlight').forEach(e=>{const b=r(e);for(const k of e.children){if(getComputedStyle(k).position=='absolute'||!r(k).width)continue;const p=r(k);if(p.right>b.right+.5||p.bottom>b.bottom+.5||p.left<b.left-.5||p.top<b.top-.5)out.push(e.className.split(' ').slice(0,3).join('.')+' overflows: '+k.className.slice(0,30)+' '+(k.textContent||'').slice(0,20))}});return[...new Set(out)]}
// ---- the screen round the page: top bar and skill bar, from mockups/skill-bar-side ----
const im=(p,a='')=>`<img src="${src(p)}" alt="" ${a}>`,cv=im('Ui/chevron_right','class="cv"');
const NAV=[['Activity',[['bank','Bank','214'],['shop','Shop','3 new'],['daily','Daily tasks','2'],['trading','Trading Post',''],['home','Home','']]],['Exploration',[['sailing','Sailing',54,60,'#3f8fa8'],['cartography','Cartography',51,55,'#8a9bb0'],['questing','Questing',38,30,'#d6b45a']]],
['Gathering',[['woodcutting','Woodcutting',71,63,'#79a85a'],['mining','Mining',66,30,'#b07a4f'],['fishing','Fishing',64,55,'#4f97bd'],['foraging','Foraging',62,20,'#c97aa0'],['hunter','Hunter',68,46,'#5a8f72'],['divination','Divination',LV,44,COLOR],['thieving','Thieving',49,80,'#9a72c4'],['farming','Farming',58,60,'#8db84a'],['husbandry','Husbandry',52,40,'#d39a5c']]],['Combat'],['Processing'],['Collection']];
const screen=b=>`<div id="app" style="width:1600px"><div class="top"><img class="wm" src="${src('Ui/title_wordmark')}" alt=""><span class="ib">${im('Skills/gear')}</span><span class="ib">${im('Skills/herblore')}</span><span class="ib coin">${im('Items/coins')}1.84M</span>
<div class="bc act"><span class="well">${im(b.img||'@node_'+b.id)}</span><div style="flex:1"><b>Divination: ${b.n}</b><em>click to work faster</em><span class="bar"><i style="width:45%;background:${COLOR}"></i></span></div><span class="stop">Stop</span></div><span class="ib">${im('Skills/appearance')}</span><span class="ib">${im('Skills/settings')}</span><span class="srch">${im('Skills/wiki')}Search the wiki...</span></div>
<div class="body left"><div class="side"><div class="sh"><span class="bc prof"><span class="face" style="flex:none">${im('Characters/player')}</span><span><b>Rovlem</b><small>Total level 1,204</small><span class="bar"><i style="width:34%;background:var(--gold)"></i></span></span></span><span class="chev"><span style="transform:scaleX(-1)">${cv}</span></span></div><span class="que"><i></i>${im('Skills/queue')}<span>QUEUE</span><small>2h 14m · 3/5</small></span>
<div class="nav">${NAV.map(g=>`<span class="gh ${g[1]?'open':''}">${cv}${g[0].toUpperCase()}<i></i></span>${(g[1]||[]).map(e=>`<span class="it ${e[4]?'sk':''} ${e[0]=='divination'?'on':''}"><span class="ti" style="${e[4]?'border-color:'+e[4]:''}">${im(e[0]=='divination'?'@skill':'Skills/'+e[0])}</span><span class="n">${e[1]}${e[4]?`<span class="xb"><i style="width:${e[3]}%;background:${e[4]}"></i></span>`:''}</span>${e[4]?`<span class="lv"><small>LV</small><b>${e[2]}</b></span>`:`<small>${e[2]}</small>`}</span>`).join('')}`).join('')}</div>
<div class="bc dimc gains"><h6>GAINS ${cv}${im('Ui/lock')}</h6>${(b.gains||[['@energy_ember','Ember Energy','+318'],['@energy_shade','Shade Energy','+96']]).map(g=>`<p>${im(g[0])}${g[1]}<b>${g[2][0]=='−'?`<span style="color:#c86a5a">${g[2]}</span>`:g[2]}</b></p>`).join('')}</div></div><div class="content" style="padding:0"><div id="at"></div></div></div></div>`;
Object.assign(window,{divination,cameTrue,omenBy,load,scene,paint,mount,misfits,screen,by,card,el,tx,sceneCard,app,B})})();
