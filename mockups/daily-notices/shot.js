const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1600,height:900},deviceScaleFactor:2});
p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>console.log(m.text()));await p.goto('file://'+__dirname+'/index.html');
for(const [n,l] of [['1-landscape',[['wide','day','now']]],['2-portrait',[['tall','day','now'],['tall','night','ready'],['tall','day','all']]],['3-landscape-night',[['wide','night','ready']]]]){
await p.evaluate(l=>sheet(l),l);await p.locator('.row').screenshot({path:__dirname+'/'+n+'.png'})}await b.close()})();
