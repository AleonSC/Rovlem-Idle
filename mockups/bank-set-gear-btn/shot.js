const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:960,height:300},deviceScaleFactor:+process.argv[2]||1});
await p.goto('file://'+__dirname+'/index.html');await p.waitForTimeout(200);
await p.locator('.wrap').screenshot({path:__dirname+'/set-gear-btn.png'});await b.close();})();
