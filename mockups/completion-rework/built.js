// The completion log as built (CompletionPanel.cs), laid out with the game's own USS and art: Assets' .uss read and turned into
// CSS, the tile sizes read from the panel's code. Pictures: node built-shot.js. Hash: pick|state|kind|width|height|chapter
//   pick: an entry id, "" = the contents page; state: going, new (0%), missing (only the missing ones); kind: wide, tall-list, tall-entry
const UI='/Assets/Resources/UI/',ART='/Assets/Resources/Art/',CS='/Assets/Scripts/Game/UI/Panels/CompletionPanel.cs';
async function uss(){let s='';for(const l of(await(await fetch(UI+'Styles/order.txt')).text()).split('\n'))if(l&&l[0]!='#')s+=(await(await fetch(UI+'Styles/'+l+'.uss')).text()).replace(/\/\*[\s\S]*?\*\//g,'')+'\n';return s}
const css=s=>s.replace(/resource\("([^"]+)"\)/g,'url("/Assets/Resources/$1.png")').replace(/-unity-font-style:\s*bold/g,'font-weight:700').replace(/-unity-font-style:\s*italic/g,'font-style:italic').replace(/-unity-font-style:\s*normal/g,'font-weight:400').replace(/-unity-text-align:\s*\w+-(left|center|right)/g,'text-align:$1').replace(/-unity-background-image-tint-color/g,'--tint').replace(/-unity-slice-(left|top|right|bottom|scale)/g,'--s-$1').replace(/-unity-background-scale-mode:[^;}]+/g,'').replace(/\bLabel\b/g,'.lb').replace(/translate:\s*([-\w.]+) ([-\w.]+)/g,(m,a,b)=>`translate:${/[a-z%]/.test(a)?a:a+'px'} ${/[a-z%]/.test(b)?b:b+'px'}`);
const BASE='div{display:flex;flex-direction:column;box-sizing:border-box;position:relative;flex-shrink:1;min-width:0;min-height:0;border:0 solid transparent;background-size:100% 100%;image-rendering:pixelated;--tint:none;--s-left:0;--s-top:0;--s-right:0;--s-bottom:0;--s-scale:1px}.lb{display:block;line-height:1.21;font-family:"Liberation Sans",Arial,sans-serif}*{transition:none!important}.carousel-track>div>div{flex-shrink:0}';
const el=(c,...k)=>{const e=document.createElement('div');e.className=c;k.flat(9).forEach(x=>x&&e.append(x));return e},tx=(t,c='')=>{const e=el('lb '+c);e.textContent=t;return e};
const pic=(p,c)=>{const e=el('sprite '+c);e.style.backgroundImage=`url("${ART+p}.png")`;return e};
const ink=(a,t,b,c='')=>el(c+' book-btn clickable',a&&pic('Ui/'+a,'book-chevron'),tx(t,'book-btn-text'),b&&pic('Ui/'+b,'book-chevron after')),chev=()=>pic('Ui/chevron_right','book-chevron');
const heading=(t,n)=>el('book-heading',tx(t.toUpperCase(),'book-heading-text'),n!=null&&tx(n,'book-count'),el('book-heading-line'));
const [PICK,STATE,KIND,W0,H0,CHAP]=decodeURIComponent(location.hash.slice(1)||'sapphire|going|wide').split('|'),TALL=KIND!='wide',W=+W0||(TALL?400:1230),H=+H0||(TALL?760:752);
const CH=Object.keys(TITLES),ICON={Materials:'Items/ore_gold',Food:'Items/apple',Weapons:'Skills/melee',Armour:'Skills/gear',Skilling:'Items/outfit_woodcutting',Magic:'Skills/magic',Home:'Skills/home',Curios:'Items/bird_nest',Pets:'Skills/pets',Monsters:'Skills/combat'};
if(STATE=='new')for(const k in DATA.ch)DATA.ch[k].forEach(e=>e[2]=0);
const got=k=>DATA.ch[k].filter(e=>e[2]).length,all=k=>DATA.ch[k].length,G=CH.reduce((s,k)=>s+got(k),0),T=CH.reduce((s,k)=>s+all(k),0),PCT=Math.floor(G/T*100)+'%';
const at=CH.find(k=>DATA.ch[k].some(e=>e[0]==PICK)),OPEN=CHAP||at||'Materials',DIR=k=>k=='Pets'?'Pets/':k=='Monsters'?'Monsters/':'Items/';
/** CompletionPanel.BuildPage and BuildContents. */
function entry(id,has){const p=PAGES[id],secret=!has&&p.kind!='Monster',show=has?3:6;
 return[el('album-card '+(has?'found':'missing'),pic((p.kind=='Pet'?'Pets/':p.kind+'s/')+id,'album-card-sprite'),tx(has?'LOGGED':'NOT YET','album-stamp')),tx(secret?'???':p.name,'album-name'),
 !secret&&tx(p.text,'book-flavour'),!secret&&el('album-facts',p.facts.map((f,i)=>el('album-fact '+(i?'':'first'),tx(f[1].toUpperCase(),'book-fact-label'),tx(f[0],'book-fact-value')))),
 heading(p.kind=='Item'?'Where to get it':'Where to find it',p.kind=='Item'?p.ways.length+(p.ways.length==1?' way':' ways'):null),
 p.ways.slice(0,show).map(w=>{const l=w[2];return el('book-line album-way '+(l?'clickable':'plain'),l&&pic(l,'album-way-icon'),tx(w[0],'book-line-name'),w[1]!=null&&tx(w[1],'book-line-note'),l&&chev())}),
 p.ways.length>show&&tx(`+${p.ways.length-show} more${secret?'':' in the wiki'}`,'album-more'),
 p.kind=='Monster'&&[heading('What it drops',p.drops.length),el('album-drops',p.drops.map(d=>pic('Items/'+d,'album-drop wiki-name')))],!secret&&ink(null,'Open in wiki',null,'album-wiki')]}
const contents=()=>[tx(PCT+' complete','album-name album-contents-title'),tx(`${G} of ${T} logged.${G?'':' Everything you find gets a place in here.'}`,'book-flavour'),heading('Contents'),CH.map(k=>el('album-chapter clickable',pic(ICON[k],'album-way-icon'),tx(TITLES[k],'album-chapter-name'),el('book-dots'),tx(`${got(k)} / ${all(k)}`,'album-chapter-count '+(got(k)==all(k)?'good-text':'')),chev()))];
/** Tinted and sliced backgrounds, drawn once per element as Unity draws them. */
async function paint(root){const L={},load=u=>L[u]=L[u]||new Promise(r=>{const i=new Image();i.onload=()=>r(i);i.onerror=()=>{console.error('missing '+u);r(null)};i.src=u});
 for(const e of root.querySelectorAll('div')){const c=getComputedStyle(e),u=/url\("([^"]+)"\)/.exec(c.backgroundImage);if(!u||c.backgroundRepeat=='repeat-x')continue;const i=await load(u[1]);if(!i)continue;const t=c.getPropertyValue('--tint').trim(),v=n=>parseFloat(c.getPropertyValue('--s-'+n))||0;const sl=[v('left'),v('top'),v('right'),v('bottom')],k=v('scale')||1;
  if((!t||t=='none')&&!sl.some(x=>x))continue;const w=e.offsetWidth,h=e.offsetHeight;if(!w||!h)continue;
  const src=document.createElement('canvas');src.width=i.width;src.height=i.height;const g=src.getContext('2d');let alpha=1;g.drawImage(i,0,0);
  if(t&&t!='none'){const d=document.createElement('div');d.style.color=t;e.append(d);const m=getComputedStyle(d).color.match(/[\d.]+/g).map(Number);d.remove();alpha=m[3]==null?1:m[3];g.globalCompositeOperation='multiply';g.fillStyle=`rgb(${m[0]},${m[1]},${m[2]})`;g.fillRect(0,0,i.width,i.height);g.globalCompositeOperation='destination-in';g.drawImage(i,0,0)}
  const cv=document.createElement('canvas');cv.width=w*2;cv.height=h*2;const x=cv.getContext('2d');x.scale(2,2);x.imageSmoothingEnabled=false;x.globalAlpha=alpha;const[l,T,r,b]=sl;
  if(sl.some(q=>q)){const X=[[0,l,0,l*k],[l,i.width-l-r,l*k,w-(l+r)*k],[i.width-r,r,w-r*k,r*k]],Y=[[0,T,0,T*k],[T,i.height-T-b,T*k,h-(T+b)*k],[i.height-b,b,h-b*k,b*k]];
   for(const a of X)for(const q of Y)if(a[1]&&q[1])for(let p=0;p<a[3];p+=a[1]*k)for(let o=0;o<q[3];o+=q[1]*k){const cw=Math.min(a[1],(a[3]-p)/k),ch=Math.min(q[1],(q[3]-o)/k);x.drawImage(src,a[0],q[0],cw,ch,a[2]+p,q[2]+o,cw*k,ch*k)}}
  else x.drawImage(src,0,0,w,h);e.style.backgroundImage=`url(${cv.toDataURL()})`;e.style.backgroundSize='100% 100%'}}
/** What doesn't fit: text wider than its box or wrapped where it should be one line, and anything past the paper or the panel. */
function faults(app){const out=[],box=e=>e.getBoundingClientRect();app.querySelectorAll('.lb').forEach(e=>{if(e.offsetParent&&e.scrollWidth>e.clientWidth+1)out.push('cut: '+e.textContent);
  if(e.matches('.book-tab-text,.book-count,.book-heading-text,.book-btn-text,.album-stamp,.book-fact-value,.book-fact-label,.book-page-count,.album-chapter-count,.album-chapter-name,.album-ribbon-pct,.wood-plank-text')&&e.offsetHeight>parseFloat(getComputedStyle(e).fontSize)*1.21+3+e.offsetHeight-e.clientHeight+parseFloat(getComputedStyle(e).paddingTop)*2)out.push('wraps: '+e.textContent)});
 app.querySelectorAll('.book-leaf').forEach(p=>{if(!p.offsetWidth)return;const a=box(p);p.querySelectorAll('.lb,.album-tile,.book-btn,.book-line').forEach(e=>{const b=box(e);if(b.width&&!e.closest('.blank')&&(b.right>a.right-24||b.left<a.left+18||(b.bottom>a.bottom-24&&!e.closest('.carousel'))))out.push('past the page: '+(e.textContent||e.className))})});
 app.querySelectorAll('.book-tab').forEach(e=>{if(box(e).right>box(app).right||e.offsetWidth<24)out.push('tab squeezed: '+e.textContent)});return[...new Set(out)]}
window.ready=(async()=>{const st=document.createElement('style'),code=await(await fetch(CS)).text(),num=n=>+new RegExp(n+' = (\\d+)').exec(code)[1];st.textContent=BASE+css(await uss());document.head.append(st);
 const list=DATA.ch[OPEN].filter(e=>STATE!='missing'||!e[2]),has=at&&DATA.ch[at].find(e=>e[0]==PICK)[2],page=el('album-page',PICK?entry(PICK,has):contents()),grid=el('album-grid'),fill=el('bar-fill');fill.style.width=got(OPEN)/all(OPEN)*100+'%';
 const head=heading(TITLES[OPEN],`${got(OPEN)} / ${all(OPEN)}`);head.children[1].classList.add('album-count');head.append(ink(null,'Missing only',null,'album-filter '+(STATE=='missing'?'selected':'')));
 const label=tx('','book-page-count'),back=ink('chevron_left','Back'),next=ink(null,'Next','chevron_right');
 const app=el('app '+(TALL?'portrait':''),el('content',el('panel completion-panel',
  el('book '+(KIND=='tall-entry'?'reading':''),el('book-leaf book-left',head,el('bar album-bar '+(got(OPEN)==all(OPEN)?'complete':''),fill),grid,el('book-turn',back,label,next)),
   el('book-leaf book-right',el('book-nav',ink('chevron_left','Back to the list',null,'book-to-list')),el('carousel panel-scroll book-scroll',el('carousel-track',page)))),
  el('book-tabs',CH.map(k=>el(`book-tab album-tab-${k.toLowerCase()} ${k==OPEN?'selected':''}`,pic(ICON[k],'book-tab-icon'),el('album-tab-col',tx(k,'book-tab-text'),tx(`${got(k)} / ${all(k)}`,'book-tab-text album-tab-count'))))),
  el('book-title wood-plank',tx('COMPLETION LOG','wood-plank-text')),el('album-ribbon',tx(PCT,'album-ribbon-pct'),tx('of all','album-ribbon-note')))));
 app.style.cssText=`position:relative;width:${W}px;height:${H}px;overflow:hidden;background:none`;document.body.append(app);await document.fonts.ready;
 // CompletionPanel.FitTiles and BuildTiles
 if(KIND!='tall-entry'){const c=getComputedStyle(grid),w=grid.clientWidth-parseFloat(c.paddingLeft),h=grid.clientHeight-parseFloat(c.paddingTop),P=TALL?'PortraitTile':' Tile';
  const cols=Math.max(1,Math.floor((w+.5)/num(P+'W'))),rows=Math.max(1,Math.floor((h+.5)/num((TALL?'PortraitTile':' Tile')+'H'))),n=cols*rows,i0=Math.max(0,list.findIndex(e=>e[0]==PICK)),pages=Math.max(1,Math.ceil(list.length/n)),pg=Math.floor(i0/n),end=Math.min(list.length,(pg+1)*n);
  for(let i=pg*n;i<end;i+=cols){const row=el('album-row');for(let j=i;j<i+cols;j++){const e=list[j];row.append(j<end?el(`album-tile clickable ${e[2]?'found':'missing'} ${e[0]==PICK?'picked':''}`,pic(DIR(OPEN)+e[0],'album-sprite'),el('album-pick',el('album-pick-diamond'))):el('album-tile blank'))}grid.append(row)}
  if(!list.length)grid.append(tx('Nothing missing here.','book-none'));label.textContent=`Page ${pg+1} of ${pages}`;for(const[b,off]of[[back,!pg],[next,pg==pages-1]])if(off)b.style.opacity=.4;window.fit=`${cols}x${rows}, tiles ${grid.querySelector('.album-tile')?.offsetWidth} wide`}
 const out=faults(app);
 if(STATE!='sweep'){await paint(app);await new Promise(r=>setTimeout(r,60));const sc=app.querySelector('.carousel');if(page.offsetHeight>sc.clientHeight+1&&sc.clientHeight)window.fit+=`, page scrolls ${page.offsetHeight-sc.clientHeight}`}
 else for(const id in PAGES)for(const f of PAGES[id].kind=='Pet'||PAGES[id].facts.length?[1,0]:[0]){page.replaceChildren(...entry(id,f).flat(9).filter(Boolean));for(const x of faults(app))out.push(id+(f?'':' missing')+': '+x);if(f&&page.offsetHeight>(window.tallest||0)){window.tallest=page.offsetHeight;window.fit=`tallest found page ${id} ${page.offsetHeight} of ${app.querySelector('.carousel').clientHeight}`}}
 return out})();
