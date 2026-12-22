// node shot.js [scale]: the pictures. node shot.js fit: checks every skill in four states for anything cut off.
const {chromium}=require('playwright');
(async()=>{const fit=process.argv[2]=='fit',b=await chromium.launch(),p=await b.newPage({viewport:{width:1600,height:900},deviceScaleFactor:fit?1:+process.argv[2]||2});
p.on('requestfailed',r=>console.log('missing',r.url()));p.on('pageerror',e=>console.log(e.message));
await p.goto('file://'+__dirname+'/index.html'+(fit?'#fit':''));await p.waitForTimeout(500);
if(fit){const bad=await p.evaluate(()=>{const out=[];document.querySelectorAll('.fit').forEach(f=>{
 f.querySelectorAll('.k').forEach(k=>{const n=k.querySelector('.nm3 b'),t1=k.querySelector('.t1').getBoundingClientRect(),t2=k.querySelector('.t2').getBoundingClientRect(),r=k.getBoundingClientRect(),w=k.querySelector('.lf'),over=[];
  if(t1.bottom>t2.top+.5)over.push('text over buttons by '+(t1.bottom-t2.top).toFixed(1));if(t2.bottom>r.bottom-6)over.push('below card by '+(t2.bottom-r.bottom+6).toFixed(1));
  if(n.scrollWidth>n.clientWidth)over.push('name cut');if(w.scrollWidth>w.clientWidth+1)over.push('left part too wide by '+(w.scrollWidth-w.clientWidth));
  if(over.length)out.push(f.dataset.k+': '+n.textContent+': '+over.join(', '))});
 const a=f.querySelector('.area').getBoundingClientRect(),top=f.querySelector('.screen').getBoundingClientRect().top;
 f.querySelectorAll('.k,.buy').forEach(c=>{if(c.getBoundingClientRect().bottom>a.bottom-14)out.push(f.dataset.k+': past the list')});
 if(Math.abs(a.top-top-284)>1)out.push(f.dataset.k+': list starts at '+(a.top-top))});return [document.querySelectorAll('.fit').length+' pages',...out]});console.log(bad.join('\n'))}
else for(const n of['a-1-cooking','a-2-farming','a-3-cartography','a-4-melee','b-cooking'])await p.locator('#'+n).screenshot({path:__dirname+'/'+n+'.png'});
await b.close()})();
