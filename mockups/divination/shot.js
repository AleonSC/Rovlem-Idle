// node shot.js: draws the pictures and lists anything cut off, at every size of screen. ONLY=name draws one; OUT=dir writes there; SCALE=1 is quick.
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1600,height:900},deviceScaleFactor:+process.env.SCALE||2}),only=process.env.ONLY;
p.on('response',r=>r.status()>399&&console.log(r.status(),r.url()));p.on('pageerror',e=>console.log(e.message));
const root=path.resolve(__dirname,'../..'),srv=http.createServer((q,r)=>{fs.readFile(path.join(root,decodeURIComponent(q.url.split('?')[0])),(e,d)=>{r.writeHead(e?404:200,{'Content-Type':{'.html':'text/html','.js':'text/javascript','.css':'text/css','.png':'image/png'}[path.extname(q.url)]||'text/plain'});r.end(d)})}).listen(0,'127.0.0.1');
await new Promise(r=>srv.on('listening',r));await p.goto(`http://127.0.0.1:${srv.address().port}/mockups/divination/index.html`,{waitUntil:'networkidle'});
// Content areas: the screen less the sidebar (230) and top bar (64); upright, less the top bar, activity bar and tabs.
const sizes={'16:9':[1370,836],'16:10':[1210,836],'4:3':[970,836],'21:9':[1870,836],'Large text':[1225,754],phone:[480,860],'phone Large text':[436,780]};
const bad=await p.evaluate(async sizes=>{document.getElementById('out').innerHTML='<div id="at"></div>';const host=await mount(document.getElementById('at')),out=[];
 for(const z in sizes)for(const omen of[0,1]){const a=page(host,...sizes[z],z.startsWith('phone'),{omen});await new Promise(r=>requestAnimationFrame(r));misfits(a).forEach(m=>out.push(z+(omen?' omen':'')+': '+m));
  const c=a.querySelector('.modal');if(c&&c.getBoundingClientRect().height>sizes[z][1]*.93)out.push(z+': the omen window is taller than its room')}return[...new Set(out)]},sizes);
console.log(bad.join('\n')||'all fits');
const draw=async(out,list)=>{if(only&&!out.includes(only))return;await p.evaluate(async list=>{const out=document.getElementById('out');out.innerHTML='<div id="row" style="display:flex;gap:24px;width:max-content">'+list.map(()=>'<div class="at"></div>').join('')+'</div>';
  for(const [i,[w,h,up,s]] of list.entries()){const host=await mount(out.querySelectorAll('.at')[i]);s.pays?pays(host,w):s.sheet?sheet(host,w):page(host,w,h,up,s);await new Promise(r=>requestAnimationFrame(r));await paint(host)}},list);
 await p.waitForTimeout(200);await p.locator('#row').screenshot({path:`${process.env.OUT||__dirname}/${out}.png`});console.log(out)};
await draw('1-springs',[[1370,1000,0,{}]]);await draw('2-readings',[[1370,1050,0,{h:634}]]);await draw('3-omen-window',[[1370,836,0,{omen:1}]]);await draw('4-omen-pays',[[1370,0,0,{pays:1}]]);
await draw('5-energies',[[1370,0,0,{sheet:1}]]);await draw('6-phone',[[480,1010,1,{}],[480,1010,1,{h:+process.env.H||1790}],[480,1010,1,{omen:1}]]);
await b.close();srv.close()})();
