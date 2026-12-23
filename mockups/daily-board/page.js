// The Daily tasks page as built (DailyPanel.cs: Build, Fill, PlaceBoard; keep the two in step) with the game's own USS (slayer/built.js: mount,
// paint, misfits), with Living light off.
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
function daily(host,w,h,up,o){const s=STATES[o.state],n=s.filter(x=>x=='claimed').length,can=n==3;
 const rows=TASKS.map((t,i)=>{const k=s[i],done=k=='ready'||k=='claimed',v=k=='new'?0:done?2:1,[a,name]=o.long?LONG[i]:t;
  const col=el('header-col daily-task-col',tx(name,'daily-task-name'),bar(o.long?.5:v==1?[.4,.38,.58][i]:FAR[v],'daily-bar'),el('row daily-meta',tx(o.long?'625 / 1,250':t[2][v],'daily-progress'),done&&tx('\u00a0\u00a0·\u00a0\u00a0'+(k=='claimed'?'claimed ':'+')+'1,630 coins','daily-reward')),o.long&&i==1&&tx('Out of Enchanted Starsteel Arrowheads: gather more to keep going','danger-text small daily-missing'));
  return el(`banner-card daily-task dim ${i==1?'daily-task-mid':''} ${k=='go'||k=='new'?'':k}`,el('banner-card-frame'),pic('Ui/note_pin_'+i,'daily-pin'),well(a,'daily-well'),col,k=='ready'&&ribbon('CLAIM','small daily-ribbon'),!done&&el('daily-pay',pic('Items/coins','daily-pay-icon'),tx('+1,630','daily-pay-text')),k=='claimed'&&tx('DONE','daily-stamp'))});
 const bonus=el('row daily-bonus',el('daily-seals',s.map(k=>el('daily-seal '+(k=='claimed'?'on':'')))),tx(can?'All 3 done':'Finish all 3 for a bonus','daily-bonus-text'),tx('+3,260 coins','daily-bonus-pay'),can&&ribbon('CLAIM','small daily-ribbon'));
 const hd=head('DAILY TASKS',tx('New tasks in 1h 14m','dim small daily-reset')),body=el('daily-body',el('daily-list',rows),bonus),scroll=el('carousel panel-scroll',el('carousel-track',body)),scraps=el('daily-scraps',[0,1,3,4,2].map(i=>el('daily-scrap scrap-'+i)));
 const board=el('daily-board',el('daily-board-shadow'),el('daily-board-cork'),el('daily-board-frame'),[0,1,2,3,4,5].map(i=>el(`daily-scrap scrap-${i} corner`)),scraps),root=el('panel daily-panel',board,hd,scroll);
 const a=el('app theme_stone '+(up?'portrait':''),st(el('content',root),{width:w+'px',height:h+'px',flexGrow:0,flexShrink:0,overflow:'hidden'}));
 a.style.cssText='position:relative;font:400 15px/1.21 Inter,sans-serif;color:var(--text)';host.replaceChildren(a);place(root,board,hd,scroll,body,scraps,up);return a}
// DailyPanel.PlaceBoard.
function place(root,board,hd,scroll,body,scraps,portrait){const F=Math.floor,w=root.clientWidth,h=root.clientHeight,side=!portrait&&w>=930+2*63,[x,y,z]=portrait?[14,30,34]:side?[27,63,45]:[24,42,40];
 root.classList.toggle('daily-columns',side);const width=F(portrait?w:Math.min(w,(side?930:560)+2*y));body.style.width=width-2*y+'px';scroll.style.marginBottom=z+'px';
 let height=x+hd.offsetHeight+(scroll.offsetTop-hd.offsetTop-hd.offsetHeight)+body.offsetHeight+z;const row=portrait&&w>=450&&h>=height+121;scraps.style.display=row?'flex':'none';if(row)height+=121;
 const top=portrait?0:F(Math.max(0,(h-height)/2));hd.style.marginTop=top+x+'px';st(board,{left:F((w-width)/2)+'px',top:top+'px',width:width+'px',height:Math.ceil(Math.min(height,h))+'px'})}
async function pages(at){const host=await mount(at),s=document.createElement('style');s.textContent='.daily-seal{background-size:100% 100%}';host.parentNode.insertBefore(s,host);return host} // Unity stretches a background with no size
// The game's frame round the page: the kit's, with Daily tasks picked in the sidebar.
const screen=body=>page('daily',['Items/log_oak','Woodcutting: Oak Tree',62],body).replace(/#c2483f(?=")/,'#79a85a').replace('click to attack sooner','click to work faster').replace(/<div class="ib"><img src="daily.png">.*?<\/div>/,'').replace('>fighting<','><')
 .replace(/(<span>Shop<\/span><span class="chipx"><\/span><\/div>)/,`$1<div class="ent sel"><div class="tile"><img src="daily.png" style="width:20px;height:20px"></div><span>Daily tasks</span><span class="chipx"></span></div>`);
Object.assign(window,{daily,pages,screen})})();
