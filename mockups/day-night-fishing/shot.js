// node shot.js: fishing-phases.png (strip + node area at the game's 20%), underwater-full.png, fishing-cycle.gif.
const {chromium}=require('playwright');const {execFileSync}=require('child_process');const fs=require('fs');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1300,height:900}});
p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+__dirname+'/index.html');await p.waitForTimeout(400);
await p.locator('#phases').screenshot({path:__dirname+'/fishing-phases.png'});
await p.locator('#full').screenshot({path:__dirname+'/underwater-full.png'});
await p.evaluate(()=>document.getElementById('lu').style.setProperty('--op',.6));
const dir=__dirname+'/.frames';fs.mkdirSync(dir,{recursive:true});
for(let i=0;i<96;i++){await p.evaluate(([h,t])=>renderAt(h,t),[i/4,i*0.25]);await p.locator('.panel').first().screenshot({path:`${dir}/${String(i).padStart(3,'0')}.png`});}
await b.close();
execFileSync('python3',['-c',`import glob;from PIL import Image
f=[Image.open(x).convert('RGB').resize((577,279)) for x in sorted(glob.glob('${dir}/*.png'))]
f[0].save('${__dirname}/fishing-cycle.gif',save_all=True,append_images=f[1:],duration=80,loop=0)`]);
fs.rmSync(dir,{recursive:true});})();
