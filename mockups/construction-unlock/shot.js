const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1440,height:900},deviceScaleFactor:+process.argv[2]||1});
p.on('pageerror',e=>console.log('ERR',e.message));p.on('requestfailed',r=>console.log('MISS',r.url()));
await p.goto('file://'+__dirname+'/index.html');await p.waitForTimeout(300);
const names=['unlock-1-locked','unlock-3-claim','unlock-4-repairs'];for(let i=0;i<names.length;i++){await p.locator('#s'+i+' .screen').screenshot({path:__dirname+'/'+names[i]+'.png'});}
await p.goto('file://'+__dirname+'/map.html');await p.waitForTimeout(300);
await p.locator('#s0').screenshot({path:__dirname+'/unlock-2-map.png'});
await b.close();})();
