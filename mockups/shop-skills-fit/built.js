// The Skills tab as built (ShopPanel.Shelves.cs), laid out with the game's own USS: read from Assets, turned into CSS, in a
// shadow root so the mockup kit's classes stay out. Used by shot.js built (pictures, and the fit check over every skill).
(()=>{
const UI='/Assets/Resources/UI/';
async function uss(){let s='';for(const l of(await(await fetch(UI+'Styles/order.txt')).text()).split('\n'))if(l&&l[0]!='#')s+=(await(await fetch(UI+'Styles/'+l+'.uss')).text()).replace(/\/\*[\s\S]*?\*\//g,'')+'\n';return s}
const css=s=>s.replace(/:root/g,':host').replace(/resource\("([^"]+)"\)/g,'url("/Assets/Resources/$1.png")').replace(/-unity-font-style:\s*bold/g,'font-weight:700').replace(/-unity-font-style:\s*normal/g,'font-weight:400')
 .replace(/-unity-text-align:\s*\w+-(left|center|right)/g,'text-align:$1').replace(/-unity-background-image-tint-color/g,'--tint').replace(/-unity-slice-(left|top|right|bottom|scale)/g,'--s-$1').replace(/-unity-background-scale-mode:[^;}]+/g,'');
// Unity's defaults: every element a column that may shrink; labels a little padded (the theme's worst case).
const BASE='div{display:flex;flex-direction:column;box-sizing:border-box;position:relative;flex-shrink:1;min-width:0;min-height:0;border:0 solid transparent;--tint:none}.lb{display:block;padding:1px 2px;line-height:1.21;font:400 14px/1.21 Inter,sans-serif}.img{background-size:contain;background-repeat:no-repeat;background-position:center;image-rendering:pixelated}';
const el=(c,...k)=>{const e=document.createElement('div');e.className=c;k.flat().forEach(x=>x&&e.append(x));return e},tx=(t,c='')=>{const e=el('lb '+c);e.textContent=t;return e};
const pic=(p,c)=>{const e=el('img '+c);e.style.backgroundImage=`url("/Assets/Resources/Art/${p}.png")`;return e};
const kicker=t=>el('kicker shop-card-kicker',el('kicker-line'),tx(t,'kicker-text'),el('kicker-line right')),rule=()=>el('banner-rule shop-card-rule',el('banner-rule-line left'),el('banner-rule-diamond'),el('banner-rule-line right'));
const ribbonB=(t,can,c)=>el('ribbon '+c+(can?'':' off'),el('ribbon-roll left'),el('ribbon-roll right'),Object.assign(tx(t,'btn '+(can?'btn-primary':'btn-secondary')),{}));
/** The tiles of a skill in a state, as BuildShelves makes them. */
function tiles(id,o){const s=SHOP[id],st=Object.assign({},DEF,o),out=[[],[],[]],cap=x=>x[0].toUpperCase()+x.slice(1);
 const status=l=>l.level?'Level '+l.level:l.lock?'Locked':l.cost+'g',mat=m=>()=>{const n=Math.min(st.bars,m[1]);return el('upgrade-mats shop-tile-mats',el('row upgrade-mat shop-tile-mat-row',pic('Items/'+m[0],'shop-mat-icon'),tx(n+' / '+m[1],'shop-tile-mat '+(n>=m[1]?'good-text':'danger-text')),tx(m[2],'shop-tile-mat-name')))};
 const tier=(list,own,name,art,verb,need)=>{const all=own>=list.length,u=list[Math.min(own,list.length-1)],l={name,title:u.n,text:u.d,art:art(u),kick:all?name.toUpperCase():'NEXT',cost:u.cost,can:!all&&u.lv<=st.lvl&&(!u.mat||st.bars>=u.mat[1])};
  if(all)l.done='ALL '+verb.toUpperCase();else if(u.lv>st.lvl){l.level=u.lv;l.lock=`Requires ${s.n} level ${u.lv}`}
  l.status=l.lock?status(l):`${own} / ${list.length} ${verb}`;l.nw=l.can&&need;
  l.mid=[rule,()=>el('shop-tier-strip',list.map((x,i)=>el('shop-tier-pip '+(i<own?'owned':i==own?'next':'locked'),el('shop-well shop-tier-well',pic(art(x),'shop-tier-icon'),i<own&&pic('Ui/icon_success','shop-tier-check')),tx(x.k=='Worker'?(i+2)+'×':x.n.split(' ')[0],'shop-tier-label'),verb=='bought'&&i==own-1&&tx('WORN','gold-tag small shop-tier-worn'))))];
  if(!all&&u.mat)l.mid.push(rule,mat(u.mat));return l};
 const line=(u,k)=>{const endless=u.max==0,after=/treatise|abundance|drill/.test(u.art),lvl=after||u.lv>st.lvl?0:st[u.k]||0,done=!endless&&lvl>=u.max,l={name:u.n.replace(s.n+' ',''),title:u.n,text:u.d,art:'Upgrades/'+u.art,cost:Array.isArray(u.cost)?u.cost[Math.min(lvl,u.cost.length-1)]:u.cost};
  if(done)l.done=u.max>1?'MAXED':'OWNED';else if(after)l.lock=u.art=='treatise'?`Requires ${s.n} ${s.kind=='Combat'?'Training':'Encyclopedia'} level 20`:u.art=='abundance'?`Requires ${s.n} Surplus level 10`:'Requires Hire a fifth worker';
  else if(u.lv>st.lvl){l.level=u.lv;l.lock=`Requires ${s.n} level ${u.lv}`}
  const rep=u.max!=1;l.kick=rep&&!done?'NEXT LEVEL':k;l.can=!l.lock&&!done;l.nw=l.can&&u.k!='Efficiency'&&!lvl;l.status=!l.lock&&rep&&!endless?`${lvl} / ${u.max}`:done?'Owned':status(l);
  if(rep){l.mid=[rule,()=>{const b=el('shop-level-track');if(!endless){const f=el('bar-fill');f.style.width=lvl/u.max*100+'%';b.append(el('bar shop-level-bar',f))}b.append(tx(endless?`Level ${lvl}  ·  no cap`:`${lvl} / ${u.max}`,'shop-level-text'));return b}];
   if(u.k=='Efficiency')l.mid.push(()=>el('row shop-card-speed',tx(s.n+' speed','shop-speed-title'),tx('×1.9','shop-speed-value')))}
  return l};
 const by=k=>s.ups.filter(u=>u.k==k),up=u=>'Upgrades/'+u.art;
 if(by('Tool').length)out[0].push(tier(by('Tool'),st.tools,'Tools',up,'owned',1));if(by('Worker').length)out[1].push(tier(by('Worker'),st.workers,'Workers',up,'hired',1));
 for(const k of['Efficiency','Explore','Thrift','Surplus'])by(k).forEach(u=>out[0].push(line(u,'UPGRADE')));for(const k of['Foreman','Drill'])by(k).forEach(u=>out[1].push(line(u,'CREW')));
 if(s.held.length)out[2].push(tier(s.held,st.tools,'Spyglass',u=>'Items/'+u.art,'bought'));
 s.gear.forEach((g,i)=>{const own=i==0&&st.outfit,l={name:g.n,title:g.n,text:g.d,art:'Items/'+g.art,kick:'GEAR',cost:g.cost};if(own)l.done='OWNED';else if(g.lv>st.lvl){l.level=g.lv;l.lock=`Requires ${s.n} level ${g.lv}`}l.can=!own&&!l.lock;l.status=own?'Owned':status(l);
  l.mid=[rule,()=>tx(own?'In your bank: equip it from the bank or the Gear window.':i?`Wear them in your ${s.n} gear set and they go on whenever you train it.`:`One item that fills your head, body and legs; taking any of them off sends the whole outfit back to the bank. Wear it in your ${s.n} gear set and it goes on whenever you train it.`,'shop-card-note')];out[2].push(l)});
 s.train.forEach(t=>out[2].push({name:t[1],title:t[1],text:'+6 accuracy  ·  +3 max hit  ·  +10 defence\nAccuracy and max hit only with '+s.n,art:'Items/'+t[0],kick:'TRAINING GEAR',cost:t[2],status:t[2]+'g',can:1,lots:1}));
 return out}
const buyCard=l=>el('shop-supply-card buy-card',el('buy-card-art',el('buy-card-side left',pic('Items/coins','buy-card-side-icon'),tx(l.cost,'buy-card-side-text gold-text')),el('buy-card-side right',pic('Skills/bank','buy-card-side-icon'),tx('0','buy-card-side-text'))),el('buy-card-extra'),el('seg banner-seg buy-card-lots',[1,10,50,100,500].map((n,i)=>tx('×'+n,'btn seg-btn buy-card-lot'+(i?'':' first selected')))),tx('Custom','btn btn-ghost btn-small buy-card-custom'),el('buy-card-spacer'),ribbonB('Buy - '+l.cost+'g',1,'small buy-card-buy'));
function card(l){const f=el('banner-frame shop-card-portrait',pic(l.art,'banner-frame-sprite'),l.level&&tx('LV '+l.level,'level-badge'));
 return el('banner-card shop-card',el('banner-card-frame'),el('shop-card-body '+(l.lock?'locked':''),f,kicker(l.kick),tx(l.title,'shop-card-name'),tx(l.text,'shop-card-text'),(l.mid||[]).map(m=>m()),el('shop-card-spacer'),l.lots?buyCard(l):l.done?tx(l.done,'gold-tag shop-card-done'):l.lock?tx(l.lock,'shop-card-lock'):ribbonB('BUY '+l.cost+'g',l.can,'shop-card-buy')))}
/** The tab's lower part in a w × h box. pick: index over all tiles. */
function built(id,o,w,h,pick=0,living=1){const g=tiles(id,o),all=g.flat(),per=Math.max(3,Math.min(6,Math.floor((w-364+(living?18:0)-38)/112)));
 const box=(t,list,i)=>{if(!list.length)return null;const nw=list.filter(l=>l.nw).length,rows=[];
  for(let k=0;k<list.length;k+=per){const r=el('shop-line-row',list.slice(k,k+per).map(l=>el(`shop-line ${l.lock?'locked ':''}${l.can?'can-buy ':''}${l.nw?'new ':''}${l.done?'owned ':''}${l==all[pick]?'selected':''}`,pic(l.art,'shop-line-icon'),tx(l.name,'shop-line-name'),tx(l.status,'shop-line-status'),tx('NEW','gold-tag small shop-tile-new'))));if(list.length>per)while(r.childElementCount<per)r.append(el('shop-line empty'));rows.push(r)}
  return el('banner-card shop-col dim'+(rows.length>1?' rows':''),el('banner-card-frame'),el('shop-col-head',el('shop-col-diamond'),tx(t,'shop-col-title'),nw&&tx(nw+' NEW','gold-tag small shop-col-new')),rows,el('shop-shelf'))};
 const boxes=[box('UPGRADES',g[0]),box('CREW',g[1]),box('GEAR',g[2])].filter(Boolean);boxes[0].classList.add('first');boxes[boxes.length-1].classList.add('last');
 const row=el('shop-pick-row shelves'+(h<430?' tight':''),el('carousel panel-scroll shop-main',el('carousel-track',el('upgrade-body',boxes))),card(all[pick])),host=el(living?'shop-living':'',el('shop-view',row));
 host.style.cssText=`width:${w}px;height:${h}px;font:400 14px/1.21 Inter,sans-serif;color:var(--text)`;return host}
/** Tinted and sliced backgrounds drawn once per element, as Unity draws them. */
async function paint(root){const load=u=>new Promise(r=>{const i=new Image();i.onload=()=>r(i);i.src=u});
 for(const e of root.querySelectorAll('div')){const c=getComputedStyle(e),u=/url\("([^"]+)"\)/.exec(c.backgroundImage),t=c.getPropertyValue('--tint').trim();if(!u||!(t&&t!='none'||parseFloat(c.getPropertyValue('--s-left'))))continue;
  const i=await load(u[1]),w=e.clientWidth,h=e.clientHeight,cv=document.createElement('canvas');if(!w||!h)continue;cv.width=w;cv.height=h;const x=cv.getContext('2d');x.imageSmoothingEnabled=false;
  const v=n=>parseFloat(c.getPropertyValue('--s-'+n))||0,k=v('scale')||1,[l,T,r,b]=[v('left'),v('top'),v('right'),v('bottom')];
  if(l||T||r||b){const X=[[0,l,0,l*k],[l,i.width-l-r,l*k,w-(l+r)*k],[i.width-r,r,w-r*k,r*k]],Y=[[0,T,0,T*k],[T,i.height-T-b,T*k,h-(T+b)*k],[i.height-b,b,h-b*k,b*k]];
   for(const a of X)for(const q of Y)if(a[1]&&q[1])for(let p=0;p<a[3];p+=a[1]*k){const cw=Math.min(a[1],(a[3]-p)/k);x.drawImage(i,a[0],q[0],cw,q[1],a[2]+p,q[2],cw*k,q[3])}}
  else x.drawImage(i,0,0,w,h);
  if(t&&t!='none'){x.globalCompositeOperation='multiply';x.fillStyle=(()=>{const d=document.createElement('div');d.style.color=t.startsWith('var')?c.getPropertyValue(t.slice(4,-1)):t;document.body.append(d);const q=getComputedStyle(d).color;d.remove();return q})();x.fillRect(0,0,w,h);
  x.globalCompositeOperation='destination-in';if(l||T||r||b){}else x.drawImage(i,0,0,w,h)}e.style.backgroundImage=`url(${cv.toDataURL()})`;e.style.backgroundSize='100% 100%'}}
async function mount(at,make){const sh=at.attachShadow({mode:'open'}),st=document.createElement('style');st.textContent=BASE+(window._css=window._css||css(await uss()))+'.lb{white-space:pre-wrap}.btn{display:flex;align-items:center;justify-content:center}.shop-line-status,.gold-tag,.btn{white-space:nowrap}';sh.append(st,make);return sh}
/** What doesn't fit in one built tab. */
function misfits(host){const out=[],r=e=>e.getBoundingClientRect(),q=s=>[...host.querySelectorAll(s)],track=r(host.querySelector('.carousel-track')).height-r(host.querySelector('.carousel')).height;
 if(track>1)out.push('shelves scroll by '+track.toFixed(0));
 q('.shop-line:not(.empty)').forEach(t=>{const a=r(t.children[0]),b=r(t.children[2]),z=r(t),n=t.children[1];if(a.top<z.top||b.bottom>z.bottom+.5)out.push(n.textContent+' too tall for its tile');if(n.scrollWidth>n.clientWidth+1||t.children[2].getBoundingClientRect().width>z.width)out.push(n.textContent+' cut off')});
 const body=host.querySelector('.shop-card-body'),over=r(body.lastChild).bottom-r(body).bottom;if(over>.5)out.push('card '+body.children[2].textContent+' over by '+over.toFixed(0));
 q('.shop-card .lb').forEach(e=>{if(e.scrollWidth>e.clientWidth+1)out.push('card text cut: '+e.textContent)});return out}
Object.assign(window,{el,tiles,built,paint,mount,misfits})})();
