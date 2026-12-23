// The Divination page, its omen window and an omen paying off, built from the game's own styles with ../trading-post-rework/kit.js
// (element by element as SkillPanel.cs, SlotButton.cs, CenserBar.cs and WorkScene.ShowBanner make them). Numbers are made up.
const COLOR='#4fd3d8',LEVEL=68,OWNER='theme_stone tc-background-h14s12 tc-text-h03s12 tc-accent-h00s00'; // the owner's colours
// id, energy, spring, its level, seconds, xp, land, proficiency | omen, its level, seconds, xp, promise, held, energy held
const KINDS=[
 ['verdant','Verdant Energy','Verdant Spring',1,3,7,'Grassland',74,'Omen of the Grove',5,6,16,'A bird nest within 100 Woodcutting or Foraging actions',4,312],
 ['tidal','Tidal Energy','Tidal Spring',20,5,18,'River Valley',51,'Omen of the Tide',24,6.5,28,'A treasure map within 100 Fishing or Sailing actions',2,148],
 ['deep','Deep Energy','Deep Spring',35,6,26,'Copper Hills',38,'Omen of the Deep',39,7,38,'A gem within 100 Mining actions',3,96],
 ['shade','Shade Energy','Shade Spring',50,7.2,37,'Hollow Marsh',12,'Omen of Shadows',54,7.5,48,'A heavy purse within 100 Thieving actions',1,18],
 ['feral','Feral Energy','Feral Spring',65,8.6,51,'Troll Hills',0,'Omen of the Beast',69,8,60,'A rare drop within 50 kills',0,0,'Chart 2 tiles of Troll Hills (0/2)'],
 ['astral','Astral Energy','Astral Spring',85,10.2,74,'Starfall Crater',0,'Omen of the Stars',89,9,82,'Any of these, in any skill, in half the time',0,0,'Requires level 85']];
const my=(n,c='',px)=>st(el('sprite '+c),{backgroundImage:`url("art/${n}.png")`,backgroundSize:'100% 100%',...px&&{width:px+'px',height:px+'px'}});
const secs=s=>s.toFixed(s%1&&(s*10)%1?2:1)+'s';
const slot=(k,left,n)=>{const b=bar(left,'slot-btn-bar');return el('btn slot-btn on',my('omen_'+k,'slot-btn-icon'),b,tx(n,'slot-btn-count'))};
const strip=(pic,cap,...k)=>card('scene-card',el('work-scene close-scene',st(el('living-look'),{backgroundImage:`url("art/${pic}.png")`,backgroundSize:'1380px 144px',backgroundPosition:'center'}),cap&&tx(cap,'scene-caption'),...k));

function header(up){const btns=[['icon_about',''],['icon_proficiency','header-skill-prof-btn']].map(([i,c])=>el('btn btn-ghost header-icon-btn '+c,pic('Ui/'+i,'header-icon '+(c&&'header-prof-icon'))));
 const badge=st(el('framed-portrait framed-portrait-tagged skill-badge',my('rod','framed-portrait-sprite'),el('framed-portrait-tag-row',tag('LV '+LEVEL)),el('framed-portrait-tag-row skill-badge-name-row',tag('DIVINATION','skill-badge-name'))),{borderColor:COLOR});
 return el('panel-header skill-header',el('row skill-header-main min-body',badge,el('header-col',el('row skill-xp-row',pic('Ui/icon_xp','skill-xp-icon'),tx('641,900 / 668,051','skill-xp-nums'),tx('XP','skill-xp-word'),tx('·','skill-xp-sep'),st(tx('26,151 to','skill-xp-to'),up?{marginLeft:'5px'}:{}),tx('LV 69','skill-xp-next'),!up&&tx('Next level in 1h 41m','skill-xp-eta')),
  el('row skill-bars-row',el('skill-bars',bar(.585,'bar-xp',COLOR),bar(.31,'bar-skill-prof')),el('skill-header-icons',btns)),el('row skill-prof-row',pic('Ui/icon_proficiency','skill-prof-icon'),tx('Divination proficiency 31%','skill-prof-text')))))}

