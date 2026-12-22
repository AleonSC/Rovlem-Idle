// node shot.js [scale]: the pictures in README.md
const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1440,height:1800},deviceScaleFactor:+process.argv[2]||1});
p.on('requestfailed',r=>console.log('missing',r.url()));p.on('pageerror',e=>console.log(e.message));
await p.goto('file://'+__dirname+'/index.html');await p.waitForFunction('window.F');await p.evaluate('document.fonts.ready');
const shot=async(n,s,f)=>{await p.evaluate(f);await p.waitForTimeout(400);await p.locator(s).screenshot({path:__dirname+'/'+n+'.png'})};
const only=process.argv[3];const S='#desk .screen';
await shot('1-home',S,()=>{D.hero(186,190,-1)});
await shot('2-furnish',S,()=>{D.open();D.hero(110,188,-1);D.pick('oak_bookshelf',{c:3,r:6})});
await shot('3-whole-house',S,()=>{D.go('cellar');D.zoom(1,590,380)});
await shot('4-wallpaper',S,()=>{D.go('hall');D.hero(186,190,-1);D.S.wall.hall='wall_green_stripes';D.S.floor.hall='floor_parquet';D.decor('wall_green_stripes')});
await shot('5-phone','#phone',()=>{F.open();F.hero(110,188,-1);F.pick('oak_bookshelf',{c:3,r:6})});
await b.close();})();
