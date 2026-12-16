const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1440,height:370},deviceScaleFactor:+process.argv[2]||1});
await p.goto('file://'+__dirname+'/index.html');await p.waitForTimeout(200);
await p.screenshot({path:__dirname+'/food-slot.png'});await b.close();})();
