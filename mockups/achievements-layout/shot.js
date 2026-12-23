// node shot.js [scale]: the mockup's pictures; lists anything cut off or past its box.
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1600,height:900},deviceScaleFactor:+process.argv[2]||2});
p.on('requestfailed',r=>console.log('missing',r.url()));p.on('response',r=>r.status()>399&&console.log(r.status(),r.url()));p.on('pageerror',e=>console.log(e.message));p.on('console',m=>console.log(m.text()));
const root=path.resolve(__dirname,'../..'),srv=http.createServer((q,r)=>{const f=path.join(root,decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{r.writeHead(e?404:200,{'Content-Type':{'.html':'text/html','.js':'text/javascript','.css':'text/css','.png':'image/png'}[path.extname(f)]||'text/plain'});r.end(d)})}).listen(0,'127.0.0.1');
await new Promise(r=>srv.on('listening',r));
await p.goto(`http://127.0.0.1:${srv.address().port}/mockups/achievements-layout/index.html`,{waitUntil:'networkidle'});
console.log((await p.evaluate(()=>{const out=[],r=e=>e.getBoundingClientRect();document.querySelectorAll('#out>div').forEach(s=>{const c=r(s.querySelector('.content'));
 s.querySelectorAll('.content *').forEach(e=>{if(e.matches('.hall,.shade'))return;const q=r(e);if(q.bottom>c.bottom+.5||q.right>c.right+.5)out.push(s.id+': '+(e.className||e.tagName)+' past the page by '+Math.max(q.bottom-c.bottom,q.right-c.right).toFixed(0));if(e.scrollWidth>e.clientWidth+1&&e.clientWidth&&!e.children.length)out.push(s.id+': cut "'+e.textContent+'"')});
 s.querySelectorAll('.ca,.pk,.nl,.nmA,.ft2').forEach(e=>{const l=[...e.children].filter(x=>getComputedStyle(x).position!='absolute').pop();if(l&&(r(l).bottom>r(e).bottom+.5||r(l).right>r(e).right+.5))out.push(s.id+': '+e.className+' overflows by '+(r(l).bottom-r(e).bottom).toFixed(0)+' / '+(r(l).right-r(e).right).toFixed(0))})});return [...new Set(out)]})).join('\n')||'all fits');
for(const s of await p.$$('#out>div'))await s.screenshot({path:`${__dirname}/${await s.getAttribute('id')}.png`});
await b.close();srv.close()})();
