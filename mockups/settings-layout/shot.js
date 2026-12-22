const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1800,height:900},deviceScaleFactor:+process.argv[2]||1});
p.on('pageerror',e=>console.log('ERR',e.message));p.on('requestfailed',r=>console.log('MISSING',r.url()));
await p.goto('file://'+__dirname+'/index.html');await p.waitForTimeout(300);
const n=['1-graphics','2-other-tabs','3-phone','4-title-screen'];
for(let i=0;i<4;i++)await p.locator('#s'+i+' > *').first().screenshot({path:__dirname+'/'+n[i]+'.png'});
await b.close();})();
