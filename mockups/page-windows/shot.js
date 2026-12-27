const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1800,height:900},deviceScaleFactor:+process.argv[2]||1});
p.on('pageerror',e=>console.log('ERR',e.message));p.on('requestfailed',r=>console.log('MISSING',r.url()));
await p.goto('file://'+__dirname+'/index.html');await p.waitForTimeout(400);
const n=['1-wiki','2-settings','3-phone'];
for(let i=0;i<3;i++)await p.locator('#w'+i+' > *').first().screenshot({path:__dirname+'/'+n[i]+'.png'});
await b.close();})();
