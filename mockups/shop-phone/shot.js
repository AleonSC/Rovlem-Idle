// node shot.js : the pictures. OUT=folder puts them there.
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:2100,height:1000},deviceScaleFactor:2}),D=process.env.OUT||__dirname,root=path.resolve(__dirname,'../..');
p.on('console',m=>console.log(m.text()));p.on('pageerror',e=>console.log(e.stack));
const srv=http.createServer((q,r)=>fs.readFile(path.join(root,decodeURIComponent(q.url.split('?')[0])),(e,d)=>{r.writeHead(e?404:200,{'Content-Type':{'.html':'text/html','.js':'text/javascript','.css':'text/css','.png':'image/png'}[path.extname(q.url)]||'text/plain'});r.end(d)})).listen(0,'127.0.0.1');
await new Promise(r=>srv.on('listening',r));await p.goto(`http://127.0.0.1:${srv.address().port}/mockups/shop-rework/index.html`);
for(const f of['../shop-rework/built-data.js','../shop-rework/built.js','page.js'])await p.addScriptTag({path:path.join(__dirname,f)});
const shots=[['0-today','today',null,'Today'],['1-ready','ready',null,'1. Opens here: everything you can buy'],['2-all-skills','drawers',null,'2. All skills, with names'],['3-one-skill','smithing',null,'3. Inside a drawer']];
const draw=async(list,cap)=>{await p.evaluate(async([list,cap])=>{const out=document.getElementById('out');out.innerHTML=`<div id="shot" style="display:flex;gap:26px;width:max-content;background:#0b0a0d;padding:${cap?16:10}px">${list.map(s=>`<div>${cap?`<div style="font:700 19px Inter,sans-serif;color:#f0cf7a;text-align:center;margin:2px 0 14px">${s[3]}</div>`:''}<div class="pg" style="position:relative;width:460px;height:834px"></div></div>`).join('')}</div>`;
 const ats=[...out.querySelectorAll(".pg")];for(let i=0;i<list.length;i++){const at=await mount(ats[i]),st=document.createElement('style');st.textContent=PHONE_CSS;at.parentNode.append(st);const n=phone(at,list[i][1],list[i][2],460,834);if(n)console.log(list[i][0]+': '+n+' ready');await paint(at);
  at.querySelectorAll('.ph .lb').forEach(e=>{if(e.offsetWidth&&e.scrollWidth>e.clientWidth+1)console.log('cut: '+e.textContent)});const s=at.querySelector('.ph-shelves.fit');if(s&&s.scrollHeight>s.clientHeight)console.log('drawers over by '+(s.scrollHeight-s.clientHeight))}},[list,cap]);await p.waitForTimeout(300)};
for(const s of shots){await draw([s],0);await p.locator('#shot').screenshot({path:D+'/'+s[0]+'.png'})}
await draw(shots.slice(0,4),1);await p.locator('#shot').screenshot({path:D+'/sheet.png'});
await b.close();srv.close()})();
