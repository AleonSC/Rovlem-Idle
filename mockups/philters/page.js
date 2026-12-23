// Arcana's page and the potion belt with philters, laid out with the game's own USS (read from Assets, turned into CSS, in a shadow root) as
// SkillPanel.cs and PotionWindow.cs build them; the kit is mockups/hunter/page.js's. What's new is in philters.css. Run by shot.js.
(()=>{
const UI='/Assets/Resources/UI/',ART='/Assets/Resources/Art/',HERE='/mockups/philters/';
async function uss(){const l=(await(await fetch(UI+'Styles/order.txt')).text()).split('\n').filter(l=>l&&l[0]!='#');return(await Promise.all(l.map(async f=>(await(await fetch(UI+'Styles/'+f+'.uss')).text()).replace(/\/\*[\s\S]*?\*\//g,'')))).join('\n')}
const css=s=>s.replace(/:root/g,':host').replace(/(^|[\s,}])Label(?=[\s,{])/g,'$1.lb').replace(/resource\("([^"]+)"\)/g,'url("/Assets/Resources/$1.png")').replace(/-unity-font-style:\s*bold/g,'font-weight:700').replace(/-unity-font-style:\s*normal/g,'font-weight:400').replace(/-unity-font-style:\s*italic/g,'font-style:italic')
 .replace(/-unity-text-align:\s*middle-(left|center|right)/g,'text-align:$1;align-content:center').replace(/-unity-text-align:\s*\w+-(left|center|right)/g,'text-align:$1').replace(/-unity-background-image-tint-color/g,'--tint').replace(/-unity-slice-(left|top|right|bottom|scale)/g,'--s-$1')
 .replace(/-unity-background-scale-mode:\s*scale-and-crop/g,'background-size:cover;background-position:center').replace(/-unity-background-scale-mode:\s*stretch-to-fill/g,'background-size:100% 100%').replace(/-unity-background-scale-mode:\s*scale-to-fit/g,'background-size:contain;background-repeat:no-repeat;background-position:center').replace(/background-repeat:\s*repeat repeat/g,'background-repeat:repeat');
const BASE='div{display:flex;flex-direction:column;box-sizing:border-box;position:relative;flex-shrink:1;min-width:0;min-height:0;border:0 solid transparent;--tint:none;--s-left:0;--s-top:0;--s-right:0;--s-bottom:0;--s-scale:1;background-repeat:no-repeat;image-rendering:pixelated;transition:none!important}.btn{justify-content:center}.btn-text{text-align:center}.icon-small{width:24px;height:24px;flex-shrink:0}.lb{display:block;line-height:1.21}';
const el=(c,...k)=>{const e=document.createElement('div');e.className=c;k.flat(9).forEach(x=>x&&e.append(x));return e},tx=(t,c='')=>{const e=el('lb '+c);e.innerHTML=t;return e},st=(e,s)=>{Object.assign(e.style,s);return e};
const src=p=>p[0]=='@'?`${HERE}art/${p.slice(1)}.png`:ART+p+'.png',pic=(p,c='')=>st(el('sprite '+c),{backgroundImage:`url("${src(p)}")`,backgroundSize:'100% 100%'});
const card=(c,...k)=>el('banner-card '+c,el('banner-card-frame'),...k),frame=(p,c)=>el('banner-frame '+c,pic(p,'banner-frame-sprite')),tag=(t,c='')=>tx(t,'gold-tag '+c),gem=c=>el('banner-gem '+c);
const btn=(k,c)=>el('btn '+c,typeof k=='string'?tx(k,'btn-text'):k),bar=(p,c,col,...k)=>{const f=el('bar-fill');f.style.width=p*100+'%';if(col)f.style.backgroundColor=col;return el('bar '+c,f,...k)};
const COLOR='#a98be8',LV=86,num=n=>n.toLocaleString('en-US');
// ---- the design: id, name, level, seconds, xp, kind, what it does, doses, potion [id, name, held], glyph [id, name, count, held], proficiency ----
const F=[['storm','Storm Philter',57,21.9,317,'combat','Leftover damage from a kill strikes the next monster',300,['lavender_focus','Lavender Focus',41],['storm','Storm Glyph',4,318],34],
['mist','Mist Philter',64,23.4,357,'combat','1 in 8 enemy attacks passes through you',300,['barkskin_tonic','Barkskin Tonic',66],['steam','Steam Glyph',4,205],21],
['mirror','Mirror Philter',70,24.7,392,'skilling','Your reflection does every 12th action free',200,['thyme_haste','Thyme Haste',58],['smoke','Smoke Glyph',5,440],27],
['midas','Midas Philter',77,26.2,433,'skilling','What you gather also pays 20% of its price in coins',200,['moonleaf_fortune','Moonleaf Fortune',3],['magma','Magma Glyph',5,96],12],
['void','Void Philter',84,27.7,474,'combat','Monsters fall at 10% HP',400,['glowcap_fury','Glowcap Fury',37],['void','Void Glyph',4,152],6],
['star','Star Philter',92,29.4,521,'skilling','Pets, wish orbs and rare drops are 25% likelier',300,['starfruit_swiftness','Starfruit Swiftness',12],['soul','Soul Glyph',4,0],1]]
.map(a=>({id:a[0],n:a[1],lv:a[2],s:a[3],xp:a[4],kind:a[5],does:a[6],doses:a[7],base:a[8],glyph:a[9],prof:a[10]})),by=id=>F.find(f=>f.id==id),unit=f=>f.kind=='combat'?'attacks':'actions';
// ---- SkillPanel.BuildHeader ----
const iconBtn=(p,c='header-icon')=>btn([pic(p,c)],'btn-ghost header-icon-btn');
const header=()=>el('panel-header skill-header',el('row skill-header-main min-body',
 st(el('framed-portrait skill-badge',pic('Skills/arcana','framed-portrait-sprite'),el('framed-portrait-tag-row',tag('LV '+LV,'framed-portrait-tag')),el('framed-portrait-tag-row skill-badge-name-row',tag('ARCANA','skill-badge-name'))),{borderColor:COLOR}),
 el('header-col',el('row skill-xp-row',pic('Ui/icon_xp','skill-xp-icon'),tx('3,771,000 / 3,972,294','skill-xp-nums'),tx('XP','skill-xp-word'),tx('·','skill-xp-sep'),tx('201,294','skill-xp-to'),tx('to LV 87','skill-xp-next'),tx('Next level in 3h 16m','skill-xp-eta')),
  el('row skill-bars-row',el('skill-bars',bar(.46,'bar-xp',COLOR),bar(.31,'bar-skill-prof')),el('skill-header-icons',iconBtn('Ui/icon_about'),iconBtn('Items/arcane_lectern','header-icon header-rank-icon'),iconBtn('Ui/icon_proficiency','header-icon header-prof-icon'))),
  el('row skill-prof-row',pic('Ui/icon_proficiency','skill-prof-icon'),tx('Arcana proficiency 31%','skill-prof-text')))),
 btn([pic('Ui/chevron_up','header-fold-icon')],'btn-ghost square-fold-btn header-fold-btn'));
// ---- the work scene: the alchemy laboratory, a potion over the plinth and its glyphs round it ----
function scene(w,f){const k=3,x=Math.round((w-104*k)/2),at=(p,l,W,H)=>st(pic(p,'lab-art'),{left:x+l*k+'px',bottom:(144-(144-18))+'px',width:W*k+'px',height:H*k+'px'});
 return el('work-scene',st(el('lab'),{backgroundImage:`url("${src('@place')}")`}),at('@job_'+f.id,-2,104,48),at(`@job_${f.id}_you`,0,48,48),w>700&&el('scene-caption lab-caption',gem(''),tx(f.n.toUpperCase())))}
const sceneCard=(...a)=>card('scene-card',scene(...a));
// ---- NodeCard ----
function node(f,w,o={}){const lock=!o.all&&f.lv>LV,act=o.on==f.id,need=(p,n,t,have)=>el('row node-need',pic('Items/'+p,'icon-small'),tx(n+' ×','node-need-count'),tx(t,'node-need-name wiki-link'),tx(`(${num(have)})`,'node-need-have'+(have<n?' short':'')));
 const c=card(`card node-card ${act?'active':''} ${lock?'locked':''}`,
  st(el('node-art',el('node-scene'),el('node-soil'),st(pic('@'+f.id,'node-sprite'),{width:'96px',height:'96px'}),el('node-corner',tx('LV '+f.lv,'level-badge'),!lock&&btn('+ Queue','btn-ghost btn-small queue-add')),
   act&&el('row node-status',gem('node-status-gem'),tx('CASTING','node-status-text'))),{borderBottomColor:COLOR}),
  el('node-body',el('row node-title-row',tx(f.n,'node-title'),bar(act?.4:0,'action-timer-inline action-timer','',el('action-timer-row',el('action-timer-stat',pic('Ui/icon_time','action-timer-icon icon-time'),tx(f.s+'s','action-timer-time')),tx('/','action-timer-sep'),el('action-timer-stat',pic('Ui/icon_xp','action-timer-icon icon-xp'),tx(`+${f.xp} xp`,'action-timer-xp'))))),
   tx(`${f.does}, for ${f.doses} ${unit(f)}`,'node-potion potion-'+f.kind),
   el('node-needs '+(o.open?'open':''),el('row loot-head node-needs-head',tx('Needs','loot-title'),pic('Ui/chevron_right','loot-caret')),el('node-needs-list',need(f.base[0],1,f.base[1],f.base[2]),need('glyph_'+f.glyph[0],f.glyph[2],f.glyph[1],o.all?Math.max(f.glyph[3],88):f.glyph[3]))),
   el('loot-table',el('row loot-head',tx('Loot','loot-title'),pic('Ui/chevron_right','loot-caret'))),
   bar(f.prof/99,'bar-proficiency proficiency-bar','',el('row proficiency-row',tx('Proficiency '+f.prof,'proficiency-text'),pic('Ui/icon_proficiency','proficiency-tree-btn')))),
  lock&&tx('Requires level '+f.lv,'lock-text'),el('node-fold',pic('Ui/chevron_up','node-fold-icon')));
 c.querySelector('.node-scene').style.setProperty('--tint',COLOR);if(w)c.style.width=w+'px';return c}
const foldPair=()=>el('row group-fold-btns',['chevron_down','chevron_up'].map(k=>btn([pic('Ui/'+k,'group-fold-icon'),pic('Ui/'+k,'group-fold-icon')],'btn-ghost group-fold-btn square-fold-btn')));
const group=(name,icon,open,all,cards,on)=>el(`node-group ${cards?'open':''} ${on?'active':''}`,card('muted row node-group-head',pic('Ui/chevron_right','node-group-caret'),icon?frame(icon,'node-group-frame'):null,tx(name.toUpperCase(),'node-group-title'),
  el('row node-group-count',el('node-group-count-bar',st(el('node-group-count-fill'),{width:open/all*100+'%'})),tx(`${open} / ${all}`,'node-group-count-nums'),tx('UNLOCKED','node-group-count-word')),el('node-group-rule'),foldPair()),cards&&el('card-grid node-group-grid',cards));
const app=(host,w,h,up,...k)=>{const a=el('app theme_stone '+(up?'portrait':''),st(el('content',...k),{width:w+'px',height:h+'px',flexGrow:0,flexShrink:0,overflow:'hidden'}));a.style.cssText='position:relative;font:400 15px/1.21 Inter,sans-serif;color:var(--text)';host.replaceChildren(a);return a};
const strip=()=>el('fold-all-strip',['chevron_down','chevron_up'].map((k,i)=>btn([pic('Ui/'+k,'fold-all-icon'),pic('Ui/'+k,'fold-all-icon')],'btn-ghost fold-all-btn square-fold-btn '+(i?'':'fold-all-btn-first'))));
/** The page in w x h (h 0: as tall as it needs). o: on (the philter), open (Needs shown), all (every card open, no header or scene). */
function arcana(host,w,h,up,o){const f=by(o.on),inner=w-(up?20:48);
 const back=st(el('node-backdrop'),{opacity:.45,backgroundImage:`url("${src(up?'@living_arcana_tall':'@living_arcana')}")`,backgroundSize:'cover',backgroundPosition:'center bottom'});
 const a=app(host,w,h||4000,up,el('panel skill-panel',o.all?null:[header(),sceneCard(inner-(up?8:12),f)],
  el('row node-area themed',back,el('carousel panel-scroll',el('carousel-track',o.all?null:[group('Wells',null,5,5),group('Alchemy','Items/ore_tin',6,6)],group('Philters','@storm',o.all?6:5,6,F.map(f=>node(f,0,o)),!!f))),o.all?null:strip())));
 if(!up){const g=a.querySelector('.node-group-grid'),q=g.clientWidth-48,cols=Math.max(1,Math.floor((q+.5)/222)),cw=Math.floor(q/cols-10);g.querySelectorAll('.node-card').forEach(c=>c.style.width=cw+'px')} // SkillPanel.FillGrid
 if(o.scroll)a.querySelector('.carousel-track').style.top=-o.scroll+'px';
 return a}
// ---- PotionWindow and its Choose popup (Banner.Head) ----
const headRule=r=>el('banner-head-rule '+(r?'right':''),r?[el('banner-head-rule-diamond'),el('banner-head-rule-line')]:[el('banner-head-rule-line'),el('banner-head-rule-diamond')]);
const head=(icon,t,c='')=>el('banner-head window-plank-head '+c,el('banner-head-row',el('banner-head-side left',icon?frame(icon,'banner-head-frame'):null,el('banner-head-slot left',icon?null:el('popup-head-spacer')),headRule()),el('wood-plank banner-head-plank',tx(t.toUpperCase(),'wood-plank-text')),
  el('banner-head-side right',headRule(1),el('banner-head-slot right',btn([pic('Ui/icon_close','btn-icon-img')],'btn-icon btn-close window-close')))),el('banner-head-col'));
const slot=(f,left)=>card('loadout-row potion-slot',el('banner-well loadout-well',pic('@'+f.id,'item-icon icon-large banner-well-sprite')),
 el('loadout-col',el('row loadout-name-row',tx(f.n,'loadout-name'),tag(f.kind.toUpperCase(),'dim loadout-tag '+(f.kind=='combat'?'tone-danger':'tone-good'))),tx(`${f.does}  ·  ${left} / ${f.doses} ${unit(f)} left`,'dim small loadout-line'),bar(left/f.doses,'potion-doses potion-doses-'+f.kind)),
 el('potion-side',el('seg banner-seg potion-auto',tx('Auto','seg-btn selected'),tx('Off','seg-btn')),el('row potion-btns',el('ribbon small potion-ribbon',el('ribbon-roll left'),el('ribbon-roll right'),btn('CHANGE','btn-primary')),el('potion-clear',pic('Ui/icon_trash','potion-clear-icon')))));
const belt=()=>card('card window loadout-window potion-window',head('Skills/herblore','Potion belt'),el('window-body',el('banner-rule potion-rule',el('banner-rule-line'),el('banner-rule-diamond'),el('banner-rule-line')),el('loadout-list',slot(by('void'),268),slot(by('mirror'),131))));
const tile=(p,n,on)=>el('food-tile '+(on?'selected':''),pic(p,'item-icon icon-large'),tx('×'+n,'food-tile-count')),kick=(t,c='')=>el('kicker potion-pick-kicker '+c,el('kicker-line'),tx(t,'kicker-text'),el('kicker-line right'));
const POT=[['ashen_draught',60],['sage_focus',22],['thyme_haste',58],['moonleaf_fortune',3],['sunfruit_vigor',14],['starfruit_swiftness',12]],PH=[['mirror',9],['midas',4],['star',2]];
const picker=()=>card('card modal popup food-popup',head(null,'Choose skilling potion','popup-head'),el('modal-scroll',el('food-popup-body',tx('Pick a skilling potion to drink, or Empty.','food-picker-title'),kick('POTIONS'),el('food-tiles',el('food-tile none',el('food-tile-none',el('food-tile-slash'))),POT.map(p=>tile('Items/'+p[0],p[1]))),kick('PHILTERS','second'),el('food-tiles',PH.map(p=>tile('@'+p[0],p[1],p[0]=='mirror'))))));
const hint=()=>card('card item-tooltip dim hint',tx(`Midas Philter: ${by('midas').does.toLowerCase()}, for 200 actions, 4 in bank`,'tooltip-hint'));
function belts(host){const a=app(host,1040,0,false),c=a.querySelector('.content');c.style.cssText+=';height:auto;padding:0 0 26px;background:none;overflow:visible;flex-direction:row;align-items:flex-start';
 const b=st(belt(),{margin:'0'}),p=st(picker(),{margin:'0 0 0 60px'}),h=st(hint(),{position:'absolute'});c.append(b,p,h);
 requestAnimationFrame(()=>{const t=[...p.querySelectorAll('.food-tile')].find(e=>e.querySelector('.item-icon')&&e.querySelector('.item-icon').style.backgroundImage.includes('midas')),r=t.getBoundingClientRect(),q=c.getBoundingClientRect();t.style.borderColor='var(--gold-dark)';st(h,{left:r.left-q.left-70+'px',top:r.bottom-q.top+8+'px'})});return a}
/** Tinted and sliced backgrounds drawn once per element, as Unity draws them (slayer/built.js). */
const cache={};
async function paint(root){const ld=u=>cache[u]=cache[u]||new Promise(r=>{const i=new Image();i.onload=()=>r(i);i.onerror=()=>{console.log('missing '+u);r(null)};i.src=u}),probe=document.createElement('div');probe.style.display='none';root.append(probe);
 for(const e of root.querySelectorAll('div')){const c=getComputedStyle(e),u=/url\("([^"]+)"\)/.exec(c.backgroundImage),t=c.getPropertyValue('--tint').trim(),v=n=>parseFloat(c.getPropertyValue('--s-'+n))||0,sl=v('left')+v('top');if(!u||!(t&&t!='none'||sl))continue;
  const i=await ld(u[1]),cv=document.createElement('canvas'),w=e.clientWidth,h=e.clientHeight,k=v('scale')||1;if(!i||!w||!h)continue;cv.width=sl?w:i.width;cv.height=sl?h:i.height;const x=cv.getContext('2d');x.imageSmoothingEnabled=false;
  if(!sl)x.drawImage(i,0,0);else{const[l,T,r,b]=[v('left'),v('top'),v('right'),v('bottom')],X=[[0,l,0,l*k],[l,i.width-l-r,l*k,w-(l+r)*k],[i.width-r,r,w-r*k,r*k]],Y=[[0,T,0,T*k],[T,i.height-T-b,T*k,h-(T+b)*k],[i.height-b,b,h-b*k,b*k]];
   for(const a of X)for(const q of Y)if(a[1]&&q[1])for(let p=0;p<a[3];p+=a[1]*k){const cw=Math.min(a[1],(a[3]-p)/k);x.drawImage(i,a[0],q[0],cw,q[1],a[2]+p,q[2],cw*k,q[3])}}
  const mask=document.createElement('canvas');mask.width=cv.width;mask.height=cv.height;mask.getContext('2d').drawImage(cv,0,0);
  if(t&&t!='none'){probe.style.color=t;x.globalCompositeOperation='multiply';x.fillStyle=getComputedStyle(probe).color;x.fillRect(0,0,cv.width,cv.height);x.globalCompositeOperation='destination-in';x.drawImage(mask,0,0)}
  e.style.backgroundImage=`url(${cv.toDataURL()})`;if(sl)e.style.backgroundSize='100% 100%'}probe.remove()}
async function mount(at){const sh=at.attachShadow({mode:'open'}),s=document.createElement('style'),host=document.createElement('div');
 s.textContent=BASE+(window._css=window._css||css(await uss()))+'.lb{white-space:normal}.wood-plank-text,.gold-tag,.node-title,.loot-info,.skill-xp-row .lb,.node-group-title,.node-group-count .lb,.btn-text{white-space:nowrap}'+(await(await fetch(HERE+'philters.css')).text());sh.append(s,host);return host}
/** Labels cut off, and boxes whose contents stick out of them or the page. */
function misfits(a){const out=[],r=e=>e.getBoundingClientRect(),c=r(a.querySelector('.content')),q=s=>[...a.querySelectorAll(s)];
 q('.lb').forEach(e=>{if(!r(e).width)return;if(e.scrollWidth>e.clientWidth+1&&!e.matches('.wood-plank-text'))out.push('cut: '+e.textContent);if(r(e).right>c.right+.5||r(e).left<c.left-.5)out.push('past the page: '+e.textContent)});
 q('.banner-card,.btn,.node-body').forEach(e=>{const b=r(e);for(const k of e.children){if(getComputedStyle(k).position=='absolute'||!r(k).width)continue;const p=r(k);if(p.right>b.right+.5||p.bottom>b.bottom+.5||p.left<b.left-.5||p.top<b.top-.5)out.push(e.className.split(' ').slice(0,3).join('.')+' overflows: '+k.className.slice(0,30)+' '+(k.textContent||'').slice(0,20))}});return[...new Set(out)]}
// ---- the screen round the page: top bar and skill bar, from mockups/skill-bar-side ----
const im=(p,a='')=>`<img src="${src(p)}" alt="" ${a}>`,cv=im('Ui/chevron_right','class="cv"');
const NAV=[['Activity',[['bank','Bank','231'],['shop','Shop','3 new'],['daily','Daily tasks','2']]],['Exploration'],['Gathering'],['Combat'],
['Processing',[['smithing','Smithing',74,60],['cooking','Cooking',71,55],['crafting','Crafting',77,30],['fletching','Fletching',69,63],['inscription','Inscription',90,30],['herblore','Herblore',88,55],['devotion','Devotion',62,20],['construction','Construction',58,40],['arcana','Arcana',LV,46]]],['Collection']];
const screen=f=>`<div id="app" style="width:1600px"><div class="top"><img class="wm" src="${src('Ui/title_wordmark')}" alt=""><span class="ib">${im('Skills/gear')}</span><span class="ib">${im('Skills/herblore')}</span><span class="ib coin">${im('Items/coins')}6.21M</span>
<div class="bc act"><span class="well">${im('@'+f.id)}</span><div style="flex:1"><b>Arcana: ${f.n}</b><em>click to work faster</em><span class="bar"><i style="width:40%;background:${COLOR}"></i></span></div><span class="stop">Stop</span></div><span class="ib">${im('Skills/appearance')}</span><span class="ib">${im('Skills/settings')}</span><span class="srch">${im('Skills/wiki')}Search the wiki...</span></div>
<div class="body left"><div class="side"><div class="sh"><span class="bc prof"><span class="face" style="flex:none">${im('Characters/player')}</span><span><b>Rovlem</b><small>Total level 1,612</small><span class="bar"><i style="width:34%;background:var(--gold)"></i></span></span></span><span class="chev"><span style="transform:scaleX(-1)">${cv}</span></span></div><span class="que"><i></i>${im('Skills/queue')}<span>QUEUE</span><small>5h 40m · 2/5</small></span>
<div class="nav">${NAV.map(g=>`<span class="gh ${g[1]?'open':''}">${cv}${g[0].toUpperCase()}<i></i></span>${(g[1]||[]).map(e=>`<span class="it ${e[3]?'sk':''} ${e[0]=='arcana'?'on':''}"><span class="ti" style="${e[3]?'border-color:'+COLOR:''}">${im('Skills/'+e[0])}</span><span class="n">${e[1]}${e[3]?`<span class="xb"><i style="width:${e[3]}%;background:${COLOR}"></i></span>`:''}</span>${e[3]?`<span class="lv"><small>LV</small><b>${e[2]}</b></span>`:`<small>${e[2]}</small>`}</span>`).join('')}`).join('')}</div>
<div class="bc dimc gains"><h6>GAINS ${cv}${im('Ui/lock')}</h6>${[['@void','Void Philter','+18'],['@midas','Midas Philter','+4']].map(g=>`<p>${im(g[0])}${g[1]}<b>${g[2]}</b></p>`).join('')}</div></div><div class="content" style="padding:0"><div id="at"></div></div></div></div>`;
Object.assign(window,{arcana,belts,scene,paint,mount,misfits,screen,by})})();
