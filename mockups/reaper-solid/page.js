// The Reaper's Hall today, and two versions with solid cards. Offers, prices, tolls and souls per kill are the game's (ReaperHall.Offers,
// Reaper.Toll); what you hold is made up. `full` and `none` are the longest and the emptiest the page gets, for the cut-off check.
const OFFERS=[['mark_for_death','Mark for Death','Boon',500,'Pick a monster: its rare drops are twice as likely for your next 100 kills of it.'],['reapers_hunger',"Reaper's Hunger",'Boon',300,'+10% combat XP for 1 hour of fighting.'],['borrowed_time','Borrowed Time','Boon',250,'Live through one killing blow on 1 HP. Hold up to 3.'],
 ['soul_ward','Soul Ward','Protection',800,'Your next death, he takes nothing. Hold one at a time.'],
 ['reapers_scythe',"Reaper's Scythe",'Relic',20000,'Melee weapon, worn at 95. Hits harder than astralite.'],['gravecloth_hood','Gravecloth Hood','Relic',6000,'Appearance outfit: your face in shadow, two pale eyes.'],['frame_grave','Grave Edges','Relic',3000,"Card frame: bone-pale edges with a soul's glow."],['pet_lantern_shade','Lantern Shade','Relic',30000,'Pet: +3% combat XP in every style.']]
 .map(([id,name,group,price,effect])=>({id,name,group,price,effect,art:'Hall/'+id}));
const KILLS=[['goblin','Goblin',1],['wraith','Wraith',7],['rift_stalker','Rift Stalker',10]];
const YOU={now:{souls:1284,earned:9640,mark:['rift_stalker','Rift Stalker',64],hunger:'42m 10s',borrowed:1,ward:0,own:['frame_grave'],keep:[['astralite_platebody','Astralite Platebody',703,18]]},
 full:{souls:1234567,earned:98765432,mark:['armoured_dummy','Armoured Dummy',100],hunger:'59m 59s',borrowed:3,ward:1,own:[],keep:[['wooden_sword','Undeniably Legendary Heroic Item',10,1],['gloves_woodcutting',"Lumberjack's Gloves",100000,2500],['silver_amethyst_pendant','Silver Amethyst Pendant',10,1],['frostplate','Frostplate Body',1000,25]]},
 none:{souls:0,earned:0,mark:null,hunger:'',borrowed:0,ward:0,own:OFFERS.filter(o=>o.group=='Relic').map(o=>o.id),keep:[]}};
const TITLE="THE REAPER'S HALL",SAYS='"Souls, please. Coins are for the living."',PLACE='Past the tear in the sky. He trades in souls, not coins.';
const app=(host,w,h,up,...k)=>{const a=el(`app theme_stone ${up?'portrait':''}`,st(el('content',...k),{width:w+'px',height:h+'px',flexGrow:0,flexShrink:0,overflow:'hidden',backgroundColor:'var(--bg)'}));a.style.cssText='position:relative;font:400 15px/1.21 Inter,sans-serif;color:var(--text)';host.replaceChildren(a);return a};
const soul=(n,c='')=>el('row hall-price '+c,pic('Hall/soul','hall-price-icon'),tx(fmt(n),'hall-price-num'));
const counter=y=>card('hall-souls',pic('Hall/soul','hall-souls-icon'),tx(fmt(y.souls),'hall-souls-num'),tx('souls','dim small'));
const held=(o,y)=>o.id=='soul_ward'&&y.ward||o.id=='borrowed_time'&&y.borrowed>=3,owned=(o,y)=>y.own.includes(o.id);
/** What you hold of a boon (ReaperHallPanel.State), and the same in a tile's few words. */
const state=(o,y)=>({mark_for_death:y.mark&&`Marked: ${y.mark[1]} · ${y.mark[2]} kills left`,reapers_hunger:y.hunger&&y.hunger+' of fighting left',borrowed_time:y.borrowed>0&&`Held: ${y.borrowed} / 3`,soul_ward:y.ward&&'Held: your next death takes nothing'})[o.id]||'';
const brief=(o,y)=>({mark_for_death:y.mark&&y.mark[2]+' kills left',reapers_hunger:y.hunger&&y.hunger+' left',borrowed_time:y.borrowed>0&&y.borrowed<3&&`${y.borrowed} of 3 held`})[o.id]||'';
const back=([id,name,coins,souls])=>({id,name:'Buy back: '+name,short:name,group:'Keep',price:souls,effect:`He took it when you fell. Or ${fmt(coins)} coins on the Combat panel.`,art:'Items/'+id});

