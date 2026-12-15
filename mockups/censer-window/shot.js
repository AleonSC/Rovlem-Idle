const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1245,height:2800},deviceScaleFactor:+process.argv[2]||1});
p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+__dirname+'/index.html');await p.waitForTimeout(300);
const n=['censer-1-icon','censer-2-window','censer-3-empty'];
for(let i=0;i<3;i++){const r=await p.locator('#s'+i).boundingBox();await p.screenshot({path:__dirname+'/'+n[i]+'.png',clip:{x:0,y:r.y+135,width:1245,height:697}});}
await b.close();})();
