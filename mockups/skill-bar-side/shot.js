// node shot.js [scale]: the pictures. Lists missing art and anything cut off.
const {chromium}=require('playwright');
const P={'1-setting':'',  '2-right':'side=right&page=mining','3-bottom-a':'side=bottom&look=A&page=mining','4-bottom-b':'side=bottom&look=B&page=mining','5-phone-a':'side=bottom&look=A&page=mining&w=1950'};
(async()=>{const b=await chromium.launch();await Promise.all(Object.entries(P).map(async([n,q])=>{const p=await b.newPage({viewport:{width:1950,height:1000},deviceScaleFactor:+process.argv[2]||1});
p.on('pageerror',e=>console.log(n,e.message));p.on('requestfailed',r=>console.log(n,'missing',r.url()));
await p.goto('file://'+__dirname+'/index.html?'+q);await p.waitForTimeout(300);
console.log(n,await p.evaluate(()=>[...document.querySelectorAll('.icons,.cards .n,.stabs button,.nav,.prof,.que,.qa,.gains,.grp h6')].filter(e=>e.scrollWidth>e.clientWidth+1).map(e=>e.className+':'+e.textContent.slice(0,24)+' '+e.scrollWidth+'>'+e.clientWidth)));
await p.locator('#stage').screenshot({path:__dirname+'/'+n+'.png'});}));await b.close()})();
