const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1552,height:900},deviceScaleFactor:2});
p.on('pageerror',e=>console.log('ERR',e.message));p.on('requestfailed',r=>console.log('MISSING',r.url()));
await p.goto('file://'+__dirname+'/index.html');await p.waitForTimeout(400);
for(const [s,n] of [['#sheet','1-all-outfits'],['#s0 .screen','2-appearance'],['#s1 .screen','3-unlock']])await p.locator(s).screenshot({path:__dirname+'/'+n+'.png'});
await b.close();})();
