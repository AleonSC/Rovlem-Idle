// The Trading Post without its strip of signs, drawn out of the page as built (../trading-post-rework/built.js): its frame, art, stall and card.
(()=>{const{STALLS,YOU,stallOf,el,tx,pic,S,fmt,short,card,plank,btn,tag,head,item,stall,fillGoods,booth,scene,tinted,paint,css}=tp;
// Since that mockup: a Hunter stall, and honeycomb at Foraging's (dumped from the game's content).
const HUNTER=['Hunter','#5a8f72',["Trapper","Tracker","Huntmaster"],[['hide_leather',"Leather Hide",6,12,120],['hide_tanned',"Tanned Hide",10,20,110],['hide_hard',"Thick Hide",15,30,120],['horn',"Horn",20,40,110],['hide_bog',"Bog Hide",25,50,80],['fur',"Fur",14,28,190],['fang',"Fang",40,80,110],['hide_frost',"Frost Pelt",100,200,60]],[3,4,7]];
{const all=Object.entries(STALLS),at=all.findIndex(([k])=>k=='farming');all.splice(at,0,['hunter',HUNTER]);for(const[k]of all)delete STALLS[k];Object.assign(STALLS,Object.fromEntries(all))}
// Made up, like the rest of the bank and the levels.
YOU.lv.hunter=12;Object.assign(YOU.bank,{bar_bronze:320,nails_iron:1260,bar_iron:145,hide_leather:85,fur:140});
const GATHER=['woodcutting','mining','fishing','foraging','hunter','farming','husbandry'],MAKE=['smithing','cooking','crafting','inscription','devotion','arcana','construction'];
const art=(c,...k)=>el(c,k),pays=o=>o.held.reduce((t,g)=>t+Math.floor(g.have*g.sell*(1+o.rate)),0);
/** Your goods by stall, the ones that pay you most first. */
const yours=()=>Object.keys(STALLS).map(stallOf).filter(o=>o.held.length).sort((a,b)=>b.rate-a.rate||pays(b)-pays(a));

const pages=on=>{const total=yours().filter(o=>o.rate).reduce((t,o)=>t+pays(o),0);
 return el('tm-pages',tx('For sale','tm-page'+(on==0?' on':'')),el('tm-page'+(on==1?' on':''),tx('Your items','tm-page-t'),el('gold-tag small tm-worth',pic('Items/coins','tm-worth-coin'),tx(short(total),'tm-worth-n'))))};

// ---- For sale: the market, a small stall per skill with what it has in now ----
const box=(g,s,up)=>g.more?el('tm-crate more',el('tm-crate-front',tx('+'+g.more,'tm-more'))):
 el(`tm-crate ${g.left?'':'out'} ${!s.sell&&s.pick==g.id&&!up?'selected':''}`,pic('Items/'+g.id,'tm-good'),el('tm-crate-front',!up&&el('trade-price tm-price',tx(fmt(g.buy)+'g','trade-price-text')),el('trade-crate-edge')));
const kiosk=(id,s,up)=>{const o=stallOf(id),dear=[...o.on].sort((a,b)=>b.buy-a.buy),show=dear.length>4?[...dear.slice(0,3),{more:dear.length-3}]:dear,rows=up?[show]:[show.slice(0,2),show.slice(2)];
 return el('tm-stall',el('tm-wall'),el('tm-post left'),el('tm-post right'),el('tm-shelves',rows.map(r=>el('tm-shelf',el('trade-board'),el('tm-on',r.map(g=>box(g,s,up)))))),
  el('tm-awning',S(el('trade-awning-dye'),{'--tint':o.col}),el('trade-awning-cloth')),el('tm-sign',pic('Skills/'+id,'tm-sign-icon'),tx(o.n,'tm-sign-name')),o.rate>0&&tag('+'+o.rate*100+'%','small tm-rate'))};
const group=t=>el('tm-group',el('tm-gem'),tx(t,'tm-group-t'),el('tm-gem'));
const market=(s,up)=>up?[pages(0),el('tm-street',[['GATHERING',GATHER],['MAKING',MAKE]].map(([t,k])=>el('tm-side',group(t),k.map(id=>kiosk(id,s,up)))))]:
 [pages(0),...[['GATHERING',GATHER],['MAKING',MAKE]].map(([t,k])=>el('tm-row',group(t),el('tm-row-stalls',k.map(id=>kiosk(id,s,up)))))];

// ---- Your items: every stall's shelf of yours on one wall ----
const bayHead=(o,up)=>el('trade-shelf-head tm-bay-head',pic('Skills/'+o.id,'tm-bay-icon'),tx(o.n.toUpperCase(),'trade-shelf-title'),tx(o.rate?`+${o.rate*100}%${up?' over the shop':''}`:"shop's price",'trade-shelf-note '+(o.rate?'good':'')),
 o.held.length>1&&o.rate>0&&btn(up?'Sell all':`Sell all  ·  ${short(pays(o))}g`,'btn-danger btn-small tm-sell-all'));
const sellWall=(s,up)=>{const all=yours(),low=all.filter(o=>!o.rate),n=low.reduce((t,o)=>t+o.held.length,0);
 return el('trade-stall tm-yours',el('trade-shadow'),el('trade-wall'),el('carousel trade-goods',el('carousel-track'),el('carousel-fade fade-end'),el('carousel-chevron chevron-end',pic('Ui/chevron_down','chevron-icon'))),el('trade-post left'),el('trade-post right'),el('trade-beam'),
  el('trade-counter',el('trade-counter-front'),el('trade-counter-top'),card('muted trade-rank tm-fold',up?[tx(`${n} more at the shop's price`,'tm-fold-t'),tx(low.map(o=>o.n).join(', '),'tm-fold-who'),pic('Ui/chevron_down','tm-chev')]:tx('Stalls pay more as you rank up in their skill: +25%, then +50%','tm-fold-who'))))};
const fillWall=(a,s,up)=>{const W=a.querySelector('.trade-goods').offsetWidth-20,wide=up?82:102,track=a.querySelector('.trade-goods>.carousel-track'),list=yours().filter(o=>!up||o.rate);
 const least=(o,i)=>i?0:o.rate?270:204,shelf=bays=>el('trade-shelf tagged',el('trade-board'),el('trade-on-shelf tm-bays',bays.map(([o,k,first])=>{const e=el('tm-bay',first&&bayHead(o,up),el('tm-bay-items',k.map(g=>{const i=item(g,s,o);if(up)i.style.width=Math.floor(W/5)+'px';return i})));if(!up)e.style.minWidth=Math.max(k.length*wide,least(o,!first))+'px';else e.style.width='100%';return e})));
 const fit=up?5:Math.floor(W/wide),gap=18,out=[];let row=[],used=0;
 for(const o of list)for(let i=0;i<o.held.length;i+=fit){const k=o.held.slice(i,i+fit),need=up?W:Math.max(k.length*wide,least(o,i))+gap;if(row.length&&used+need-gap>W){out.push(row);row=[];used=0}row.push([o,k,!i]);used+=i?W:need}
 if(row.length)out.push(row);track.append(...out.map(shelf))};

const back=()=>el('tm-back',pic('Ui/chevron_left','tm-chev'),tx('All stalls','tm-back-t'));
/** view: market, yours, or stall. s: {id, pick, sell, look, lot}. */
window.market=async(into,view,s,w,h,up)=>{const o=stallOf(s.id),slim=!up&&w-48<1050,bg=el('page-scene');S(bg,{opacity:.6,background:`url(${await scene(s.look||'day',up)}) 50% 100%/cover`});
 const main=view=='market'?market(s,up):view=='yours'?[pages(1),sellWall(s,up)]:[stall(s,o,up)],alone=up&&view=='market';
 const body=el(`trade-body ${slim?'slim':''}`,el('trade-main tm-main',main),!alone&&el('trade-side',booth(s,o,up,slim))),a=el(`app theme_stone tm ${view} ${up?'portrait':''}`,el('content',el('panel trade-panel page-living',bg,head(),body)));
 S(a,{position:'relative',width:w+'px',height:h+'px',flexShrink:0,overflow:'hidden',backgroundColor:'var(--bg)'});S(a.firstChild,{flexGrow:1});into.append(a);await document.fonts.ready;
 if(view=='stall'){fillGoods(a,s,o,up,slim);a.querySelector('.trade-stall').append(back())}if(view=='yours')fillWall(a,s,up);
 const goods=a.querySelector('.trade-goods');if(goods&&goods.firstChild.offsetHeight>goods.offsetHeight+1)goods.classList.add('more-after');
 for(const e of a.querySelectorAll('div'))await tinted(e);await paint(a);
 const out=[],b=e=>e.getBoundingClientRect(),A=b(a);if(goods)out.push(`goods ${goods.firstChild.offsetHeight} in ${goods.offsetHeight}`);
 a.querySelectorAll('.lb').forEach(e=>{if(e.offsetWidth&&e.scrollWidth>e.clientWidth+1)out.push('cut: '+e.textContent)});
 a.querySelectorAll('.tm-stall,.trade-deal,.tm-pages').forEach(e=>{const r=b(e);if(r.bottom>A.bottom-4||r.right>A.right-4)out.push('off the page: '+e.textContent.slice(0,30))});
 a.querySelectorAll('.tm-sign').forEach(e=>{const r=b(e),p=b(e.parentNode);if(r.right>p.right||r.left<p.left)out.push('sign too wide: '+e.textContent);const t=e.parentNode.querySelector('.tm-rate');if(t&&up&&b(t).left<r.right+2)out.push('tag on sign: '+e.textContent)});
 a.querySelectorAll('.tm-shelves').forEach(e=>{if(e.scrollHeight>e.clientHeight+1)out.push('shelves over by '+(e.scrollHeight-e.clientHeight))});
 a.querySelectorAll('.tm-bay-head').forEach(e=>{const k=[...e.children].map(b);for(let i=1;i<k.length;i++)if(k[i].left<k[i-1].right+2)out.push('bay head too tight: '+e.textContent)});return out};

const st=document.createElement('style');st.textContent=css(`
.tm .trade-main.tm-main { flex-direction: column; }
.tm-pages { flex-direction: row; flex-shrink: 0; height: 38px; width: 430px; align-self: center; margin-bottom: 6px; border-width: 1px; border-color: var(--gold-dark); background-color: var(--panel); }
.tm-page { flex: 1 1 0; display: flex; flex-direction: row; align-items: center; justify-content: center; font-size: 14px; -unity-font-style: bold; color: var(--text-dim); }
.tm-page.on { background-color: var(--panel-3); color: var(--gold-bright); box-shadow: inset 0 0 0 1px var(--gold); }
.tm-worth { flex-direction: row; align-items: center; margin-left: 8px; padding: 1px 6px; }
.tm-worth-coin { width: 14px; height: 14px; margin-right: 3px; }
.tm-worth-n { line-height: 14px; }
.tm-chev { width: 16px; height: 16px; flex-shrink: 0; }
.tm-back { position: absolute; left: 14px; top: 18px; flex-direction: row; align-items: center; height: 38px; padding: 0 12px 0 6px; background-color: var(--panel); border-width: 1px; border-color: var(--gold-dark); }
.tm-back-t { margin-left: 3px; font-size: 13px; -unity-font-style: bold; color: var(--text); white-space: nowrap; }
.tm-group { flex-direction: row; align-items: center; justify-content: center; height: 22px; flex-shrink: 0; }
.tm-group-t { font-size: 13px; -unity-font-style: bold; letter-spacing: 2.5px; color: var(--gold-bright); text-shadow: 0 1px 0 #000, 0 0 4px #000, 0 0 4px #000; margin: 0 10px; }
.tm-gem { width: 7px; height: 7px; transform: rotate(45deg); background-color: var(--gold); }
.tm-row { flex: 1 1 0; }
.tm-row-stalls { flex: 1 1 0; flex-direction: row; margin-right: 8px; }
.tm-stall { flex: 1 1 0; margin: 0 4px 10px 4px; }
.tm-wall { position: absolute; left: 4px; right: 4px; top: 12px; bottom: 4px; background-image: resource("Art/Ui/stall_wall"); background-size: 360px 288px; background-repeat: repeat; }
.tm-post { position: absolute; top: 18px; bottom: 0; width: 10px; background-image: resource("Art/Ui/stall_post"); background-size: 10px 92px; background-repeat: repeat-y; }
.tm-post.left { left: 0; }
.tm-post.right { right: 0; }
.tm-awning { position: absolute; left: -3px; right: -3px; top: 0; height: 54px; overflow: hidden; }
.tm-awning > .trade-awning-dye, .tm-awning > .trade-awning-cloth { top: auto; height: 64px; background-size: 48px 64px; background-position: center top; }
.tm-sign { position: absolute; align-self: center; top: 6px; height: 32px; flex-direction: row; align-items: center; padding: 0 9px 0 5px; background-image: resource("Art/Ui/stall_sign");
  -unity-slice-left: 4; -unity-slice-top: 2; -unity-slice-right: 4; -unity-slice-bottom: 2; -unity-slice-scale: 2px; }
.tm-sign-icon { width: 24px; height: 24px; margin-right: 4px; flex-shrink: 0; }
.tm-sign-name { font-size: 12px; -unity-font-style: bold; color: var(--parchment-light); text-shadow: 0 1px 0 rgba(0,0,0,0.9); white-space: nowrap; }
.gold-tag.small.tm-rate { position: absolute; align-self: center; top: 33px; margin: 0; }
.tm-shelves { position: absolute; left: 10px; right: 10px; top: 56px; bottom: 4px; }
.tm-shelf { flex: 1 1 0; justify-content: flex-end; padding-bottom: 17px; }
.tm-on { flex-direction: row; justify-content: center; }
.tm-crate { flex: 0 1 50%; max-width: 84px; height: 90px; padding: 0 2px; justify-content: flex-end; align-items: center; }
.tm-good { position: absolute; left: 50%; top: 4px; width: 56px; height: 56px; margin-left: -28px; }
.tm-crate.out .tm-good { display: none; }
.tm-crate-front { align-self: stretch; height: 42px; align-items: center; justify-content: center; background-image: resource("Art/Ui/stall_crate_small");
  -unity-slice-left: 5; -unity-slice-top: 0; -unity-slice-right: 5; -unity-slice-bottom: 0; -unity-slice-scale: 3px; }
.tm-crate.selected > .tm-crate-front { background-image: resource("Art/Ui/stall_crate_small_on"); }
.tm-crate.selected .trade-crate-edge { border-color: var(--gold-bright); }
.tm-crate.out { opacity: 0.55; }
.tm-more { font-size: 14px; -unity-font-style: bold; color: var(--gold-bright); text-shadow: 0 1px 2px #000; }
.tm-yours .trade-goods { top: 9px; }
.tm-yours .trade-goods > .carousel-track { padding-top: 6px; }
.tm-yours > .trade-post { top: 6px; }
.tm-yours > .trade-wall { top: 6px; }
.tm-bays { align-items: flex-end; }
.tm-bay { margin-right: 18px; }
.tm-bay-items { flex-direction: row; padding-top: 12px; }
.tm .tagged > .tm-bays { padding-top: 0; }
.tm .tm-bay-head { justify-content: flex-start; padding: 0 0 0 4px; height: 30px; margin: 0; }
.tm-bay-icon { width: 24px; height: 24px; margin-right: 6px; flex-shrink: 0; }
.tm .tm-bay-head > .trade-shelf-note { margin-left: 8px; }
.app .btn.btn-danger.btn-small.tm-sell-all { height: 26px; margin: 0 0 0 14px; border-radius: 0; padding: 0 10px; }
.banner-card.trade-rank.tm-fold { width: 460px; justify-content: center; }
.tm-fold-t { font-size: 13px; -unity-font-style: bold; color: var(--text); }
.tm-fold-who { font-size: 12px; color: var(--text-dim); }
.portrait .tm-pages { width: auto; align-self: stretch; }
.portrait .tm-street { flex: 1 1 0; flex-direction: row; }
.portrait .tm-side { flex: 1 1 0; }
.portrait .tm-stall { margin: 0 3px 7px 3px; }
.portrait .tm-awning { height: 34px; }
.portrait .tm-awning > .trade-awning-dye, .portrait .tm-awning > .trade-awning-cloth { height: 64px; }
.portrait .tm-sign { align-self: flex-start; left: 6px; top: 3px; height: 26px; }
.portrait .tm-sign-icon { width: 20px; height: 20px; }
.portrait .tm-sign-name { font-size: 13px; }
.portrait .gold-tag.small.tm-rate { align-self: flex-end; right: 6px; top: 6px; }
.portrait .tm-shelves { top: 28px; bottom: 3px; }
.portrait .tm-shelf { padding-bottom: 11px; }
.portrait .tm-shelf > .trade-board { height: 12px; background-size: 152px 12px; }
.portrait .tm-crate { flex: 0 0 25%; max-width: none; height: 50px; }
.portrait .tm-good { width: 38px; height: 38px; top: 0; margin-left: -19px; }
.portrait .tm-crate-front { height: 24px; -unity-slice-scale: 2px; }
.portrait .tm-more { font-size: 13px; }
.portrait .tm-wall { background-size: 240px 192px; }
.portrait .tm-back { left: 8px; top: 16px; height: 36px; padding-right: 10px; }
.portrait .tm-bay { margin-right: 0; }
.portrait .tm-bay-head { height: 34px; }
.app.portrait .btn.btn-danger.btn-small.tm-sell-all { margin-left: auto; height: 30px; }
.portrait .banner-card.trade-rank.tm-fold { width: 100%; justify-content: flex-start; padding: 8px 12px; }
.portrait .tm-fold-who { margin-left: 8px; flex-grow: 1; }
`);document.head.append(st)})();
