// node shot.js [scale] ; node shot.js gif DIR
const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch(),gif=process.argv[2]=='gif';const p=await b.newPage({viewport:{width:1440,height:900},deviceScaleFactor:gif?1:+process.argv[2]||2});
p.on('requestfailed',r=>console.log('missing',r.url()));p.on('pageerror',e=>console.log(e.message));
await p.goto('file://'+__dirname+'/index.html');await p.waitForTimeout(500);
if(gif){await p.evaluate(()=>gif(0));await p.evaluate(()=>gif(40));await p.evaluate(()=>gif(90));await p.waitForTimeout(400);
 for(let i=0;i<138;i++){await p.evaluate(i=>gif(i),i);await p.locator('#gif').screenshot({path:process.argv[3]+'/f'+String(i).padStart(3,'0')+'.png'});}}
else for(const n of ['1-offer','2-a-step','3-hand-in','4-farewell','5-every-step','6-tracker','7-phones'])await p.locator('#s'+n).screenshot({path:__dirname+'/'+n+'.png'});
await b.close()})();
