// The Daily tasks page (DailyPanel.cs) with the game's own USS (slayer/built.js: mount, paint, misfits): today's plain look, and the board.
(()=>{
const el=(c,...k)=>{const e=document.createElement('div');e.className=c;k.flat(9).forEach(x=>x&&e.append(x));return e},tx=(t,c='')=>{const e=el('lb '+c);e.textContent=t;return e},st=(e,s)=>{Object.assign(e.style,s);return e};
const pic=(p,c='')=>st(el('sprite '+c),{backgroundImage:`url("${p[0]=='/'?p:'/Assets/Resources/Art/'+p}.png")`});
const btn=(t,c)=>el('btn '+c,tx(t,'btn-text')),well=(p,c)=>el('banner-well '+c,pic(p,'banner-well-sprite'));
const bar=(p,k)=>{const f=el('bar-fill');f.style.width=p*100+'%';return el('bar '+k,f)},ribbon=(t,c)=>el('ribbon '+c,el('ribbon-roll left'),el('ribbon-roll right'),btn(t,'btn-primary'));
const head=(t,col)=>el('banner-head',el('banner-head-row',el('banner-head-side left',el('banner-frame banner-head-frame',pic('Skills/daily','banner-frame-sprite')),el('banner-head-slot left'),el('banner-head-rule',el('banner-head-rule-line'),el('banner-head-rule-diamond'))),el('wood-plank banner-head-plank',tx(t,'wood-plank-text')),el('banner-head-side right',el('banner-head-rule right',el('banner-head-rule-diamond'),el('banner-head-rule-line')),el('banner-head-slot right'))),el('banner-head-col',col));
// [art, task, progress, how far, state]
const TASKS=[['Skills/crafting','Train Crafting for 30 min',['0s / 30 min','12 min / 30 min','30 min / 30 min']],['Items/coins','Earn 3,300 coins from selling',['0 / 3,300','1,240 / 3,300','3,300 / 3,300']],['Items/bark_silver','Gather 110 Silverbark',['0 / 110','64 / 110','110 / 110']]],FAR=[0,.4,1];
const STATES={now:['go','claimed','new'],ready:['ready','claimed','go'],all:['claimed','claimed','claimed']};
const LONG=[['Skills/inscription','Train Inscription for 30 min'],['Items/bark_silver','Make 1,250 Enchanted Starsteel Arrows'],['Monsters/frost_giant','Defeat 140 Frost Giants']];
function daily(host,w,h,up,o){const board=!o.today,s=STATES[o.state],n=s.filter(x=>x=='claimed').length,inner=w-(up?20:48),cols=board&&!up&&inner>=1056;
 const rows=TASKS.map((t,i)=>{const k=s[i],done=k=='ready'||k=='claimed',v=k=='new'?0:done?2:1,[a,name]=o.long?LONG[i]:t;
  const col=el('header-col daily-task-col',tx(name,'daily-task-name'),bar(o.long?.5:[FAR[v],v==1?[.4,.38,.58][i]:0][+(v==1)],'daily-bar'),el('row daily-meta',tx(o.long?'625 / 1,250':t[2][v],'daily-progress'),(!board||done)&&tx('\u00a0\u00a0·\u00a0\u00a0'+(k=='claimed'?'claimed ':'+')+'1,630 coins','daily-reward')),o.long&&i==1&&tx('Out of Enchanted Starsteel Arrowheads: gather more to keep going','danger-text small daily-missing'));
  return el(`banner-card daily-task dim ${i==1?'daily-task-mid':''} ${k=='go'||k=='new'?'':k}`,el('banner-card-frame'),pic('Ui/note_pin_'+i,'daily-pin'),well(a,'daily-well'),col,k=='ready'&&ribbon('CLAIM','small daily-ribbon'),!board&&k!='ready'&&btn(k=='claimed'?'Done':'Claim','btn-secondary btn-small daily-claim '+(k=='claimed'?'done':'disabled')),
   board&&!done&&el('daily-pay',pic('Items/coins','daily-pay-icon'),tx('+1,630','daily-pay-text')),board&&k=='claimed'&&tx('DONE','daily-stamp'))});
 const can=n==3,bonus=el('row daily-bonus',pic('Items/coins','daily-bonus-icon'),el('daily-seals',s.map(k=>el('daily-seal '+(k=='claimed'?'on':'')))),tx(board?(can?'All 3 done':'Finish all 3 for a bonus'):'Finish all 3 for a bonus of 3,260 coins','daily-bonus-text'),
  board?tx('+3,260 coins','daily-bonus-pay'):btn('Claim bonus','btn-small daily-claim '+(can?'btn-primary':'btn-secondary disabled')),board&&can&&ribbon('CLAIM','small daily-ribbon'));
 const hd=head('DAILY TASKS',tx('New tasks in 1h 14m','dim small daily-reset')),body=el('daily-body',el('daily-list',rows),bonus);
 const scrap=(i,x,y,right)=>{const z=SCRAPS[i];return st(pic('/mockups/daily-board/art/scrap_'+i,'daily-scrap'),{width:z[0]*3+'px',height:z[1]*3+'px',top:y+'px',[right?'right':'left']:x+'px',backgroundSize:'100% 100%'})};
 const cork=board&&el('daily-cork '+(cols?'wide':up?'':'strips'),el('daily-frame'),cols&&[scrap(0,60,30),scrap(1,147,39),scrap(2,222,28),scrap(3,222,32,1),scrap(4,138,38,1),scrap(5,57,29,1)],hd,body,up&&h>=720&&el('daily-scraps',[0,1,3,4,2].map((i,k)=>scrap(i,0,[2,6,0,5,1][k]))));
 const a=el('app theme_stone '+(up?'portrait':''),st(el('content',el(`panel daily-panel ${board?'daily-living':''} ${cols?'daily-columns':''}`,board?cork:[hd,el('carousel panel-scroll',el('carousel-track',body))])),{width:w+'px',height:h+'px',flexGrow:0,flexShrink:0,overflow:'hidden'}));
 a.style.cssText='position:relative;font:400 15px/1.21 Inter,sans-serif;color:var(--text)';host.replaceChildren(a);return a}
let SCRAPS;
async function pages(at){SCRAPS=SCRAPS||await Promise.all([0,1,2,3,4,5].map(i=>new Promise(r=>{const m=new Image();m.onload=()=>r([m.width,m.height]);m.src=`/mockups/daily-board/art/scrap_${i}.png`})));
 const host=await mount(at);window._extra=window._extra||await(await fetch('/mockups/daily-board/page.css')).text();const s=document.createElement('style');s.textContent=window._extra;host.parentNode.insertBefore(s,host);return host}
// The game's frame round the page: the kit's, with Daily tasks picked in the sidebar.
const screen=body=>page('daily',['Items/log_oak','Woodcutting: Oak Tree',62],body).replace(/#c2483f(?=")/,'#79a85a').replace('click to attack sooner','click to work faster').replace(/<div class="ib"><img src="daily.png">.*?<\/div>/,'').replace('>fighting<','><')
 .replace(/(<span>Shop<\/span><span class="chipx"><\/span><\/div>)/,`$1<div class="ent sel"><div class="tile"><img src="daily.png" style="width:20px;height:20px"></div><span>Daily tasks</span><span class="chipx"></span></div>`);
Object.assign(window,{daily,pages,screen})})();
