// node shot.js <frames folder>: the pictures, and the frames of the walk (gif.py joins them).
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
(async()=>{const root=path.resolve(__dirname,'../..'),out=process.argv[2],T={'.html':'text/html','.js':'text/javascript','.css':'text/css','.png':'image/png'};
const srv=http.createServer((q,r)=>{const f=path.join(root,decodeURIComponent(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{r.writeHead(e?404:200,{'Content-Type':T[path.extname(f)]||'text/plain'});r.end(d)})}).listen(0,'127.0.0.1');await new Promise(r=>srv.on('listening',r));
const b=await chromium.launch(),open=async(w,h,s)=>{const p=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:s});p.on('pageerror',e=>console.log('ERR',e.message));p.on('response',r=>r.status()>399&&console.log(r.status(),r.url()));await p.goto(`http://127.0.0.1:${srv.address().port}/mockups/queue-scene/index.html?film`);await p.addStyleTag({content:'.backs canvas{transition:none!important}.opts{display:none!important}'});await p.waitForFunction(()=>window.film&&film.ready());return p};
const to=(p,mode,id,extra)=>p.evaluate(([m,i,x])=>{let n=0;do{film.step(1/30)}while(n++<9000&&!(film.state.mode==m&&film.state.id==i&&(!x||(x.cam?film.state.cam>=x.cam:x.x?film.state.x>x.x:film.state.hits>=x.hits))));for(const c of document.querySelectorAll('.pop'))c.remove();return film.state},[mode,id,extra]);
let p=await open(1370,836,2);
const snap=async(n,...a)=>{console.log(n,await to(p,...a));await p.evaluate(()=>{for(let i=0;i<6;i++)film.step(1/30)});await p.waitForTimeout(400);await p.screenshot({path:`${__dirname}/${n}.png`})};
await snap('1-woodcutting','work','oak',{hits:2});await snap('2-walking-across','slide','iron',{cam:.35});await snap('3-mining','work','iron',{hits:2});await snap('4-smithing','work','bar',{hits:1});await snap('5-fight','work','bandit',{hits:1});await snap('6-fishing','work','trout',{hits:1});
p=await open(430,900,2);await snap('7-phone','work','iron',{hits:2});
if(out){fs.mkdirSync(out,{recursive:true});p=await open(1000,560,1);await to(p,'work','oak',{hits:3});for(let i=0;i<340;i++){await p.evaluate(()=>{film.step(1/24);film.step(1/24)});await p.screenshot({path:`${out}/${String(i).padStart(3,'0')}.png`})}}
await b.close();srv.close()})();
