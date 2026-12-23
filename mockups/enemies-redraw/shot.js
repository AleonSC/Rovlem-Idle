// Pictures of the page: python3 make.py; node shot.js; python3 make.py shots
const {chromium}=require('playwright'),fs=require('fs'),D=__dirname+'/';
(async()=>{const b=await chromium.launch(),open=async(w,h,s)=>{const p=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:s});
 p.on('pageerror',e=>console.log('error',e.message));p.on('requestfailed',r=>r.url().startsWith('file')&&console.log('missing',r.url()));
 await p.goto('file://'+D+'page.html');await p.evaluate(()=>{hold=true});return p};
const shot=async(p,id,now,small,t,path)=>{await p.evaluate(a=>{pick(...a.slice(0,3));at(a[3])},[id,now,small,t]);await p.waitForTimeout(350);await p.evaluate(t=>at(t),t);await p.locator('#frame').screenshot({path})};
fs.rmSync(D+'tmp',{recursive:true,force:true});fs.mkdirSync(D+'tmp');
const wide=[['troll',1.35],['wyvern',.7],['elder_drake',1.35],['threshold_titan',2.45]],small=[['goblin',.7],['frost_giant',1.35],['elder_drake',.7],['rift_stalker',1.35]];
const moving=['bandit','troll','wyvern','frost_giant','elder_drake','hollow_star'],FRAMES=48;
await Promise.all([
 ...[0,1].map(async now=>{const p=await open(1184,900,2);for(const [i,[id,t]] of wide.entries())await shot(p,id,!!now,false,t,`${D}tmp/wide-${i}-${now}.png`)}),
 (async()=>{const p=await open(420,900,2);for(const [i,[id,t]] of small.entries())await shot(p,id,true,true,t,`${D}tmp/phone-${i}.png`)})(),
 ...moving.map(async(id,i)=>{const p=await open(420,900,1);await shot(p,id,true,true,4.8,`${D}tmp/m.png`);
  for(let k=0;k<FRAMES;k++){await p.evaluate(t=>at(t),4.8+k/10);await p.locator('#frame').screenshot({path:`${D}tmp/gif-${String(k).padStart(2,'0')}-${i}.png`})}}),
 ...[[1184,1500],[390,1400]].map(async([w,h])=>{const p=await open(w,h,1);await p.evaluate(()=>{pick('elder_drake',true,false);at(1.35)});await p.waitForTimeout(500);await p.evaluate(()=>at(1.35));
  await p.screenshot({path:`${D}tmp/page-${w}.png`});const o=await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth);if(o)console.log('too wide by',o,'at',w)}),
]);await b.close()})();
