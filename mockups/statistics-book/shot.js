// node shot.js <out folder> [look|chapter|kind|page ...]: pictures of the mockup, six at a time, and how much of each page is filled.
const {chromium}=require('playwright'),path=require('path'),OUT=process.argv[2]||require('os').tmpdir();
const C=['overview','graphs','skills','combat','monsters','work','items'],J=process.argv.length>3?process.argv.slice(3):[...C.map(c=>`a|${c}|wide`),...C.map(c=>`b|${c}|wide`),...C.flatMap(c=>[0,1].map(p=>`a|${c}|tall|${p}`)),'a|skills|tall|2'];
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']}),one=async j=>{const t=j.includes('tall'),p=await b.newPage({viewport:t?{width:400,height:780}:{width:1440,height:900},deviceScaleFactor:2});
p.on('pageerror',e=>console.log(j,e.message));p.on('console',m=>console.log(j,m.text()));p.on('requestfailed',r=>console.log('missing',r.url()));
await p.goto('file://'+path.join(__dirname,'page.html')+'#'+encodeURIComponent(j));console.log(j,(await p.evaluate(()=>window.ready)).join('; '));await p.waitForTimeout(80);await p.screenshot({path:path.join(OUT,j.replace(/\|/g,'-')+'.png')});await p.close()};
await Promise.all([...Array(6)].map(async()=>{while(J.length)await one(J.shift())}));await b.close()})();
