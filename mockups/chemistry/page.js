// The Chemistry page, laid out with the game's own USS (read from Assets, turned into CSS, in a shadow root), as SkillPanel.cs builds a skill page,
// and what it adds to the Combat page (slayer/built.js) and the potion belt (PotionWindow.cs). What's new is in chemistry.css. Run by shot.js.
(()=>{
const UI='/Assets/Resources/UI/',ART='/Assets/Resources/Art/';
async function uss(){const l=(await(await fetch(UI+'Styles/order.txt')).text()).split('\n').filter(l=>l&&l[0]!='#');return(await Promise.all(l.map(async f=>(await(await fetch(UI+'Styles/'+f+'.uss')).text()).replace(/\/\*[\s\S]*?\*\//g,'')))).join('\n')}
const css=s=>s.replace(/:root/g,':host').replace(/(^|[\s,}])Label(?=[\s,{])/g,'$1.lb').replace(/resource\("([^"]+)"\)/g,'url("/Assets/Resources/$1.png")').replace(/-unity-font-style:\s*bold/g,'font-weight:700').replace(/-unity-font-style:\s*normal/g,'font-weight:400').replace(/-unity-font-style:\s*italic/g,'font-style:italic')
 .replace(/-unity-text-align:\s*middle-(left|center|right)/g,'text-align:$1;align-content:center').replace(/-unity-text-align:\s*\w+-(left|center|right)/g,'text-align:$1').replace(/-unity-background-image-tint-color/g,'--tint').replace(/-unity-slice-(left|top|right|bottom|scale)/g,'--s-$1')
 .replace(/-unity-background-scale-mode:\s*scale-and-crop/g,'background-size:cover;background-position:center').replace(/-unity-background-scale-mode:\s*stretch-to-fill/g,'background-size:100% 100%').replace(/-unity-background-scale-mode:\s*scale-to-fit/g,'background-size:contain;background-repeat:no-repeat;background-position:center').replace(/background-repeat:\s*repeat repeat/g,'background-repeat:repeat');
const BASE='div{display:flex;flex-direction:column;box-sizing:border-box;position:relative;flex-shrink:1;min-width:0;min-height:0;border:0 solid transparent;--tint:none;--s-left:0;--s-top:0;--s-right:0;--s-bottom:0;--s-scale:1;background-repeat:no-repeat;image-rendering:pixelated;transition:none!important}.btn{justify-content:center}.btn-text{text-align:center}.icon-small{width:24px;height:24px;flex-shrink:0}.lb{display:block;line-height:1.21}';
const el=(c,...k)=>{const e=document.createElement('div');e.className=c;k.flat(9).forEach(x=>x&&e.append(x));return e},tx=(t,c='')=>{const e=el('lb '+c);e.innerHTML=t;return e},st=(e,s)=>{Object.assign(e.style,s);return e};
const src=p=>p[0]=='@'?`/mockups/chemistry/art/${p.slice(1)}.png`:ART+p+'.png',pic=(p,c='')=>st(el('sprite '+c),{backgroundImage:`url("${src(p)}")`});
const card=(c,...k)=>el('banner-card '+c,el('banner-card-frame'),...k),frame=(p,c)=>el('banner-frame '+c,pic(p,'banner-frame-sprite')),tag=(t,c='')=>tx(t,'gold-tag '+c),gem=c=>el('banner-gem '+c);
const btn=(k,c)=>el('btn '+c,typeof k=='string'?tx(k,'btn-text'):k),bar=(p,c,col,...k)=>{const f=el('bar-fill');f.style.width=p*100+'%';if(col)f.style.backgroundColor=col;return el('bar '+c,f,...k)};
const plank=(t,c)=>el('wood-plank small '+c,tx(t,'wood-plank-text'));
const COLOR='#48bfd0',LV=72;
// ---- made-up save: Chemistry 72, on Shrapnel Bombs ----
const G=[['Bombs','@fire_pot'],['Weapon Oils','@venom_oil'],['Reagents','@blue_vitriol']];
const I={potash:['@potash','Potash',86],vitriol:['@blue_vitriol','Blue Vitriol',41],saltpetre:['@saltpetre','Saltpetre',212],powder:['@black_powder','Black Powder',148],quick:['@quicksilver','Quicksilver',19],pot:['@clay_pot','Clay Pot',640],
 vial:['Items/vial','Empty Vial',55],ash:['Items/ash','Ash',1310],ore_copper:['Items/ore_copper','Copper Ore',902],compost:['Items/compost','Compost',77],coal:['Items/coal','Coal',1184],ore_silver:['Items/ore_silver','Silver Ore',260],weeds:['Items/weeds','Weeds',1240],sand:['Items/sand','Sand',388],
 fang:['Items/fang','Fang',34],amethyst:['Items/amethyst','Amethyst',21],mushroom:['Items/mushroom','Mushroom',17],diamond:['Items/diamond','Diamond',2],burnt:['Items/burnt_food','Burnt Food',93],bark:['Items/bark_basic','Basic Bark',455],nails:['Items/nails_iron','Iron Nails',720],mint:['Items/mint','Mint',58],sky:['Items/ore_skyshard','Skyshard Ore',64]};
// id, name, group, level, seconds, xp, makes, what it does, needs [item, how many], proficiency
const B=[['smoke_pot','Smoke Pot',0,12,12.3,79,5,'The monster misses its next attack',[['pot',5],['burnt',3],['potash',1]],41],
['fire_pot','Fire Pot',0,32,16.6,180,5,'Burns for 40% of your max hit',[['pot',5],['coal',3],['bark',3]],33],
['shrapnel_bomb','Shrapnel Bomb',0,44,19.1,244,5,'Hits for 50% of your max hit',[['pot',5],['powder',3],['nails',10]],22],
['frost_bomb','Frost Bomb',0,58,22.1,322,5,'30% of your max hit, and 40% slower attacks for 10s',[['pot',5],['saltpetre',4],['mint',2]],11],
['thunder_flask','Thunder Flask',0,70,24.7,391,5,'60% of your max hit and a stun',[['vial',5],['powder',3],['quick',2]],3],
['starfall_bomb','Starfall Bomb',0,94,29.8,532,5,'Hits for 80% of your max hit',[['pot',5],['powder',5],['sky',3]],1],
['stinging_oil','Stinging Oil',1,5,10.9,47,1,'Hits poison for 3% more damage',[['vial',1],['weeds',3],['potash',1]],28],
['etching_oil','Etching Oil',1,18,13.6,108,1,'Monsters hit 4% softer',[['vial',1],['vitriol',1],['sand',2]],19],
['bane_oil','Bane Oil',1,26,15.3,148,1,'+4% accuracy and max hit on monsters not weak to your style',[['vial',1],['vitriol',1],['ore_silver',2]],15],
['venom_oil','Venom Oil',1,40,18.3,223,1,'Hits poison for 5% more damage',[['vial',1],['fang',1],['potash',2]],17],
['strong_bane_oil','Strong Bane Oil',1,54,21.3,300,1,'+7% accuracy and max hit on monsters not weak to your style',[['vial',1],['quick',1],['amethyst',1]],6],
['corroding_oil','Corroding Oil',1,62,23,346,1,'Monsters hit 7% softer',[['vial',1],['quick',1],['vitriol',2]],4],
['deathcap_oil','Deathcap Oil',1,76,25.9,425,1,'Hits poison for 8% more damage',[['vial',1],['fang',1],['mushroom',2],['quick',1]],1],
['true_bane_oil','True Bane Oil',1,90,28.9,508,1,'+10% accuracy and max hit on monsters not weak to your style',[['vial',1],['quick',2],['diamond',1]],1],
['potash','Potash',2,1,6,15,1,'',[['ash',2]],37],['blue_vitriol','Blue Vitriol',2,8,7,30,1,'',[['ore_copper',2]],30],['saltpetre','Saltpetre',2,28,8.5,68,2,'',[['compost',1],['potash',1]],20],
['black_powder','Black Powder',2,36,9.5,88,3,'',[['saltpetre',1],['coal',2]],24],['quicksilver','Quicksilver',2,46,10.5,110,1,'',[['ore_silver',2],['vitriol',1]],12]]
.map(a=>({id:a[0],n:a[1],g:a[2],lv:a[3],s:a[4],xp:a[5],make:a[6],does:a[7],needs:a[8],prof:a[9]})),by=id=>B.find(b=>b.id==id);
// ---- SkillPanel.BuildHeader ----
const iconBtn=(p,c='header-icon')=>btn([pic(p,c)],'btn-ghost header-icon-btn');
const header=up=>el('panel-header skill-header',el('row skill-header-main min-body',
 st(el('framed-portrait skill-badge',pic('@skill','framed-portrait-sprite'),el('framed-portrait-tag-row',tag('LV '+LV,'framed-portrait-tag')),el('framed-portrait-tag-row skill-badge-name-row',tag('CHEMISTRY','skill-badge-name'))),{borderColor:COLOR}),
 el('header-col',el('row skill-xp-row',pic('Ui/icon_xp','skill-xp-icon'),tx('941,600 / 992,895','skill-xp-nums'),tx('XP','skill-xp-word'),tx('·','skill-xp-sep'),tx('51,295','skill-xp-to'),tx('to LV 73','skill-xp-next'),tx('Next level in 1h 7m','skill-xp-eta')),
  el('row skill-bars-row',el('skill-bars',bar(.45,'bar-xp',COLOR),bar(.15,'bar-skill-prof')),el('skill-header-icons',iconBtn('Ui/icon_about'),iconBtn('@still','header-icon header-rank-icon'),iconBtn('Ui/icon_proficiency','header-icon header-prof-icon'))),
  el('row skill-prof-row',pic('Ui/icon_proficiency','skill-prof-icon'),tx('Chemistry proficiency 15%','skill-prof-text')))),
 btn([pic('Ui/chevron_up','header-fold-icon')],'btn-ghost square-fold-btn header-fold-btn'));
// ---- the work scene: you at the bench, tipping a flask; what's done stands at its end ----
const size={},load=p=>size[p]?Promise.resolve():new Promise(r=>{const i=new Image();i.onload=()=>{size[p]=[i.width,i.height];r()};i.onerror=()=>{console.log('missing '+p);size[p]=[1,1];r()};i.src=src(p)});
const put=(p,x,b,k)=>{const[w,h]=size[p];return st(pic(p,'lab-art'),{left:x+'px',bottom:b+'px',width:w*k+'px',height:h*k+'px'})};
/** One bench: k the scale, x the lane's left, who the sheet, b what's made, n how many of the five stand there. */
function lane(k,x,floor,who,b,n,plate){const f=st(el('lab-art'),{left:x+'px',bottom:floor-3*k+'px',width:64*k+'px',height:64*k+'px',backgroundImage:`url("${src('Anim/'+who+'_brew_strip')}")`,backgroundSize:`${26*64*k}px ${64*k}px`,backgroundPosition:`-${3*64*k}px 0`});
 return[f,put('@bench',x+40*k,floor-2*k,k),...[...Array(n)].map((_,i)=>put('@small_'+b.id,x+(83+i*10)*k,floor+9*k,k)),put('@pour',x+34*k,floor+15*k,k),
  plate&&st(el('lab-plate',st(el('lab-plate-fill'),{width:plate+'%'}),st(pic('@'+b.id),{width:'16px',height:'16px',position:'relative'})),{left:x+4*k+'px',bottom:floor-24+'px'})]}
function scene(w,b,o={}){const you=w>700?(o.crew?w*.1:w/2-180):w/2-(w<500?172:180),s=el('work-scene',st(el('lab-bg'),{backgroundImage:`url("${src('@place_lab')}")`}));
 if(o.crew)s.append(...lane(2,w*.51,28,'worker2',b,2,35),...lane(2,w*.757,28,'worker3',b,1,70));
 s.append(...lane(3,you,14,'player',b,3).filter(Boolean),el('scene-caption lab-caption',gem(''),tx(b.n.toUpperCase())));return s}
const sceneCard=(...a)=>card('scene-card',scene(...a));
// ---- NodeCard: a recipe, with what it does in a fight under the time (as a potion's card) ----
const note=b=>b.g==0?b.does:b.g==1?b.does+' · 300 attacks':'';
function node(b,w,o={}){const lock=!o.all&&b.lv>LV,act=o.on==b.id;
 const c=card(`card node-card ${act?'active':''} ${lock?'locked':''}`,
  st(el('node-art',el('node-scene'),el('node-soil'),st(pic('@'+b.id,'node-sprite'),{width:'96px',height:'96px',marginTop:'auto'}),
   el('node-corner',tx('LV '+b.lv,'level-badge'),!lock&&btn('+ Queue','btn-ghost btn-small queue-add')),b.make>1&&tx('×'+b.make,'lab-makes'),
   act&&el('row node-status',gem('node-status-gem'),tx('MIXING','node-status-text'))),{borderBottomColor:COLOR}),
  el('node-body',el('row node-title-row',tx(b.n,'node-title'),bar(act?.45:0,'action-timer-inline action-timer','',el('action-timer-row',el('action-timer-stat',pic('Ui/icon_time','action-timer-icon icon-time'),tx(b.s+'s','action-timer-time')),tx('/','action-timer-sep'),el('action-timer-stat',pic('Ui/icon_xp','action-timer-icon icon-xp'),tx(`+${b.xp} xp`,'action-timer-xp'))))),
   b.does&&tx(note(b),'node-potion '+(b.g==0?'lab-bomb':'lab-oil')),
   el('node-needs open',el('row loot-head node-needs-head',tx('Needs','loot-title'),pic('Ui/chevron_right','loot-caret')),el('node-needs-list',b.needs.map(([i,n])=>el('row node-need',pic(I[i][0],'icon-small'),tx(n+' ×','node-need-count'),tx(I[i][1],'node-need-name'),tx('('+I[i][2].toLocaleString('en-US')+')','node-need-have '+(I[i][2]<n?'short':'')))))),
   bar(b.prof/99,'bar-proficiency proficiency-bar','',el('row proficiency-row',tx('Proficiency '+b.prof,'proficiency-text'),pic('Ui/icon_proficiency','proficiency-tree-btn')))),
  lock&&tx('Requires level '+b.lv,'lock-text'),el('node-fold',pic('Ui/chevron_up','node-fold-icon')));
 c.querySelector('.node-scene').style.setProperty('--tint',COLOR);if(w)c.style.width=w+'px';return c}
const foldPair=()=>el('row group-fold-btns',['chevron_down','chevron_up'].map(k=>btn([pic('Ui/'+k,'group-fold-icon'),pic('Ui/'+k,'group-fold-icon')],'btn-ghost group-fold-btn square-fold-btn')));
function group(i,w,o){const l=B.filter(b=>b.g==i),open=l.filter(b=>o.all||b.lv<=LV).length,lock=!open,shut=o.shut&&o.shut.includes(i);
 return el(`node-group ${shut?'':'open'} ${l.some(b=>b.id==o.on)?'active':''} ${lock?'locked':''}`,card('muted row node-group-head',pic('Ui/chevron_right','node-group-caret'),frame(G[i][1],'node-group-frame'),tx(G[i][0].toUpperCase(),'node-group-title'),
  el('row node-group-count',lock?null:el('node-group-count-bar',st(el('node-group-count-fill'),{width:open/l.length*100+'%'})),lock?null:tx(`${open} / ${l.length}`,'node-group-count-nums'),tx(lock?'FROM LEVEL '+l[0].lv:'UNLOCKED','node-group-count-word')),el('node-group-rule'),foldPair()),
  el('card-grid node-group-grid',l.map(b=>node(b,w,o))))}
const app=(host,w,h,up,...k)=>{const a=el('app theme_stone '+(up?'portrait':''),st(el('content',...k),{width:w+'px',height:h+'px',flexGrow:0,flexShrink:0,overflow:'hidden'}));a.style.cssText='position:relative;font:400 15px/1.21 Inter,sans-serif;color:var(--text)';host.replaceChildren(a);return a};
const strip=()=>el('fold-all-strip',['chevron_down','chevron_up'].map((k,i)=>btn([pic('Ui/'+k,'fold-all-icon'),pic('Ui/'+k,'fold-all-icon')],'btn-ghost fold-all-btn square-fold-btn '+(i?'':'fold-all-btn-first'))));
/** The page in w x h (h 0: as tall as it needs). o: on (the recipe), crew, all (every recipe, nothing locked). */
function chemistry(host,w,h,up,o){const b=by(o.on)||B[2],pad=up?20:48,inner=w-pad,grid=inner-(up?0:38+48),cols=Math.max(1,Math.floor((grid+.5)/222)),cw=up?0:Math.floor(grid/cols-10);
 return app(host,w,h||4000,up,el('panel skill-panel',o.all?null:[header(up),sceneCard(inner-(up?8:12),b,o)],
  el('row node-area themed',st(el('node-backdrop'),{opacity:o.all?.2:.5,backgroundImage:`url("${src('@back_lab'+(up?'_tall':''))}")`}),el('carousel panel-scroll',el('carousel-track',[0,1,2].map(i=>group(i,cw,o)))),o.all?null:strip())))}
// ---- the belt (PotionWindow.cs): the two potions it has, and above them the oil and the bomb ----
const ribbon=t=>el('ribbon small potion-ribbon',el('ribbon-roll left'),el('ribbon-roll right'),btn(t,'btn-primary')),seg=on=>el('banner-seg seg potion-auto',btn('Auto','seg-btn '+(on?'selected':'')),btn('Off','seg-btn '+(on?'':'selected')));
const slot=(art,n,kind,tone,line,p,c)=>card('loadout-row potion-slot row',el('banner-well loadout-well',pic(art,'banner-well-sprite')),el('loadout-col',el('row loadout-name-row',tx(n,'loadout-name'),tag(kind,'dim loadout-tag '+tone)),tx(line,'dim small loadout-line'),bar(p,'potion-doses',c)),el('potion-side',seg(1),el('row potion-btns',ribbon('CHANGE'),el('potion-clear',pic('Ui/icon_trash','potion-clear-icon')))));
function belt(host){const a=app(host,600,440,false),c=a.querySelector('.content');c.style.cssText+=';height:auto;padding:20px;background:none';
 c.append(card('card window loadout-window potion-window',el('banner-head window-plank-head',el('banner-head-row',el('banner-head-side left',frame('Skills/herblore','banner-head-frame'),el('banner-head-rule',el('banner-head-rule-line'),el('banner-head-rule-diamond'))),el('wood-plank banner-head-plank',gem('banner-head-plank-diamond'),tx('BELT','wood-plank-text'),gem('banner-head-plank-diamond')),el('banner-head-side right',el('banner-head-rule right',el('banner-head-rule-diamond'),el('banner-head-rule-line')),el('banner-head-slot right',btn([pic('Ui/icon_close','btn-icon-img')],'btn-ghost window-close'))))),
  el('window-body',el('banner-rule potion-rule',el('banner-rule-line'),el('banner-rule-diamond'),el('banner-rule-line')),el('loadout-list',
   slot('@venom_oil','Venom Oil','OIL','tone-gold','Hits poison for 5% more damage  ·  212 / 300 attacks left',212/300,'#3cb45c'),slot('@fire_pot','Fire Pot','BOMB','tone-gold','Burns for 40% of your max hit  ·  next in 14s  ·  412 left',26/40,'#f08030'),
   slot('Items/mushroom_might','Mushroom Might','COMBAT','tone-danger','+6% max hit  ·  140 / 300 attacks left',140/300,'var(--danger)'),slot('Items/thyme_haste','Thyme Haste','SKILLING','tone-good','+8% skilling speed  ·  96 / 200 actions left',.48,'var(--good)')))));return a}
// ---- the fight (slayer/built.js draws the Combat page): the belt's button in the bar, the oil and the bomb in the scene ----
/** Five buttons in the bar: under 1300 px wide it drops the value chips, under 1100 the arrows too (each is in the button's popup). */
function fight(a){const bars=a.querySelector('.combat-loadout-bar'),scene=a.querySelector('.combat-scene'),frame=a.querySelector('.combat-scene-frame');
 bars.querySelector('.last').classList.remove('last');bars.append(el('row combat-bar-btn last',pic('@venom_oil','combat-bar-icon'),el('combat-bar-col',tx('BELT','combat-bar-kicker'),tx('Venom Oil','combat-bar-title')),el('combat-bar-chips',tx('Fire Pot ×412','combat-bar-chip'),tx('every 40s','combat-bar-chip')),pic('Ui/chevron_right','combat-bar-chevron')));
 const wide=a.querySelector('.content').clientWidth;if(!a.classList.contains('portrait')){bars.classList.toggle('lab-tight',wide<1300);bars.classList.toggle('lab-tighter',wide<1100)}
 const sl=(p,k,n,c)=>btn([pic(p,'slot-btn-icon'),bar(k,'slot-btn-bar',c),tx(n,'slot-btn-count')],'slot-btn on lab-slot');frame.append(el('row lab-slots',sl('@venom_oil',212/300,'212','#3cb45c'),sl('@fire_pot',.02,'412','#f08030')));
 // The Fire Pot's arc from your hand to the boss, in the stage's own pixels; where it lands; the numbers; the plate's state tag.
 const at=e=>{const r=a.querySelector(e).getBoundingClientRect(),q=a.querySelector('.combat-stage').getBoundingClientRect();return[r.left-q.left,q.bottom-r.bottom,r.width]},m=at('.combat-monster'),you=at('.combat-fighter-you'),stage=a.querySelector('.combat-stage'),far=m[0]-you[0]>300,x0=you[0]+(far?66:50),x1=m[0]+m[2]/2-26,n=far?22:9;
 for(let i=1;i<n;i++){const t=i/n,x=x0+(x1-x0)*t,y=46+t*18+Math.sin(t*Math.PI)*(far?20:14);stage.append(st(el('lab-spark'),{left:Math.round(x/2)*2+'px',bottom:Math.round(y/2)*2+'px',opacity:.45+.55*t,background:i%3?'#ffb84c':'#fff0a0'}))}
 stage.append(st(pic('@burst','lab-art'),{left:Math.round(x1)-52+'px',bottom:'18px',width:'104px',height:'88px'}));
 const sp=(t,c,x,b)=>st(tx(t,'lab-splat '+c),{left:x+'px',bottom:b+'px'});stage.append(sp('51','splat-burn',x1-(far?72:20),far?84:104),sp('6','splat-poison',x1+72,30));
 a.querySelector('.combat-plate-right').append(tag('BURNING  ·  POISONED','combat-stun-tag'));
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
async function mount(at){await Promise.all(B.map(b=>'@small_'+b.id).concat('@bench','@pour').map(load));const sh=at.attachShadow({mode:'open'}),s=document.createElement('style'),host=document.createElement('div');
 s.textContent=BASE+(window._css=window._css||css(await uss()))+'.lb{white-space:normal}.wood-plank-text,.gold-tag,.node-title,.loot-info,.skill-xp-row .lb,.node-group-title,.node-group-count .lb{white-space:nowrap}'+(await(await fetch('/mockups/chemistry/chemistry.css')).text());sh.append(s,host);return host}
/** Labels cut off, and boxes whose contents stick out of them or the page. */
function misfits(a){const out=[],r=e=>e.getBoundingClientRect(),c=r(a.querySelector('.content')),q=s=>[...a.querySelectorAll(s)];
 q('.lb').forEach(e=>{if(!r(e).width)return;if(e.scrollWidth>e.clientWidth+1&&!e.matches('.wood-plank-text'))out.push('cut: '+e.textContent);if(r(e).right>c.right+.5||r(e).left<c.left-.5)out.push('past the page: '+e.textContent)});
 q('.banner-card,.btn,.node-body,.bait-row').forEach(e=>{const b=r(e);for(const k of e.children){if(getComputedStyle(k).position=='absolute'||!r(k).width)continue;const p=r(k);if(p.right>b.right+.5||p.bottom>b.bottom+.5||p.left<b.left-.5||p.top<b.top-.5)out.push(e.className.split(' ').slice(0,3).join('.')+' overflows: '+k.className.slice(0,30)+' '+(k.textContent||'').slice(0,20))}});return[...new Set(out)]}
// ---- the screen round the page: top bar and skill bar, from mockups/skill-bar-side ----
const im=(p,a='')=>`<img src="${src(p)}" alt="" ${a}>`,cv=im('Ui/chevron_right','class="cv"');
const NAV=[['Activity'],['Exploration',[['sailing','Sailing',54,60,'#3f8fa8'],['cartography','Cartography',51,55,'#8a9bb0'],['questing','Questing',38,30,'#d6b45a']]],['Gathering'],
['Processing',[['smithing','Smithing',68,40,'#d0663c'],['cooking','Cooking',61,72,'#d99a3f'],['crafting','Crafting',64,35,'#5fb0a0'],['fletching','Fletching',49,20,'#b89a5a'],['inscription','Inscription',46,66,'#6f86d6'],['herblore','Herblore',55,50,'#7fbf6a'],['chemistry','Chemistry',LV,45,COLOR],['devotion','Devotion',58,15,'#b8475e'],['construction','Construction',52,80,'#c2804a'],['arcana','Arcana',50,33,'#a98be8']]],['Combat'],['Collection']];
const screen=b=>`<div id="app" style="width:1600px"><div class="top"><img class="wm" src="${src('Ui/title_wordmark')}" alt=""><span class="ib">${im('Skills/gear')}</span><span class="ib">${im('Skills/herblore')}</span><span class="ib coin">${im('Items/coins')}1.84M</span>
<div class="bc act"><span class="well">${im(b?'@'+b.id:'Monsters/old_mossback')}</span><div style="flex:1"><b>${b?'Chemistry: '+b.n:'Combat: Troll Cave'}</b><em>${b?'click to work faster':'click to attack sooner'}</em><span class="bar"><i style="width:45%;background:${b?COLOR:'#c2483f'}"></i></span></div><span class="stop">Stop</span></div><span class="ib">${im('Skills/appearance')}</span><span class="ib">${im('Skills/settings')}</span><span class="srch">${im('Skills/wiki')}Search the wiki...</span></div>
<div class="body left"><div class="side"><div class="sh"><span class="bc prof"><span class="face" style="flex:none">${im('Characters/player')}</span><span><b>Rovlem</b><small>Total level 1,204</small><span class="bar"><i style="width:34%;background:var(--gold)"></i></span></span></span><span class="chev"><span style="transform:scaleX(-1)">${cv}</span></span></div><span class="que"><i></i>${im('Skills/queue')}<span>QUEUE</span><small>2h 14m · 3/5</small></span>
<div class="nav">${NAV.map(g=>`<span class="gh ${g[1]?'open':''}">${cv}${g[0].toUpperCase()}<i></i></span>${(g[1]||[]).map(e=>`<span class="it ${e[4]?'sk':''} ${b&&e[0]=='chemistry'?'on':''}"><span class="ti" style="${e[4]?'border-color:'+e[4]:''}">${im(e[0]=='chemistry'?'@skill':'Skills/'+e[0])}</span><span class="n">${e[1]}${e[4]?`<span class="xb"><i style="width:${e[3]}%;background:${e[4]}"></i></span>`:''}</span>${e[4]?`<span class="lv"><small>LV</small><b>${e[2]}</b></span>`:`<small>${e[2]}</small>`}</span>`).join('')}`).join('')}</div>
<div class="bc dimc gains"><h6>GAINS ${cv}${im('Ui/lock')}</h6>${[['@shrapnel_bomb','Shrapnel Bomb','+235'],['@black_powder','Black Powder','−141'],['@clay_pot','Clay Pot','−235']].map(g=>`<p>${im(g[0])}${g[1]}<b${g[2][0]=='−'?' style="color:#e07a6a"':''}>${g[2]}</b></p>`).join('')}</div></div><div class="content" style="padding:0"><div id="at"></div></div></div></div>`;
window.chem={chemistry,belt,fight,paint,mount,misfits,screen,by}})();
