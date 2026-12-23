const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1260,height:900},deviceScaleFactor:+process.argv[2]||1});
p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>console.log(m.text()));
await p.goto('file://'+__dirname+'/index.html');await p.waitForTimeout(2000);
const names=['areas-1-journey','areas-2-homeland','areas-3-closeups','areas-4-trail-or-not'];
for(let i=0;i<names.length;i++){await p.locator('#s'+i).screenshot({path:__dirname+'/'+names[i]+'.png'});}
await b.close();})();