const timer=(s,xp,p=0)=>{const b=bar(p,'action-timer action-timer-inline');b.append(el('action-timer-row',el('action-timer-stat',pic('Ui/icon_time','action-timer-icon icon-time'),tx(secs(s),'action-timer-time')),tx('/','action-timer-sep'),el('action-timer-stat',pic('Ui/icon_xp','action-timer-icon icon-xp'),tx(`+${xp} xp`,'action-timer-xp'))));return b};
const prof=n=>{const b=bar(n/100,'bar-proficiency proficiency-bar');b.append(el('row proficiency-row',tx('Proficiency '+n,'proficiency-text'),pic('Ui/icon_proficiency','proficiency-tree-btn')));return b};
function node(o){const scene=st(el('node-scene'),{});scene.style.setProperty('--tint',COLOR);
 return card(`card node-card ${o.on?'active':''} ${o.lock?'locked':''}`,st(el('node-art',scene,el('node-soil'),my(o.art,'node-sprite',96),el('node-corner',tx('LV '+o.level,'level-badge'),btn('+ Queue','btn-ghost btn-small queue-add')),o.on&&el('row node-status',gem('node-status-gem'),tx('WORKING','node-status-text'))),{borderBottomColor:COLOR}),
  el('node-body',el('row node-title-row',tx(o.name,'node-title'),timer(o.s,o.xp,o.on?.62:0)),tx(o.note,'node-potion node-incense'),
   o.need&&el('node-needs open',el('row loot-head',tx('Needs','loot-title'),pic('Ui/chevron_right','loot-caret')),el('node-needs-list',el('row node-need',my('energy_'+o.k,'icon-small'),tx('25 ×','node-need-count'),tx(o.need,'node-need-name'),tx(`(${o.have})`,'node-need-have '+(o.have<25?'short':''))))),
   !o.need&&el('loot-table',el('row loot-head',tx('Loot','loot-title'),pic('Ui/chevron_right','loot-caret'))),prof(o.prof)),
  o.lock&&tx(o.lock,'lock-text'),el('node-fold',pic('Ui/chevron_up','node-fold-icon')))}
const group=(name,icon,open,cards)=>{const fill=st(el('node-group-count-fill'),{width:open/6*100+'%'}),pair=['chevron_down','chevron_up'].map(c=>el('btn btn-ghost group-fold-btn square-fold-btn',pic('Ui/'+c,'group-fold-icon'),pic('Ui/'+c,'group-fold-icon')));
 return el('node-group open '+(name=='SPRINGS'?'active':''),card('muted row node-group-head',pic('Ui/chevron_right','node-group-caret'),el('banner-frame node-group-frame',my(icon,'banner-frame-sprite')),tx(name,'node-group-title'),el('row node-group-count',el('node-group-count-bar',fill),tx(open+' / 6','node-group-count-nums'),tx('UNLOCKED','node-group-count-word')),el('node-group-rule'),el('row group-fold-btns',pair)),el('card-grid node-group-grid',cards))};
const springs=()=>KINDS.map(([k,e,n,level,s,xp,land,p,,,,,,,,lock])=>node({k,art:'spring_'+k,name:n,level,s,xp,note:`1–3 ${e}, in ${land}`,prof:p,on:k=='deep',lock}));
const readings=()=>KINDS.map(([k,e,,,,,,p,n,level,s,xp,what,,have])=>node({k,art:'omen_'+k,name:n,level,s,xp,note:what,need:e,have,prof:Math.round(p*.4),lock:level>LEVEL&&'Requires level '+level}));

/** The omen window: the drawn omen, Auto-draw, then every omen with what it promises. */
function omenWindow(){const art=st(el('node-art censer-art',(()=>{const s=el('node-scene');s.style.setProperty('--tint',COLOR);return s})(),el('node-soil'),el('censer-well',my('omen_deep','node-sprite',64))) ,{borderBottomColor:COLOR});
 const left=bar(.62,'censer-burns-bar');left.append(tx('62 / 100 actions left  ·  3 in bank','censer-burns'));
 const row=([k,,,,,,,,n,level,,,what,held])=>el(`omen-row ${k=='deep'?'lit':''} ${held?'':'none'}`,el('omen-row-well',my('omen_'+k)),el('omen-row-col',tx(n,'omen-row-name'),tx(what,'omen-row-text')),el('omen-row-side',tx(held?'×'+held:level>LEVEL?'LV '+level:'None','omen-row-count'),held&&(k=='deep'?tag('DRAWN','small'):btn('Draw','btn-small'))));
 const seg=el('seg banner-seg censer-auto',tx('Auto','seg-btn selected'),tx('Off','seg-btn')),close=el('btn btn-icon window-close',pic('Ui/icon_close','btn-icon-img'));
 const h=headB('Ui/icon_eye','OMEN',null,close,tx('One omen at a time. Its find turns up somewhere in its actions, offline too. Pets and wish orbs are never promised.','popup-subtitle'));h.classList.add('window-plank-head','popup-head');
 const fr=h.querySelector('.banner-frame-sprite');fr.style.backgroundImage='url("art/rod.png")';
 return el('modal-layer popup-layer ui-anim ui-open',card('card modal popup censer-popup omen-popup',h,el('modal-scroll',el('censer-popup-body',card('row censer-bar censer-slot lit',art,el('censer-col',tx('Omen of the Deep','node-title censer-name'),tx('A gem within 100 Mining actions','censer-effect'),left)),
  el('row censer-controls',tx('Auto-draw','censer-auto-label'),seg,btn('Put away','btn-ghost btn-small censer-put-out')),section('Your omens'),el('omen-list',KINDS.map(row))))))}

