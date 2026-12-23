// The Reaper's Hall as built (ReaperHallPanel*.cs), laid out with the game's own USS and art, without this mockup's page.css. The tree and
// the arithmetic are ReaperHallPanel.Cabinet.cs's and .Counter.cs's; the numbers are read from those files. Used by built-shot.js.
let N,SHEETS;
async function builtLoad(){const cs=(await Promise.all(['Cabinet','Counter'].map(async f=>(await fetch('/Assets/Scripts/Game/UI/Panels/ReaperHallPanel.'+f+'.cs')).text()))).join('\n');N={};
 for(const m of cs.matchAll(/^\s*const float ([^;]+);/gm))for(const p of m[1].split(',')){const[k,v]=p.split('=');N[k.trim()]=parseFloat(v)}
 SHEETS={};for(const s of['','_portrait'])SHEETS[s]=(await(await fetch('/Assets/Resources/Art/BackdropFx/reaperhall_living'+s+'.txt')).text()).split('\n').filter(l=>l.startsWith('loop')).map(l=>l.split(' ')).map(p=>({n:p[1],x:+p[2],y:+p[3],cols:+p[6]}));
 for(const s in SHEETS)for(const l of SHEETS[s])await new Promise(r=>{const i=new Image();i.onload=()=>{l.w=i.width/l.cols;l.sw=i.width;l.sh=i.height;r()};i.src=ART+'BackdropFx/'+l.n+'.png'});
 window._built=css(await uss())+'.btn.disabled{opacity:.5}'}
async function builtHost(at){if(!N)await builtLoad();const sh=at.attachShadow({mode:'open'}),s=document.createElement('style'),host=document.createElement('div');s.textContent=BASE+window._built;sh.append(s,host);return host}
const px=n=>Math.round(n)+'px',put=(e,x,y,w,h)=>st(e,{left:px(x),top:px(y),width:px(w),height:px(h)}),box=(c,...k)=>el(c,...k);
const compact=n=>n<1e4?fmt(n):short(n);

