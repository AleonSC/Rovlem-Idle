// node shot.js [scale]: the mockup's pictures; lists anything cut off or past its box. node shot.js built [check]: option B as built,
// from the game's own USS (built.js): built-*.png, or only the check (every size, every tab, many saves).
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1600,height:900},deviceScaleFactor:process.argv[3]=='check'?1:+process.argv[2]||2});
p.on('requestfailed',r=>console.log('missing',r.url()));p.on('response',r=>r.status()>399&&console.log(r.status(),r.url()));p.on('pageerror',e=>console.log(e.message));p.on('console',m=>console.log(m.text()));
const root=path.resolve(__dirname,'../..'),srv=http.createServer((q,r)=>{const f=path.join(root,decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{r.writeHead(e?404:200,{'Content-Type':{'.html':'text/html','.js':'text/javascript','.css':'text/css','.png':'image/png'}[path.extname(f)]||'text/plain'});r.end(d)})}).listen(0,'127.0.0.1');
await new Promise(r=>srv.on('listening',r));
await p.goto(`http://127.0.0.1:${srv.address().port}/mockups/achievements-layout/index.html`,{waitUntil:'networkidle'});
if(process.argv[2]=='built'){await p.addScriptTag({path:__dirname+'/built.js'});
 // Content areas: the screen less the sidebar (230) and top bar (64); upright, less the top bar, activity bar and tabs.
 const sizes={'16:9':[1370,836],'16:10':[1210,836],'4:3':[970,836],'21:9':[1870,836],'16:9 Large text':[1225,754],'16:9 Small text':[1548,936],'phone':[480,860],'phone Large text':[436,780]};
 if(process.argv[3]=='check')console.log((await p.evaluate(async sizes=>{document.getElementById('out').innerHTML='<div id="at"></div>';const host=await mount(document.getElementById('at')),seen={};let n=0;
  const saves=[NOW,LATE,...[1,9,10,24,25,49,50,74,75,98,99].map(l=>({lv:Object.fromEntries(SK.map(s=>[s[0],l])),act:Object.fromEntries(SK.map(s=>[s[0],l*110])),v:{total:l*23,proficiency:l,kills:l*110,pets:l>98?24:l>40?5:0,items:l>98?100:l,completion:l,sales:l*110000,spent:l*11000}}))];
  for(const z in sizes)for(const s of saves)for(const [t,k] of[['Skills','sailing'],['Combat','kills'],['Combat','kill_troll_100'],['Collection','items'],['Wealth','sales']]){setState(s);const up=z.startsWith('phone'),app=await panel(host,...sizes[z],t,k,up);if(up)popup(app,k);n++;misfits(app,t,up).forEach(m=>{const q=z+': '+m;seen[q]=(seen[q]||0)+1})}
  return[n+' pages',...Object.keys(seen).map(k=>k+'  (x'+seen[k]+')')]},sizes)).join('\n'));
 else for(const [name,st,t,k,z] of[['built-1-skills','NOW','Skills','sailing','16:9'],['built-2-skills-late','LATE','Skills','mining','16:9'],['built-3-combat','LATE','Combat','kills','16:9'],['built-4-collection','LATE','Collection','pets','16:9'],['built-5-wealth','LATE','Wealth','sales','16:9'],['built-6-phone','NOW','Skills','sailing','phone'],['built-7-phone-card','NOW','Skills','sailing','phone+'],['built-8-phone-combat','LATE','Combat','kills','phone']]){
  await p.evaluate(async([st,t,k,z,size])=>{setState(st=='NOW'?NOW:LATE);const up=z[0]=='p',out=document.getElementById('out');out.innerHTML=`<div id="shot" style="width:max-content">${up?'<div id="at"></div>':page('<div id="at"></div>')}</div>`;
   const at=document.getElementById('at');if(!up){const c=at.closest('.content');c.style.padding=0;c.style.display='block';window._size=[c.clientWidth,c.clientHeight]}const host=await mount(at),app=await panel(host,...(up?size:window._size),t,k,up);if(z.endsWith('+'))popup(app,k);await paint(host)},[st,t,k,z,sizes['phone']]);
  await p.waitForTimeout(200);await p.locator('#shot').screenshot({path:`${process.env.OUT||__dirname}/${name}.png`})}
 await b.close();srv.close();return}
console.log((await p.evaluate(()=>{const out=[],r=e=>e.getBoundingClientRect();document.querySelectorAll('#out>div').forEach(s=>{const c=r(s.querySelector('.content'));
 s.querySelectorAll('.content *').forEach(e=>{if(e.matches('.hall,.shade'))return;const q=r(e);if(q.bottom>c.bottom+.5||q.right>c.right+.5)out.push(s.id+': '+(e.className||e.tagName)+' past the page by '+Math.max(q.bottom-c.bottom,q.right-c.right).toFixed(0));if(e.scrollWidth>e.clientWidth+1&&e.clientWidth&&!e.children.length)out.push(s.id+': cut "'+e.textContent+'"')});
 s.querySelectorAll('.ca,.pk,.nl,.nmA,.ft2').forEach(e=>{const l=[...e.children].filter(x=>getComputedStyle(x).position!='absolute').pop();if(l&&(r(l).bottom>r(e).bottom+.5||r(l).right>r(e).right+.5))out.push(s.id+': '+e.className+' overflows by '+(r(l).bottom-r(e).bottom).toFixed(0)+' / '+(r(l).right-r(e).right).toFixed(0))})});return [...new Set(out)]})).join('\n')||'all fits');
for(const s of await p.$$('#out>div'))await s.screenshot({path:`${__dirname}/${await s.getAttribute('id')}.png`});
await b.close();srv.close()})();