/** s: {omen: the window open, h: scrolled this far} */
function page(host,w,h,up,s={}){const nodes=el('node-area themed has-tall-backdrop',st(el('node-backdrop'),{opacity:.45,backgroundImage:'url("art/backdrop.png")'}),st(el('node-backdrop-tall'),{opacity:.45,backgroundImage:'url("art/backdrop_tall.png")'}),
  el('carousel panel-scroll',st(el('carousel-track',group('SPRINGS','energy_verdant',4,springs()),group('READINGS','omen_verdant',4,readings())),{marginTop:-(s.h||0)+'px'})));
 const a=el(`app ${OWNER} ${up?'portrait':''}`,st(el('content',el('panel skill-panel',header(up),strip('scene_dowse',!up&&'Drawing from the Deep Spring',slot('deep',.62,3)),nodes)),{width:w+'px',height:h+'px',flexGrow:0,flexShrink:0,overflow:'hidden',backgroundColor:'var(--bg)'}),s.omen&&omenWindow());
 look(a);host.replaceChildren(a);
 if(!up)for(const g of a.querySelectorAll('.node-group-grid')){const c=getComputedStyle(g),W=g.clientWidth-parseFloat(c.paddingLeft)-parseFloat(c.paddingRight),n=Math.max(1,Math.floor((W+.5)/222));for(const k of g.children)k.style.width=Math.floor(W/n-10)+'px'} // SkillPanel.FitCards
 blur(a,up);return a}
const look=a=>a.style.cssText='position:relative;font:400 15px/1.21 Inter,sans-serif;color:var(--text)';
/** The scene behind, blurred, in every card and group header (SkillPanel.PlaceBlurs). */
function blur(a,up){const b=a.querySelector(up?'.node-backdrop-tall':'.node-backdrop').getBoundingClientRect();for(const e of a.querySelectorAll('.node-card,.node-group-head')){const r=e.getBoundingClientRect(),f=st(el(up?'node-blur-tall':'node-blur'),{left:b.left-r.left-1+'px',top:b.top-r.top-1+'px',width:b.width+'px',height:b.height+'px',backgroundImage:`url("art/backdrop${up?'_tall':''}_blur.png")`,imageRendering:'auto'});e.style.overflow='hidden';e.insertBefore(f,e.firstChild)}}
/** Mining, the moment a promised gem turns up. */
function pays(host,w){const banner=card('scene-banner',el('banner-frame scene-banner-frame',my('omen_deep','banner-frame-sprite')),el('scene-banner-text',el('row scene-banner-head',gem('scene-banner-gem'),tx('OMEN FULFILLED','scene-banner-head-text'),gem('scene-banner-gem')),plank('AMETHYST','small scene-banner-plank'),tx('Omen of the Deep, 38 actions in','scene-banner-detail')));
 const pop=st(el('scene-popup',pic('Items/amethyst','',32),tx('+1','scene-popup-text')),{left:'425px',top:'14px'}),a=el('app '+OWNER,st(el('content',el('skill-panel',strip('scene_mine','',pop,banner,slot('deep',1,2)))),{width:w+'px',flexGrow:0,padding:'14px 24px 0',backgroundColor:'var(--bg)'}));
 look(a);host.replaceChildren(a);return a}

/** Every energy with its spring, its omen and what the omen promises. */
function sheet(host,w){const cell=k=>{const [id,e,,lv,,,land,,n,at,,,what]=k,box=(n,px)=>st(el('banner-well',my(n,'',px)),{width:'116px',height:'116px',alignItems:'center',justifyContent:'center',margin:'0 auto 8px'}),line=(t,c,s)=>st(tx(t,c),{textAlign:'center',...s});
  return st(card('',box('energy_'+id,64),line(e,'',{fontSize:'16px',fontWeight:700,color:'var(--gold-bright)'}),line('LV '+lv+'  ·  '+land,'',{fontSize:'12px',color:'var(--text-dim)',margin:'2px 0 14px'}),box('spring_'+id,96),st(box('omen_'+id,96),{marginTop:'6px'}),line(n,'',{fontSize:'15px',fontWeight:700}),line('LV '+at,'',{fontSize:'12px',color:'var(--text-dim)',margin:'2px 0 6px'}),line(what,'',{fontSize:'12px',whiteSpace:'normal'})),{flex:'1 1 0',margin:'0 5px',padding:'18px 14px'})};
 const a=el('app '+OWNER,st(el('content',st(el('',KINDS.map(cell)),{flexDirection:'row'})),{width:w+'px',flexGrow:0,padding:'20px',backgroundColor:'var(--bg)'}));look(a);host.replaceChildren(a);return a}