/** The page's head. On phones A and B put the souls under the title, where today the two run into each other. */
const head=(y,up,fresh)=>up&&fresh?headB('Characters/reaper',TITLE,null,null,counter(y)):headB('Characters/reaper',TITLE,counter(y),null,tx(PLACE,'dim'));

/** The living hall: its loop's first frame, as PageScene and BackdropFx place it (cover, from the bottom, 60%, fading in at the top). */
const load=u=>new Promise(r=>{const i=new Image();i.onload=()=>r(i);i.src=u});
let scenes={};
async function scene(up){if(!scenes[up]){const c=document.createElement('canvas'),[w,h]=up?[160,284]:[480,270],x=c.getContext('2d');c.width=w;c.height=h;
  if(up)x.drawImage(await load(ART+'BackdropFx/living_reaperhall_tall.png'),0,0,w,h,0,0,w,h);else for(const i of[0,1])x.drawImage(await load(`${ART}BackdropFx/living_reaperhall_${i}.png`),0,0,240,270,i*240,0,240,270);scenes[up]=c.toDataURL()}
 return st(el('page-scene'),{opacity:.6,backgroundImage:`url(${scenes[up]})`,backgroundSize:'cover',backgroundPosition:'center bottom',imageRendering:'pixelated',maskImage:'linear-gradient(transparent,#000 54px)'})}
/** Today's frosted cards: the hall's blur at 20%, lined up with the scene (PageScene.PlaceCards). */
function frost(a,up){const p=a.querySelector('.page-scene').getBoundingClientRect();a.querySelectorAll('.frosted').forEach(e=>{const r=e.getBoundingClientRect(),f=st(el(''),{position:'absolute',left:p.left-r.left-1+'px',top:p.top-r.top-1+'px',width:p.width+'px',height:p.height+'px',opacity:.2,backgroundImage:`url("${ART}LivingBackdrops/reaperhall${up?'_tall':''}_blur.png")`,backgroundSize:'cover',backgroundPosition:'center bottom',imageRendering:'auto'});e.style.overflow='hidden';e.prepend(f)})}

// ---------------- Today (ReaperHallPanel.cs), and A: the same page, its cards solid ----------------
async function rows(host,w,h,up,y,solid){
 const buy=(t,can)=>solid?ribbon(t,'small rh-buy',can):btn(t,`btn-primary btn-small ${can?'':'disabled'}`),f=solid?'':'frosted';
 const row=o=>{const relic=o.group=='Relic',own=owned(o,y),s=state(o,y);return el('hall-row',well(o.art,'hall-well'),el('hall-row-text',tx(o.name,'hall-row-name'),tx(o.effect,'dim small hall-row-effect'),s&&tx(s,'small hall-row-state'),relic&&!own&&bar(Math.min(1,y.souls/o.price),'bar-thin hall-progress')),
  el('hall-row-side',own||held(o,y)?tag(own?'OWNED':'HELD','hall-tag'):[soul(o.price),buy(o.id=='mark_for_death'?'Mark...':o.group=='Keep'&&!solid?'Buy back':'Buy',y.souls>=o.price)]))};
 const col=(t,note,...k)=>card(`muted shop-col hall-col ${f}`,el('shop-col-head',el('shop-col-diamond'),tx(t,'shop-col-title')),tx(note,'dim small hall-col-note'),el('hall-rows',...k)),of=g=>OFFERS.filter(o=>o.group==g).map(row);
 const portrait=el('framed-portrait framed-portrait-tagged hall-portrait',pic('Characters/reaper','framed-portrait-sprite hall-reaper',96),el('framed-portrait-tag-row',tag('THE REAPER')));
 const keeper=card(`hall-keeper ${f}`,portrait,tx(SAYS,'hall-quote'),rule(''),section('Souls','where they come from'),tx('Every kill sends one soul per armour tier of the monster: '+KILLS.map(k=>`a ${k[1]} ${k[2]}`).join(', ')+'.','hall-text'),tx(`Earned so far: ${fmt(y.earned)} souls`,'hall-earned'),el('hall-fill'),
  section('Trade back'),tx("1 soul = 40 coins. A poor rate: he'd rather keep them.",'dim small'),el('row hall-sells',btn('Sell 100',`btn-danger btn-small ${y.souls<100?'disabled':''}`),btn('Sell all',`btn-danger btn-small ${y.souls?'':'disabled'}`)));
 return app(host,w,h,up,el(`panel hall-panel page-living ${solid?'rh-solid':''} ${w<1100?'slim':''}`,await scene(up),head(y,up,solid),
  el('hall-body',keeper,el('carousel panel-scroll hall-scroll',el('carousel-track',el('hall-cols',el('hall-stack',col('BOONS','used up as you fight',of('Boon')),col('PROTECTION','for when you come back to him',of('Protection'),y.keep.map(back).map(row),!y.keep.length&&tx('He holds nothing of yours.','dim small hall-note'))),el('hall-stack last',col('RELICS','one of each, for good',of('Relic')))))))))}

