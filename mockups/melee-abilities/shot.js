const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1440,height:900},deviceScaleFactor:+process.argv[2]||1});
p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>console.log(m.text()));
await p.goto('file://'+__dirname+'/index.html');await p.waitForTimeout(400);
const names=['melee-1-page','melee-2-fight','melee-3-fight-collapsed','melee-4-loadout-picker','melee-5-proficiency'];for(let i=0;i<5;i++){await p.locator('#s'+i+' .screen').screenshot({path:__dirname+'/'+names[i]+'.png'});}
await b.close();})();
