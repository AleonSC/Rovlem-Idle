// node shot.js [scale] [only]: the pictures, and anything cut off on 16:9, 16:10, 4:3 and phone pages.
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const S={'1-page':{on:'shrapnel_bomb',crew:1},'2-every-recipe':{all:1},'3-fight':{fight:1},'4-belt':{belt:1},'5-phone':{on:'shrapnel_bomb',phone:1}};
(async()=>{const b=await chromium.launch(),root=path.resolve(__dirname,'../..'),srv=http.createServer((q,r)=>{fs.readFile(path.join(root,decodeURIComponent(q.url.split('?')[0])),(e,d)=>{r.writeHead(e?404:200,{'Content-Type':{'.html':'text/html','.js':'text/javascript','.css':'text/css','.png':'image/png'}[path.extname(q.url)]||'text/plain'});r.end(d)})}).listen(0,'127.0.0.1');
await new Promise(r=>srv.on('listening',r));const only=process.argv[3],open=async scale=>{const p=await b.newPage({viewport:{width:1600,height:900},deviceScaleFactor:scale});p.on('response',r=>r.status()>399&&console.log(r.status(),r.url()));p.on('pageerror',e=>console.log(e.message));p.on('console',m=>console.log(m.text()));
 await p.goto(`http://127.0.0.1:${srv.address().port}/mockups/chemistry/index.html`);return p};
await Promise.all([...Object.entries(S).filter(([n])=>!only||n.includes(only)).map(async([n,o])=>{const p=await open(+process.argv[2]||2);
 const bad=await p.evaluate(async o=>{const out=document.getElementById('out'),C=window.chem,tick=()=>new Promise(r=>requestAnimationFrame(r));
  if(o.on&&!o.phone||o.fight)out.innerHTML='<div id="shot" style="width:1600px;height:900px;overflow:hidden">'+C.screen(o.fight?null:C.by(o.on))+'</div>';else out.innerHTML='<div id="shot" style="width:max-content;background:#12100e"><div id="at"></div></div>';
  const host=await C.mount(document.getElementById('at'));let a;
  if(o.fight){window._beasts=await(await fetch('/Assets/Resources/Art/Anim/monsters.txt')).text();a=C.fight(combatB(host,1370,836,false,{tab:'dungeons',run:10}))}
  else if(o.belt)a=C.belt(host);
  else{const s=o.phone?[480,0]:o.all?[1370,0]:[1370,836];a=C.chemistry(host,...s,!!o.phone,o);await tick();const c=a.querySelector('.content');
   if(!s[1]){const l=a.querySelector('.carousel-track').lastElementChild.getBoundingClientRect().bottom-c.getBoundingClientRect().top;c.style.height=Math.min(o.phone?1560:9999,l+10)+'px'}}
  await tick();await C.paint(host);return C.misfits(a)},o);
 await p.waitForTimeout(250);await p.locator('#shot').screenshot({path:`${__dirname}/${n}.png`});console.log(n,bad.length?bad:'fits')}),
 (async()=>{if(only)return;const p=await open(1);console.log(await p.evaluate(async()=>{const o={},C=window.chem,tick=()=>new Promise(r=>requestAnimationFrame(r));window._beasts=await(await fetch('/Assets/Resources/Art/Anim/monsters.txt')).text();
  for(const [n,w,h,up] of [['16:9',1370,836],['16:10',1210,836],['4:3',970,836],['large text',1225,754],['phone',480,860,1],['phone large text',436,780,1]])for(const v of [{on:'shrapnel_bomb',crew:1},{on:'bane_oil'},{on:'potash'},{fight:1}]){document.getElementById('out').innerHTML='<div id="at"></div>';const host=await C.mount(document.getElementById('at')),a=v.fight?C.fight(combatB(host,w,h,!!up,{tab:'dungeons',run:10})):C.chemistry(host,w,h,!!up,v);await tick();const m=C.misfits(a);if(m.length)o[n+' '+(v.on||'fight')]=m}return o}))})()]);
await b.close();srv.close()})();
