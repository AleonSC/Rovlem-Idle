// node shot.js [scale]: 1-slayer.png and 2-dungeon.png; lists anything cut off or past its box.
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1600,height:900},deviceScaleFactor:+process.argv[2]||2});
p.on('response',r=>r.status()>399&&console.log(r.status(),r.url()));p.on('pageerror',e=>console.log(e.message));
const root=path.resolve(__dirname,'../..'),srv=http.createServer((q,r)=>{fs.readFile(path.join(root,decodeURIComponent(q.url.split('?')[0])),(e,d)=>{r.writeHead(e?404:200,{'Content-Type':{'.html':'text/html','.js':'text/javascript','.css':'text/css','.png':'image/png'}[path.extname(q.url)]||'text/plain'});r.end(d)})}).listen(0,'127.0.0.1');
await new Promise(r=>srv.on('listening',r));await p.goto(`http://127.0.0.1:${srv.address().port}/mockups/slayer/index.html`,{waitUntil:'networkidle'});
console.log((await p.evaluate(()=>{const o=[],r=e=>e.getBoundingClientRect();document.querySelectorAll('.content').forEach(c=>{const C=r(c);c.querySelectorAll('*').forEach(e=>{if(e.matches('.bk,.cv,.lay'))return;const q=r(e);if(q.bottom>C.bottom+.5||q.right>C.right+.5)o.push((e.className||e.tagName)+' past the page: '+e.textContent.slice(0,30));
 if(e.children.length==0&&e.clientWidth&&e.scrollWidth>e.clientWidth+1)o.push('cut: '+e.textContent)});
 c.querySelectorAll('.po,.bc,.si,.fo,.st').forEach(e=>{const l=[...e.children].filter(x=>getComputedStyle(x).position!='absolute').pop();if(l&&(r(l).bottom>r(e).bottom+.5||r(l).right>r(e).right+.5))o.push(e.className+' overflows: '+l.textContent.slice(0,30))})});return[...new Set(o)]})).join('\n')||'all fits');
for(const id of ['1-slayer','2-dungeon'])await p.locator(`[id="${id}"]`).screenshot({path:`${__dirname}/${id}.png`});await b.close();srv.close()})();
