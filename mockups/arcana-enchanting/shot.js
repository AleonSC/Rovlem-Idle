const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1440,height:900},deviceScaleFactor:+process.argv[2]||1});
p.setDefaultTimeout(5000);p.on('requestfailed',r=>console.log('missing',r.url()));p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+__dirname+'/index.html');await p.waitForTimeout(300);
for(const [i,n] of ['1-enchanting','2-gear-window','3-the-loop','4-phone'].entries())await p.locator('#s'+i+'>*').first().screenshot({path:__dirname+'/'+n+'.png'});
console.log(await p.$$eval('.fit',e=>e.map(x=>x.scrollHeight-x.clientHeight+','+(x.scrollWidth-x.clientWidth)).join(' ')));
await b.close();})();