// ---------------- B: the Shop's layout: his wares on shelves, the picked one's card beside them ----------------
async function shelves(host,w,h,up,y,pick){
 const keep=y.keep.map(back),all=[...OFFERS,...keep],on=all.find(o=>o.id==pick)||all[0],tight=h<800,slim=w<1100&&!up;
 const tile=o=>{const own=owned(o,y),got=held(o,y),can=y.souls>=o.price,b=o.group=='Keep'?'his Keep':brief(o,y);return el(`shop-line rh-tile ${o==on?'selected':''} ${own||got?'got':can?'can-buy':''}`,pic(o.art,'shop-line-icon'),tx(o.short||o.name,'shop-line-name'),
  own||got?tx(own?'Owned':'Held','shop-line-status rh-got'):el('row rh-line',soul(o.price),b&&tx(b,'rh-have')),o.group=='Relic'&&!own&&bar(Math.min(1,y.souls/o.price),'bar-thin rh-far'))};
 const shelf=(t,note,c,list,none)=>card('muted shop-col rh-shelf '+c,el('shop-col-head',el('shop-col-diamond'),tx(t,'shop-col-title'),note&&tx(note,'dim small rh-note')),el('shop-line-row rh-row',list.map(tile),none&&el('rh-none',tx(none,'dim small')))),of=g=>OFFERS.filter(o=>o.group==g);
 const keeper=card('rh-keeper',frame('Characters/reaper','rh-reaper'),el('rh-says',tx(SAYS,'hall-quote'),el('row rh-kills',KILLS.map(k=>el('row rh-kill',!up&&well('Monsters/'+k[0],'rh-mon'),tx(k[1],'rh-kill-name'),soul(k[2])))),tx((up?'One per armour tier. Earned: ':'Every kill sends one soul per armour tier of the monster. Earned so far: ')+fmt(y.earned),'dim small rh-each')),
  el('rh-trade',tx('TRADE BACK','sell-stat-label'),tx('1 soul = 40 coins','small'),el('row hall-sells',btn('Sell 100',`btn-danger btn-small ${y.souls<100?'disabled':''}`),btn('Sell all',`btn-danger btn-small ${y.souls?'':'disabled'}`))));
 // the picked one's card: the Shop's (ShopPanel.Shelves.cs)
 const own=owned(on,y),got=held(on,y),can=y.souls>=on.price,s=state(on,y),r=()=>rule('shop-card-rule'),cell=(k,x,c)=>el('rh-pair-cell '+c,tx(k,'sell-stat-label'),tx(x,'rh-pair-num')),verb=on.id=='mark_for_death'?'MARK':on.group=='Keep'?'BUY BACK':'BUY';
 const has=on.id=='mark_for_death'&&y.mark?el('row rh-has',well('Monsters/'+y.mark[0],'rh-has-well'),el('rh-has-text',tx(y.mark[1],'rh-has-name'),tx(`marked, ${y.mark[2]} kills left`,'rh-has-state'))):on.group=='Relic'&&!own?el('rh-has bar-row',bar(Math.min(1,y.souls/on.price),'rh-bar'),tx(can?'You have enough':`${fmt(on.price-y.souls)} souls to go`,'rh-has-state')):s&&tx(s,'rh-has-state rh-alone');
 const go=own||got?tag(own?'OWNED':'HELD','shop-card-done'):ribbon(verb,'shop-card-buy',can),kind={Boon:'BOON',Protection:'PROTECTION',Relic:'RELIC',Keep:'HIS KEEP'}[on.group];
 const deal=up?card('shop-card rh-deal up',el('shop-card-body',el('row rh-deal-row',frame(on.art,'rh-deal-pic'),el('rh-deal-col',tx(on.short||on.name,'shop-card-name'),tx(on.effect,'shop-card-text'),s&&tx(s,'rh-has-state')),!(own||got)&&soul(on.price,'big')),go)):
  card('shop-card rh-deal',el('shop-card-body',frame(on.art,'shop-card-portrait'),kicker(kind,'shop-card-kicker'),tx(on.short||on.name,'shop-card-name'),tx(on.effect,'shop-card-text'),has&&[r(),has],!(own||got)&&[r(),el('rh-pair',cell('PRICE',fmt(on.price),'first'),cell(can?'SOULS LEFT AFTER':'YOU HAVE',fmt(can?y.souls-on.price:y.souls),can?'':'short'))],el('shop-card-spacer'),go));
 const prot=shelf('PROTECTION',up||w>1300?'for when you come back to him':'','prot',[...of('Protection'),...keep],!keep.length&&'He holds nothing of yours.'),boons=shelf('BOONS','used up as you fight','boons',of('Boon'));
 const a=app(host,w,h,up,el(`panel hall-panel page-living rh-b ${tight?'tight':''} ${slim?'slim':''}`,await scene(up),head(y,up,true),
  el('shop-pick-row',el('rh-main',el('carousel panel-scroll',el('carousel-track',keep.length>1||up?[boons,prot]:el('row rh-two',boons,prot),shelf('RELICS','one of each, for good','relics',of('Relic')),!up&&keeper)),up&&keeper),deal)));
 if(!up){const row=a.querySelector('.shop-pick-row'),t=a.querySelector('.carousel-track').offsetHeight;if(t<row.offsetHeight)st(row,{flexGrow:0,height:t+'px'})}
 return a}

