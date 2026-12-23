// node built-shot.js [out folder]: the tip boxes as built, every tip, wide and upright, and a check that nothing is cut or leaves its paper.
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path'),ROOT=path.join(__dirname,'../..'),OUT=process.argv[2]||require('os').tmpdir();
const OWN='theme_stone+tc-background-h14s12+tc-text-h03s12+tc-accent-h00s00';
const J=[['built-every-tip',600,440,2,'',OWN],['built-phone',480,480,3,'',OWN],['built-gold',600,440,2,'death,quests',''],['built-narrow',360,560,3,'','']];
const T={js:'text/javascript',html:'text/html',png:'image/png'};
(async()=>{const s=http.createServer((q,r)=>{const f=path.join(ROOT,decodeURIComponent(q.url.split('?')[0]));if(!f.startsWith(ROOT)||!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':T[f.split('.').pop()]||'text/plain'});fs.createReadStream(f).pipe(r)}).listen(0,'127.0.0.1');await new Promise(r=>s.on('listening',r));
const b=await chromium.launch();await Promise.all(J.map(async([n,w,h,c,ids,th])=>{const p=await b.newPage({viewport:{width:w*c,height:h*Math.ceil((ids?ids.split(',').length:6)/c)},deviceScaleFactor:2});p.on('pageerror',e=>console.log(n,e.message));p.on('console',m=>console.log(n,m.text()));
await p.goto(`http://127.0.0.1:${s.address().port}/mockups/tip-boxes/built.html#`+[w,h,c,ids,th].join('|'));console.log(n,(await p.evaluate(()=>window.ready)).join('; '));await p.screenshot({path:`${OUT}/${n}.png`});await p.close()}));await b.close();s.close()})();
