// A skill page's groups as a row of tiles, laid out with the game's own USS; the kit (first and last lines) is mockups/philters/page.js's. New styles: tabs.css.
(()=>{
const UI='/Assets/Resources/UI/',ART='/Assets/Resources/Art/',HERE='/mockups/group-tabs/';
async function uss(){const l=(await(await fetch(UI+'Styles/order.txt')).text()).split('\n').filter(l=>l&&l[0]!='#');return(await Promise.all(l.map(async f=>(await(await fetch(UI+'Styles/'+f+'.uss')).text()).replace(/\/\*[\s\S]*?\*\//g,'')))).join('\n')}
const css=s=>s.replace(/:root/g,':host').replace(/(^|[\s,}])Label(?=[\s,{])/g,'$1.lb').replace(/resource\("([^"]+)"\)/g,'url("/Assets/Resources/$1.png")').replace(/-unity-font-style:\s*bold/g,'font-weight:700').replace(/-unity-font-style:\s*normal/g,'font-weight:400').replace(/-unity-font-style:\s*italic/g,'font-style:italic')
 .replace(/-unity-text-align:\s*middle-(left|center|right)/g,'text-align:$1;align-content:center').replace(/-unity-text-align:\s*\w+-(left|center|right)/g,'text-align:$1').replace(/-unity-background-image-tint-color/g,'--tint').replace(/-unity-slice-(left|top|right|bottom|scale)/g,'--s-$1')
 .replace(/-unity-background-scale-mode:\s*scale-and-crop/g,'background-size:cover;background-position:center').replace(/-unity-background-scale-mode:\s*stretch-to-fill/g,'background-size:100% 100%').replace(/-unity-background-scale-mode:\s*scale-to-fit/g,'background-size:contain;background-repeat:no-repeat;background-position:center').replace(/background-repeat:\s*repeat repeat/g,'background-repeat:repeat');
const BASE='div{display:flex;flex-direction:column;box-sizing:border-box;position:relative;flex-shrink:1;min-width:0;min-height:0;border:0 solid transparent;--tint:none;--s-left:0;--s-top:0;--s-right:0;--s-bottom:0;--s-scale:1;background-repeat:no-repeat;image-rendering:pixelated;transition:none!important}.btn{justify-content:center}.btn-text{text-align:center}.icon-small{width:24px;height:24px;flex-shrink:0}.lb{display:block;line-height:1.21}';
const el=(c,...k)=>{const e=document.createElement('div');e.className=c;k.flat(9).forEach(x=>x&&e.append(x));return e},tx=(t,c='')=>{const e=el('lb '+c);e.innerHTML=t;return e},st=(e,s)=>{Object.assign(e.style,s);return e};
const src=p=>p[0]=='@'?`${HERE}art/${p.slice(1)}.png`:ART+p+'.png',pic=(p,c='')=>st(el('sprite '+c),{backgroundImage:`url("${src(p)}")`,backgroundSize:'100% 100%'});
const card=(c,...k)=>el('banner-card '+c,el('banner-card-frame'),...k),frame=(p,c)=>el('banner-frame '+c,pic(p,'banner-frame-sprite')),tag=(t,c='')=>tx(t,'gold-tag '+c),gem=c=>el('banner-gem '+c);
const btn=(k,c)=>el('btn '+c,typeof k=='string'?tx(k,'btn-text'):k),bar=(p,c,col,...k)=>{const f=el('bar-fill');f.style.width=p*100+'%';if(col)f.style.backgroundColor=col;return el('bar '+c,f,...k)};
const COLOR="#d0663c",LV=74;
const iconBtn=p=>btn([pic(p,'header-icon')],'btn-ghost header-icon-btn');
const header=()=>el('panel-header skill-header',el('row skill-header-main min-body',
 st(el('framed-portrait skill-badge',pic('Skills/smithing','framed-portrait-sprite'),el('framed-portrait-tag-row',tag('LV '+LV,'framed-portrait-tag')),el('framed-portrait-tag-row skill-badge-name-row',tag('SMITHING','skill-badge-name'))),{borderColor:COLOR}),
 el('header-col',el('row skill-xp-row',pic('Ui/icon_xp','skill-xp-icon'),tx('1,142,300 / 1,210,421','skill-xp-nums'),tx('XP','skill-xp-word'),tx('·','skill-xp-sep'),tx('68,121','skill-xp-to'),tx('to LV 75','skill-xp-next'),tx('Next level in 3h 57m','skill-xp-eta')),
  el('row skill-bars-row',el('skill-bars',bar(.6,'bar-xp',COLOR),bar(.42,'bar-skill-prof')),el('skill-header-icons',iconBtn('Ui/icon_about'),iconBtn('Ui/icon_proficiency'))),
  el('row skill-prof-row',pic('Ui/icon_proficiency','skill-prof-icon'),tx('Smithing proficiency 42%','skill-prof-text')))),
 btn([pic('Ui/chevron_up','header-fold-icon')],'btn-ghost square-fold-btn header-fold-btn'));
const sceneCard=up=>card('scene-card',st(el('work-scene'),{backgroundImage:`url("${src(up?'@scene-tall':'@scene')}")`,backgroundSize:'100% 100%'}));
const PROF=[38,31,22,29,18,26,24,35,9,14];
function node(a,i,on){const lock=a[2]>LV,act=a[0]==on;
 const c=card(`card node-card ${act?'active':''} ${lock?'locked':''}`,st(el('node-art',el('node-scene'),el('node-soil'),st(pic('Items/'+a[0],'node-sprite'),{width:'96px',height:'96px'}),el('node-corner',tx('LV '+a[2],'level-badge'),!lock&&btn('+ Queue','btn-ghost btn-small queue-add')),
   act&&el('row node-status',gem('node-status-gem'),tx('WORKING','node-status-text'))),{borderBottomColor:COLOR}),
  el('node-body',el('row node-title-row',tx(a[1],'node-title'),bar(act?.4:0,'action-timer-inline action-timer','',el('action-timer-row',el('action-timer-stat',pic('Ui/icon_time','action-timer-icon icon-time'),tx((+a[3].toFixed(1))+'s','action-timer-time')),tx('/','action-timer-sep'),el('action-timer-stat',pic('Ui/icon_xp','action-timer-icon icon-xp'),tx(`+${Math.round(a[4])} xp`,'action-timer-xp'))))),
   el('node-needs',el('row loot-head node-needs-head',tx('Needs','loot-title'),pic('Ui/chevron_right','loot-caret'))),
   bar(PROF[i]/99,'bar-proficiency proficiency-bar','',el('row proficiency-row',tx('Proficiency '+PROF[i],'proficiency-text'),pic('Ui/icon_proficiency','proficiency-tree-btn')))),
  lock&&tx('Requires level '+a[2],'lock-text'),el('node-fold',pic('Ui/chevron_up','node-fold-icon')));
 c.querySelector('.node-scene').style.setProperty('--tint',COLOR);return c}
const foldPair=()=>el('row group-fold-btns',['chevron_down','chevron_up'].map(k=>btn([pic('Ui/'+k,'group-fold-icon'),pic('Ui/'+k,'group-fold-icon')],'btn-ghost group-fold-btn square-fold-btn')));
const strip=()=>el('fold-all-strip',['chevron_down','chevron_up'].map((k,i)=>btn([pic('Ui/'+k,'fold-all-icon'),pic('Ui/'+k,'fold-all-icon')],'btn-ghost fold-all-btn square-fold-btn '+(i?'':'fold-all-btn-first'))));
const count=(g,lv)=>g.lv.filter(l=>l<=lv).length,low=g=>Math.min(...g.lv);
/** Today's folding header. */
const head=(g,lv,open,on)=>{const n=count(g,lv);return el(`node-group ${open?'open':''} ${on?'active':''} ${n?'':'locked'}`,card('muted row node-group-head',pic('Ui/chevron_right','node-group-caret'),frame('Items/'+g.icon,'node-group-frame'),tx(g.n.toUpperCase(),'node-group-title'),
 el('row node-group-count',el('node-group-count-bar',st(el('node-group-count-fill'),{width:n/g.lv.length*100+'%'})),n?tx(`${n} / ${g.lv.length}`,'node-group-count-nums'):null,tx(n?'UNLOCKED':'FROM LEVEL '+low(g),'node-group-count-word')),el('node-group-rule'),foldPair()))};
/** The new row. small (B): the picture alone. */
const tiles=(gs,lv,sel,work,small)=>el('row group-tabs '+(small?'small':''),gs.map(g=>{const n=count(g,lv);return el(`group-tab ${g.n==sel?'selected':''} ${n?'':'locked'} ${g.n==work?'working':''}`,g.n==sel&&gem('group-tab-gem'),
 g.n==work&&el('row group-tab-work',pic('Skills/smithing','group-tab-work-icon')),
 pic(g.n=='Charted Land'?'Skills/cartography':'Items/'+g.icon,'group-tab-icon'),!small&&tx(g.n,'group-tab-name'),!small&&tx(n?`${n} / ${g.lv.length}`:'LV '+low(g),'group-tab-count'),
 el('group-tab-bar',st(el('group-tab-fill'),{width:n/g.lv.length*100+'%'})))}));
const app=(host,w,h,up,...k)=>{const a=el('app theme_stone '+(up?'portrait':''),st(el('content',...k),{width:w+'px',height:h+'px',flexGrow:0,flexShrink:0,overflow:'hidden'}));a.style.cssText='position:relative;font:400 15px/1.21 Inter,sans-serif;color:var(--text)';host.replaceChildren(a);return a};
/** o.look: today | a | b; o.open: the open group, or none. */
function smithing(host,w,h,up,o){const gs=DATA.smithing,on='steel_platebody',g=gs.find(x=>x.n==o.open);
 const cards=()=>el('card-grid tab-grid',g.nodes.map((a,i)=>node(a,i,on)));
 const list=o.look=='today'?gs.map(x=>head(x,LV,false,x.n=='Steel')):[tiles(gs,LV,o.open,'Steel',o.look=='b'),o.look=='b'&&g&&head(g,LV,true,g.n=='Steel'),g&&cards()];
 const back=st(el('node-backdrop'),{opacity:.45,backgroundImage:`url("/mockups/smithing-fancy/works${up?'-tall':''}.png")`,backgroundSize:'cover',backgroundPosition:'center bottom'});
 const a=app(host,w,h,up,el('panel skill-panel',header(),sceneCard(up),el('row node-area themed',back,el('carousel panel-scroll',el('carousel-track',list)),strip())));
 const q=a.querySelector('.tab-grid');if(q&&!up){const iw=q.clientWidth-48,cols=Math.max(1,Math.floor((iw+.5)/222)),cw=Math.floor(iw/cols-10);q.querySelectorAll('.node-card').forEach(c=>c.style.width=cw+'px')}
 return a}
/** The row alone, for other skills. */
function others(host){const L=[['mining','Mining: 3 groups',62,'Core Ores'],['hunter','Hunter: 6 groups',58,'Woods'],['crafting','Crafting: 12 groups, the longest names',71,'Jewellery']];
 const a=app(host,1330,0,false,el('others',L.map(l=>[tx(l[1],'others-title'),tiles(DATA[l[0]],l[2],l[3])])));a.querySelector('.content').style.height='auto';return a}
/** Tinted and sliced backgrounds drawn once per element, as Unity draws them (slayer/built.js). */
const cache={};
async function paint(root){const ld=u=>cache[u]=cache[u]||new Promise(r=>{const i=new Image();i.onload=()=>r(i);i.onerror=()=>{console.log('missing '+u);r(null)};i.src=u}),probe=document.createElement('div');probe.style.display='none';root.append(probe);
 for(const e of root.querySelectorAll('div')){const c=getComputedStyle(e),u=/url\("([^"]+)"\)/.exec(c.backgroundImage),t=c.getPropertyValue('--tint').trim(),v=n=>parseFloat(c.getPropertyValue('--s-'+n))||0,sl=v('left')+v('top');if(!u||!(t&&t!='none'||sl))continue;
  const i=await ld(u[1]),cv=document.createElement('canvas'),w=e.clientWidth,h=e.clientHeight,k=v('scale')||1;if(!i||!w||!h)continue;cv.width=sl?w:i.width;cv.height=sl?h:i.height;const x=cv.getContext('2d');x.imageSmoothingEnabled=false;
  if(!sl)x.drawImage(i,0,0);else{const[l,T,r,b]=[v('left'),v('top'),v('right'),v('bottom')],X=[[0,l,0,l*k],[l,i.width-l-r,l*k,w-(l+r)*k],[i.width-r,r,w-r*k,r*k]],Y=[[0,T,0,T*k],[T,i.height-T-b,T*k,h-(T+b)*k],[i.height-b,b,h-b*k,b*k]];
   for(const a of X)for(const q of Y)if(a[1]&&q[1])for(let p=0;p<a[3];p+=a[1]*k){const cw=Math.min(a[1],(a[3]-p)/k);x.drawImage(i,a[0],q[0],cw,q[1],a[2]+p,q[2],cw*k,q[3])}}
  const mask=document.createElement('canvas');mask.width=cv.width;mask.height=cv.height;mask.getContext('2d').drawImage(cv,0,0);
  if(t&&t!='none'){probe.style.color=t;x.globalCompositeOperation='multiply';x.fillStyle=getComputedStyle(probe).color;x.fillRect(0,0,cv.width,cv.height);x.globalCompositeOperation='destination-in';x.drawImage(mask,0,0)}
  e.style.backgroundImage=`url(${cv.toDataURL()})`;if(sl)e.style.backgroundSize='100% 100%'}probe.remove()}
async function mount(at){const sh=at.attachShadow({mode:'open'}),s=document.createElement('style'),host=document.createElement('div');
 s.textContent=BASE+(window._css=window._css||css(await uss()))+'.lb{white-space:normal}.wood-plank-text,.gold-tag,.node-title,.loot-info,.skill-xp-row .lb,.node-group-title,.node-group-count .lb,.btn-text{white-space:nowrap}'+(await(await fetch(HERE+'tabs.css')).text());sh.append(s,host);return host}
/** Labels cut off, and boxes whose contents stick out of them or the page. */
function misfits(a){const out=[],r=e=>e.getBoundingClientRect(),c=r(a.querySelector('.content')),q=s=>[...a.querySelectorAll(s)];
 q('.lb').forEach(e=>{if(!r(e).width)return;if(e.scrollWidth>e.clientWidth+1&&!e.matches('.wood-plank-text'))out.push('cut: '+e.textContent);if(r(e).right>c.right+.5||r(e).left<c.left-.5)out.push('past the page: '+e.textContent)});
 q('.banner-card,.btn,.node-body').forEach(e=>{const b=r(e);for(const k of e.children){if(getComputedStyle(k).position=='absolute'||!r(k).width)continue;const p=r(k);if(p.right>b.right+.5||p.bottom>b.bottom+.5||p.left<b.left-.5||p.top<b.top-.5)out.push(e.className.split(' ').slice(0,3).join('.')+' overflows: '+k.className.slice(0,30)+' '+(k.textContent||'').slice(0,20))}});return[...new Set(out)]}
const im=(p,a='')=>`<img src="${src(p)}" alt="" ${a}>`,cv=im('Ui/chevron_right','class="cv"');
const NAV=[['Activity',[['bank','Bank','231'],['shop','Shop','3 new'],['daily','Daily tasks','2']]],['Exploration'],['Gathering'],['Combat'],
['Processing',[['smithing','Smithing',LV,60],['cooking','Cooking',71,55],['crafting','Crafting',77,30],['fletching','Fletching',69,63],['inscription','Inscription',90,30],['herblore','Herblore',88,55],['devotion','Devotion',62,20],['construction','Construction',58,40],['arcana','Arcana',86,46]]],['Collection']];
const screen=()=>`<div id="app" style="width:1600px"><div class="top"><img class="wm" src="${src('Ui/title_wordmark')}" alt=""><span class="ib">${im('Skills/gear')}</span><span class="ib">${im('Skills/herblore')}</span><span class="ib coin">${im('Items/coins')}6.21M</span>
<div class="bc act"><span class="well">${im('Items/steel_platebody')}</span><div style="flex:1"><b>Smithing: Steel Platebody</b><em>click to work faster</em><span class="bar"><i style="width:40%;background:${COLOR}"></i></span></div><span class="stop">Stop</span></div><span class="ib">${im('Skills/appearance')}</span><span class="ib">${im('Skills/settings')}</span><span class="srch">${im('Skills/wiki')}Search the wiki...</span></div>
<div class="body left"><div class="side"><div class="sh"><span class="bc prof"><span class="face" style="flex:none">${im('Characters/player')}</span><span><b>Rovlem</b><small>Total level 1,612</small><span class="bar"><i style="width:34%;background:var(--gold)"></i></span></span></span><span class="chev"><span style="transform:scaleX(-1)">${cv}</span></span></div><span class="que"><i></i>${im('Skills/queue')}<span>QUEUE</span><small>5h 40m · 2/5</small></span>
<div class="nav">${NAV.map(g=>`<span class="gh ${g[1]?'open':''}">${cv}${g[0].toUpperCase()}<i></i></span>${(g[1]||[]).map(e=>`<span class="it ${e[3]?'sk':''} ${e[0]=='smithing'?'on':''}"><span class="ti" style="${e[3]?'border-color:'+COLOR:''}">${im('Skills/'+e[0])}</span><span class="n">${e[1]}${e[3]?`<span class="xb"><i style="width:${e[3]}%;background:${COLOR}"></i></span>`:''}</span>${e[3]?`<span class="lv"><small>LV</small><b>${e[2]}</b></span>`:`<small>${e[2]}</small>`}</span>`).join('')}`).join('')}</div>
<div class="bc dimc gains"><h6>GAINS ${cv}${im('Ui/lock')}</h6>${[['Items/steel_platebody','Steel Platebody','+18'],['Items/bar_steel','Steel Bar','+40']].map(g=>`<p>${im(g[0])}${g[1]}<b>${g[2]}</b></p>`).join('')}</div></div><div class="content" style="padding:0"><div id="at"></div></div></div></div>`;
Object.assign(window,{smithing,others,paint,mount,misfits,screen})})();
