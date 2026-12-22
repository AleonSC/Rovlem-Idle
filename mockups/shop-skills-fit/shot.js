// node shot.js [scale]: the mockup's pictures. node shot.js fit: checks option A in every skill and four states for anything cut
// off. node shot.js built [check]: option B as built, from the game's own USS (built.js): built-*.png, or the same check.
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
(async()=>{const mode=process.argv[2],fit=mode=='fit',built=mode=='built',b=await chromium.launch(),p=await b.newPage({viewport:{width:1600,height:900},deviceScaleFactor:fit||process.argv[3]=='check'?1:+mode||2});
p.on('requestfailed',r=>console.log('missing',r.url()));p.on('pageerror',e=>console.log(e.message));
const root=path.resolve(__dirname,'../..'),srv=http.createServer((q,r)=>{const f=path.join(root,decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{r.writeHead(e?404:200,{'Content-Type':{'.html':'text/html','.js':'text/javascript','.css':'text/css','.png':'image/png'}[path.extname(f)]||'text/plain'});r.end(d)})}).listen(0,'127.0.0.1');
await new Promise(r=>srv.on('listening',r));
await p.goto(`http://127.0.0.1:${srv.address().port}/mockups/shop-skills-fit/index.html`+(fit?'#fit':''));await p.waitForTimeout(500);
if(built){await p.addScriptTag({path:__dirname+'/built.js'});
 if(process.argv[3]=='check'){const bad=await p.evaluate(async()=>{
  const early={lvl:62,tools:0,workers:0,Efficiency:0,bars:0,outfit:0},states=[DEF,early,{lvl:99,tools:5,workers:4,bars:400,outfit:0,Efficiency:20,Thrift:10,Surplus:10},{lvl:1,tools:0,workers:0,bars:0,outfit:0}],seen={};let n=0;
  const sizes={'16:9':[1320,465],'16:10':[1160,465],'4:3':[920,465],'16:9 Large text':[1175,383],'4:3 Large text':[820,383]};
  const at=document.createElement('div');document.body.append(at);const slot=el('');const sh=await mount(at,slot);
  for(const z in sizes)for(const id in SHOP)states.forEach((o,i)=>tiles(id,o).flat().forEach((l,k)=>{const h=built(id,o,...sizes[z],k);slot.replaceChildren(h);n++;misfits(h).forEach(m=>{const key=z+': '+m;(seen[key]=seen[key]||new Set()).add(id)})}));
  return [n+' pages',...Object.keys(seen).map(k=>k+'  ('+[...seen[k]].join(', ')+')')]});console.log(bad.join('\n'))}
 else for(const [name,id,o,pick] of[['built-1-cooking','cooking',{},0],['built-2-farming','farming',{lvl:62,tools:0,workers:0,Efficiency:3,bars:0,outfit:0},2],['built-3-cartography','cartography',{lvl:86},8],['built-4-melee','melee',{Efficiency:7},2]]){
  await p.evaluate(async([id,o,pick])=>{document.getElementById('out').innerHTML=`<div id="shot" style="width:max-content">${page(id,'<div class="area"><div id="at"></div></div>')}</div>`;const sh=await mount(document.getElementById('at'),built(id,o,1320,465,pick));await paint(sh)},[id,o,pick]);await p.waitForTimeout(300);
  await p.locator('#shot').screenshot({path:__dirname+'/'+name+'.png'})}}
else if(fit){const bad=await p.evaluate(()=>{const out=[];document.querySelectorAll('.fit').forEach(f=>{
 f.querySelectorAll('.k').forEach(k=>{const n=k.querySelector('.nm3 b'),t1=k.querySelector('.t1').getBoundingClientRect(),t2=k.querySelector('.t2').getBoundingClientRect(),r=k.getBoundingClientRect(),w=k.querySelector('.lf'),over=[];
  if(t1.bottom>t2.top+.5)over.push('text over buttons by '+(t1.bottom-t2.top).toFixed(1));if(t2.bottom>r.bottom-6)over.push('below card by '+(t2.bottom-r.bottom+6).toFixed(1));
  if(n.scrollWidth>n.clientWidth)over.push('name cut');if(w.scrollWidth>w.clientWidth+1)over.push('left part too wide by '+(w.scrollWidth-w.clientWidth));
  if(over.length)out.push(f.dataset.k+': '+n.textContent+': '+over.join(', '))});
 const a=f.querySelector('.area').getBoundingClientRect(),top=f.querySelector('.screen').getBoundingClientRect().top;
 f.querySelectorAll('.k,.buy').forEach(c=>{if(c.getBoundingClientRect().bottom>a.bottom-14)out.push(f.dataset.k+': past the list')});
 if(Math.abs(a.top-top-284)>1)out.push(f.dataset.k+': list starts at '+(a.top-top))});return [document.querySelectorAll('.fit').length+' pages',...out]});console.log(bad.join('\n'))}
else for(const n of['a-1-cooking','a-2-farming','a-3-cartography','a-4-melee','b-cooking'])await p.locator('#'+n).screenshot({path:__dirname+'/'+n+'.png'});
await b.close();srv.close()})();
