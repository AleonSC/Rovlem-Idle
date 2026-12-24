// node shot.js [phone|wide] : the pictures. OUT=folder puts them there.
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const V=['today','ready','drawers','smithing'],N=['0-today','1-ready','2-all-skills','3-one-skill'];
const T=['Today','1. Opens here: everything you can buy','2. All skills, with names','3. Inside a drawer'];
const SETS={phone:{f:'phone',s:[460,834],scale:2,cols:4,shots:V.map((v,i)=>[N[i],v,null,T[i]]),more:[['4-living-light','ready','day']]},
 wide:{f:'wide',s:[1612,813],scale:1.5,cols:2,shots:V.map((v,i)=>['wide-'+N[i],v,'day',T[i]]),more:[]},
 // The same on a 16:9 screen, to look at only: node shot.js wide169 with OUT.
 wide169:{f:'wide',s:[1322,816],scale:1,cols:2,shots:V.map((v,i)=>['w169-'+N[i],v,'day',T[i]]),more:[]}};
const one=async name=>{const S=SETS[name],b=await chromium.launch(),p=await b.newPage({viewport:{width:3400,height:1900},deviceScaleFactor:S.scale}),D=process.env.OUT||__dirname,root=path.resolve(__dirname,'../..');
p.on('console',m=>console.log(name,m.text()));p.on('pageerror',e=>console.log(e.stack));
const srv=http.createServer((q,r)=>fs.readFile(path.join(root,decodeURIComponent(q.url.split('?')[0])),(e,d)=>{r.writeHead(e?404:200,{'Content-Type':{'.html':'text/html','.js':'text/javascript','.css':'text/css','.png':'image/png'}[path.extname(q.url)]||'text/plain'});r.end(d)})).listen(0,'127.0.0.1');
await new Promise(r=>srv.on('listening',r));await p.goto(`http://127.0.0.1:${srv.address().port}/mockups/shop-rework/index.html`);
for(const f of['../shop-rework/built-data.js','../shop-rework/built.js','page.js'])await p.addScriptTag({path:path.join(__dirname,f)});
await p.evaluate(()=>rooms(['day']));
const draw=async(list,cap)=>{await p.evaluate(async([list,cap,S])=>{const[w,h]=S.s,out=document.getElementById('out');out.innerHTML=`<div id="shot" style="display:grid;grid-template-columns:repeat(${cap?S.cols:1},${w}px);gap:${S.cols==2?56:26}px;width:max-content;background:#0b0a0d;padding:${cap?16:10}px">${list.map(s=>`<div>${cap?`<div style="font:700 ${S.cols==2?30:19}px Inter,sans-serif;color:#f0cf7a;text-align:center;margin:2px 0 ${S.cols==2?26:14}px">${s[3]}</div>`:''}<div class="pg" style="position:relative;width:${w}px;height:${h}px"></div></div>`).join('')}</div>`;
 const ats=[...out.querySelectorAll('.pg')];for(let i=0;i<list.length;i++){const at=await mount(ats[i]),st=document.createElement('style');st.textContent=PHONE_CSS;at.parentNode.append(st);const n=window[S.f](at,list[i][1],list[i][2],w,h);if(n&&!cap)console.log(list[i][0]+': '+n+' ready');await paint(at);
  if(!cap&&S.f=='wide'&&at.querySelector('.shop-shelves'))misfits(at,{tab:'skills'}).forEach(m=>console.log(list[i][0]+': '+m));
  at.querySelectorAll('.ph .lb,.pw .lb').forEach(e=>{if(e.offsetWidth&&e.scrollWidth>e.clientWidth+1)console.log('cut: '+e.textContent)});const s=at.querySelector('.ph-shelves.fit');if(s&&s.scrollHeight>s.clientHeight)console.log('drawers over by '+(s.scrollHeight-s.clientHeight))}},[list,cap,S]);await p.waitForTimeout(300)};
for(const s of[...S.shots,...S.more]){await draw([s],0);await p.locator('#shot').screenshot({path:D+'/'+s[0]+'.png'})}
await draw(S.shots,1);await p.locator('#shot').screenshot({path:D+'/'+(name=='phone'?'sheet':name+'-sheet')+'.png'});
await b.close();srv.close()};
Promise.all((process.argv[2]?[process.argv[2]]:['phone','wide']).map(one));
