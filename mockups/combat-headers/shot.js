// node shot.js: draws the pictures and lists anything cut off, at every size of screen. ONLY=name draws one.
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1600,height:900},deviceScaleFactor:2}),only=process.env.ONLY;
p.on('response',r=>r.status()>399&&console.log(r.status(),r.url()));p.on('pageerror',e=>console.log(e.message));
const root=path.resolve(__dirname,'../..'),srv=http.createServer((q,r)=>{fs.readFile(path.join(root,decodeURIComponent(q.url.split('?')[0])),(e,d)=>{r.writeHead(e?404:200,{'Content-Type':{'.html':'text/html','.js':'text/javascript','.png':'image/png'}[path.extname(q.url)]||'text/plain'});r.end(d)})}).listen(0,'127.0.0.1');
await new Promise(r=>srv.on('listening',r));await p.goto(`http://127.0.0.1:${srv.address().port}/mockups/combat-headers/index.html`,{waitUntil:'networkidle'});
// Content areas: the screen less the sidebar (230) and top bar (64); upright, less the top bar, activity bar and tabs.
const sizes={'16:9':[1370,836],'16:10':[1210,836],'4:3':[970,836],'21:9':[1870,836],'Large text':[1225,754],'phone':[480,860],'phone Large text':[436,780]};
const cases={plain:{},task:{task:1},locked:{area:1},'long flavour, locked':{area:10},fighting:{fight:1},folded:{fold:1},'headers shut':{shut:1}};
const bad=await p.evaluate(async([sizes,cases])=>{document.getElementById('out').innerHTML='<div id="at"></div>';const host=await mount(document.getElementById('at')),out=[];
 for(const z in sizes)for(const c in cases){const a=combat(host,...sizes[z],z.startsWith('phone'),cases[c]);await new Promise(r=>requestAnimationFrame(r));misfits(a).forEach(m=>out.push(z+' '+c+': '+m))}return[...new Set(out)]},[sizes,cases]);
console.log(bad.join('\n')||'all fits');
const draw=(list,out)=>p.evaluate(async list=>{const out=document.getElementById('out');out.innerHTML='<div id="row" style="display:flex;gap:24px;width:max-content">'+list.map(()=>'<div class="at"></div>').join('')+'</div>';const said=[];
 for(const [i,[s,w,h,up]] of list.entries()){const host=await mount(out.querySelectorAll('.at')[i]),a=combat(host,w,h,up,s);await new Promise(r=>requestAnimationFrame(r));await paint(host);const c=a.querySelector('.content').getBoundingClientRect();
  const at=(q,k)=>{const e=a.querySelector(q);return e?Math.round(e.getBoundingClientRect()[k]-c.top):'none'};said.push(`cards start at ${at('.monster-card','top')}, FIGHT ends at ${at('.monster-acts','bottom')}`)}return said.join('; ')},list)
 .then(async said=>{console.log(out,said);await p.waitForTimeout(200);await p.locator('#row').screenshot({path:`${process.env.OUT||__dirname}/${out}.png`})});
const W=sizes['16:9'],P=[{},{task:1},{area:10}].map(s=>[s,480,1130,1]),X=[{area:1},{fight:1},{fold:1},{shut:1}].map(s=>[s,1000,1010]);
for(const [out,list] of [['built-1',[[{},...W]]],['built-2-locked',[[{area:1},...W]]],['built-3-phone',P],...process.env.OUT?[['states',X],['4x3',[[{task:1},...sizes['4:3']]]]]:[]])if(!only||out.includes(only))await draw(list,out);
await b.close();srv.close()})();
