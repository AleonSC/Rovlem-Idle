// The game's own USS turned into CSS in a shadow root (as ../combat-headers/page.js), the helpers that build its elements, and the
// new pixel art (placeholders, drawn here at 3x; ArtGen would draw the real ones).
const UI='/Assets/Resources/UI/',ART='/Assets/Resources/Art/';
async function uss(){const get=async f=>{const r=await fetch(UI+'Styles/'+f);if(!r.ok)throw Error('no '+f);return r.text()};
 const names=(await get('order.txt')).split('\n').map(l=>l.trim()).filter(l=>l&&l[0]!='#');
 return(await Promise.all(names.map(n=>get(n+'.uss')))).join('\n').replace(/\/\*[\s\S]*?\*\//g,'')}
const css=s=>s.replace(/:root/g,':host').replace(/(^|[\s,}])Label(?=[\s,{])/g,'$1.lb').replace(/resource\("([^"]+)"\)/g,'url("/Assets/Resources/$1.png")').replace(/-unity-font-style:\s*bold/g,'font-weight:700').replace(/-unity-font-style:\s*normal/g,'font-weight:400;font-style:normal').replace(/-unity-font-style:\s*italic/g,'font-style:italic')
 .replace(/-unity-text-align:\s*middle-(left|center|right)/g,'text-align:$1;align-content:center').replace(/-unity-text-align:\s*\w+-(left|center|right)/g,'text-align:$1').replace(/-unity-background-image-tint-color/g,'--tint').replace(/-unity-slice-(left|top|right|bottom|scale)/g,'--s-$1')
 .replace(/-unity-background-scale-mode:\s*scale-and-crop/g,'background-size:cover;background-position:center').replace(/-unity-background-scale-mode:\s*stretch-to-fill/g,'background-size:100% 100%').replace(/-unity-background-scale-mode:\s*scale-to-fit/g,'background-size:contain;background-repeat:no-repeat;background-position:center').replace(/background-repeat:\s*repeat repeat/g,'background-repeat:repeat')
 .replace(/\.unity-base-text-field__input/g,'.field-input');
const BASE='div{display:flex;flex-direction:column;box-sizing:border-box;position:relative;flex-shrink:1;min-width:0;min-height:0;border:0 solid transparent;--tint:none;--s-left:0;--s-top:0;--s-right:0;--s-bottom:0;--s-scale:1;background-repeat:no-repeat;image-rendering:pixelated}.btn{justify-content:center}.btn-text{text-align:center}.icon-small{width:24px;height:24px;flex-shrink:0}.lb{display:block;line-height:1.21}.wood-plank-text,.gold-tag{white-space:nowrap}';
const el=(c,...k)=>{const e=document.createElement('div');e.className=c;k.flat(9).forEach(x=>x&&e.append(x));return e},tx=(t,c='')=>{const e=el('lb '+c);e.innerHTML=t;return e},st=(e,s)=>{Object.assign(e.style,s);return e};
const pic=(p,c='',px)=>st(el('sprite '+c),{backgroundImage:`url("${ART+p}.png")`,backgroundSize:'100% 100%',...px&&{width:px+'px',height:px+'px'}});
// As Banner.cs, Ui.cs and Bar.cs build them.
const card=(c,...k)=>el('banner-card '+c,el('banner-card-frame'),...k),well=(p,c='')=>el('banner-well '+c,pic(p,'banner-well-sprite')),frame=(p,c)=>el('banner-frame '+c,pic(p,'banner-frame-sprite')),tag=(t,c='')=>tx(t,'gold-tag '+c),gem=(c='')=>el('banner-gem '+c);
const btn=(t,c)=>el('btn '+c,tx(t,'btn-text')),bar=(p,k,c)=>{const f=el('bar-fill');f.style.width=p*100+'%';if(c)f.style.backgroundColor=c;return el('bar '+k,f)},rule=c=>el('banner-rule '+c,el('banner-rule-line'),el('banner-rule-diamond'),el('banner-rule-line'));
const section=(t,n,c='')=>el('banner-section '+c,tx(t.toUpperCase(),'banner-section-title'),n&&tx(n,'banner-section-note'),el('banner-section-line')),kicker=(t,c)=>el('kicker '+c,el('kicker-line'),tx(t,'kicker-text'),el('kicker-line right'));
const ribbon=(t,c,on=1)=>el(`ribbon ${c} ${on?'':'off'}`,el('ribbon-roll left'),el('ribbon-roll right'),btn(t,on?'btn-primary':'btn-secondary')),plank=(t,c='')=>el('wood-plank '+c,tx(t,'wood-plank-text'));
const headB=(icon,t,left,right,col)=>el('banner-head',el('banner-head-row',el('banner-head-side left',frame(icon,'banner-head-frame'),el('banner-head-slot left',left),el('banner-head-rule',el('banner-head-rule-line'),el('banner-head-rule-diamond'))),plank(t,'banner-head-plank'),el('banner-head-side right',el('banner-head-rule right',el('banner-head-rule-diamond'),el('banner-head-rule-line')),el('banner-head-slot right',right))),el('banner-head-col',col));
const fmt=n=>Math.floor(n).toLocaleString('en-US'),each=v=>String(+v.toFixed(2)),short=n=>n>=1e6?+(n/1e6).toFixed(1)+'M':n>=1e4?+(n/1e3).toFixed(1)+'K':fmt(n);

// ---- pixel art: draw(w, h, f) paints w x h art pixels and gives a picture 3x that size ----
const K=3,kept={};
const hex=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)),mul=(h,k)=>'rgb('+(h[0]=='#'?hex(h):h.match(/\d+/g).map(Number)).map(v=>Math.max(0,Math.min(255,Math.round(v*k))))+')';
function draw(key,w,h,f){key+=w+'x'+h;if(!kept[key]){const c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d');f((X,Y,W,H,col)=>{x.fillStyle=col;x.fillRect(X,Y,W,H)},(X,Y,W,H)=>x.clearRect(X,Y,W,H));kept[key]=c.toDataURL()}return kept[key]}
const art=(c,w,h,url,...k)=>st(el(c,...k),{width:w*K+'px',height:h*K+'px',flexShrink:0,backgroundImage:`url(${url})`,backgroundSize:'100% 100%'});
const noise=(x,y)=>{const s=Math.sin(x*127.1+y*311.7)*43758.5;return s-Math.floor(s)};
/** Striped canvas on a rail, a scalloped gold hem (as the market behind the page: living_market.py awning). */
const awning=(w,col)=>draw('awning'+col,w,30,r=>{const S=12,off=Math.floor((w-S)/2)%(2*S);
 for(let x=1;x<w-1;x++){const k=(x-off+4*S)/S,i=Math.floor(k),f=k%1,c=i%2?'#efe4cc':col,sh=1-.14*Math.abs(2*f-1),sc=Math.round(5*Math.sqrt(Math.max(0,1-(2*f-1)**2)));
  r(x,3,1,3,mul(c,sh*1.16));r(x,6,1,8,mul(c,sh*1.03));r(x,14,1,7,mul(c,sh*.92));r(x,21,1,1,mul(c,.58));r(x,22,1,2+sc,mul(c,sh*.8));r(x,24+sc,1,1,'#e8c860')}
 r(0,0,w,3,'#8a5c34');r(0,0,w,1,'#c89058');r(0,3,w,1,'rgba(30,16,8,.45)')});
/** The stall's back wall: planks in the shade, darker at the top. */
const wall=(w,h)=>draw('wall',w,h,r=>{for(let x=0;x<w;x+=15){const b=.92+.14*noise(x,1);r(x,0,15,h,mul('#3f2a1e',b));r(x,0,1,h,'#22150e');r(x+1,0,1,h,mul('#573c2b',b));
  for(let y=0;y<h;y+=1)if(noise(x+3,y)>.93)r(x+3+Math.floor(noise(y,x)*7),y,2+Math.floor(noise(x,y+9)*3),1,mul('#33211700'.slice(0,7),1))}
 for(let y=0;y<16;y++)for(let x=0;x<w;x++)if((x*3+y*5)%16<16-y)r(x,y,1,1,'rgba(12,6,3,.42)')});
/** A shelf board with its shadow. */
const shelf=w=>draw('shelf',w,6,r=>{r(0,0,w,1,'#c98f59');r(0,1,w,3,'#96653d');for(let x=7;x<w;x+=19)r(x,2,5+x%4,1,'#835431');r(0,4,w,1,'#4f311c');r(0,5,w,1,'rgba(10,5,2,.5)')});
const post=h=>draw('post',5,h,r=>{r(0,0,5,h,'#7e5432');r(0,0,1,h,'#b8804c');r(4,0,1,h,'#4c301c');for(let y=6;y<h;y+=23)r(2,y,1,7,'#6a4427')});
/** The counter: a board over a planked front, a cloth in the stall's colour with the guild's coin at `at`. */
const counter=(w,h,col,at)=>draw('counter'+col+at,w,h,r=>{r(1,5,w-2,h-5,'#8c5c34');for(let x=1,i=0;x<w-1;x+=14,i++){const W=Math.min(13,w-1-x),c=['#84552f','#7a4d2b','#8b5b35'][i%3];r(x,5,W,h-5,c);r(x,5,1,h-5,'#4e321b');r(x+1,6,1,h-6,mul(c,1.18))}
 r(0,0,w,5,'#b07a46');r(0,0,w,1,'#e8b878');for(let x=9;x<w;x+=27)r(x,2,9,1,'#9a6838');r(0,5,w,1,'#3e2816');r(0,h-1,w,1,'#3e2816');
 if(at){const H=h-9;for(let x=-15;x<=15;x++){const d=Math.floor((15-Math.abs(x))/2.4);r(at+x,5,1,H-6+d,mul(col,x==-15||x==15?.62:.92));r(at+x,5+H-6+d,1,1,'#e8c860');r(at+x,3+H-6+d,1,1,'#a87c28')}
  for(let y=-6;y<=6;y++){const q=Math.round(Math.sqrt(38-y*y));r(at-q,12+y,2*q+1,1,'#a87c28');if(Math.abs(y)<6){const z=Math.round(Math.sqrt(27-Math.min(27,y*y)));r(at-z,12+y-(y>0?1:0),2*z+1,1,'#f0cc64')}}r(at-1,9,3,6,'#a87c28');r(at-4,8,2,2,'#fff0b0')}});
/** A crate's front: three slats and corner boards. */
const crate=(w,h,lit)=>draw('crate'+lit,w,h,r=>{r(0,0,w,h,'#2a190e');const s=Math.floor((h-1)/2);for(let i=0;i<2;i++){const c=lit?['#a8743f','#9a6838'][i]:['#8a5c34','#7e5330'][i];r(1,1+i*s,w-2,s-1,c);r(1,1+i*s,w-2,1,mul(c,1.28));for(let x=8+i*9;x<w-9;x+=17)r(x,3+i*s,6,1,mul(c,.86))}
 for(const x of[1,w-5]){r(x,1,4,h-2,lit?'#b98348':'#94633a');r(x,1,1,h-2,lit?'#dcaa6a':'#b98350');r(x+3,1,1,h-2,'#4f311c');for(const y of[3,h-5])r(x+1,y,1,1,'#efd9a8')}});
/** A price tag: paper on a string. */
const price=(w,h)=>draw('price',w,h,(r,cut)=>{r(0,1,w,h-2,'#5b3b20');r(1,0,w-2,h,'#5b3b20');r(1,1,w-2,h-2,'#ecd9ac');r(1,1,w-2,1,'#f8edcc');r(1,h-2,w-2,1,'#cdb27c');if(h>9)r(3,4,2,2,'#5b3b20');for(const[x,y]of[[0,0],[w-1,0],[0,h-1],[w-1,h-1]])cut(x,y,1,1)});
/** A hanging sign. */
const sign=(w,h,on)=>draw('sign'+on,w,h,(r,cut)=>{const a=on?'#a06a3a':'#5a3a22',b=on?'#8d5c31':'#4d311d';r(0,0,w,h,'#1a0f08');r(1,1,w-2,h-2,a);r(1,Math.floor(h/2),w-2,1,mul(a,.6));r(1,Math.floor(h/2)+1,w-2,h-2-Math.floor(h/2),b);r(1,1,w-2,1,on?'#f0c878':'#7a5232');for(let i=0;i<w*h/60;i++)r(2+Math.floor(noise(i,w)*(w-9)),3+Math.floor(noise(w,i)*(h-6)),4,1,mul(b,.86));
 if(on){r(0,0,w,1,'#f3cd75');r(0,h-1,w,1,'#d9ad55');r(0,0,1,h,'#f3cd75');r(w-1,0,1,h,'#d9ad55')}for(const[x,y]of[[0,0],[w-1,0],[0,h-1],[w-1,h-1]])cut(x,y,1,1)});
const beam=w=>draw('beam',w,3,r=>{r(0,0,w,3,'#7e5432');r(0,0,w,1,'#c08a54');r(0,2,w,1,'#3e2616')});
const chain=(h)=>draw('chain',2,h,r=>{for(let y=0;y<h;y++)r(y%4<2?0:1,y,1,1,y%2?'#a88440':'#e0be70')});
const lantern=()=>draw('lantern',9,16,r=>{r(4,0,1,4,'#c89a48');r(2,4,5,1,'#8a6428');r(1,5,7,1,'#c89a48');r(1,6,7,8,'#5a3f1c');r(2,6,5,8,'#ffd86a');r(3,7,3,6,'#fff3b8');r(4,8,1,4,'#ffffff');r(0,14,9,1,'#c89a48');r(1,15,7,1,'#6e4c20')});

/** The deal's board: dark planks lying flat in a frame of the stall's posts, a nail in each corner. */
const board=(w,h)=>draw('board',w,h,(r,cut)=>{for(let y=0,i=0;y<h;y+=17,i++){const b=.94+.12*noise(3,i);r(0,y,w,17,mul('#38251a',b));r(0,y,w,1,'#2b1b12');r(0,y+1,w,1,mul('#40291d',b));for(let n=0;n<w/16;n++)r(5+Math.floor(noise(n,i)*(w-16)),y+3+Math.floor(noise(i,n+7)*12),3+Math.floor(noise(n+2,i)*6),1,mul('#312016',b))}
 r(4,4,w-8,2,'rgba(10,5,2,.5)');r(4,4,1,h-8,'rgba(10,5,2,.4)');
 for(const[x,y,W,H]of[[0,0,4,h],[w-4,0,4,h],[0,0,w,4],[0,h-4,w,4]]){r(x,y,W,H,'#4c301c');r(x,y,W-(W<9?1:0),H-(H<9?1:0),'#8a5c38');W<9?r(x,y,1,H,'#bd8650'):r(x,y,W,1,'#c89058')}
 for(let y=12;y<h-12;y+=21){r(2,y,1,7,'#744a2c');r(w-2,y+5,1,7,'#744a2c')}for(let x=14;x<w-14;x+=19){r(x,2,6,1,'#744a2c');r(x+4,h-2,6,1,'#744a2c')}
 for(const x of[1,w-3])for(const y of[1,h-3]){r(x,y,2,2,'#d8d2c4');r(x+1,y+1,1,1,'#6c655a')}});
/** The deal's order slip: a sheet of the price tags' paper, worn at the edges, nailed up at the top. */
const slip=(w,h)=>draw('slip',w,h,(r,cut)=>{r(0,0,w,h,'#5b3b20');r(1,1,w-2,h-2,'#e6d2a4');r(1,1,w-2,1,'#f6eac8');r(1,h-3,w-2,2,'#cdb27c');r(1,1,1,h-3,'#f0e0b8');r(w-2,1,1,h-3,'#d3ba86');
 for(let i=0;i<w*h/70;i++){const x=3+Math.floor(noise(i,1)*(w-10)),y=3+Math.floor(noise(2,i)*(h-8));r(x,y,2+Math.floor(noise(i,3)*4),1,noise(i,5)>.5?'#dec795':'#eedcb2')}
 for(let y=6;y<h-6;y++){if(noise(y,11)>.9)cut(0,y,1,1+(y%2));if(noise(y,12)>.9)cut(w-1,y,1,1+(y%2))}for(let x=6;x<w-6;x++)if(noise(x,13)>.86)cut(x,h-1,1+(x%2),1);
 for(const[x,y]of[[0,0],[w-1,0],[0,h-1],[w-1,h-1]])cut(x,y,1,1);if(h<90)return;const n=Math.floor(w/2)-2;r(n,3,4,4,'#4a4038');r(n,3,3,3,'#a8a090');r(n+1,3,1,1,'#efe9da');r(n+1,7,4,1,'#c4aa78')});

/** Tinted and sliced backgrounds drawn once per element, as Unity draws them. */
const cache={};
async function paint(root){const load=u=>cache[u]=cache[u]||new Promise(r=>{const i=new Image();i.onload=()=>r(i);i.src=u}),probe=document.createElement('div');probe.style.display='none';root.append(probe);
 for(const e of root.querySelectorAll('div')){const c=getComputedStyle(e),u=/url\("([^"]+)"\)/.exec(c.backgroundImage),t=c.getPropertyValue('--tint').trim(),v=n=>parseFloat(c.getPropertyValue('--s-'+n))||0,sl=v('left')+v('top');if(!u||u[1].startsWith('data')||!(t&&t!='none'||sl))continue;
  const i=await load(u[1]),cv=document.createElement('canvas'),w=e.clientWidth,h=e.clientHeight,k=v('scale')||1;if(!w||!h)continue;cv.width=sl?w:i.width;cv.height=sl?h:i.height;const x=cv.getContext('2d');x.imageSmoothingEnabled=false;
  const go=()=>{if(!sl){x.drawImage(i,0,0);return}const[l,T,r,b]=[v('left'),v('top'),v('right'),v('bottom')],X=[[0,l,0,l*k],[l,i.width-l-r,l*k,w-(l+r)*k],[i.width-r,r,w-r*k,r*k]],Y=[[0,T,0,T*k],[T,i.height-T-b,T*k,h-(T+b)*k],[i.height-b,b,h-b*k,b*k]];
   for(const a of X)for(const q of Y)if(a[1]&&q[1])for(let p=0;p<a[3];p+=a[1]*k)for(let o=0;o<q[3];o+=q==Y[1]?q[1]*k:1e9){const cw=Math.min(a[1],(a[3]-p)/k),ch=q==Y[1]?Math.min(q[1],(q[3]-o)/k):q[1];x.drawImage(i,a[0],q[0],cw,ch,a[2]+p,q[2]+o,cw*k,ch*k)}};go();const mask=document.createElement('canvas');mask.width=cv.width;mask.height=cv.height;mask.getContext('2d').drawImage(cv,0,0);
  if(t&&t!='none'){probe.style.color=t;x.globalCompositeOperation='multiply';x.fillStyle=getComputedStyle(probe).color;x.fillRect(0,0,cv.width,cv.height);x.globalCompositeOperation='destination-in';x.drawImage(mask,0,0)}
  e.style.backgroundImage=`url(${cv.toDataURL()})`;if(sl)e.style.backgroundSize='100% 100%'}probe.remove()}
async function mount(at){window._css=window._css||css(await uss())+(await(await fetch('page.css')).text());const sh=at.attachShadow({mode:'open'}),s=document.createElement('style'),host=document.createElement('div');s.textContent=BASE+window._css;sh.append(s,host);return host}
/** The living market behind the page: the loops' first frame at 60%, and its blur in the frosted cards at 20% (PageScene.cs). */
async function scene(look,up){const key='scene'+look+up;if(kept[key])return kept[key];const load=u=>new Promise(r=>{const i=new Image();i.onload=()=>r(i);i.src=u}),c=document.createElement('canvas'),[w,h]=up?[160,284]:[480,270];c.width=w;c.height=h;const x=c.getContext('2d');
 if(up)x.drawImage(await load(`${ART}BackdropFx/living_trading_${look}_tall.png`),0,0,w,h,0,0,w,h);else for(const i of[0,1])x.drawImage(await load(`${ART}BackdropFx/living_trading_${look}_${i}.png`),0,0,240,270,i*240,0,240,270);
 return kept[key]=c.toDataURL()}
/** Labels cut off or past the page, and boxes whose contents stick out of them. */
function misfits(a){const out=[],r=e=>e.getBoundingClientRect(),c=r(a.querySelector('.content')),q=s=>[...a.querySelectorAll(s)],off=e=>e.closest('.tp-signs.scrolls');
 q('.lb').forEach(e=>{if(off(e))return;if(r(e).width&&e.scrollWidth>e.clientWidth+1)out.push('cut: '+e.textContent);if(r(e).right>c.right+.5||r(e).left<c.left-.5)out.push('past the page: '+e.textContent)});
 q('.banner-card,.btn,.tp-sign,.tp-crate,.sell-tile,.tp-stall,.book-leaf,.tl-row').forEach(e=>{if(off(e))return;const b=r(e);for(const k of e.children){if(getComputedStyle(k).position=='absolute'||!r(k).width)continue;const p=r(k);if(p.right>b.right+.5||p.bottom>b.bottom+.5||p.left<b.left-.5||p.top<b.top-.5)out.push(e.className.split(' ').slice(0,3).join('.')+' overflows: '+k.className.slice(0,30)+' '+(k.textContent||'').slice(0,20))}});
 return[...new Set(out)]}
