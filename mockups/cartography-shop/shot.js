const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1440,height:900},deviceScaleFactor:+process.argv[2]||1});
await p.goto('file://'+__dirname+'/index.html');await p.waitForTimeout(300);
const names=['cartography-shop-1-skills','cartography-shop-2-upgrades','cartography-shop-3-gear'];for(let i=0;i<3;i++){await p.locator('#s'+i+' .screen').screenshot({path:__dirname+'/'+names[i]+'.png'});}
await b.close();})();
