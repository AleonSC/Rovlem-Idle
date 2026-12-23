// node shot.js: draws the pictures, and lists anything cut off at every size of screen (CHECK=1: only the list). ONLY=name draws one; OUT=dir writes
// there, with the other sizes too.
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1600,height:900},deviceScaleFactor:+process.env.SCALE||2}),only=process.env.ONLY,out=process.env.OUT||__dirname;
p.on('response',r=>r.status()>399&&!r.url().endsWith('favicon.ico')&&console.log(r.status(),r.url()));p.on('pageerror',e=>console.log(e.stack));
const root=path.resolve(__dirname,'../..'),srv=http.createServer((q,r)=>{fs.readFile(path.join(root,decodeURIComponent(q.url.split('?')[0])),(e,d)=>{r.writeHead(e?404:200,{'Content-Type':{'.html':'text/html','.js':'text/javascript','.css':'text/css','.png':'image/png'}[path.extname(q.url)]||'text/plain'});r.end(d)})}).listen(0,'127.0.0.1');
await new Promise(r=>srv.on('listening',r));await p.goto(`http://127.0.0.1:${srv.address().port}/mockups/reaper-shop/index.html`,{waitUntil:'networkidle'});
// Content areas: the screen less the sidebar (230) and top bar (64); upright, less the top bar, activity bar and tabs.
const sizes={'16:9':[1370,836],'16:10':[1210,836],'4:3':[970,836],'21:9':[1870,836],'Large text':[1225,754],'4:3 Large text':[867,754],'phone':[480,860],'phone Large text':[436,780]};
if(!process.env.NOCHECK)console.log((await p.evaluate(async sizes=>{document.getElementById('out').innerHTML='<div id="at"></div>';const host=await mount(document.getElementById('at')),out=new Map(),r=e=>e.getBoundingClientRect();
 for(const z in sizes)for(const c in YOU)for(const pick of[...OFFERS.map(o=>o.id),...YOU[c].keep.map(k=>k[0])]){const a=await PAGES.shop(host,...sizes[z],z.startsWith('phone'),YOU[c],pick),bad=misfits(a),q=s=>[...a.querySelectorAll(s)];await new Promise(r=>requestAnimationFrame(r));
  // the shop's own: goods under their shelf's label, things past a box, the card's words into its button
  q('.rs-bay').forEach(b=>{const l=b.querySelector('.rs-bay-label');if(r(l).right>r(b).right)bad.push('label past its bay: '+l.textContent);b.querySelectorAll('.rs-art').forEach(g=>{if(r(g).top<r(l).bottom-2&&r(g).left<r(l).right)bad.push('art under the label: '+l.textContent)})});
  q('.rs-base,.rs-tag,.rs-tag-line,.rs-card,.rs-pair-cell,.rs-ledger').forEach(b=>{for(const k of b.children)if(getComputedStyle(k).position!='absolute'&&r(k).width&&(r(k).right>r(b).right+.5||r(k).left<r(b).left-.5||r(k).bottom>r(b).bottom+.5))bad.push(b.className.split(' ').pop()+' overflows: '+k.textContent)});
  q('.rs-base').forEach(b=>{const k=[...b.children].filter(e=>r(e).width);k.slice(1).forEach((e,i)=>{if(r(e).left<r(k[i]).right)bad.push('base crowded at: '+e.textContent)})});
  bad.forEach(m=>{const n=z+' | '+m;out.set(n,(out.get(n)||new Set()).add(c))})}
 return[...out].map(([m,c])=>m+'  ('+[...c].join(', ')+')')},sizes)).join('\n')||'all fits');
const draw=async(name,list,zoom=1)=>{if(only&&!name.includes(only))return;await p.evaluate(async([list,zoom])=>{const out=document.getElementById('out');out.innerHTML=`<div id="row" style="display:flex;gap:24px;width:max-content">`+list.map(x=>`<div>${x[6]?`<div style="font:700 22px Inter,sans-serif;color:#f3cd75;padding:14px 4px 12px">${x[6]}</div>`:''}<div class="at"></div></div>`).join('')+'</div>';
 for(const[i,[v,c,w,h,up,pick]]of list.entries()){const host=await mount(out.querySelectorAll('.at')[i]),a=await PAGES[v](host,w,h,!!up,YOU[c],pick);await new Promise(r=>requestAnimationFrame(r));await paint(host);if(v=='today')frost(a,!!up)}Object.assign(document.getElementById('row').style,{transform:`scale(${zoom})`,transformOrigin:'0 0'})},[list,zoom]);await p.waitForTimeout(250);await p.locator('#row').screenshot({path:`${out}/${name}.png`})};
const W=sizes['16:9'],P=sizes.phone;
if(!process.env.CHECK){await draw('0-today-vs-shop',[['today','now',...W,0,'','Today'],['shop','now',...W,0,'mark_for_death','The Reaper\'s shop']],.6);
await draw('1-shop',[['shop','now',...W,0,'mark_for_death']]);await draw('2-relic',[['shop','now',...W,0,'reapers_scythe']]);await draw('3-keep',[['shop','now',...W,0,'astralite_platebody']]);
await draw('4-phone',[['today','now',...P,1,'','Today'],['shop','now',...P,1,'mark_for_death','The Reaper\'s shop']]);
if(process.env.OUT){for(const z of['16:10','4:3','Large text','4:3 Large text','21:9'])await draw('x-'+z.replace(/\W/g,''),[['shop','now',...sizes[z],0,'reapers_scythe']]);await draw('x-full',[['shop','full',...W,0,'wooden_sword']]);await draw('x-none',[['shop','none',...W,0,'mark_for_death']]);
 await draw('x-phones',[['shop','full',...sizes['phone Large text'],1,'wooden_sword'],['shop','none',...sizes['phone Large text'],1,'reapers_scythe'],['shop','now',...P,1,'reapers_scythe'],['shop','now',...P,1,'astralite_platebody']])}}
await b.close();srv.close()})();
