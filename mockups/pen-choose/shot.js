const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1200,height:1200},deviceScaleFactor:+process.argv[2]||1});
p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+__dirname+'/index.html');await p.waitForTimeout(300);
const names=['pen-1-equal-height','pen-2-choose-popup','farm-1-equal-height','farm-2-seed-popup','farm-3-compost-popup'];for(let i=0;i<names.length;i++){await p.locator('#s'+i+' .screen').screenshot({path:__dirname+'/'+names[i]+'.png'});}
await b.close();})();
