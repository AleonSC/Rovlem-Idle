// Renders frames for each wobble style, plus blips.json (when each blip plays). Run: node shot.js; then ./make.sh
const {chromium}=require('playwright');const fs=require('fs');
const FPS=30,OUT=process.argv[2]||__dirname+'/frames';
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:720,height:900},deviceScaleFactor:1});
p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+__dirname+'/index.html');await p.waitForTimeout(300);
const info=await p.evaluate(()=>({total:TOTAL,blips:T}));fs.writeFileSync(__dirname+'/blips.json',JSON.stringify(info));
const box=await p.locator('#stage').boundingBox();
for(const mode of ['hop','shake','both']){const dir=OUT+'/'+mode;fs.mkdirSync(dir,{recursive:true});
 const n=Math.ceil(info.total*FPS);
 for(let f=0;f<n;f++){await p.evaluate(([t,m])=>render(t,m),[f/FPS,mode]);
  await p.screenshot({path:`${dir}/${String(f).padStart(4,'0')}.png`,clip:box});}}
await b.close();})();
