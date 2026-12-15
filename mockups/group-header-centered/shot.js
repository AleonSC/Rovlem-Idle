const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1200,height:900},deviceScaleFactor:+process.argv[2]||1});
p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+__dirname+'/index.html');await p.waitForTimeout(300);
const n=['1-now','2-proposed','3-proposed-phone'];for(let i=0;i<3;i++)await p.locator('#s'+i).screenshot({path:__dirname+'/'+n[i]+'.png'});
await b.close();})();
