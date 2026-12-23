// node shot.js [scale]: the pictures. Lists missing art and anything cut off. node shot.js fits: how many skills each look holds.
const {chromium}=require('playwright');
const B='side=bottom&page=mining&look=';
const P={'1-setting':'','2-right':'side=right&page=mining','3-bottom-a':B+'A','4-bottom-b':B+'B','5-phone-a':B+'A&w=1950','6-growth':'sheet','7-bottom-a-20-more':B+'A&more=20','8-bottom-b-20-more':B+'B&more=20&sec=4'};
(async()=>{const b=await chromium.launch();
if(process.argv[2]=='fits'){const p=await b.newPage({viewport:{width:1950,height:1000}});await p.goto('file://'+__dirname+'/index.html?'+B+'A');
 console.log(await p.evaluate(()=>{const o={};for(const l of ['A','B'])for(const w of [1600,1950,1440,1200]){const r={};for(let m=0;m<=60;m++){Object.assign(S,{look:l,w,more:m,sec:4});draw();const f=app.querySelector('.foot'),i=f.querySelector('.icons,.cards');
  const cut=i.scrollWidth>i.clientWidth+1||[...f.querySelectorAll('.cards u')].some(u=>u.scrollWidth>u.clientWidth);if(!f.classList.contains('two')&&!cut)r.oneLine=m;if(!cut)r.fits=m;else break}o[l+' '+w]=r}return o}));return b.close()}
await Promise.all(Object.entries(P).map(async([n,q])=>{const p=await b.newPage({viewport:{width:1950,height:1000},deviceScaleFactor:+process.argv[2]||1});
p.on('pageerror',e=>console.log(n,e.message));p.on('requestfailed',r=>console.log(n,'missing',r.url()));
await p.goto('file://'+__dirname+'/index.html?'+q);await p.waitForTimeout(300);
console.log(n,await p.evaluate(()=>[...document.querySelectorAll('.icons,.cards .n,.cards u,.stabs button,.nav,.prof,.que,.qa,.gains,.grp h6')].filter(e=>e.scrollWidth>e.clientWidth+1).map(e=>e.className+':'+e.textContent.slice(0,24)+' '+e.scrollWidth+'>'+e.clientWidth)));
await p.locator('#stage').screenshot({path:__dirname+'/'+n+'.png'});}));await b.close()})();
