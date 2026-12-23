// Pictures of the page: node shot.js (Playwright's Chromium), then python3 make.py grid.
const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();await Promise.all([['tmp-0','today|0.45|'],['tmp-1','new|0.45|']].map(async([n,h])=>{const p=await b.newPage({viewport:{width:1440,height:1000},deviceScaleFactor:1});
p.on('pageerror',e=>console.log(e.message));p.on('requestfailed',r=>console.log('missing',r.url()));
await p.goto('file://'+__dirname+'/page.html#'+encodeURIComponent(h));await p.waitForTimeout(400);
await p.locator('#area').screenshot({path:__dirname+'/'+n+'.png'});}));await b.close();})();
