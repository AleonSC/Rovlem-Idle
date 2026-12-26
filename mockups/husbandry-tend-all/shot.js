// Pictures of the page: node shot.js (Playwright's Chromium).
const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});await Promise.all([['1-in-page','page','.screen'],['2-states','states','.sheet'],['3-phone','phone','.phone']].map(async([n,h,s])=>{
const p=await b.newPage({viewport:{width:1440,height:1000},deviceScaleFactor:2});p.on('pageerror',e=>console.log(e.message));p.on('requestfailed',r=>console.log('missing',r.url()));
await p.goto('file://'+__dirname+'/page.html#'+h);await p.waitForTimeout(400);await p.locator(s).screenshot({timeout:5000,path:__dirname+'/'+n+'.png'});}));await b.close();})();
