const {chromium}=require('playwright');
// node shot.js [scale]: the three stills, a keyframe strip of the entrance, and frames for entrance.gif (gif.py).
(async()=>{const b=await chromium.launch();const sc=+process.argv[2]||1;const p=await b.newPage({viewport:{width:1440,height:900},deviceScaleFactor:sc});
p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+__dirname+'/index.html');await p.waitForTimeout(2500);
const names=['intro-1-offer','intro-2-decline','intro-3-accepted'];
for(let i=0;i<names.length;i++)await p.locator('#s'+i+' .screen').screenshot({path:__dirname+'/'+names[i]+'.png'});
const fs=require('fs');fs.mkdirSync(__dirname+'/frames',{recursive:true});
const seek=t=>p.evaluate(t=>document.querySelectorAll('#s0 *').forEach(e=>e.getAnimations().forEach(a=>{a.pause();a.currentTime=t})),t);
for(let f=0,t=0;t<=2300;f++,t+=50){await seek(t);await p.locator('#s0 .screen').screenshot({path:__dirname+`/frames/f${String(f).padStart(3,'0')}.png`,scale:'css'});}
await b.close();})();
