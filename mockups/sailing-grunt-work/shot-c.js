const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1440,height:900},deviceScaleFactor:+process.argv[2]||1});
p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+__dirname+'/index-c.html');await p.waitForTimeout(400);
const names=['sea-1-shipshape','sea-2-leaking'];for(let i=0;i<2;i++){await p.locator('#s'+i+' .screen').screenshot({path:__dirname+'/'+names[i]+'.png'});}
await b.close();})();
