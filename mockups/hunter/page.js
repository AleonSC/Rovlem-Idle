// The Hunter page, laid out with the game's own USS (read from Assets, turned into CSS, in a shadow root), as SkillPanel.cs builds a skill page.
// What's new is in hunter.css. Run by shot.js.
(()=>{
const UI='/Assets/Resources/UI/',ART='/Assets/Resources/Art/';
async function uss(){const l=(await(await fetch(UI+'Styles/order.txt')).text()).split('\n').filter(l=>l&&l[0]!='#');return(await Promise.all(l.map(async f=>(await(await fetch(UI+'Styles/'+f+'.uss')).text()).replace(/\/\*[\s\S]*?\*\//g,'')))).join('\n')}
const css=s=>s.replace(/:root/g,':host').replace(/(^|[\s,}])Label(?=[\s,{])/g,'$1.lb').replace(/resource\("([^"]+)"\)/g,'url("/Assets/Resources/$1.png")').replace(/-unity-font-style:\s*bold/g,'font-weight:700').replace(/-unity-font-style:\s*normal/g,'font-weight:400').replace(/-unity-font-style:\s*italic/g,'font-style:italic')
 .replace(/-unity-text-align:\s*middle-(left|center|right)/g,'text-align:$1;align-content:center').replace(/-unity-text-align:\s*\w+-(left|center|right)/g,'text-align:$1').replace(/-unity-background-image-tint-color/g,'--tint').replace(/-unity-slice-(left|top|right|bottom|scale)/g,'--s-$1')
 .replace(/-unity-background-scale-mode:\s*scale-and-crop/g,'background-size:cover;background-position:center').replace(/-unity-background-scale-mode:\s*stretch-to-fill/g,'background-size:100% 100%').replace(/-unity-background-scale-mode:\s*scale-to-fit/g,'background-size:contain;background-repeat:no-repeat;background-position:center').replace(/background-repeat:\s*repeat repeat/g,'background-repeat:repeat');
const BASE='div{display:flex;flex-direction:column;box-sizing:border-box;position:relative;flex-shrink:1;min-width:0;min-height:0;border:0 solid transparent;--tint:none;--s-left:0;--s-top:0;--s-right:0;--s-bottom:0;--s-scale:1;background-repeat:no-repeat;image-rendering:pixelated;transition:none!important}.btn{justify-content:center}.btn-text{text-align:center}.icon-small{width:24px;height:24px;flex-shrink:0}.lb{display:block;line-height:1.21}';
const el=(c,...k)=>{const e=document.createElement('div');e.className=c;k.flat(9).forEach(x=>x&&e.append(x));return e},tx=(t,c='')=>{const e=el('lb '+c);e.innerHTML=t;return e},st=(e,s)=>{Object.assign(e.style,s);return e};
const src=p=>p[0]=='@'?`/mockups/hunter/art/${p.slice(1)}.png`:ART+p+'.png',pic=(p,c='')=>st(el('sprite '+c),{backgroundImage:`url("${src(p)}")`});
const card=(c,...k)=>el('banner-card '+c,el('banner-card-frame'),...k),frame=(p,c)=>el('banner-frame '+c,pic(p,'banner-frame-sprite')),tag=(t,c='')=>tx(t,'gold-tag '+c),gem=c=>el('banner-gem '+c);
const btn=(k,c)=>el('btn '+c,typeof k=='string'?tx(k,'btn-text'):k),bar=(p,c,col,...k)=>{const f=el('bar-fill');f.style.width=p*100+'%';if(col)f.style.backgroundColor=col;return el('bar '+c,f,...k)};
const plank=(t,c)=>el('wood-plank small '+c,tx(t,'wood-plank-text'));
const COLOR='#5a8f72';
// ---- made-up save: Hunter 68, on Great Bears ----
const D=[['Meadow','@node_hare'],['Woods','@node_boar'],['Highlands','@node_ram'],['Marsh','@node_croc'],['Frostwild','@node_leopard']];
// id, name, place, level, seconds, xp, loot [art, name, amount], proficiency, rare drop [art, name, chance]
const B=[['pigeon','Wood Pigeon',0,1,5.5,15,[['Items/feather','Feather','x 2–3 - 100%']],31],
['hare','Wild Hare',0,6,14.5,52,[['Items/hide_leather','Leather Hide','x 1 - 100%'],['Items/raw_rabbit','Raw Rabbit','x 1 - 50%']],24],
['fox','Red Fox',0,12,17,71,[['Items/hide_tanned','Tanned Hide','x 1 - 100%'],['Items/raw_chicken','Raw Chicken','x 1–2 - 25%']],27],
['boar','Wild Boar',1,22,15,76,[['Items/hide_hard','Thick Hide','x 1 - 100%'],['Items/raw_pork','Raw Pork','x 1 - 10%']],18],
['deer','Musk Deer',1,55,20,151,[['@horn','Horn','x 1–2 - 100%'],['@musk','Musk','x 1 - 35%']],22,['@antler','Crowned Antler','x 1 - 0.19%']],
['bear','Great Bear',1,66,25,201,[['@fur','Fur','x 4–6 - 100%'],['@fang','Fang','x 1 - 25%']],12,['@claw','Great Claw','x 1 - 0.23%']],
['ram','Mountain Ram',2,30,16.5,92,[['@horn','Horn','x 1 - 100%'],['Items/raw_mutton','Raw Mutton','x 1 - 15%']],20],
['wolf','Dire Wolf',2,60,24,187,[['@fang','Fang','x 1–2 - 100%'],['@fur','Fur','x 1 - 35%']],16,['@dire_pelt','Dire Pelt','x 1 - 0.22%']],
['stag','White Stag',2,99,28,282,[['@horn','Horn','x 5–7 - 100%'],['@musk','Musk','x 1 - 100%'],['@fur','Fur','x 1–3 - 50%']],1,['@moon_antler','Moonlit Antler','x 1 - 0.16%']],
['croc','Mire Crocodile',3,36,22,132,[['Items/hide_bog','Bog Hide','x 1 - 100%'],['@fang','Fang','x 1 - 10%']],9],
['beaver','River Beaver',3,45,19,129,[['@fur','Fur','x 2 - 100%']],14],
['leopard','Snow Leopard',4,76,31,263,[['Items/hide_frost','Frost Pelt','x 1 - 100%'],['@fur','Fur','x 1–2 - 50%']],1,['@ghost_pelt','Ghost Pelt','x 1 - 0.29%']],
['sabre','Sabrecat',4,88,26,240,[['@fang','Fang','x 2–4 - 100%'],['@fur','Fur','x 1–3 - 50%']],1,['@sabre_tooth','Sabre Tooth','x 1 - 0.18%']]]
.map(a=>({id:a[0],n:a[1],p:a[2],lv:a[3],s:a[4],xp:a[5],loot:a[6],prof:a[7],rare:a[8]}));
const BAIT={pigeon:['Items/weeds','Weeds',1240],hare:['Items/cabbage','Cabbage',88],fox:['Items/egg','Egg',410],boar:['Items/potato','Potato',640],ram:['Items/wheat','Wheat',152],croc:['Items/raw_duck','Raw Duck',75],beaver:['Items/log_willow','Willow Logs',318],deer:['Items/apple','Apple',0],wolf:['Items/raw_goat','Raw Goat',64],bear:['Items/raw_salmon','Raw Salmon',186],leopard:['Items/raw_mutton','Raw Mutton',120],sabre:['Items/raw_yak','Raw Yak',47],stag:['Items/moonmelon','Moonmelon',22]}; // each beast's one bait: art, name, how many you hold
const TICKED={bear:1}; // bait is off until you tick it, beast by beast
const LV=68,by=id=>B.find(b=>b.id==id);
const PLACE=['meadow','woods','highlands','marsh','frost'],BACK=['ForageBackdrops/flax_field','CombatBackdrops/forest_road','ForageBackdrops/cliffside_nests','ForageBackdrops/marsh_herb_beds','CombatBackdrops/frostreach'];
// ---- SkillPanel.BuildHeader ----
const iconBtn=(p,c='header-icon')=>btn([pic(p,c)],'btn-ghost header-icon-btn');
const header=up=>el('panel-header skill-header',el('row skill-header-main min-body',
 st(el('framed-portrait skill-badge',pic('@skill','framed-portrait-sprite'),el('framed-portrait-tag-row',tag('LV '+LV,'framed-portrait-tag')),el('framed-portrait-tag-row skill-badge-name-row',tag('HUNTER','skill-badge-name'))),{borderColor:COLOR}),
 el('header-col',el('row skill-xp-row',pic('Ui/icon_xp','skill-xp-icon'),tx('634,000 / 668,051','skill-xp-nums'),tx('XP','skill-xp-word'),tx('·','skill-xp-sep'),tx('34,051','skill-xp-to'),tx('to LV 69','skill-xp-next'),tx('Next level in 56m','skill-xp-eta')),
  el('row skill-bars-row',el('skill-bars',bar(.46,'bar-xp',COLOR),bar(.18,'bar-skill-prof')),el('skill-header-icons',iconBtn('Ui/icon_about'),iconBtn('@trap_shut','header-icon header-rank-icon'),iconBtn('Ui/icon_proficiency','header-icon header-prof-icon'))),
  el('row skill-prof-row',pic('Ui/icon_proficiency','skill-prof-icon'),tx('Hunter proficiency 18%','skill-prof-text')))),
 btn([pic('Ui/chevron_up','header-fold-icon')],'btn-ghost square-fold-btn header-fold-btn'));
// ---- the work scene: you hide behind a bush with the rope, the beast comes to the trap ----
const size={};const load=p=>size[p]?Promise.resolve():new Promise(r=>{const i=new Image();i.onload=()=>{size[p]=[i.width,i.height];r()};i.onerror=()=>{console.log('missing '+p);size[p]=[1,1];r()};i.src=src(p)});
const put=(p,x,b,k,o={})=>{const[w,h]=size[p];return st(pic(p,'hunt-art'),Object.assign({left:x+'px',bottom:b+'px',width:w*k+'px',height:h*k+'px'},o))};
/** One hunter: k the scale, x the lane's left, who the sheet, beast the art. */
function lane(k,x,floor,who,beast,trap='@trap',plate,plateArt){const f=st(el('hunt-art'),{left:x-8*k+'px',bottom:floor-1*k+'px',width:48*k+'px',height:48*k+'px',backgroundImage:`url("${src('Anim/'+who+'_pluck')}")`,backgroundSize:`${26*48*k}px ${48*k}px`,backgroundPosition:`-${13*48*k}px 0`});
 const bw=size[beast][0]*k,tx0=x+44*k,bx=x+64*k;
 return[f,put('@bush',x-14*k,floor-3*k,k*.8),st(el('hunt-art'),{left:x+29*k+'px',bottom:floor+4*k+'px',width:20*k+'px',height:k+'px',background:'#a07c4c',rotate:'9deg'}),put(beast,bx,floor-4*k,k),put(trap,tx0,floor-2*k,k),
  plate&&st(el('hunt-plate',st(el('hunt-plate-fill'),{width:plate+'%'}),pic(plateArt,'')),{left:x+4*k+'px',bottom:floor-24+'px',width:72+'px'})]}
const PLATE=e=>{e.querySelectorAll('.hunt-plate .sprite').forEach(i=>st(i,{width:'16px',height:'16px',position:'relative'}));return e};
function scene(w,b,o={}){const s=el('work-scene',st(el('hunt-bg'),{backgroundImage:`url("${src('@place_'+(o.bg||PLACE[b.p]))}")`})),big=size['@beast_'+b.id][0];
 const you=w>700?(o.crew?w*.14:w/2-(64+big)*1.5+20):w/2-(60+big)*(w<500?1.35:1.5)+(w<500?10:0);
 if(o.crew)s.append(...lane(2,w*.51,28,'worker2','@beast_'+b.id,'@trap',35,b.loot[0][0]).filter(Boolean),...lane(2,w*.757,28,'worker3','@beast_'+b.id,'@trap',70,b.loot[0][0]).filter(Boolean));
 s.append(...lane(3,you,14,'player','@beast_'+b.id).filter(Boolean));
 s.append(el('scene-caption hunt-caption',gem(''),tx(b.n.toUpperCase())));
 // the bait slot, as the tea cup and the compost bin: grey while off, else the bar is the catches left in the one in use
 const q=BAIT[b.id];s.append(btn([pic(q[0],'slot-btn-icon'),TICKED[b.id]&&bar(.6,'slot-btn-bar'),TICKED[b.id]&&tx(q[2],'slot-btn-count')],'slot-btn'+(TICKED[b.id]?' on':'')));return PLATE(s)}
const sceneCard=(...a)=>card('scene-card',scene(...a));
// ---- NodeCard ----
function node(b,w,o={}){const lock=!o.all&&b.lv>LV,act=o.on==b.id,bait=BAIT[b.id],tick=!o.all&&TICKED[b.id],quick=tick&&bait[2]>0; // bait: 20% less time
 const c=card(`card node-card ${act?'active':''} ${lock?'locked':''}`,
  st(el('node-art',st(el('node-scene'),{}),el('node-soil'),st(pic('@node_'+b.id,'node-sprite'),{width:size['@node_'+b.id][0]*3+'px',height:size['@node_'+b.id][1]*3+'px',marginTop:'auto'}),
   el('node-corner',tx('LV '+b.lv,'level-badge'),!lock&&btn('+ Queue','btn-ghost btn-small queue-add')),
   act&&el('row node-status',gem('node-status-gem'),tx('HUNTING','node-status-text'))),{borderBottomColor:COLOR}),
  el('node-body',el('row node-title-row',tx(b.n,'node-title'),bar(act?.45:0,'action-timer-inline action-timer','',el('action-timer-row',el('action-timer-stat',pic('Ui/icon_time','action-timer-icon icon-time'),tx(+(b.s*(quick?.8:1)).toFixed(1)+'s','action-timer-time'+(quick?' baited':''))),tx('/','action-timer-sep'),el('action-timer-stat',pic('Ui/icon_xp','action-timer-icon icon-xp'),tx(`+${b.xp} xp`,'action-timer-xp'))))),
   el('row bait-row'+(tick?' on':'')+(bait[2]?'':' none'),el('bait-check',tick&&pic('Ui/icon_success','bait-tick')),tx('BAIT','bait-kicker'),pic(bait[0],'bait-icon'),tx(bait[1],'bait-name'),tx(bait[2].toLocaleString('en-US'),'bait-count')),
   el('loot-table '+(o.open?'open':''),el('row loot-head',tx('Loot','loot-title'),pic('Ui/chevron_right','loot-caret')),el('loot-list',b.loot.map(l=>el('row loot-row',pic(l[0],'icon-small'),tx(l[1],'loot-name'),tx(l[2],'loot-info'))),b.rare&&el('row loot-row rare-row',pic(b.rare[0],'icon-small'),tx(b.rare[1],'loot-name'),tx(b.rare[2],'loot-info')))),
   bar(b.prof/99,'bar-proficiency proficiency-bar','',el('row proficiency-row',tx('Proficiency '+b.prof,'proficiency-text'),pic('Ui/icon_proficiency','proficiency-tree-btn')))),
  lock&&tx('Requires level '+b.lv,'lock-text'),el('node-fold',pic('Ui/chevron_up','node-fold-icon')));
 c.querySelector('.node-scene').style.setProperty('--tint',COLOR);if(w)c.style.width=w+'px';return c}
const foldPair=()=>el('row group-fold-btns',['chevron_down','chevron_up'].map(k=>btn([pic('Ui/'+k,'group-fold-icon'),pic('Ui/'+k,'group-fold-icon')],'btn-ghost group-fold-btn square-fold-btn')));
function group(i,w,o){const l=B.filter(b=>b.p==i),open=l.filter(b=>o.all||b.lv<=LV).length,lock=!open,icons=['Items/feather','Items/hide_hard','@horn','Items/hide_bog','Items/hide_frost'],shut=o.shut&&o.shut.includes(i);
 return el(`node-group ${shut?'':'open'} ${l.some(b=>b.id==o.on)?'active':''} ${lock?'locked':''}`,card('muted row node-group-head',pic('Ui/chevron_right','node-group-caret'),frame(icons[i],'node-group-frame'),tx(D[i][0].toUpperCase(),'node-group-title'),
  el('row node-group-count',lock?null:el('node-group-count-bar',st(el('node-group-count-fill'),{width:open/l.length*100+'%'})),lock?null:tx(`${open} / ${l.length}`,'node-group-count-nums'),tx(lock?'FROM LEVEL '+l[0].lv:'UNLOCKED','node-group-count-word')),el('node-group-rule'),foldPair()),
  el('card-grid node-group-grid',l.map(b=>node(b,w,o))))}
const app=(host,w,h,up,...k)=>{const a=el('app theme_stone '+(up?'portrait':''),st(el('content',...k),{width:w+'px',height:h+'px',flexGrow:0,flexShrink:0,overflow:'hidden'}));a.style.cssText='position:relative;font:400 15px/1.21 Inter,sans-serif;color:var(--text)';host.replaceChildren(a);return a};
const strip=()=>el('fold-all-strip',['chevron_down','chevron_up'].map((k,i)=>btn([pic('Ui/'+k,'fold-all-icon'),pic('Ui/'+k,'fold-all-icon')],'btn-ghost fold-all-btn square-fold-btn '+(i?'':'fold-all-btn-first'))));
/** The page in w x h (h 0: as tall as it needs). o: on (the beast), crew, order (group order), open (loot shown), shut (folded groups). */
function hunter(host,w,h,up,o){const b=by(o.on)||B[1],pad=up?20:48,inner=w-pad,grid=inner-(up?0:38+48),cols=Math.max(1,Math.floor((grid+.5)/222)),cw=up?0:Math.floor(grid/cols-10),order=o.order||[0,1,2,3,4];
 const a=app(host,w,h||4000,up,el('panel skill-panel',o.all?null:[header(up),sceneCard(inner-(up?8:12),b,o)],
  el('row node-area themed',st(el('node-backdrop'),{opacity:o.all?.16:.45,backgroundImage:`url("${src(BACK[b.p])}")`}),el('carousel panel-scroll',el('carousel-track',order.map(i=>group(i,cw,o)))),o.all?null:strip())));
 return a}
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
async function mount(at){await Promise.all(B.flatMap(b=>['@beast_'+b.id,'@node_'+b.id]).concat('@bush','@trap').map(load));const sh=at.attachShadow({mode:'open'}),s=document.createElement('style'),host=document.createElement('div');
 s.textContent=BASE+(window._css=window._css||css(await uss()))+'.lb{white-space:normal}.wood-plank-text,.gold-tag,.node-title,.loot-info,.skill-xp-row .lb,.node-group-title,.node-group-count .lb{white-space:nowrap}'+(await(await fetch('/mockups/hunter/hunter.css')).text());sh.append(s,host);return host}
/** Labels cut off, and boxes whose contents stick out of them or the page. */
function misfits(a){const out=[],r=e=>e.getBoundingClientRect(),c=r(a.querySelector('.content')),q=s=>[...a.querySelectorAll(s)];
 q('.lb').forEach(e=>{if(!r(e).width)return;if(e.scrollWidth>e.clientWidth+1&&!e.matches('.wood-plank-text'))out.push('cut: '+e.textContent);if(r(e).right>c.right+.5||r(e).left<c.left-.5)out.push('past the page: '+e.textContent)});
 q('.banner-card,.btn,.node-body,.bait-row').forEach(e=>{const b=r(e);for(const k of e.children){if(getComputedStyle(k).position=='absolute'||!r(k).width)continue;const p=r(k);if(p.right>b.right+.5||p.bottom>b.bottom+.5||p.left<b.left-.5||p.top<b.top-.5)out.push(e.className.split(' ').slice(0,3).join('.')+' overflows: '+k.className.slice(0,30)+' '+(k.textContent||'').slice(0,20))}});return[...new Set(out)]}
// ---- the screen round the page: top bar and skill bar, from mockups/skill-bar-side ----
const im=(p,a='')=>`<img src="${src(p)}" alt="" ${a}>`,cv=im('Ui/chevron_right','class="cv"');
const NAV=[['Activity',[['bank','Bank','214'],['shop','Shop','3 new'],['daily','Daily tasks','2'],['trading','Trading Post',''],['home','Home','']]],['Exploration',[['sailing','Sailing',54,60,'#3f8fa8'],['cartography','Cartography',51,55,'#8a9bb0'],['questing','Questing',38,30,'#d6b45a']]],
['Gathering',[['woodcutting','Woodcutting',71,63,'#79a85a'],['mining','Mining',66,30,'#b07a4f'],['fishing','Fishing',64,55,'#4f97bd'],['foraging','Foraging',62,20,'#c97aa0'],['hunter','Hunter',LV,46,COLOR],['thieving','Thieving',49,80,'#9a72c4'],['farming','Farming',58,60,'#8db84a'],['husbandry','Husbandry',52,40,'#d39a5c']]],['Combat'],['Processing'],['Collection']];
const screen=b=>`<div id="app" style="width:1600px"><div class="top"><img class="wm" src="${src('Ui/title_wordmark')}" alt=""><span class="ib">${im('Skills/gear')}</span><span class="ib">${im('Skills/herblore')}</span><span class="ib coin">${im('Items/coins')}1.84M</span>
<div class="bc act"><span class="well">${im('@head_'+b.id)}</span><div style="flex:1"><b>Hunter: ${b.n}</b><em>click to work faster</em><span class="bar"><i style="width:45%;background:${COLOR}"></i></span></div><span class="stop">Stop</span></div><span class="ib">${im('Skills/appearance')}</span><span class="ib">${im('Skills/settings')}</span><span class="srch">${im('Skills/wiki')}Search the wiki...</span></div>
<div class="body left"><div class="side"><div class="sh"><span class="bc prof"><span class="face" style="flex:none">${im('Characters/player')}</span><span><b>Rovlem</b><small>Total level 1,204</small><span class="bar"><i style="width:34%;background:var(--gold)"></i></span></span></span><span class="chev"><span style="transform:scaleX(-1)">${cv}</span></span></div><span class="que"><i></i>${im('Skills/queue')}<span>QUEUE</span><small>2h 14m · 3/5</small></span>
<div class="nav">${NAV.map(g=>`<span class="gh ${g[1]?'open':''}">${cv}${g[0].toUpperCase()}<i></i></span>${(g[1]||[]).map(e=>`<span class="it ${e[4]?'sk':''} ${e[0]=='hunter'?'on':''}"><span class="ti" style="${e[4]?'border-color:'+e[4]:''}">${im(e[0]=='hunter'?'@skill':'Skills/'+e[0])}</span><span class="n">${e[1]}${e[4]?`<span class="xb"><i style="width:${e[3]}%;background:${e[4]}"></i></span>`:''}</span>${e[4]?`<span class="lv"><small>LV</small><b>${e[2]}</b></span>`:`<small>${e[2]}</small>`}</span>`).join('')}`).join('')}</div>
<div class="bc dimc gains"><h6>GAINS ${cv}${im('Ui/lock')}</h6>${[['@fur','Fur','+212'],['@fang','Fang','+11'],['@claw','Great Claw','+1']].map(g=>`<p>${im(g[0])}${g[1]}<b>${g[2]}</b></p>`).join('')}</div></div><div class="content" style="padding:0"><div id="at"></div></div></div></div>`;
Object.assign(window,{hunter,scene,paint,mount,misfits,screen,by,card,el,tx,sceneCard,app,B})})();
