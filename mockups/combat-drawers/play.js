// Makes the mockup clickable: the pack button and the area icons slide their drawers. (shot.js opens the page with ?still, which skips this.)
if(!location.search.includes('still')){(async()=>{
const S={small:'',wide:'',up:innerWidth<700?1:'',strip:1,area:1,open:1},at=document.getElementById('at'),fit=document.getElementById('fit'),calm=matchMedia('(prefers-reduced-motion: reduce)').matches;
let root,k=1,busy=0;
const q=s=>root.querySelector(s),wait=ms=>new Promise(r=>setTimeout(r,ms));
const PLAY='.panel-scroll{overflow-y:auto!important}.route-scroll{overflow-x:auto!important}.carousel{scrollbar-width:none}.carousel::-webkit-scrollbar{display:none}.carousel-track{overflow:visible!important}[data-act]:focus-visible{outline:2px solid var(--gold-bright);outline-offset:2px}';
/** Slides a drawer in or out: its content follows its bottom edge, so it comes from under the box above. */
async function slide(d,open,ms){const h=d.firstChild.offsetHeight;d.style.height=(open?0:h)+'px';if(!calm){d.style.transition=`height ${ms}ms ease-out`;d.offsetHeight;d.style.height=(open?h:0)+'px';await wait(ms+20);d.style.transition=''}d.style.height=open?'auto':'0px'}
/** Draws the page unseen, then swaps it in, so nothing shows half painted. */
async function draw(shut){const up=!!S.up,w=up?480:Math.max(970,Math.min(1370,innerWidth)),n=document.createElement('div'),keep=root&&[q('.panel-scroll').scrollTop,q('.route-scroll').scrollLeft];
 k=Math.min(1,innerWidth/w);const h=Math.max(up?860:720,Math.min(1000,(innerHeight-document.getElementById('bar').offsetHeight)/k));
 n.style.cssText='position:absolute;left:0;top:0;visibility:hidden';at.append(n);const host=await mount(n);combat(host,w,h,S);const css=document.createElement('style');css.textContent=PLAY;host.before(css);await paint(host);
 if(shut)host.querySelector('.drawer.nodes').style.height='0px';
 n.style.cssText='';[...at.children].forEach(c=>c!==n&&c.remove());at.style.transform=`scale(${k})`;fit.style.width=w*k+'px';fit.style.height=h*k+'px';root=host;
 if(keep){q('.panel-scroll').scrollTop=keep[0];q('.route-scroll').scrollLeft=keep[1]}
 root.querySelectorAll('[data-act]').forEach(e=>{e.tabIndex=0;e.setAttribute('role','button');e.setAttribute('aria-label',e.dataset.act=='strip'?'Show or hide Rotation, Style, Food and Gear':AREAS[e.dataset.i].n+"'s monsters");e.onclick=()=>act(e.dataset);e.onkeydown=v=>{if(v.key=='Enter'||v.key==' '){v.preventDefault();act(e.dataset)}}});
 const r=q('.route-scroll'),chev=q('.route-scroll>.chevron-end'),fade=q('.route-scroll>.fade-end'),end=()=>{const x=r.scrollLeft;for(const e of[chev,fade]){e.style.translate=x+'px 0';e.style.visibility=x+r.clientWidth>=r.scrollWidth-2?'hidden':''}};chev.style.pointerEvents='auto';chev.style.cursor='pointer';chev.onclick=()=>r.scrollBy({left:r.clientWidth*.6,behavior:calm?'auto':'smooth'});r.onscroll=end;end();
 document.querySelectorAll('#bar .pick').forEach(e=>e.hidden=up&&!e.querySelector('[data-k=up]')); // upright, both are as wide as the page
 document.querySelectorAll('#bar button').forEach(b=>b.setAttribute('aria-pressed',String(S[b.dataset.k]||'')==b.dataset.v))}
async function act({act,i}){if(busy)return;busy=1;try{
 if(act=='strip'){S.strip=+!S.strip;q('.kit-btn').classList.toggle('on',!!S.strip);await slide(q('.drawer.kit'),S.strip,180)}
 else if(+i==S.area){S.open=+!S.open;q('.route-stop.selected').classList.toggle('open',!!S.open);await slide(q('.drawer.nodes'),S.open,240)}
 else{if(S.open)await slide(q('.drawer.nodes'),0,130);S.area=+i;S.open=1;await draw(1);await slide(q('.drawer.nodes'),1,240)}}finally{busy=0}}
document.querySelectorAll('#bar button').forEach(b=>b.onclick=()=>{if(busy)return;S[b.dataset.k]=b.dataset.v&&1;draw()});
let t;addEventListener('resize',()=>{clearTimeout(t);t=setTimeout(()=>draw(),150)});
await draw()})()}
