// The Combat page with the loadout strip and the monsters as drawers, laid out with the game's own USS (read from Assets, turned into CSS, as
// ../combat-headers/page.js does). NEW holds the styles the build would add. Run by shot.js; play.js makes it clickable.
(()=>{
const UI='/Assets/Resources/UI/',ART='/Assets/Resources/Art/',U=p=>window._files&&window._files[p]||p;
// Every style file, in the order the game puts them on (UiStyles.cs reads the same list).
async function uss(){if(window._css0)return window._css0;const get=async f=>{const r=await fetch(UI+'Styles/'+f);if(!r.ok)throw Error('no '+f);return r.text()};
 const names=(await get('order.txt')).split('\n').map(l=>l.trim()).filter(l=>l&&l[0]!='#');
 return(await Promise.all(names.map(n=>get(n+'.uss')))).join('\n').replace(/\/\*[\s\S]*?\*\//g,'')}
const css=s=>s.replace(/:root/g,':host').replace(/(^|[\s,}])Label(?=[\s,{])/g,'$1.lb').replace(/resource\("([^"]+)"\)/g,(m,p)=>`url("${U('/Assets/Resources/'+p+'.png')}")`).replace(/-unity-font-style:\s*bold/g,'font-weight:700').replace(/-unity-font-style:\s*normal/g,'font-weight:400;font-style:normal').replace(/-unity-font-style:\s*italic/g,'font-style:italic')
 .replace(/-unity-text-align:\s*middle-(left|center|right)/g,'text-align:$1;align-content:center').replace(/-unity-text-align:\s*\w+-(left|center|right)/g,'text-align:$1').replace(/-unity-background-image-tint-color/g,'--tint').replace(/-unity-slice-(left|top|right|bottom|scale)/g,'--s-$1')
 .replace(/-unity-background-scale-mode:\s*scale-and-crop/g,'background-size:cover;background-position:center').replace(/-unity-background-scale-mode:\s*stretch-to-fill/g,'background-size:100% 100%').replace(/-unity-background-scale-mode:\s*scale-to-fit/g,'background-size:contain;background-repeat:no-repeat;background-position:center').replace(/background-repeat:\s*repeat repeat/g,'background-repeat:repeat');
// Unity's defaults: every element a column that may shrink; pixel art stays sharp.
const BASE='div{display:flex;flex-direction:column;box-sizing:border-box;position:relative;flex-shrink:1;min-width:0;min-height:0;border:0 solid transparent;--tint:none;--s-left:0;--s-top:0;--s-right:0;--s-bottom:0;--s-scale:1;background-repeat:no-repeat;image-rendering:pixelated}.btn{justify-content:center}.btn-text{text-align:center}.icon-small{width:24px;height:24px;flex-shrink:0}.lb{display:block;line-height:1.21}.wood-plank-text,.gold-tag,.route-name{white-space:nowrap}';
const el=(c,...k)=>{const e=document.createElement('div');e.className=c;k.flat(9).forEach(x=>x&&e.append(x));return e},tx=(t,c='')=>{const e=el('lb '+c);e.textContent=t;return e},st=(e,s)=>{Object.assign(e.style,s);return e};
const pic=(p,c='',px)=>st(el('sprite '+c),{backgroundImage:`url("${U(p=='kit'?'/mockups/combat-drawers/kit.png':ART+p+'.png')}")`,backgroundSize:'100% 100%',...px&&{width:px+'px',height:px+'px'}});
const card=(c,...k)=>el('banner-card '+c,el('banner-card-frame'),...k),well=(p,c)=>el('banner-well '+c,pic(p,'banner-well-sprite')),tag=(t,c='')=>tx(t,'gold-tag '+c),gem=c=>el('banner-gem '+c);
const btn=(t,c)=>el('btn '+c,tx(t,'btn-text')),bar=(p,k,c)=>{const f=el('bar-fill');f.style.width=p*100+'%';if(c)f.style.backgroundColor=c;return el('bar '+k,f)};

let AREAS=[],FOE={};
// Areas and monsters as ContentDb.Monsters.cs has them; hit chances are samples (combat 1, a bare fist's 11 max hit).
function content(cs){const num=(l,k,d)=>+((new RegExp('\\b'+k+' = ([\\d.]+)').exec(l)||[])[1]||d);
 for(const l of cs.split('\n')){let m=/AddMonster\(new MonsterDef \{ Id = "(\w+)"/.exec(l);
  if(m){const atk=num(l,'AttackLevel',1),def=num(l,'DefenceLevel',1),max=num(l,'MaxHit',1),lv=Math.max(1,Math.round((atk+def)/2));FOE[m[1]]={id:m[1],n:/ Name = "([^"]+)"/.exec(l)[1],lv,hp:num(l,'Hitpoints',10),atk,def,tier:num(l,'ArmourTier',0),you:[Math.max(5,Math.round(62-def*1.4))+'%','1–11','3.0s'],it:[Math.min(97,Math.round(50+atk*1.2))+'%',max>1?'1–'+max:'1',num(l,'AttackSeconds',2.4).toFixed(1)+'s']}}
  m=/^\s*Area\(c, "(\w+)", "([^"]+)", (\d+), \d+, \d+, (\d+), "([^"]+)", (.*)\);/.exec(l);
  if(m)AREAS.push({id:m[1],n:m[2],leagues:+m[3],need:+m[4],flavour:m[5],foes:m[6].split(', ').map(x=>x.replace(/"/g,''))})}}

// ---- as CombatPanel.Header.cs, CombatScene.cs, CombatPanel.Cards.cs, CombatPanel.Bar.cs build them ----
const header=()=>el('panel-header skill-header combat-header',el('row skill-header-main',st(el('framed-portrait framed-portrait-tagged skill-badge',pic('Skills/melee','framed-portrait-sprite'),el('framed-portrait-tag-row',tag('LV 1')),el('framed-portrait-tag-row skill-badge-name-row',tag('MELEE','skill-badge-name'))),{borderColor:'#c2483f'}),el('header-col',el('row skill-xp-row',pic('Ui/icon_xp','skill-xp-icon'),tx('47 / 83','skill-xp-nums'),tx('XP','skill-xp-word'),tx('·','skill-xp-sep'),tx('35 to','skill-xp-to'),tx('LV 2','skill-xp-next'),tx('Combat 1  ·  Hitpoints 1','skill-xp-eta')),el('row skill-bars-row',el('skill-bars',bar(.57,'bar-xp','#c2483f'),bar(.43,'bar-skill-prof')),el('skill-header-icons',el('btn btn-ghost header-icon-btn header-skill-prof-btn',pic('Ui/icon_proficiency','header-icon header-prof-icon')))),el('row skill-prof-row',pic('Ui/icon_proficiency','skill-prof-icon'),tx('Melee proficiency 1','skill-prof-text'),tx('next ability at 5: Heavy Strike','skill-prof-note')))));
function scene(W,s,at){const up=s.up,sheet=U(`${ART}BackdropFx/living_combat_bar_${at.id}.png`),one=window._files,tiles=el('combat-light',[0,1,2].map(()=>st(el('combat-light-tile'),{width:'1152px',height:'144px',backgroundImage:`url("${sheet}")`,backgroundSize:one?'1152px 144px':'3456px auto'})));
 const you=st(el('combat-fighter combat-fighter-you',st(el('combat-sprite combat-layer'),{width:'96px',height:'96px',backgroundImage:`url("${U(ART+'Anim/player_look_none.png')}")`,backgroundSize:'192px 96px'})),{left:W*.2-30+'px'});
 const id=at.foes[0],r=(window._beasts.split('\n').find(x=>x.startsWith(id+' '))||id+' 0 0 0 0 0 1').split(' ').slice(1).map(Number),[half,l,t,w,h,n]=r,x=Math.max(Math.min(W*.8,up?W-(l+w)*1.1:W-233-(l+w)*2),W*.2+half*2+34);
 const foe=st(el('combat-fighter combat-monster',el('beast',st(el('combat-sprite beast-sprite'),{left:l*2+'px',top:t*2+'px',width:w*2+'px',height:h*2+'px',backgroundImage:`url("${U(`${ART}Anim/${id}_idle.png`)}")`,backgroundSize:`${w*2*n}px ${h*2}px`}))),{left:x-72+'px',opacity:.35});
 const hp=bar(1,'combat-plate-bar combat-you-bar tone-danger');hp.append(st(el('food-eat-tick'),{left:'40%'}));
 const youP=card('row combat-plate combat-you-plate',el('combat-you',el('row combat-plate-row combat-you-line',tx('YOU','combat-plate-name'),el('combat-you-spacer'),tx('100 / 100','combat-plate-hp')),hp,bar(0,'bar-thin combat-plate-swing tone-gold'),el('row combat-you-food',pic('Skills/food','combat-you-food-icon'),tx('No food','combat-you-food-text warn'),btn('Eat','btn-small combat-eat-btn'))));
 const kit=el('btn kit-btn '+(s.strip?'on':''),pic('kit','kit-btn-icon'),pic('Ui/chevron_down','kit-btn-chevron'));kit.dataset.act='strip';
 return card('scene-card combat-scene-frame',el('work-scene combat-scene idle',tiles,el('scene-stage combat-stage',you,foe),tx('Pick a foe on the route below','combat-caption'),kit),el('combat-plates',youP,card('combat-plate combat-plate-right',el('row combat-plate-row',tx('No enemy','combat-plate-name')),bar(0,'combat-plate-bar tone-danger'),bar(0,'bar-thin combat-plate-swing tone-gold'))))}
const barBtn=(i,k,t,chips,c='')=>el('row combat-bar-btn '+c,pic(i,'combat-bar-icon'),el('combat-bar-col',tx(k,'combat-bar-kicker'),tx(t,'combat-bar-title')),el('combat-bar-chips '+(k=='GEAR'?'wrap':''),chips.map(x=>tx(x,'combat-bar-chip '+(x=='Not eating'?'warn':'')))),pic('Ui/chevron_right','combat-bar-chevron'));
const loadout=()=>el('row kit-strip',barBtn('Abilities/melee_heavy_strike','ROTATION','No abilities on',['0 / 2 slots'],'rotation'),barBtn('Skills/melee','STYLE','Melee  ·  Plain',[],'second'),barBtn('Skills/food','FOOD','No food',['Not eating']),barBtn('Skills/gear','GEAR','Loadout 1',['11 max hit','3.0s','+0 def'],'last gear'));
const vt=(n,i,c,on)=>el('btn tab shop-tab combat-tab banner-card '+(on?'selected ':'')+(n=='Dungeons'?'last':''),el('banner-card-frame'),pic('Skills/'+i,'shop-tab-icon'),tx(n,'shop-tab-label'),tx(c,'combat-tab-count'));
const task=()=>card('muted row combat-task',pic('Skills/slayer','combat-task-icon'),tx('Slayer task: slay 30 Straw Dummies','combat-task-text'),tx('12 / 30','combat-task-count'));
const stops=s=>AREAS.map((a,i)=>{const on=i==s.area,e=el(`route-stop ${a.need?'locked':''} ${on?'selected':''} ${on&&s.open?'open':''}`,el('banner-well route-well',el('route-glow'),pic('Monsters/'+a.foes[0],'route-sprite'),pic('Ui/lock','route-lock'),el('route-tab',pic('Ui/chevron_down','route-tab-icon'))),tx(a.n,'route-name'),tx(a.need?`0 / ${a.need} kills`:'In town','route-sub'));e.dataset.act='area';e.dataset.i=i;return[i&&el('route-link'),e]});
const route=s=>el('carousel horizontal route-scroll more-after',el('carousel-track',el('route',stops(s))),st(el('carousel-fade fade-end'),{backgroundImage:`url("${U(ART+'Ui/fade_right.png')}")`}),el('carousel-chevron chevron-end',st(el('chevron-icon'),{backgroundImage:`url("${U(ART+'Ui/chevron_right.png')}")`})));
const chip=(i,v,l,k)=>el('row monster-stat '+k,pic(i,'monster-stat-icon'),tx(v,'monster-stat-value'),tx(l,'monster-stat-label'));
const tape=(i,l,a,b,e)=>el('row tape-row',el('row tape-side tape-you '+(e>0?'edge':''),tx(a,'tape-value'),gem('tape-gem')),el('row tape-label',pic('Talents/'+i,'tape-icon'),tx(l,'tape-label-text')),el('row tape-side tape-it '+(e<0?'edge':''),gem('tape-gem'),tx(b,'tape-value')));
const foe=({id,n,lv,hp,atk,def,tier,you,it},lock)=>{const xp=Math.round(hp*.6).toLocaleString('en'),on=0,fold=0;const q=btn('+ Queue','btn-ghost btn-small queue-add'),stats=el('row monster-stats',chip('Skills/hitpoints',hp.toLocaleString('en'),'HP','hp'),chip('Skills/melee',atk,'ATK','atk'),chip('Talents/evasion',def,'DEF','def'),chip('Ui/icon_xp','+'+xp,'XP','xp'));
 return card(`monster-card ${on?'fighting':'dim'} ${lock?'locked':''} ${fold?'folded':''}`,el('monster-glow'),el('monster-head',el('banner-well monster-well '+(tier?'has-armour':''),pic('Monsters/'+id,'monster-head-sprite',fold?32:48),tag('LV '+lv,'monster-level '+(lv>11?'matchup-beyond':lv>1?'matchup-stretch':'matchup-within')),tier&&el('gold-tag row monster-armour '+(tier>1?'armour-far':'armour-behind'),pic('Ui/slot_head','gold-tag-icon'),tx('TIER '+tier,'gold-tag-text'))),el('monster-head-col',el('monster-name-row',tx(n,'monster-name')),stats),el('node-fold',pic('Ui/chevron_up','node-fold-icon'))),
  el('monster-tape',el('row tape-head',tx('YOU','tape-head-you'),tx('VS','tape-head-vs'),tx('IT','tape-head-it')),tape('accuracy','HIT CHANCE',you[0],it[0],parseInt(you[0])-50),tape('maxhit','DAMAGE',you[1],it[1],1),tape('speed','SPEED',you[2],it[2],1)),on&&el('bar monster-hp-bar',st(el('bar-fill'),{width:'60%'}),tx('5 / 8 HP','monster-hp-text')),
  el('monster-foot',el('loot-table',el('row loot-head',tx('Loot','loot-title'),pic('Ui/chevron_right','loot-caret'))),el('row monster-acts',on?btn('Retreat','btn-small monster-retreat'):lock?btn('LOCKED','btn-secondary btn-locked btn-small monster-fight'):btn('FIGHT','btn-primary btn-small monster-fight'),q)))};

const NEW=`
/* The button on the scene, bottom left: the Overtime button's box, a little wider for its chevron; gold while the strip shows. */
.app .btn.kit-btn{position:absolute;left:8px;bottom:8px;width:54px;height:36px;min-width:0;min-height:0;margin:0;padding:0 7px 0 4px;flex-direction:row;align-items:center;justify-content:space-between;border:1px solid var(--gold-dark);border-radius:0;background-color:var(--scrim);background-image:none}
.app .btn.kit-btn:hover{border-color:var(--gold);background-color:var(--panel-3)}
.app .btn.kit-btn.on{border-color:var(--gold-bright)}
.kit-btn-icon{width:28px;height:28px}.kit-btn-chevron{width:10px;height:7px}.kit-btn.on .kit-btn-chevron{rotate:180deg}
/* A drawer: slides out from under the box above it, a little narrower, that box's shadow on its top edge. */
.app .combat-scene-frame,.app .route-card{margin-bottom:0;z-index:1}
.drawer{flex-shrink:0;overflow:hidden;margin:0 14px;justify-content:flex-end}
.drawer>.drawer-in{flex-shrink:0;border:1px solid var(--gold-dark);border-top-width:0}
.drawer-shade{position:absolute;left:0;right:0;top:0;height:10px;background:linear-gradient(rgba(0,0,0,.6),rgba(0,0,0,0));pointer-events:none}
.kit-gap{height:14px;flex-shrink:0}
/* The strip: one bar of four cells, thin lines between. */
.kit-strip{background-color:var(--panel);align-items:stretch}
.kit-strip>.combat-bar-btn{height:54px;margin:0;border-width:0 1px 0 0;border-color:var(--border);background-color:transparent;padding:0 8px 0 10px}
.kit-strip>.combat-bar-btn:hover{background-color:var(--panel-hover)}
.kit-strip>.combat-bar-btn.last{border-right-width:0}
.kit-strip .combat-bar-icon{width:32px;height:32px;margin-right:8px}
/* 4:3 and small windows: the arrows go, so the names fit (in the game a 'narrow' class, as the Dungeons tab has). */
.drawer.kit{container-type:inline-size}.strip-small .drawer.kit{container-type:normal}@container (max-width:1000px){.kit-strip .combat-bar-chevron{display:none}}
/* The route: no fold arrow; a small tab on the picked icon says its monsters are out (up) or in (down). */
.route-title{justify-content:center}.app .route-scroll{height:106px}
.route-stop{cursor:pointer}.route-tab{display:none;position:absolute;left:12px;bottom:-8px;width:22px;height:14px;align-items:center;justify-content:center;background-color:var(--panel);border:1px solid var(--gold-dark)}
.route-stop:hover .route-tab,.route-stop.selected .route-tab{display:flex}.route-stop.selected .route-tab{border-color:var(--gold-bright)}
.route-tab-icon{width:10px;height:7px}.route-stop.open .route-tab-icon{rotate:180deg}
.route-stop .route-name{margin-top:10px}
/* The monsters' own box. */
.foes{background-color:var(--bg);padding:12px 14px 0 14px}
.foes-head{flex-direction:row;flex-wrap:wrap;justify-content:center;align-items:baseline;margin:0 0 12px 0}
.foes-name{font-size:15px;font-weight:700;color:var(--text);margin:0 10px}.foes-line{font-size:12px;font-style:italic;color:var(--text-dim);margin:0 10px;text-align:center}
.foes-lock{font-size:12px;color:var(--danger-light);margin:2px 10px 0 10px;text-align:center;flex-basis:100%}
.foes .monster-card{margin:0 7px 14px 7px}
.kit-btn,.combat-bar-btn{cursor:pointer}.combat-plates{pointer-events:none}
/* The other choices: the strip only as wide as its names, the monsters' box only as wide as its cards. */
.strip-small .drawer.kit{align-self:flex-start}
.strip-small .kit-strip>.combat-bar-btn{flex:0 0 auto;height:46px;padding:0 16px 0 12px}.strip-small .kit-strip .combat-bar-icon{width:28px;height:28px}
.strip-small .kit-strip .combat-bar-chips,.strip-small .kit-strip .combat-bar-chevron{display:none}
.box-fit .drawer.nodes{align-self:center;max-width:100%}.box-fit .foes{max-width:100%}
.monster-armour .gold-tag-text{white-space:nowrap}
/* Upright: the strip is one row (it was two), its chips gone as now. */
.app.portrait .drawer.kit,.app.portrait .drawer.nodes{margin:0 6px;align-self:stretch}.app.portrait .route-scroll{height:112px}.portrait .kit-gap{height:10px}
.app.portrait .kit-strip>.combat-bar-btn{flex:1 1 0;height:58px;flex-direction:column;justify-content:center;padding:0 3px;margin:0}
.app.portrait .kit-strip .combat-bar-icon{width:24px;height:24px;margin:0 0 3px 0}.portrait .kit-strip .combat-bar-col{flex:0 0 auto;max-width:100%;align-items:center}
.portrait .kit-strip .combat-bar-kicker,.portrait .kit-strip .combat-bar-chevron{display:none}.portrait .kit-strip .combat-bar-title{font-size:12px;max-width:100%}
.app.portrait .foes{min-width:0;padding:10px 8px 0 8px}.portrait .foes .monster-card{width:auto;align-self:stretch;margin:0 0 10px 0;flex-basis:100%}
`;
const drawer=(c,open,...k)=>st(el('drawer '+c,el('drawer-in',...k),el('drawer-shade')),{height:open?'auto':'0px'});
const foes=s=>{const a=AREAS[s.area],lock=a.need,b=el('foes',el('foes-head',tx(a.n,'foes-name'),tx(a.flavour,'foes-line'),lock&&tx(`Locked: defeat ${lock} enemies in ${s.area==1?'the ':''}${AREAS[s.area-1].n} to travel here (0/${lock})`,'foes-lock')),el('card-grid monster-grid',a.foes.map(f=>foe(FOE[f],lock))));if(!s.wide&&!s.up)b.style.width=Math.max(640,a.foes.length*330+30)+'px';return b};
/** s: {small: the strip only as wide as its names, wide: the monsters' box full width, up: upright, strip: strip shown, area: the picked one, open: its monsters out} */
function combat(host,w,h,s){const up=s.up,W=w-(up?20:48)-12,at=AREAS[s.area];
 const tabRow=el('combat-tab-row',el('combat-tab-side'),el('combat-tabs',vt('Areas','combat','1 / 11',1),vt('Dungeons','dungeon','0 / 1')),el('combat-tab-side end'));
 const body=[card('muted route-card',el('fold-head route-title',el('fold-head-line'),el('fold-head-diamond'),el('fold-head-col',tx('ROUTE FROM TOWN','fold-head-title')),el('fold-head-diamond'),el('fold-head-line')),route(s)),drawer('nodes',s.open,foes(s)),el('kit-gap')];
 const back=up?'node-backdrop-tall':'node-backdrop',a=el(`app theme_stone ${s.small?'strip-small':''} ${s.wide?'':'box-fit'} ${up?'portrait':''}`,st(el('content',el('panel combat-panel',header(),scene(W,s,at),drawer('kit',s.strip,loadout()),el('kit-gap'),el('combat-list-area themed has-tall-backdrop',st(el(back),{opacity:.45,backgroundImage:`url("${U(`${ART}CombatBackdrops/${at.id}${up?'_tall':''}.png`)}")`}),el('carousel panel-scroll',el('carousel-track',tabRow,el('combat-areas',body)))))),{width:w+'px',height:h+'px',flexGrow:0,flexShrink:0,overflow:'hidden',backgroundColor:'var(--bg)'}));
 a.style.cssText='position:relative;font:400 15px/1.21 "Liberation Sans",Arial,sans-serif;color:var(--text)';host.replaceChildren(a);return a}

/** Tinted and sliced backgrounds drawn once per element, as Unity draws them. */
const cache={};
async function paint(root){const load=u=>cache[u]=cache[u]||new Promise(r=>{const i=new Image();i.onload=()=>r(i);i.src=u}),probe=document.createElement('div');probe.style.display='none';root.append(probe);
 for(const e of root.querySelectorAll('div')){const c=getComputedStyle(e),u=/url\("([^"]+)"\)/.exec(c.backgroundImage),t=c.getPropertyValue('--tint').trim(),v=n=>parseFloat(c.getPropertyValue('--s-'+n))||0,sl=v('left')+v('top');if(!u||u[1].startsWith('data')||!(t&&t!='none'||sl))continue;
  const i=await load(u[1]),cv=document.createElement('canvas'),w=e.clientWidth,h=e.clientHeight,k=v('scale')||1;if(!w||!h)continue;cv.width=sl?w:i.width;cv.height=sl?h:i.height;const x=cv.getContext('2d');x.imageSmoothingEnabled=false;
  const draw=()=>{if(!sl){x.drawImage(i,0,0);return}const[l,T,r,b]=[v('left'),v('top'),v('right'),v('bottom')],X=[[0,l,0,l*k],[l,i.width-l-r,l*k,w-(l+r)*k],[i.width-r,r,w-r*k,r*k]],Y=[[0,T,0,T*k],[T,i.height-T-b,T*k,h-(T+b)*k],[i.height-b,b,h-b*k,b*k]];
   for(const a of X)for(const q of Y)if(a[1]&&q[1])for(let p=0;p<a[3];p+=a[1]*k){const cw=Math.min(a[1],(a[3]-p)/k);x.drawImage(i,a[0],q[0],cw,q[1],a[2]+p,q[2],cw*k,q[3])}};draw();const mask=document.createElement('canvas');mask.width=cv.width;mask.height=cv.height;mask.getContext('2d').drawImage(cv,0,0);
  if(t&&t!='none'){probe.style.color=t;const[R,G,B,A=1]=getComputedStyle(probe).color.match(/[\d.]+/g).map(Number);x.globalCompositeOperation='multiply';x.fillStyle=`rgb(${R},${G},${B})`;x.fillRect(0,0,cv.width,cv.height);x.globalCompositeOperation='destination-in';x.globalAlpha=A;x.drawImage(mask,0,0)}
  e.style.backgroundImage=`url(${cv.toDataURL()})`;if(sl)e.style.backgroundSize='100% 100%'}probe.remove()}
async function mount(at){window._beasts=window._beasts||await(await fetch(ART+'Anim/monsters.txt')).text();if(!AREAS.length)content(window._cs||await(await fetch('/Assets/Scripts/Core/Content/ContentDb.Monsters.cs')).text());
 window._css=window._css||css(await uss());const sh=at.attachShadow({mode:'open'}),s=document.createElement('style'),host=document.createElement('div');s.textContent=BASE+window._css+NEW;sh.append(s,host);return host}
/** Labels cut off or past the page, and boxes whose contents stick out of them. */
function misfits(a){const out=[],r=e=>e.getBoundingClientRect(),c=r(a.querySelector('.content')),q=s=>[...a.querySelectorAll(s)],off=e=>e.closest('.route');
 q('.lb').forEach(e=>{if(off(e))return;if(r(e).width&&e.scrollWidth>e.clientWidth+1)out.push('cut: '+e.textContent);if(r(e).right>c.right+.5||r(e).left<c.left-.5)out.push('past the page: '+e.textContent)});
 q('.route-stop').forEach(e=>{const l=e.querySelector('.route-name');if(r(l).width>r(e).width+.5)out.push('wider than its stop: '+l.textContent)});
 q('.banner-card,.btn').forEach(e=>{const b=r(e);for(const k of e.children){if(getComputedStyle(k).position=='absolute'||!r(k).width)continue;const p=r(k);if(p.right>b.right+.5||p.bottom>b.bottom+.5||p.left<b.left-.5||p.top<b.top-.5)out.push(e.className.split(' ').slice(0,3).join('.')+' overflows: '+k.className.slice(0,30)+' '+(k.textContent||'').slice(0,20))}});
 return[...new Set(out)]}
Object.assign(window,{combat,paint,mount,misfits,uss,AREAS})})();
