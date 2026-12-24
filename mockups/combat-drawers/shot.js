// node shot.js: draws the pictures side by side in parallel and lists anything cut off, at every size of screen. ONLY=name draws one, OUT=dir writes there.
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
(async()=>{const b=await chromium.launch(),only=process.env.ONLY,root=path.resolve(__dirname,'../..');
const types={'.html':'text/html','.js':'text/javascript','.png':'image/png'},srv=http.createServer((q,r)=>{const f=decodeURIComponent(q.url.split('?')[0]);fs.readFile(path.join(root,f),(e,d)=>{r.writeHead(e?404:200,{'Content-Type':types[path.extname(f)]||'text/plain'});r.end(d)})}).listen(0,'127.0.0.1');
await new Promise(r=>srv.on('listening',r));const url=`http://127.0.0.1:${srv.address().port}/mockups/combat-drawers/index.html?still`;
const open=async()=>{const p=await b.newPage({viewport:{width:1600,height:900},deviceScaleFactor:2});p.on('response',r=>r.status()>399&&!r.url().includes('favicon')&&console.log(r.status(),r.url()));p.on('pageerror',e=>console.log(e.message));await p.goto(url,{waitUntil:'load'});return p};
// Content areas: the screen less the sidebar (230) and top bar (64); upright, less the top bar, activity bar and tabs.
const sizes={'16:9':[1370,836],'16:10':[1210,836],'4:3':[970,836],'21:9':[1870,836],'Large text':[1225,754],'phone':[480,860],'phone Large text':[436,780]};
const S=(o,...z)=>[[{area:1,open:1,strip:1,...o},...z]],W=sizes['16:9'],P=[480,860],up=1;
const shots={'1-open':S({},...W),'2-shut':S({open:0,strip:0},...W),'3-other-choices':S({small:1,wide:1},...W),'4-training-yard':S({area:0},...W),
 '5-phone':[...S({up},...P),...S({up,strip:0},...P),...S({up,strip:0,open:0},...P)]};
const fits=async()=>{const p=await open(),bad=await p.evaluate(async sizes=>{document.body.innerHTML='<div id="at"></div>';const host=await mount(document.getElementById('at')),out=[];
  for(const z in sizes)for(const wide of[0,1])for(const area of AREAS.keys()){const a=combat(host,...sizes[z],{wide,small:wide,area,open:1,strip:1,up:z.startsWith('phone')});misfits(a).forEach(m=>out.push(z+(wide?' wide ':' ')+AREAS[area].n+': '+m))}return[...new Set(out)]},sizes);console.log(bad.slice(0,40).join('\n')||'all fits')};
const draw=async(out,list)=>{const p=await open(),said=await p.evaluate(async list=>{document.body.innerHTML='<div id="row" style="display:flex;gap:24px;width:max-content">'+list.map(()=>'<div class="at"></div>').join('')+'</div>';const said=[];
  for(const [i,[s,w,h]] of list.entries()){const host=await mount(document.querySelectorAll('.at')[i]),a=combat(host,w,h,s),c=a.querySelector('.content').getBoundingClientRect();await paint(host);
   const at=(q,k)=>Math.round(a.querySelector(q).getBoundingClientRect()[k]-c.top);said.push(s.open?`cards start at ${at('.monster-card','top')}, FIGHT ends at ${at('.monster-acts','bottom')}`:'shut')}return said.join('; ')},list);
 await p.waitForTimeout(150);await p.locator('#row').screenshot({path:`${process.env.OUT||__dirname}/${out}.png`});console.log(out,said)};
await Promise.all([only?null:fits(),...Object.entries(shots).filter(([n])=>!only||n.includes(only)).map(([n,l])=>draw(n,l))]);
await b.close();srv.close()})();
