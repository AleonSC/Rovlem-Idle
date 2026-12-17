const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1340,height:900},deviceScaleFactor:+process.argv[2]||1});
p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+__dirname+'/index.html');await p.waitForTimeout(300);
const names=['1-energy-blade','2-circuit-armour','3-matched-sets'];for(let i=0;i<names.length;i++){await p.locator('#s'+i).screenshot({path:__dirname+'/'+names[i]+'.png'});}
await b.close();})();
