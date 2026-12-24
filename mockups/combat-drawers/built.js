// node built.js: the page as built in the game: the elements CombatPanel builds (Bar.cs, Route.cs), with the game's own USS and none of the mockup's.
// Lists anything cut off at every size of screen and area, and draws built-*.png. ONLY=name draws one, OUT=dir writes there.
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const inPage=()=>{const one=(r,s)=>r.querySelector(s),name=(e,from,to)=>e&&e.classList.replace(from,to);
 /** Turns the mockup's tree into the game's. s.slide: 0..1, both drawers that far out (FoldMotion: a height, clipped). */
 window.game=(host,w,h,s)=>{const a=combat(host,w,h,{...s,small:0,wide:0}),div=c=>{const e=document.createElement('div');e.className=c;return e};
  const b=one(a,'.kit-btn');b.className='btn btn-ghost combat-pack-btn'+(s.strip?' open':'');name(b.children[0],'kit-btn-icon','combat-pack-icon');name(b.children[1],'kit-btn-chevron','combat-pack-chevron');b.children[0].style.backgroundImage='url("/Assets/Resources/Art/Ui/icon_pack.png")';
  for(const [old,kind,open] of [['.drawer.kit','loadout-drawer',s.strip],['.drawer.nodes','foes-drawer',s.open]]){const d=one(a,old),box=div('combat-drawer '+kind+(open?' open':'')),body=div('combat-drawer-body'),c=one(d,'.drawer-in').firstChild,shade=div('combat-drawer-shade');
   c.classList.add('combat-drawer-in');body.append(c,shade);box.append(body);d.nextSibling.remove();d.replaceWith(box)}
  const bar=one(a,'.kit-strip');bar.className='row combat-loadout-bar combat-drawer-in'+(bar.clientWidth&&bar.clientWidth<1000?' narrow':'');
  const f=one(a,'.foes');f.className='combat-foes combat-drawer-in';f.style.width='';name(one(f,'.foes-line'),'foes-line','foes-flavour');const lock=one(f,'.foes-lock');if(lock)one(f,'.foes-head').after(lock);
  const t=one(a,'.route-title');t.className='fancy-header route-title';const [l1,d1,c,d2,l2]=[...t.children],text=c.firstChild;l1.className=l2.className='fancy-line';d1.className=d2.className='fancy-diamond';text.className='lb fancy-title';c.replaceWith(text);
  if(s.slide)for(const x of a.querySelectorAll('.combat-drawer-body')){x.style.height=x.offsetHeight*s.slide+'px';x.classList.add('fold-running')}
  return a}};
(async()=>{const b=await chromium.launch(),only=process.env.ONLY,root=path.resolve(__dirname,'../..');
const types={'.html':'text/html','.js':'text/javascript','.png':'image/png'},srv=http.createServer((q,r)=>{const f=decodeURIComponent(q.url.split('?')[0]);fs.readFile(path.join(root,f),(e,d)=>{
 if(f.endsWith('/page.js'))d=Buffer.from(String(d).replace(/const NEW=`[\s\S]*?\n`;/,'const NEW=".monster-armour .gold-tag-text{white-space:nowrap}";')); // only the game's styles (the TIER tag wraps in a browser, not in Unity)
 r.writeHead(e?404:200,{'Content-Type':types[path.extname(f)]||'text/plain'});r.end(d)})}).listen(0);
await new Promise(r=>srv.on('listening',r));const url=`http://127.0.0.1:${srv.address().port}/mockups/combat-drawers/index.html?still`;
const open=async()=>{const p=await b.newPage({viewport:{width:1600,height:900},deviceScaleFactor:2});p.on('response',r=>r.status()>399&&!r.url().includes('favicon')&&console.log(r.status(),r.url()));p.on('pageerror',e=>console.log(e.message));await p.goto(url,{waitUntil:'networkidle'});await p.evaluate(inPage);return p};
const sizes={'16:9':[1370,836],'16:10':[1210,836],'4:3':[970,836],'21:9':[1870,836],'Large text':[1225,754],'phone':[480,860],'phone Large text':[436,780]};
const S=(o,...z)=>[[{area:1,open:1,strip:1,...o},...z]],W=sizes['16:9'],P=sizes.phone,up=1;
const shots={'open':S({},...W),'shut':S({open:0,strip:0},...W),'sliding':S({slide:.5},...W),'training-yard':S({area:0},...W),'small-window':S({},...sizes['4:3']),
 'phone':[...S({up},...P),...S({up,slide:.5},...P),...S({up,strip:0,open:0},...P)]};
const fits=async()=>{const p=await open(),bad=await p.evaluate(async sizes=>{document.body.innerHTML='<div id="at"></div>';const host=await mount(document.getElementById('at')),out=[],wide=new Set();
  for(const z in sizes)for(const area of AREAS.keys()){const a=game(host,...sizes[z],{area,open:1,strip:1,up:z.startsWith('phone')});misfits(a).forEach(m=>out.push(z+' '+AREAS[area].n+': '+m));
   const r=q=>a.querySelector(q).getBoundingClientRect(),f=r('.combat-foes'),c=r('.route-card');if(f.right>c.right+.5||f.left<c.left-.5)out.push(z+' '+AREAS[area].n+': the monsters\' box is wider than the route');if(z=='16:9')wide.add(AREAS[area].foes.length+' cards '+Math.round(f.width))}
  return{out:[...new Set(out)],wide:[...wide]}},sizes);console.log(bad.out.length?bad.out.join('\n'):'all fits');console.log('box widths at 16:9: '+bad.wide.join(', '))};
const draw=async(out,list)=>{const p=await open(),said=await p.evaluate(async list=>{document.body.innerHTML='<div id="row" style="display:flex;gap:24px;width:max-content">'+list.map(()=>'<div class="at"></div>').join('')+'</div>';const said=[];
  for(const [i,[s,w,h]] of list.entries()){const host=await mount(document.querySelectorAll('.at')[i]),a=game(host,w,h,s),c=a.querySelector('.content').getBoundingClientRect();await paint(host);said.push(s.open?'cards start at '+Math.round(a.querySelector('.monster-card').getBoundingClientRect().top-c.top):'shut')}return said.join('; ')},list);
 await p.waitForTimeout(150);await p.locator('#row').screenshot({path:`${process.env.OUT||__dirname}/built-${out}.png`});console.log(out,said)};
await Promise.all([only?null:fits(),...Object.entries(shots).filter(([n])=>!only||n==only).map(([n,l])=>draw(n,l))]);
await b.close();srv.close()})();
