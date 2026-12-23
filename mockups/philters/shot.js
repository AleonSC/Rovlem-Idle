// node shot.js [scale] [only]: the pictures, and anything cut off on 16:9, 16:10, 4:3 and phone pages.
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const S={'1-page':{on:'void',scroll:76},'2-philters':{all:1,open:1},'3-belt':{belt:1},'4-phone':{on:'storm',phone:1,open:1}};
(async()=>{const b=await chromium.launch(),root=path.resolve(__dirname,'../..'),srv=http.createServer((q,r)=>{fs.readFile(path.join(root,decodeURIComponent(q.url.split('?')[0])),(e,d)=>{r.writeHead(e?404:200,{'Content-Type':{'.html':'text/html','.js':'text/javascript','.css':'text/css','.png':'image/png'}[path.extname(q.url)]||'text/plain'});r.end(d)})}).listen(0,'127.0.0.1');
await new Promise(r=>srv.on('listening',r));const only=process.argv[3],open=async scale=>{const p=await b.newPage({viewport:{width:1600,height:900},deviceScaleFactor:scale});p.on('response',r=>r.status()>399&&console.log(r.status(),r.url()));p.on('pageerror',e=>console.log(e.message));p.on('console',m=>console.log(m.text()));
 await p.goto(`http://127.0.0.1:${srv.address().port}/mockups/philters/index.html`);return p};
await Promise.all([...Object.entries(S).filter(([n])=>!only||n.includes(only)).map(async([n,o])=>{const p=await open(+process.argv[2]||2);
 const bad=await p.evaluate(async o=>{const out=document.getElementById('out'),tick=()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
  out.innerHTML=o.on&&!o.phone?'<div id="shot" style="width:1600px;height:900px;overflow:hidden">'+screen(by(o.on))+'</div>':`<div id="shot" style="width:max-content;background:#12100e;padding:${o.belt?28:0}px"><div id="at"></div></div>`;
  const host=await mount(document.getElementById('at'));let a;
  if(o.belt)a=belts(host);else{a=arcana(host,o.phone?480:o.all?940:1370,o.on&&!o.phone?836:0,!!o.phone,o);await tick();
   if(!o.on||o.phone){const c=a.querySelector('.content'),l=a.querySelector('.carousel-track').lastElementChild.getBoundingClientRect().bottom-c.getBoundingClientRect().top;c.style.height=Math.min(o.phone?940:9999,l+10)+'px'}}
  await tick();await paint(host);return misfits(a)},o);
 await p.waitForTimeout(250);await p.locator('#shot').screenshot({path:`${__dirname}/${n}.png`});console.log(n,bad.length?bad:'fits')}),
 (async()=>{if(only)return;const p=await open(1);console.log(await p.evaluate(async()=>{const o={};for(const [n,w,h,up] of [['16:9',1370,836],['16:10',1210,836],['4:3',970,836],['large text',1225,754],['phone',480,860,1],['phone large text',436,780,1]])for(const v of [{on:'void',open:1},{on:'storm'}]){document.getElementById('out').innerHTML='<div id="at"></div>';const a=arcana(await mount(document.getElementById('at')),w,h,!!up,v);await new Promise(r=>requestAnimationFrame(r));const m=misfits(a);if(m.length)o[n+' '+v.on]=m}return o}))})()]);
await b.close();srv.close()})();
