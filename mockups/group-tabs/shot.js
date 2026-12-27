// node shot.js [scale] [only]: the pictures, and anything cut off on other page sizes.
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const S={'0-today':{look:'today'},'1-option-a':{look:'a',open:'Steel'},'2-option-a-another-open':{look:'a',open:'Starforged'},'3-option-b':{look:'b',open:'Steel'},'4-other-skills':{others:1},'6-built':{look:'a',open:'Starforged'},'7-built-phone':{look:'a',open:'Steel',phone:1},'5-phone':{look:'a',open:'Steel',phone:1}};
(async()=>{const b=await chromium.launch(),root=path.resolve(__dirname,'../..'),srv=http.createServer((q,r)=>{fs.readFile(path.join(root,decodeURIComponent(q.url.split('?')[0])),(e,d)=>{r.writeHead(e?404:200,{'Content-Type':{'.html':'text/html','.js':'text/javascript','.css':'text/css','.png':'image/png'}[path.extname(q.url)]||'text/plain'});r.end(d)})}).listen(0,'127.0.0.1');
await new Promise(r=>srv.on('listening',r));const only=process.argv[3],open=async scale=>{const p=await b.newPage({viewport:{width:1600,height:900},deviceScaleFactor:scale});p.on('response',r=>r.status()>399&&console.log(r.status(),r.url()));p.on('pageerror',e=>console.log(e.message));p.on('console',m=>console.log(m.text()));
 await p.goto(`http://127.0.0.1:${srv.address().port}/mockups/group-tabs/index.html`);return p};
for(const[n,o]of Object.entries(S).filter(([n])=>!only||n.includes(only))){const p=await open(+process.argv[2]||2);
 const bad=await p.evaluate(async o=>{const out=document.getElementById('out'),full=o.look&&!o.phone;
  out.innerHTML=full?'<div id="shot" style="width:1600px;height:900px;overflow:hidden">'+screen()+'</div>':'<div id="shot" style="width:max-content;background:#12100e"><div id="at"></div></div>';
  const host=await mount(document.getElementById('at')),a=o.others?others(host):smithing(host,o.phone?480:1370,o.phone?940:836,!!o.phone,o);
  await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));await paint(host);return misfits(a)},o);
 await p.waitForTimeout(250);await p.locator('#shot').screenshot({path:`${__dirname}/${n}.png`});console.log(n,bad.length?bad:'fits')}
if(!only){const p=await open(1);console.log(await p.evaluate(async()=>{const o={};for(const[n,w,h,up]of[['16:9',1370,836],['16:10',1210,836],['4:3',970,836],['phone',480,860,1],['phone large text',436,780,1]])for(const look of['a','b']){document.getElementById('out').innerHTML='<div id="at"></div>';const a=smithing(await mount(document.getElementById('at')),w,h,!!up,{look,open:'Steel'});await new Promise(r=>requestAnimationFrame(r));const m=misfits(a);if(m.length)o[n+' '+look]=m}return o}))}
await b.close();srv.close()})();
