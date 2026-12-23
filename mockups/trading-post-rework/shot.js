// node shot.js: draws the pictures and lists anything cut off, at every size of screen. ONLY=name draws one; OUT=dir writes there.
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1600,height:900},deviceScaleFactor:+process.env.SCALE||2}),only=process.env.ONLY;
p.on('response',r=>r.status()>399&&console.log(r.status(),r.url()));p.on('pageerror',e=>console.log(e.message));
const root=path.resolve(__dirname,'../..'),srv=http.createServer((q,r)=>{fs.readFile(path.join(root,decodeURIComponent(q.url.split('?')[0])),(e,d)=>{r.writeHead(e?404:200,{'Content-Type':{'.html':'text/html','.js':'text/javascript','.css':'text/css','.png':'image/png'}[path.extname(q.url)]||'text/plain'});r.end(d)})}).listen(0,'127.0.0.1');
await new Promise(r=>srv.on('listening',r));await p.goto(`http://127.0.0.1:${srv.address().port}/mockups/trading-post-rework/index.html`,{waitUntil:'networkidle'});
// Content areas: the screen less the sidebar (230) and top bar (64); upright, less the top bar, activity bar and tabs.
const sizes={'16:9':[1370,836],'16:10':[1210,836],'4:3':[970,836],'21:9':[1870,836],'Large text':[1225,754],'phone':[480,860],'phone Large text':[436,780]};
const buy={id:'woodcutting',pick:'log_ironwood',n:50},sell={id:'fishing',pick:'raw_perch',sell:1,look:'night'},cook={id:'cooking',pick:'truffle_pie',n:10};
if(!process.env.NOCHECK)console.log((await p.evaluate(async([sizes,cases])=>{document.getElementById('out').innerHTML='<div id="at"></div>';const host=await mount(document.getElementById('at')),out=[];
 for(const z in sizes)for(const v of['a','b'])for(const c in cases){const a=await PAGES[v](host,...sizes[z],z.startsWith('phone'),cases[c]);await new Promise(r=>requestAnimationFrame(r));misfits(a).forEach(m=>out.push(`${z} ${v} ${c}: ${m}`))}return[...new Set(out)]},[sizes,{buy,sell,cook,wood:{...buy,deal:'wood'},woodSell:{...sell,deal:'wood'},paper:{...buy,deal:'paper'},paperSell:{...sell,deal:'paper'}}])).join('\n')||'all fits');
const draw=(name,list)=>{if(only&&!name.includes(only))return;return p.evaluate(async list=>{const out=document.getElementById('out');out.innerHTML='<div id="row" style="display:flex;gap:24px;width:max-content">'+list.map(()=>'<div class="at"></div>').join('')+'</div>';
 for(const[i,[v,s,w,h,up]]of list.entries()){const host=await mount(out.querySelectorAll('.at')[i]),a=await PAGES[v](host,w,h,up,s);await new Promise(r=>requestAnimationFrame(r));await paint(host);frost(a,s.look,up)}},list).then(async()=>{await p.waitForTimeout(250);await p.locator('#row').screenshot({path:`${process.env.OUT||__dirname}/${name}.png`});console.log(name)})};
const W=sizes['16:9'],P=[480,960,1];
await draw('0-today',[['today',buy,...W]]);await draw('1-option-a-buying',[['a',buy,...W]]);await draw('2-option-a-selling',[['a',sell,...W]]);await draw('3-option-b',[['b',buy,...W]]);
for(const[i,m]of['wood','paper'].entries())await draw(`${5+i}-option-a-${m}`,[['a',{...buy,deal:m},...W]]);
await draw('4-phone',[['today',buy,...P],['a',buy,...P],['b',buy,...P]]);
if(process.env.OUT){await draw('cook-today',[['today',cook,...W]]);await draw('cook-a',[['a',cook,...W]]);await draw('cook-b',[['b',cook,...W]]);for(const m of['wood','paper']){await draw('sell-'+m,[['a',{...sell,deal:m},...W]]);await draw('phone-'+m,[['a',{...buy,deal:m},...P],['a',{...sell,deal:m},...P]])}await draw('mine-a',[['a',{id:'mining',pick:'ore_iron',n:100,look:'dusk'},...W]]);await draw('4x3-a',[['a',buy,...sizes['4:3']]]);await draw('large-a',[['a',buy,...sizes['Large text']]]);await draw('wide-a',[['a',sell,...sizes['21:9']]]);
 await draw('owner-a',[['a',{...buy,theme:'theme_stone tc-background-h14s12 tc-text-h03s12 tc-accent-h00s00'},...W]]);await draw('phone-sell',[['a',sell,...P],['b',{...sell,reading:1},...P],['a',cook,...P]])}
await b.close();srv.close()})();
