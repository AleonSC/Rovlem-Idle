// Pictures of the page: node shot.js (Playwright's Chromium), then python3 make.py grid.
const {chromium}=require('playwright');
const K=['quest_wade_reeds','quest_slip_past','quest_follow_feathers','quest_stake_out','quest_mine_starstone'];
const J=[['1-in-page','quest_wade_reeds|new|0.45|'],...K.flatMap(k=>['today','new'].map(a=>['tmp-'+k+'-'+a,k+'|'+a+'|0.45|']))];
(async()=>{const b=await chromium.launch();await Promise.all(J.map(async([n,h])=>{const t=n[0]=='t',p=await b.newPage({viewport:{width:1440,height:1000},deviceScaleFactor:t?1:2});
p.on('pageerror',e=>console.log(e.message));p.on('requestfailed',r=>console.log('missing',r.url()));
await p.goto('file://'+__dirname+'/page.html#'+encodeURIComponent(h));await p.waitForTimeout(400);
await p.locator(t?'#area':'.screen').screenshot({path:__dirname+'/'+n+'.png'});}));await b.close();})();
