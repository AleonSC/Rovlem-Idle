// Pictures: node shot.js (Playwright's Chromium), then python3 sheet.py.
const {chromium}=require('playwright');
const J=process.argv[2]?[process.argv[2].split('=')]:[...'abc'].flatMap(l=>[['tmp-'+l+'-ready',l+'|ready|wide'],['tmp-'+l+'-doing',l+'|doing|wide'],['tmp-'+l+'-list',l+'|doing|tall-list'],['tmp-'+l+'-locked',l+'|locked|tall-quest']]);
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});for(const[n,h]of J){const t=h.includes('tall'),p=await b.newPage({viewport:t?{width:400,height:711}:{width:1440,height:810},deviceScaleFactor:2});
p.on('pageerror',e=>console.log(n,e.message));p.on('console',m=>console.log(n,m.text()));p.on('requestfailed',r=>console.log('missing',r.url()));
await p.goto('file://'+__dirname+'/page.html#'+encodeURIComponent(h));await p.evaluate(()=>window.ready);await p.waitForTimeout(150);await p.screenshot({path:__dirname+'/'+n+'.png'});await p.close()}await b.close()})();