/** w, h: the page's Root. */
async function built(host,{w,h,tall,lit,you:y,pick}){const T=!!tall,keep=y.keep.map(back),all=[...OFFERS,...keep],on=all.find(o=>o.id==pick)||all[0],yours=o=>!!(owned(o,y)||held(o,y));
 const slim=!T&&w<N.SlimWidth;let room,card_,cab,stand_,still_,pic_,fits;
 const raise=(lip,most)=>{const up=Math.min(0,Math.max(most-(room.y+lip),h-(room.y+room.h)));room.y+=up;return Math.round(room.y+lip)};
 if(!T){const k=Math.max((w+2*N.MarginX)/N.SceneW,(h+N.MarginTop)/N.SceneH);room={k,x:w+N.MarginX-N.SceneW*k,y:-N.MarginTop,w:N.SceneW*k,h:N.SceneH*k};
  const top=raise(N.Lip*k,h-N.CardFoot-N.CardLow),cw=N.CardR-N.CardL,wide=Math.min(N.CardMost,Math.max(N.CardLeast,cw*k)),left=Math.min(room.x+N.CardL*k,room.x+N.CardR*k-wide),head=h<780?80:88,q=Math.max(k,wide/cw);
  card_=[left,top,wide,h-N.CardFoot-top];cab=[9,head,left-38,h-24-head];stand_=[left+N.SpotX*q-N.Thing/2,top-N.SpotY*k-N.Thing,N.Thing,N.Thing];still_=[left,62,wide,top-61];pic_=[0,top-61-N.Lip*q,cw*q,N.Lip*q];fits=true}
 else{const k=Math.max((w+2*N.TallMarginX)/N.TallW,(h+N.TallMarginTop)/N.TallH);room={k,x:(w-N.TallW*k)/2,y:-N.TallMarginTop,w:N.TallW*k,h:N.TallH*k};
  const top=raise(N.TallLip*k,h-N.TallCardFoot-N.TallCardLow),foot=Math.max(room.y+N.TallHood*k,Math.min(54+230,top-2));
  card_=[0,top,w,h-N.TallCardFoot-top];cab=[0,54,w,foot-54];fits=top-foot>=N.StandRoom;stand_=[room.x+N.TallSpotX*k-N.TallThing/2,top-N.TallSpotY*k-N.TallThing,N.TallThing,N.TallThing];still_=[0,foot+6,w,top-foot-5];pic_=[room.x,top-foot-5-N.TallLip*k,N.TallW*k,N.TallLip*k]}
 // ---- the cabinet
 const inner=Math.round(cab[3])-(T?27+57:42+60),sw=cab[2],high=T?N.ShelfTall:Math.floor(inner/Math.min(3,Math.max(1,Math.floor(inner/(slim?N.ShelfLowNarrow:N.ShelfLow))))),pitch=slim||T?N.KeepPitchNarrow:N.KeepPitch,room_=sw-(T?36:slim?54:81),per=Math.max(1,Math.floor(room_/pitch));
 const count=o=>o.group=='Keep'?'':o.id=='mark_for_death'?y.mark?y.mark[2]+' left':'':o.id=='reapers_hunger'?y.hunger?parseInt(y.hunger)+'m left':'':o.id=='borrowed_time'&&y.borrowed?y.borrowed+' / 3':'';
 const nm=o=>o.short||o.name,pics=o=>[pic(o.art,'hall-icon shade'),pic(o.art,'hall-icon')];
 const good=o=>{const mine=yours(o),can=y.souls>=o.price;return box(`hall-good ${o==on?'selected':''} ${mine?'own':can?'can':'off'}`,box('hall-glow'),box('hall-art',pics(o)),box('hall-tag',box('hall-nail'),tx(nm(o),'hall-tag-name'),
  box('hall-tag-line',mine?pic('Ui/icon_success','hall-tag-tick'):pic('Hall/soul','hall-tag-soul'),tx(mine?o.group=='Relic'?'Owned':'Held':compact(o.price),'hall-tag-price'),!mine&&tx(count(o),'hall-tag-count'))))};
 const shelf=(c='')=>st(box('hall-shelf '+c,box('hall-board-shade'),box('hall-board')),{height:high+'px'}),bay=(caps,grow,list)=>st(box('hall-bay',box('hall-goods',list.map(good)),caps&&box('hall-bay-label',box('hall-gem'),tx(caps,'hall-bay-title'))),{flexGrow:grow}),of=g=>OFFERS.filter(o=>o.group==g);
 const boons=shelf(),relics=shelf();boons.append(bay('BOONS',3,of('Boon')),box('hall-post between'),bay('PROTECTION',slim||T?1.2:1.1,of('Protection')));relics.append(box('hall-claws'),bay('RELICS',1,of('Relic')));
 const cages=[];for(let i=0;i==0||i<keep.length;i+=per){const k=keep.slice(i,i+per),r=shelf('keep'),free=room_-k.length*pitch,half=free>room_/2+40;r.append(box('hall-rail'));if(half)r.append(box('hall-bones'));r.append(bay(i?null:'HIS KEEP',1,k));if(!k.length)r.append(tx('He holds nothing of yours.','hall-empty'));r.append(box('hall-cage',box('hall-bars'),(half||free>64)&&box('hall-lock '+(half?'middle':'side'))));cages.push(r)}
 const kills=()=>{const r=box('row hall-kills',KILLS.map(x=>box('row hall-kill',pic('Monsters/'+x[0],'hall-kill-icon'),tx(x[1],'hall-kill-name'),tx(x[2],'hall-kill-num'))));r.lastChild.classList.add('last');return r},fact=(t,v,k)=>box('hall-fact '+k,tx(t,'hall-fact-label'),v);
 const ledger=box('hall-ledger',tx('Every kill sends the Reaper one soul per armour tier of the monster. Earned so far: '+fmt(y.earned)+'.','hall-ledger-text'),kills());
 const track=box('carousel-track',box('hall-shelf-rows',boons,relics,cages,ledger)),car=box('carousel hall-shelves '+(!T&&(slim||high<N.ShelfLargeArt)?'small-art':''),track,pic('Ui/fade_top','carousel-fade fade-start'),pic('Ui/fade_bottom','carousel-fade fade-end'),box('carousel-chevron chevron-start',pic('Ui/chevron_up','chevron-icon')),box('carousel-chevron chevron-end',pic('Ui/chevron_down','chevron-icon')));
 const foot=box('hall-base',box('row hall-hold',pic('Hall/soul','hall-hold-icon'),tx(fmt(y.souls),'hall-souls-num')),fact('SOULS A KILL',kills(),'kills'),box('hall-gem hall-base-gem'),fact('EARNED SO FAR',tx(fmt(y.earned),'hall-fact-value'),'earned'),box('hall-gem hall-base-gem earned'),fact('TRADE BACK',tx('1 soul = 40 coins','hall-fact-value'),'back'),
  box('row hall-sells',btn('Sell 100',`btn-danger btn-small ${y.souls<100?'disabled':''}`),btn('Sell all',`btn-danger btn-small ${y.souls?'':'disabled'}`)));
 const cabinet=put(box('hall-cabinet',box('hall-crown'),box('hall-candles left'),box('hall-candles right'),box('hall-inside',box('hall-inside-shade'),box('hall-web left'),box('hall-web right'),car,box('hall-post left'),box('hall-post right')),foot,box('hall-crest')),...cab);
 // ---- the card
 const mine=yours(on),can=y.souls>=on.price,s=state(on,y),R=()=>!T&&rule('hall-card-rule'),cell=(a,b,c='')=>box('hall-pair-cell '+c,tx(a,'hall-pair-label'),tx(b,'hall-pair-num')),line=t=>tx(t,'hall-has-state');
 const has=on.group=='Keep'||on.group=='Relic'&&mine?null:on.group=='Relic'?box('hall-far',bar(Math.min(1,y.souls/on.price),'hall-far-bar'),line(can?'You have enough':fmt(on.price-y.souls)+' souls to go')):!s?null:T||on.id!='mark_for_death'?line(s):box('row hall-has',well('Monsters/'+y.mark[0],'hall-has-well'),box('',tx(y.mark[1],'hall-has-name'),line(`marked, ${y.mark[2]} kills left`)));
 const c=put(card('hall-card',box('hall-card-body',!T&&kicker(on.group=='Keep'?'HIS KEEP':on.group.toUpperCase(),'hall-card-kicker'),tx(nm(on),'hall-card-name'),tx(on.effect,'hall-card-text'),has&&[R(),has],!mine&&[R(),box('hall-pair',cell('PRICE',fmt(on.price),'first'),cell(can?'LEFT AFTER':'YOU HAVE',fmt(can?y.souls-on.price:y.souls),can?'':'short'))],box('hall-card-spacer'),
  (!T||!has)&&tx(SAYS,'hall-quote hall-card-quote'),mine?tag(on.group=='Relic'?'OWNED':'HELD','hall-card-done'):ribbon(on.id=='mark_for_death'?'MARK':on.group=='Keep'?'BUY BACK':'BUY','hall-card-buy',can))),...card_);
 const layer=lit&&box('page-scene room',st(box('living-look',SHEETS[T?'_portrait':''].map(l=>st(box('backdrop-fx'),{left:l.x*room.k+'px',top:l.y*room.k+'px',width:l.w*room.k+'px',height:room.h+'px',background:`url(${ART}BackdropFx/${l.n}.png) 0 0/${l.sw*room.k}px ${l.sh*room.k}px no-repeat`}))),{right:'auto',bottom:'auto',left:room.x+(T?N.TallMarginX:N.MarginX)+'px',top:room.y+(T?N.TallMarginTop:N.MarginTop)+'px',width:room.w+'px',height:room.h+'px'}));
 const still=!lit&&fits&&put(box('hall-still',put(box('hall-still-pic'),...pic_)),...still_),stand=fits&&put(box('hall-stand',box('hall-glow'),pics(on)),...stand_);
 const W=w+(T?20:48),H=h+(T?12:20),a=el(`app theme_stone ${T?'portrait':''}`,st(el('content',el(`panel hall-panel ${slim?'slim':''} ${lit?'page-living':''}`,layer,cabinet,still,c,stand,headB('Characters/reaper',TITLE,counter(y),null))),{width:W+'px',height:H+'px',flexGrow:0,flexShrink:0,overflow:'hidden',backgroundColor:'var(--bg)'}));
 a.style.cssText='position:relative;font:400 14px/1.21 Inter,sans-serif;color:var(--text)';host.replaceChildren(a);await new Promise(r=>requestAnimationFrame(r));
 // Unity multiplies a see-through tint's alpha into the picture; the kit only mixes its colour in.
 for(const e of a.querySelectorAll('div')){const m=/rgba\((.+),\s*([\d.]+)\)/.exec(getComputedStyle(e).getPropertyValue('--tint'));if(m&&+m[2]<1){e.style.setProperty('--tint',`rgb(${m[1]})`);e.style.opacity=getComputedStyle(e).opacity*m[2]}}
 car.classList.toggle('more-after',track.getBoundingClientRect().height>car.getBoundingClientRect().height+1);return a}
