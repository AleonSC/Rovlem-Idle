// Pictures of the page: node shot.js (Playwright's Chromium), then python3 make.py grid.
const {chromium}=require('playwright');
const J=[['1-in-page','new|0.45||pellwick'],['tmp-0','today|0.2||solenne'],['tmp-1','new|0.2||solenne'],['tmp-2','new|0.45||solenne'],['tmp-3','new|0.45|1|solenne']];
(async()=>{const b=await chromium.launch();await Promise.all(J.map(async([n,h])=>{const p=await b.newPage({viewport:{width:1440,height:1000},deviceScaleFactor:n[0]=='t'?1:2});
p.on('pageerror',e=>console.log(e.message));p.on('requestfailed',r=>console.log('missing',r.url()));
await p.goto('file://'+__dirname+'/page.html#'+encodeURIComponent(h));await p.waitForTimeout(400);
await p.locator(n[0]=='t'?'#area':'.screen').screenshot({path:__dirname+'/'+n+'.png'});}));await b.close();})();
