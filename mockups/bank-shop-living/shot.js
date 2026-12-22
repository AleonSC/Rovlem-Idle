const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1440,height:900},deviceScaleFactor:+process.argv[2]||2});
p.on('requestfailed',r=>console.log('missing',r.url()));p.on('pageerror',e=>console.log(e.message));
await p.goto('file://'+__dirname+'/index.html');await p.waitForTimeout(400);
for(const n of ['1-bank','2-shop','3-bank-night','4-shop-night','5-phones'])await p.locator('#s'+n).screenshot({path:__dirname+'/'+n+'.png'});
await b.close()})();
