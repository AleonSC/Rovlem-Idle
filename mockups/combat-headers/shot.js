// node shot.js: draws the pictures and lists anything cut off that isn't today, at every size of screen.
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1600,height:900},deviceScaleFactor:2}),only=process.argv[2];
p.on('response',r=>r.status()>399&&console.log(r.status(),r.url()));p.on('pageerror',e=>console.log(e.message));
const root=path.resolve(__dirname,'../..'),srv=http.createServer((q,r)=>{fs.readFile(path.join(root,decodeURIComponent(q.url.split('?')[0])),(e,d)=>{r.writeHead(e?404:200,{'Content-Type':{'.html':'text/html','.js':'text/javascript','.png':'image/png'}[path.extname(q.url)]||'text/plain'});r.end(d)})}).listen(0,'127.0.0.1');
await new Promise(r=>srv.on('listening',r));await p.goto(`http://127.0.0.1:${srv.address().port}/mockups/combat-headers/index.html`,{waitUntil:'networkidle'});
// Content areas: the screen less the sidebar (230) and top bar (64); upright, less the top bar, activity bar and tabs.
const sizes={'16:9':[1370,836],'16:10':[1210,836],'4:3':[970,836],'21:9':[1870,836],'Large text':[1225,754],'phone':[480,860]};
const bad=await p.evaluate(async sizes=>{document.getElementById('out').innerHTML='<div id="at"></div>';const host=await mount(document.getElementById('at')),out=[];
 for(const z in sizes)for(const v of ['a','b'])for(const task of [0,1]){const a=combat(host,...sizes[z],z=='phone',{v,task});await new Promise(r=>requestAnimationFrame(r));const bad=misfits(a),old=misfits(combat(host,...sizes[z],z=='phone',{v:'today',task}));bad.filter(m=>!old.includes(m)).forEach(m=>out.push(z+' '+v+(task?' with a task':'')+': '+m))}return[...new Set(out)]},sizes);
console.log(bad.join('\n')||'all fits');
const draw=(list,out)=>p.evaluate(async list=>{const out=document.getElementById('out');out.innerHTML='<div id="row" style="display:flex;gap:24px;width:max-content">'+list.map(()=>'<div class="at"></div>').join('')+'</div>';const said=[];
 for(const [i,[s,w,h,up]] of list.entries()){const host=await mount(out.querySelectorAll('.at')[i]),a=combat(host,w,h,up,s);await new Promise(r=>requestAnimationFrame(r));await paint(host);const c=a.querySelector('.content').getBoundingClientRect();
  said.push(s.v+': cards start at '+Math.round(a.querySelector('.monster-card').getBoundingClientRect().top-c.top)+', FIGHT ends at '+Math.round(a.querySelector('.monster-fight').getBoundingClientRect().bottom-c.top))}return said.join('; ')},list)
 .then(async said=>{console.log(out,said);await p.waitForTimeout(200);await p.locator('#row').screenshot({path:`${process.env.OUT||__dirname}/${out}.png`})});
const W=sizes['16:9'],P=['today','a','b'].map(v=>[{v},480,1130,1]);
for(const [out,list] of [['0-today',[[{v:'today'},...W]]],['1-option-a',[[{v:'a'},...W]]],['2-option-b',[[{v:'b'},...W]]],['3-slayer-task',[[{v:'a',task:1},...W]]],['4-phone',P],...process.env.OUT?[['4x3',[[{v:'a',task:1},...sizes['4:3']]]]]:[]])if(!only||out.includes(only))await draw(list,out);
await b.close();srv.close()})();
