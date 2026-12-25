// Rank items in the Shop's Skills drawers. Draws the built shop page (../shop-rework/built.js, the game's own styles and art)
// on a skill's next rank. node shot.js [check]
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const root=path.resolve(__dirname,'../..'),R=path.join(__dirname,'../shop-rework');
(async()=>{const check=process.argv[2]=='check',b=await chromium.launch(),p=await b.newPage({viewport:{width:1600,height:900},deviceScaleFactor:check?1:2});
p.on('console',m=>m.type()=='error'||m.text().startsWith('missing')?console.log(m.text()):0);p.on('pageerror',e=>console.log(e.stack));
const srv=http.createServer((q,r)=>{fs.readFile(path.join(root,decodeURIComponent(q.url.split('?')[0])),(e,d)=>{r.writeHead(e?404:200,{'Content-Type':{'.html':'text/html','.js':'text/javascript','.css':'text/css','.png':'image/png'}[path.extname(q.url.split('?')[0])]||'text/plain'});r.end(d)})}).listen(0,'127.0.0.1');
await new Promise(r=>srv.on('listening',r));await p.goto(`http://127.0.0.1:${srv.address().port}/mockups/shop-rework/index.html`);
for(const f of['built-data.js','standing.js','built.js'])await p.addScriptTag({path:path.join(R,f)});
const none={workers:0,Efficiency:0,Thrift:0,Surplus:0,Explore:0,bars:100,outfit:0,gloves:0};
if(check){const bad=await p.evaluate(async none=>{const h=document.createElement('div');document.getElementById('out').replaceChildren(h);const at=await mount(h),seen=new Set();await rooms(['day']);
  for(const id in SHOP)for(const[z,w,hh,P]of[['16:9',1322,816],['4:3',922,816],['phone',460,849,1]])for(const lvl of[12,42,62]){const o={tab:'skills',skill:id,look:'day',portrait:P,check:1,open:1,name:RANKS[id]&&(lvl>60?RANKS[id][2]:RANKS[id][1]).slice(2,3)[0].replace(SHOP[id].n+' Master','Master'),state:Object.assign({},none,{lvl,tools:1})};built(at,o,w,hh);misfits(at,o).forEach(m=>seen.add(z+' '+id+' '+lvl+': '+m))}return[...seen]},none);console.log(bad.length?bad.join('\n'):'everything fits')}
else for(const[name,o,w,h]of[['1-beginner',{tab:'skills',skill:'mining',look:'day',name:'Mine Cart',state:Object.assign({},none,{lvl:12,tools:1})},1322,816],['2-ready',{tab:'skills',skill:'mining',look:'day',name:'Mine Cart',state:Object.assign({},none,{lvl:42,tools:2,Efficiency:4})},1322,816],['3-phone',{tab:'skills',skill:'mining',look:'day',portrait:1,open:1,state:Object.assign({},none,{lvl:12,tools:1})},460,849]]){
  await p.evaluate(async([o,w,h])=>{document.getElementById('out').innerHTML=`<div id="shot" style="background:#0b0a0d;padding:10px;width:${w+20}px;height:${h+20}px;box-sizing:border-box"><div id="at"></div></div>`;await rooms([o.look]);const at=await mount(document.getElementById('at'));built(at,o,w,h);await paint(at)},[o,w,h]);
  await p.waitForTimeout(300);await p.locator('#shot').screenshot({path:path.join(__dirname,name+'.png')})}
await b.close();srv.close()})();
