// node shot.js [name]: the pictures of the page as built (page.js). node shot.js check: every size of screen and state, for anything cut off or past its box.
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1600,height:900},deviceScaleFactor:+process.env.SCALE||2}),root=path.resolve(__dirname,'../..'),arg=process.argv[2];
p.on('response',r=>r.status()>399&&console.log(r.status(),r.url()));p.on('pageerror',e=>console.log(e.message));
const srv=http.createServer((q,r)=>{fs.readFile(path.join(root,decodeURIComponent(q.url.split('?')[0])),(e,d)=>{r.writeHead(e?404:200,{'Content-Type':{'.html':'text/html','.js':'text/javascript','.css':'text/css','.png':'image/png'}[path.extname(q.url)]||'text/plain'});r.end(d)})}).listen(0,'127.0.0.1');
await new Promise(r=>srv.on('listening',r));await p.goto(`http://127.0.0.1:${srv.address().port}/mockups/slayer/index.html`,{waitUntil:'networkidle'});
for(const f of['../slayer/built.js','page.js'])await p.addScriptTag({path:path.join(__dirname,f)});
// Content areas: the screen less the sidebar and top bar; upright, less the top bar, activity bar and tabs.
const sizes={'16:9':[1370,836],'16:10':[1210,836],'4:3':[970,836],'21:9':[1870,836],'Large text':[1225,754],'4:3 Large text':[868,754],'phone':[480,785],'phone 16:9':[480,610],'phone Large text':[436,710],'small window':[700,420],'tiny phone':[400,470]};
if(arg=='check'){console.log((await p.evaluate(async sizes=>{document.getElementById('out').innerHTML='<div id="at"></div>';const host=await pages(document.getElementById('at')),out=[];
 for(const z in sizes)for(const o of[{state:'now'},{state:'ready'},{state:'all'},{state:'now',long:1},{state:'ready',long:1}]){const a=daily(host,...sizes[z],z.startsWith('phone'),o);await new Promise(r=>requestAnimationFrame(r));const n=z+' '+o.state+(o.long?' (long names)':'')+': ',R=e=>e.getBoundingClientRect(),P=R(a.querySelector('.content')),C=R(a.querySelector('.daily-board'));
  misfits(a).forEach(m=>out.push(n+m));const T=R(a.querySelector('.carousel-track')),V=R(a.querySelector('.carousel')),B=R(a.querySelector('.daily-body'));if(B.bottom>V.bottom+.5)out.push(n+'the list scrolls by '+Math.round(B.bottom-V.bottom));if(C.bottom>P.bottom+.5)out.push(n+'the board runs past the page');if(C.right>P.right||C.left<P.left)out.push(n+'board wider than the page')
  a.querySelectorAll('.daily-task').forEach(e=>[...e.children].forEach(k=>{if(R(k).width&&!k.matches('.daily-stamp,.banner-card-frame')&&(R(k).bottom>R(e).bottom-8||R(k).right>R(e).right-6))out.push(n+k.className+' off its paper')}))}
 return[...new Set(out)]},sizes)).join('\n')||'all fits');await b.close();srv.close();return}
const W=[1370,836],T=[480,785],S={'built-1-board':[[null,W,{state:'now'}]],'built-2-ready-and-done':[['A TASK READY TO CLAIM',W,{state:'ready'}],['ALL THREE DONE',W,{state:'all'}]],
 'built-3-phone':[['UNDER WAY',T,{state:'now'},1],['ONE READY',T,{state:'ready'},1],['ALL DONE',T,{state:'all'},1],['A SHORT PHONE',[480,610],{state:'ready'},1]],'x-43':[['4:3',[970,836],{state:'ready'}]]};
for(const name in S){if(arg?!name.startsWith(arg):name[0]=='x')continue;await p.evaluate(async list=>{const out=document.getElementById('out');
  out.innerHTML=`<div id="shot" style="width:max-content;background:#0a0908;${list[0][0]?'display:flex;gap:24px;padding:24px':''}">${list.map(([t])=>t?`<div><div style="font:700 20px Inter,sans-serif;letter-spacing:3px;color:#f3cd75;margin:0 0 14px 2px">${t}</div><div class="at" style="border:1px solid #3e342b"></div></div>`:screen('<div class="at"></div>')).join('')}</div>`;
  const at=[...out.querySelectorAll('.at')];for(let i=0;i<list.length;i++){let[t,s,o,up]=list[i];if(!t){const c=at[i].closest('.content');c.style.padding=0;c.style.display='block';s=[c.clientWidth,c.clientHeight]}const h=await pages(at[i]);daily(h,...s,!!up,o);await new Promise(r=>requestAnimationFrame(r));await paint(h)}},S[name]);
 await p.waitForTimeout(200);await p.locator('#shot').screenshot({path:`${process.env.OUT||__dirname}/${name}.png`})}
await b.close();srv.close()})();
