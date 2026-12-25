// node shot.js: rank-items-clear.png
const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1500,height:900},deviceScaleFactor:2});
p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+__dirname+'/index.html');await p.waitForTimeout(300);
await p.screenshot({path:__dirname+'/rank-items-clear.png',fullPage:true});await b.close();})();
