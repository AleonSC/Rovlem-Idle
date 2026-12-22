// node shot.js: the still sheets and the harvest loop's frames (the gif is put together by gif.py).
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1340,height:1000},deviceScaleFactor:2});
p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>m.type()=='error'&&console.log(m.text()));
await p.goto('file://'+__dirname+'/index.html#shots');
for(const n of ['1-before-after','2-all-five','3-phone']){await p.evaluate(n=>sheet(n),n);await p.locator('.sheet').screenshot({path:__dirname+'/'+n+'.png'})}
const d=process.argv[2];if(d){fs.mkdirSync(d,{recursive:true});const q=await b.newPage({viewport:{width:1262,height:156}});await q.goto('file://'+__dirname+'/index.html#shots');
for(let f=0;f<108;f++){await q.evaluate(f=>anim(f,'day'),f);await q.screenshot({path:d+'/'+String(f).padStart(3,'0')+'.png'})}}
await b.close()})();
