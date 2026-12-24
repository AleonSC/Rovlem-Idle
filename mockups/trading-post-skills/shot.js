// node shot.js [phone|wide|wide169|wide1370]: the pictures, and anything cut off. OUT=folder puts them there.
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path'),ROOT=path.join(__dirname,'../..'),D=process.env.OUT||__dirname;
const buy={id:'woodcutting',pick:'log_ironwood'},sell={id:'mining',pick:'ore_gold',sell:1};
const V=[['0-today','Today',null,buy],['1-for-sale','1. Opens here: every stall, by name','market',buy],['2-your-items','2. Your items: best price first','yours',sell],['3-one-stall','3. Inside a stall','stall',buy]];
const SETS={phone:{s:[460,834,1],scale:2,cols:4,pre:''},wide:{s:[1612,813],scale:1.5,cols:2,pre:'wide-'},
 // Only to look at, with OUT: a 16:9 screen, and the narrowest that names today's signs.
 wide169:{s:[1322,816],scale:1,cols:2,pre:'w169-'},wide1370:{s:[1370,836],scale:1,cols:2,pre:'w1370-'},slim:{s:[970,836],scale:1,cols:2,pre:'slim-'},small:{s:[436,780,1],scale:1,cols:4,pre:'small-'}};
const T={js:'text/javascript',html:'text/html',png:'image/png'};
const one=async(name,b,port)=>{const c=SETS[name],p=await b.newPage({viewport:{width:3400,height:1900},deviceScaleFactor:c.scale});p.on('pageerror',e=>console.log(name,e.stack));p.on('console',m=>console.log(name,m.text()));
 await p.goto(`http://127.0.0.1:${port}/mockups/trading-post-rework/built.html`);await p.evaluate(()=>window.ready);await p.addScriptTag({path:path.join(__dirname,'page.js')});
 const out=await p.evaluate(async([V,c])=>{const[w,h,up]=c.s,o=[],g=document.createElement('div');g.id='shot';g.style.cssText=`display:grid;grid-template-columns:repeat(${c.cols},${w}px);gap:${up?26:50}px;width:max-content;padding:16px;background:#0b0a0d`;document.body.append(g);
  for(const[n,t,view,s]of V){const cell=document.createElement('div'),cap=document.createElement('div'),at=document.createElement('div');cap.textContent=t;cap.style.cssText=`display:block;font:700 ${up?19:30}px Inter,sans-serif;color:#f0cf7a;text-align:center;margin:2px 0 ${up?14:22}px`;at.id='p'+n;at.style.cssText=`width:${w}px;height:${h}px;overflow:hidden`;cell.append(cap,at);g.append(cell);
   o.push(n+': '+(view?await market(at,view,s,w,h,up):await page(at,s,w,h,up)).join('; '))}return o},[V,c]);
 console.log(name+'\n  '+out.join('\n  '));for(const[n]of V)await p.locator('[id="p'+n+'"]').screenshot({path:`${D}/${c.pre}${n}.png`});await p.locator('#shot').screenshot({path:`${D}/${c.pre}sheet.png`});await p.close()};
(async()=>{const s=http.createServer((q,r)=>{const f=path.join(ROOT,decodeURIComponent(q.url.split('?')[0]));if(!f.startsWith(ROOT)||!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':T[f.split('.').pop()]||'text/plain'});fs.createReadStream(f).pipe(r)}).listen(0,'127.0.0.1');await new Promise(r=>s.on('listening',r));
 const b=await chromium.launch();await Promise.all((process.argv[2]?process.argv[2].split(','):['phone','wide']).map(n=>one(n,b,s.address().port)));await b.close();s.close()})();