const PAGES={today:(host,w,h,up,y)=>rows(host,w,h,up,y,false),a:(host,w,h,up,y)=>rows(host,w,h,up,y,true),b:shelves};
/** Labels cut off or past the page, boxes whose contents stick out of them, and how far a list has to scroll. */
function misfits(a){const out=[],r=e=>e.getBoundingClientRect(),c=r(a.querySelector('.content')),q=s=>[...a.querySelectorAll(s)],abs=e=>getComputedStyle(e).position=='absolute';
 q('.lb').forEach(e=>{const b=r(e);if(!b.width)return;if(e.scrollWidth>e.clientWidth+1||e.scrollHeight>e.clientHeight+2)out.push('cut: '+e.textContent);if(b.right>c.right+.5||b.left<c.left-.5||!e.closest('.carousel')&&b.bottom>c.bottom+.5)out.push('past the page: '+e.textContent)});
 q('.banner-card,.btn,.ribbon,.shop-line,.hall-row,.hall-row-text,.wood-plank,.banner-head-row,.rh-says,.shop-card-body,.row').forEach(e=>{const b=r(e);if(!b.width)return;for(const k of e.children){if(abs(k)||!r(k).width)continue;const p=r(k);if(p.right>b.right+.5||p.bottom>b.bottom+.5||p.left<b.left-.5||p.top<b.top-.5)out.push(e.className.split(' ').slice(0,4).join('.')+' overflows: '+k.className.slice(0,30)+' '+(k.textContent||'').slice(0,24))}});
 q('.banner-head-row').forEach(e=>{const k=e.querySelector('.hall-souls');if(k&&r(k).right>r(e.querySelector('.banner-head-plank')).left)out.push('title under the soul counter')});
 q('.carousel').forEach(e=>{const d=r(e.firstChild).height-r(e).height;if(d>1)out.push(`scrolls ${Math.round(d)} px of ${Math.round(r(e.firstChild).height)}`)});return[...new Set(out)]}
