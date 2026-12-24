// Phone shop, Skills tab: drawn over the page as built (../shop-rework/built.js), so the frame, art and type are the game's.
(()=>{const ART='/Assets/Resources/Art/',ME='/mockups/shop-phone/';
const tx=(t,c='')=>{const e=el('lb '+c);e.textContent=t;return e},pic=(p,c)=>{const e=el('img '+c);e.style.backgroundImage=`url("${ART}${p}.png")`;return e};
const x=v=>'×'+(Math.round(v*100)/100);
// Made-up progress: [level, tools, thrift, surplus, encyclopedia]. 17 things are new, as in the owner's screenshot.
const ME_AT={thieving:[34,1,0,0,3],woodcutting:[41,2,0,0,5],mining:[43,2,0,0,4],fishing:[28,2,0,0,2],foraging:[22,1,0,0,0],sailing:[12,0,0,0,0],cartography:[18,1,0,0,0],farming:[24,1,0,0,1],husbandry:[11,1,0,0,0],smithing:[27,1,0,0,0],cooking:[31,1,0,0,2],crafting:[26,1,0,0,0],fletching:[14,1,1,0,0],inscription:[21,1,0,1,0],devotion:[9,0,0,0,0],herblore:[8,0,0,0,0],arcana:[6,0,0,0,0],construction:[7,0,0,0,0],melee:[33,0,0,0,4],ranged:[12,0,0,0,0],magic:[9,0,0,0,0]};
const price=c=>+String(c).replace(/,/g,'').replace(/K$/,'e3').replace(/M$/,'e6');
/** What a skill sells now: [ready (NEW), other open things, locked]. */
function stock(id){const s=SHOP[id],[lv,tools,th,su,enc]=ME_AT[id],sp=(t,e)=>(1+.05*e)*(1+.1*t),now=sp(tools,enc),by=k=>s.ups.filter(u=>u.k==k),fresh=[],open=[],locked=[];
 const T=by('Tool')[tools];if(T)(T.lv<=lv?fresh:locked).push({art:'Upgrades/'+T.art,n:T.n,d:`${s.n} speed ${x(now)} to ${x(sp(tools+1,enc))}`,m:T.mat,c:T.cost,lv:T.lv,short:T.n});
 const rep=(k,l,say)=>by(k).forEach(u=>{const after=/treatise|abundance/.test(u.art),o={art:'Upgrades/'+u.art,n:u.n,d:say(l),c:Array.isArray(u.cost)?u.cost[l]:u.cost,lv:u.lv,short:u.n.replace(s.n+' ','')};(after||u.lv>lv?locked:k!='Efficiency'&&!l?fresh:open).push(o)});
 rep('Thrift',th,l=>`${2*l+2}% chance to keep your materials`);rep('Surplus',su,l=>`${2.5*l+2.5}% chance to make double`);rep('Efficiency',enc,l=>`${s.n} speed ${x(now)} to ${x(sp(tools,enc+1))}`);
 by('Worker').slice(0,1).forEach(u=>locked.push({short:'Workers',lv:u.lv}));by('Foreman').concat(by('Drill')).forEach(u=>locked.push({short:u.n.replace(s.n+' ','')}));
 s.gear.forEach((g,i)=>(g.lv<=lv?open:locked).push({art:'Items/'+g.art,n:g.n,d:g.d,c:g.cost,lv:g.lv,short:i?'Gloves':'Outfit'}));
 return{s,lv,now,fresh,open,locked}}
const ALL=()=>Object.fromEntries(Object.keys(SHOP).map(k=>[k,stock(k)]));
const row=(g,extra='')=>el('ph-row '+extra,el('ph-board'),el('ph-shade'),pic(g.art,'ph-icon'),el('ph-words',tx(g.n,'ph-name'),tx(g.d,'ph-does'),g.m&&el('ph-mat',tx('Uses','ph-does'),tx(g.m[1]+' '+g.m[2],'ph-does good'))),
 el('shop-good can ph-buy',el('shop-tag',el('shop-tag-pin'),tx('BUY','shop-tag-name'),el('shop-tag-line',pic('Items/coins','shop-tag-icon coins'),tx(g.c,'shop-tag-status')))));
const label=(t,note)=>el('ph-label',el('shop-bay-gem'),tx(t,'shop-bay-title'),note&&tx(note,'ph-note'));
const pages=(on,n)=>el('ph-pages',tx('Ready to buy','ph-page'+(on==0?' on':'')),tx('All skills','ph-page'+(on==1?' on':'')));
const count=n=>tx(String(n),'gold-tag small ph-count');
function ready(){const a=ALL(),first='thieving',rest=Object.keys(a).filter(k=>k!=first).flatMap(k=>a[k].fresh).sort((p,q)=>price(p.c)-price(q.c)),n=a[first].fresh.length+rest.length,p=pages(0);p.children[0].append(count(n));
 return{n,parts:[p,label('THIEVING','you\'re training this'),...a[first].fresh.map(g=>row(g)),label('EVERYTHING ELSE','cheapest first'),...rest.map(g=>row(g))]}}
function drawers(){const a=ALL(),box=k=>{const s=a[k]||{s:{n:'Hunter'},fresh:[]},n=s.fresh.length;return el('ph-drawer'+(n?' lit':''),pic('Skills/'+k,'ph-drawer-icon'),tx(s.s.n,'ph-drawer-name'),n&&count(n))},kind=k=>Object.keys(a).filter(i=>a[i].s.kind==k);
 return{n:0,parts:[pages(1),label('GATHERING'),el('ph-drawers',[...kind('Gathering'),'hunter'].map(box)),label('MAKING'),el('ph-drawers',kind('Processing').map(box)),label('COMBAT'),el('ph-drawers',kind('Combat').map(box))]}}
function skill(id){const a=stock(id),next=a.locked.filter(g=>g.lv>a.lv).sort((p,q)=>p.lv-q.lv)[0];
 return{n:0,parts:[el('ph-head',el('ph-back',pic('Ui/chevron_left','ph-chev'),tx('All skills','ph-back-t')),pic('Skills/'+id,'ph-head-icon'),tx(a.s.n,'ph-head-name'),tx('Speed '+x(a.now),'ph-head-fact')),...[...a.fresh,...a.open].map(g=>row(g)),
  el('ph-later',pic('Ui/lock','ph-later-lock'),el('ph-later-w',tx(a.locked.length+' still locked','ph-name'),tx(`Next: ${next.short} at level ${next.lv}`,'ph-does')),pic('Ui/chevron_down','ph-chev'))]}}
// ---- Landscape: the cabinet, the counter and the card stay; what the shelves hold is new. ----
const at=id=>{const[lvl,tools,Thrift,Surplus,Efficiency]=ME_AT[id];return{lvl,tools,workers:0,Efficiency,Thrift,Surplus,Explore:1,bars:100,outfit:0,gloves:0}};
const goods=id=>skillBays(id,at(id));
const wideStrip=(...k)=>el('shop-strip ph-strip',k);
function wideReady(){const first='thieving',mine=goods(first).bays.flatMap(b=>b[1]).filter(g=>g.nw),rest=Object.keys(SHOP).filter(k=>k!=first).flatMap(k=>goods(k).bays.flatMap(b=>b[1]).filter(g=>g.nw)).sort((a,b)=>price(a.cost)-price(b.cost));
 [...mine,...rest].forEach(g=>{g.name=g.title;g.nw=false;g.count=null});const p=pages(0);p.children[0].append(count(mine.length+rest.length));
 return{n:mine.length+rest.length,strip:wideStrip(p),data:{bays:[[null,[...mine,...rest]]],base:el('shop-base-line',tx('What you can buy now: your current skill first, then cheapest','shop-base-note'))}}}
function wideSkill(id){const d=goods(id),all=d.bays.flatMap(b=>b[1]),open=all.filter(g=>!g.lock&&!g.own),shut=all.filter(g=>g.lock);all.forEach(g=>{g.nw=false;g.count=null;if(/hammer/i.test(g.title))g.name=g.title});
 return{n:0,strip:wideStrip(el('ph-back',pic('Ui/chevron_left','ph-chev'),tx('All skills','ph-back-t')),pic('Skills/'+id,'ph-head-icon'),tx(SHOP[id].n,'ph-head-name')),data:{bays:[['UNLOCKED',open],['LOCKED',shut]],base:d.base,rows:()=>[[['UNLOCKED',open]],[['LOCKED',shut]]]}}}
/** view: today, ready, drawers, or a skill's id. */
window.wide=(at_,view,look,w,h)=>{if(view=='today'){built(at_,{tab:'skills',skill:'smithing',look,cap:440,state:at('smithing')},w,h).root.querySelector('.shop-tab-new').textContent='17 NEW';return}
 const v=SHOP[view]?wideSkill(view):wideReady();if(view=='drawers')v.strip=wideStrip(pages(1));
 const{root}=built(at_,{tab:'skills',skill:'smithing',look,data:v.data,strip:v.strip,lay:view=='ready'?'supplies':null,pick:0},w,h);root.classList.add('pw');root.querySelector('.shop-tab-new').textContent='17 NEW';
 if(view=='drawers'){root.querySelector('.shop-shelves').replaceWith(el('ph-shelves fit',drawers().parts.slice(1)));root.querySelector('.shop-base-note').textContent='A number is how many things you can buy now'}return v.n};
/** view: today, ready, drawers, or a skill's id. */
window.phone=(at,view,look,w,h)=>{const o={tab:'skills',skill:view=='today'||!SHOP[view]?'smithing':view,portrait:1,look,state:{lvl:27,tools:1,workers:0,Efficiency:0,Thrift:0,Surplus:0,bars:50,outfit:0}};
 const{root}=built(at,o,w,h);root.querySelector('.shop-tab-new').textContent='17 NEW';if(view=='today')return;
 const v=view=='ready'?ready():view=='drawers'?drawers():skill(view);
 root.classList.add('ph');const inside=root.querySelector('.shop-inside');inside.querySelector('.shop-strip').remove();inside.querySelector('.shop-shelves').replaceWith(el('ph-shelves '+(view=='drawers'?'fit':''),v.parts));
 root.querySelector('.shop-counter-side').remove();root.querySelector('.shop-stand')?.remove();return v.n};
window.PHONE_CSS=`
.ph .shop-tab-icon{display:none!important}.ph .shop-tabs .shop-tab-label{font-size:13px!important}
.ph-shelves{flex:1 1 0;overflow:hidden;padding:8px 18px 0}
.ph-pages{flex-direction:row;flex-shrink:0;margin:0 8px 4px;height:38px;border:1px solid var(--gold-dark);background:var(--panel)}
.ph-page{flex:1 1 0;display:flex;flex-direction:row;align-items:center;justify-content:center;font-size:14px;font-weight:700;color:var(--text-dim)}
.ph-page.on{background:var(--panel-3);color:var(--gold-bright);box-shadow:inset 0 0 0 1px var(--gold)}
.ph-page .ph-count{position:static;margin-left:8px}
.ph-label{flex-direction:row;align-items:center;flex-shrink:0;height:24px;margin:4px 10px 0}
.ph-note{margin-left:8px;font-size:11px;color:var(--text-dim)}
.ph-row{flex-direction:row;align-items:flex-start;height:78px;flex-shrink:0;padding:0 8px 0 6px}
.ph-board{position:absolute;left:-6px;right:-6px;bottom:4px;height:18px;background:url(${ART}Ui/shop_shelf.png) 0 0/160px 18px repeat-x}
.ph-shade{position:absolute;left:0;right:0;bottom:-4px;height:8px;background:linear-gradient(rgba(0,0,0,.6),transparent)}
.ph-icon{position:absolute;left:8px;bottom:13px;width:56px;height:56px;filter:drop-shadow(3px 0 0 rgba(0,0,0,.4))}
.ph-words{flex:1 1 0;margin-left:66px;height:58px;justify-content:center;padding-right:8px}
.ph-name{font-size:15px;font-weight:700;color:var(--text);padding:0;text-shadow:0 1px 0 #000}
.ph-does{font-size:12px;color:#c9c2b2;padding:0;margin-top:2px;text-shadow:0 1px 0 #000}
.ph-does.good{color:var(--good-text,#79a85a);margin-left:4px}.ph-mat{flex-direction:row}
.ph-buy{flex:0 0 88px!important;max-width:none;margin-top:9px}.ph-buy .shop-tag{height:49px!important;padding-top:6px!important;margin:0!important}
.ph-buy .shop-tag-name{font-size:14px!important;letter-spacing:1px}.ph-buy .shop-tag-status{font-size:13px!important}.ph-buy .shop-tag-pin{top:-11px}
.ph-drawers{flex-direction:row;flex-wrap:wrap;margin:2px 4px 6px;flex-shrink:0}
.ph-drawer{flex:0 0 calc(33.333% - 6px);height:56px;margin:3px;flex-direction:row;align-items:center;padding:0 6px 0 8px;background:url(${ME}drawer.png) 0 0/100% 100%}
.ph-drawer.lit{background-image:url(${ME}drawer_lit.png)}
.ph-drawer-icon{width:30px;height:30px;flex-shrink:0;margin-right:5px}
.ph-drawer-name{font-size:12.5px;font-weight:700;color:#f5e7c2;padding:0;white-space:nowrap;text-shadow:0 1px 0 #000}
.ph-drawer:not(.lit) .ph-drawer-name{color:#cdb996}
.ph-count{margin:0}.ph-drawer .ph-count{position:absolute;right:-3px;top:-5px}
.ph-head{flex-direction:row;align-items:center;flex-shrink:0;height:44px;margin:0 8px 6px}
.ph-back{flex-direction:row;align-items:center;height:36px;padding:0 10px 0 6px;margin-right:12px;background:var(--panel);border:1px solid var(--gold-dark)}
.ph-back-t{font-size:13px;font-weight:700;color:var(--text)}.ph-chev{width:16px;height:16px;flex-shrink:0;margin-right:3px}
.ph-head-icon{width:30px;height:30px;margin-right:8px}.ph-head-name{font-size:18px;font-weight:700;color:var(--gold-bright);flex-grow:1;padding:0}
.ph-head-fact{font-size:13px;font-weight:700;color:var(--text)}
.ph-later{flex-direction:row;align-items:center;flex-shrink:0;margin:14px 8px 0;padding:10px 12px;background:var(--panel);border:1px solid var(--border)}
.ph-later-w{flex:1 1 0}.ph-later-lock{width:22px;height:26px;margin-right:12px}
.pw .ph-strip{margin:0 40px 2px;justify-content:center;height:46px}.pw .ph-pages{width:430px;margin:0;height:36px}
.pw .ph-back{position:absolute;left:0;top:5px}.pw .ph-head-name{flex-grow:0}
.pw .ph-shelves{padding:4px 40px 0;justify-content:space-around}.pw .ph-drawer{flex-basis:calc(20% - 10px);height:60px;margin:4px 5px;padding-left:14px}
.pw .ph-drawer-name{font-size:14px}.pw .ph-drawer-icon{width:36px;height:36px;margin-right:9px}.pw .ph-drawers{margin:0}`;
})();
