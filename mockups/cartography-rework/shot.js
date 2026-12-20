const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1260,height:900},deviceScaleFactor:+process.argv[2]||1});
p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+__dirname+'/index.html');await p.waitForTimeout(300);
const names=['rework-1-maximized','rework-2-tile','rework-3-poi','rework-4-locked','rework-5-map-table'];
for(let i=0;i<names.length;i++){await p.locator('#s'+i).screenshot({path:__dirname+'/'+names[i]+'.png'});}
await b.close();})();
