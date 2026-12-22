const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1440,height:1800},deviceScaleFactor:+process.argv[2]||1});
p.on('requestfailed',r=>console.log('missing',r.url()));p.on('pageerror',e=>console.log(e.message));
await p.goto('file://'+__dirname+'/index.html');await p.waitForTimeout(400);
await p.locator('#desk .screen').screenshot({path:__dirname+'/1-desktop.png'});await p.locator('#phone').screenshot({path:__dirname+'/2-phone.png'});
for(const s of ['#desk .leaf','#phone .leaf'])console.log(await p.$$eval(s,e=>e.map(x=>[x.scrollHeight,x.clientHeight]+'')));
await b.close();})();
