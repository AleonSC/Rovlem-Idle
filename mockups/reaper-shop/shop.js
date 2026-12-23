// The Reaper's Hall as a shop: laid out as the Shop (cabinet, counter, the picked thing's card), in black wood, bone and iron.
// Data, today's page and the helpers are ../reaper-solid's. The room (art/crypt*.png) is drawn 2.88 px a pixel, from its right end.
const im=(n,c)=>st(el(c),{backgroundImage:`url(art/${n}.png)`});
const WORD={Boon:'BOON',Protection:'PROTECTION',Relic:'RELIC',Keep:'HIS KEEP'};
// Where things are in the room, in its own pixels: its size, the card's left and right, the thing's middle and the counter it stands on.
const ROOM={wide:{w:650,h:290,l:504,r:641,x:520.5,y:118,lip:126},tall:{w:160,h:287,x:27,y:216,lip:222,hood:147}};

async function reaperShop(host,w,h,up,y,pick){
 const keep=y.keep.map(back),all=[...OFFERS,...keep],on=all.find(o=>o.id==pick)||all[0],R=up?ROOM.tall:ROOM.wide,k=Math.max(h/R.h,w/R.w),ox=up?(w-R.w*k)/2:w-R.w*k;
 const own=owned(on,y),got=held(on,y),can=y.souls>=on.price,s=state(on,y),slim=!up&&w<1150;
 // ---- a thing on a shelf: its art, its toe tag
 const good=o=>{const mine=owned(o,y)||held(o,y),ok=y.souls>=o.price,b=brief(o,y);
  return el(`rs-good ${o==on?'selected':''} ${mine?'own':ok?'can':'off'}`,pic('Ui/glow_soft','rs-glow'),el('rs-art',pic(o.art,'rs-icon shade'),pic(o.art,'rs-icon')),
   el('rs-tag',im('nail','rs-nail'),tx(o.short||o.name,'rs-tag-name'),el('rs-tag-line',mine?[pic('Ui/icon_success','rs-tick'),tx(owned(o,y)?'Owned':'Held','rs-tag-price')]:[pic('Hall/soul','rs-soul'),tx(short(o.price),'rs-tag-price'),b&&tx(b.replace(' kills left',' left').replace(/ \d+s left/,' left').replace(' of 3 held',' / 3'),'rs-tag-count')])))};
 const bay=(t,grow,list,...more)=>st(el('rs-bay',el('rs-bay-label',el('rs-bay-gem'),tx(t,'rs-bay-title')),el('rs-goods',list.map(good)),...more),{flexGrow:grow}),of=g=>OFFERS.filter(o=>o.group==g);
 const row=(c,...k)=>el('rs-row '+c,el('rs-board-shade'),el('rs-board'),...k),mid=()=>im('post','rs-post mid');
 const roomy=(w-(R.r?(R.w-R.l)*k:0)-(up?56:122))-Math.max(1,keep.length)*(slim||up?108:162)-(slim||up?0:27);
 const cage=el('rs-cage',im('bars','rs-bars'),im('lock','rs-lock '+(roomy>180?'':'side')));
 const rows=[row('',bay('BOONS',3,of('Boon')),mid(),bay('PROTECTION',slim||up?1.2:1.1,of('Protection'))),
  row('',im('claws','rs-claws'),bay('RELICS',1,of('Relic'))),
  row('keep',im('rail','rs-rail'),roomy>180&&im('bones','rs-bones'),bay('HIS KEEP',1,keep,!keep.length&&el('rs-empty',tx('He holds nothing of yours.'))),cage)];
 // ---- the base: where souls come from, and what he pays for them
 const kills=c=>el('row rs-kills '+c,KILLS.map(x=>el('row rs-kill',pic('Monsters/'+x[0],'rs-mon'),tx(x[1],'rs-kill-name'),tx(x[2],'rs-kill-num')))),fact=(t,...v)=>el('rs-fact',tx(t,'rs-label'),...v),dot=()=>el('rs-bay-gem rs-dot');
 const sells=el('row rs-sells',btn('Sell 100',`btn-danger btn-small ${y.souls<100?'disabled':''}`),btn('Sell all',`btn-danger btn-small ${y.souls?'':'disabled'}`));
 const base=up?el('rs-base',el('row rs-hold',pic('Hall/soul','rs-hold-icon'),tx(fmt(y.souls),'hall-souls-num'),w>460&&tx('souls','rs-hold-word')),el('rs-spacer'),fact('TRADE BACK',tx('1 soul = 40 coins','rs-value small')),sells)
  :el('rs-base',fact('SOULS A KILL',kills('')),dot(),!slim&&[fact('EARNED SO FAR',tx(fmt(y.earned),'rs-value')),dot()],fact('TRADE BACK',tx('1 soul = 40 coins','rs-value')),sells);
 const ledger=up&&el('rs-ledger',tx(`Every kill sends one soul per armour tier of the monster. Earned so far: ${fmt(y.earned)}.`,'rs-ledger-text'),kills(''));
 const cab=el('rs-cabinet',el('rs-crown'),!up&&!slim&&[im('candles','rs-candles left'),im('candles','rs-candles right')],!up&&im('crest','rs-crest'),el('rs-inside',el('rs-inside-shade'),im('web','rs-web left'),im('web','rs-web right'),el('carousel rs-shelves',el('carousel-track',rows,ledger)),up&&el('rs-more',pic('Ui/chevron_down','',14)),im('post','rs-post left'),im('post','rs-post right')),base);
 // ---- the counter: the thing, and its card
 const rl=()=>rule('shop-card-rule'),cell=(a,x,c)=>el('rs-pair-cell '+c,tx(a,'sell-stat-label'),tx(x,'rs-pair-num')),verb=on.id=='mark_for_death'?'MARK':on.group=='Keep'?'BUY BACK':'BUY';
 const has=on.id=='mark_for_death'&&y.mark?el('row rs-has',well('Monsters/'+y.mark[0],'rs-has-well'),el('',tx(y.mark[1],'rs-has-name'),tx(`marked, ${y.mark[2]} kills left`,'rs-has-state'))):on.group=='Relic'&&!own?el('rs-far',bar(Math.min(1,y.souls/on.price),'rs-bar'),tx(can?'You have enough':`${fmt(on.price-y.souls)} souls to go`,'rs-has-state')):s&&tx(s,'rs-has-state');
 const go=own||got?tag(own?'OWNED':'HELD','shop-card-done'):ribbon(verb,'shop-card-buy',can),pair=!(own||got)&&el('rs-pair',cell('PRICE',fmt(on.price),'first'),cell(can?'LEFT AFTER':'YOU HAVE',fmt(can?y.souls-on.price:y.souls),can?'':'short'));
 const cardB=card('shop-card rs-card',el('shop-card-body',!up&&kicker(WORD[on.group],'shop-card-kicker'),tx(on.short||on.name,'shop-card-name'),tx(on.effect,'shop-card-text'),up?has?on.id=='mark_for_death'?tx(s,'rs-has-state'):has:null:has&&[rl(),has],pair&&[!up&&rl(),pair],el('shop-card-spacer'),(!up||!has)&&tx(SAYS,'hall-quote rs-quote'),go));
 const px=n=>Math.round(n)+'px',thing=up?80:96,stand=st(el('rs-stand',pic('Ui/glow_soft','rs-glow'),pic(on.art,'rs-icon shade'),pic(on.art,'rs-icon')),{left:px(ox+R.x*k-thing/2),top:px(R.y*k-thing)});
 const lip=px(R.lip*k);
 if(up){st(cardB,{left:'10px',right:'10px',top:lip,bottom:'8px'});st(cab,{left:'10px',right:'10px',top:'66px',height:px(R.hood*k-66)})}
 else{st(cardB,{left:px(ox+R.l*k),width:px((R.r-R.l)*k),top:lip,bottom:'30px'});st(cab,{left:'33px',width:px(ox+R.l*k-62),top:h<800?'100px':'108px',bottom:'24px'})}
 const room=st(im(up?'crypt_tall':'crypt','rs-room'),{left:px(ox),top:'0',width:px(R.w*k),height:px(R.h*k)}),inner=h<800?h-226:h-234;
 const a=app(host,w,h,up,el(`panel hall-panel rs ${slim?'slim':''} ${slim||up?'two-line':''} ${!up&&(slim||inner/3<196)?'small-art':''}`,room,headB('Characters/reaper',TITLE,!up&&counter(y),null),cab,stand,cardB));
 return a}
PAGES.shop=reaperShop;
