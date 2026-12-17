const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1100,height:900},deviceScaleFactor:+process.argv[2]||1});
p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+__dirname+'/index.html');await p.waitForTimeout(300);
const names=['queue-1-overview','queue-2-count','queue-3-until-found','queue-4-thieving-gear'];for(let i=0;i<names.length;i++){await p.locator('#s'+i).screenshot({path:__dirname+'/'+names[i]+'.png'});}
await b.close();})();
