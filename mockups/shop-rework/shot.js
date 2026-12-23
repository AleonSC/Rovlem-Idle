// node shot.js [scale] [name]: the pictures. node shot.js check: anything cut off or spilling, in every picture and every skill.
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
(async()=>{const check=process.argv[2]=='check',b=await chromium.launch(),p=await b.newPage({viewport:{width:1600,height:900},deviceScaleFactor:check?1:+process.argv[2]||2});
p.on('requestfailed',r=>console.log('missing',r.url()));p.on('response',r=>r.status()>=400&&console.log(r.status(),r.url()));p.on('pageerror',e=>console.log(e.message));
const root=path.resolve(__dirname,'../..'),srv=http.createServer((q,r)=>{const f=path.join(root,decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{r.writeHead(e?404:200,{'Content-Type':{'.html':'text/html','.js':'text/javascript','.css':'text/css','.png':'image/png'}[path.extname(f)]||'text/plain'});r.end(d)})}).listen(0,'127.0.0.1');
await new Promise(r=>srv.on('listening',r));await p.goto(`http://127.0.0.1:${srv.address().port}/mockups/shop-rework/index.html`);await p.waitForTimeout(700);
if(check)console.log((await p.evaluate(()=>{const out=[],bad=(root,k)=>{
  root.querySelectorAll('.tg').forEach(t=>{const w=t.clientWidth-6;for(const c of t.children){const r=document.createRange();r.selectNodeContents(c);const tw=r.getBoundingClientRect().width;if(tw>w)out.push(`${k}: tag "${t.textContent}" over by ${(tw-w).toFixed(1)}`)}});
  root.querySelectorAll('.cd').forEach(c=>{const m=c.getBoundingClientRect(),go=c.querySelector('.go');[...c.children].forEach(e=>{const r=e.getBoundingClientRect();if(r.bottom>m.bottom-6||r.right>m.right-6)out.push(`${k}: card spills at ${e.className||e.tagName}`)});if(go&&go.previousElementSibling.getBoundingClientRect().bottom>go.getBoundingClientRect().top)out.push(k+': card overlaps its button')});
  root.querySelectorAll('.chs').forEach(c=>{if(c.scrollWidth>c.clientWidth+1&&!c.closest('.ph2'))out.push(k+': chips spill')});
  root.querySelectorAll('.bay').forEach(y=>{const g=y.querySelector('.gs').getBoundingClientRect(),l=y.querySelector('.bl');if(l&&l.getBoundingClientRect().bottom>g.top+14)out.push(k+': label on the goods');if(l&&l.scrollWidth>y.clientWidth-14)out.push(k+': label too wide')})};
 document.querySelectorAll('.shot').forEach(s=>bad(s,s.id));
 const at=document.createElement('div');document.body.append(at);let n=0;
 for(const id in SHOP)for(const o of[{},{lvl:1,tools:0,workers:0,Efficiency:0,Thrift:0,Surplus:0,outfit:0},{lvl:99,tools:5,workers:4,Efficiency:19,outfit:0}]){const w=wares(id,o),r=[row(bay('UPGRADES',w.U,96,1)),row(...[w.C.length?bay('CREW',w.C,96):'',w.G.length?bay('GEAR',w.G,96):''].filter(Boolean))];at.innerHTML=page('day',cab(skillChips(id),r,speed));bad(at,id+' '+JSON.stringify(o));n++}
 return[n+' skill pages',...new Set(out)]})).join('\n'));
else for(const h of await p.$$('.shot')){const id=(await h.getAttribute('id')).slice(1);if(process.argv[3]&&!id.startsWith(process.argv[3]))continue;await h.screenshot({path:`${__dirname}/${id}.png`})}
await b.close();srv.close()})();
