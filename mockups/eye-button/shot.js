// node shot.js: where the eye could go, on the Hunter mockup's page (mockups/hunter), PC and phone.
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const T={'.html':'text/html','.js':'text/javascript','.css':'text/css','.png':'image/png'};
(async()=>{const b=await chromium.launch(),root=path.resolve(__dirname,'../..'),srv=http.createServer((q,r)=>{fs.readFile(path.join(root,decodeURIComponent(q.url.split('?')[0])),(e,d)=>{r.writeHead(e?404:200,{'Content-Type':T[path.extname(q.url)]||'text/plain'});r.end(d)})}).listen(0,'127.0.0.1');
await new Promise(r=>srv.on('listening',r));
const p=await b.newPage({viewport:{width:1600,height:900},deviceScaleFactor:2});
p.on('response',r=>r.status()>399&&console.log(r.status(),r.url()));p.on('pageerror',e=>console.log(e.message));
await p.goto(`http://127.0.0.1:${srv.address().port}/mockups/hunter/index.html`);
await p.evaluate(()=>{const pic=(q,c)=>{const e=el('sprite '+c);e.style.backgroundImage=`url("/Assets/Resources/Art/${q}.png")`;return e},btn=(k,c)=>el('btn '+c,k);
window.make=async(where,up,hidden)=>{
 const out=document.getElementById('out');out.innerHTML='<div id="shot" style="width:max-content;background:#12100e"><div id="at"></div></div>';
 const host=await mount(document.getElementById('at')),a=hunter(host,up?480:1370,up?760:760,up,{on:'bear',order:[1,0,2,3,4],open:1,crew:up?0:1});
 a.querySelector('.fold-all-strip')?.remove(); // grouped skills have none in the game
 const eye=c=>btn([pic('Ui/'+(hidden?'icon_eye_closed':'icon_eye'),'eye-pic')],'btn-ghost square-fold-btn '+c);
 const css=(e,s)=>{for(const k in s)e.style.setProperty(k,s[k],'important');return e};
 const img=(e,w,h)=>{css(e.querySelector('.eye-pic'),{width:w+'px',height:h+'px'});return e};
 const lit=e=>hidden?css(e,{'border-color':'#d9a441','background-color':'#3a2c14'}):e;
 const area=a.querySelector('.node-area'),head=a.querySelector('.skill-header');
 if(where==='now')area.append(img(css(eye('at'),{position:'absolute',right:'6px',bottom:'20px',width:'30px',height:'24px'}),13,7));
 if(where==='A')head.append(lit(img(css(eye('at'),{position:'absolute',top:0,right:up?'42px':'36px',width:up?'36px':'30px',height:up?'28px':'22px',margin:0}),13,7)));
 if(where==='B'){const e=btn([pic('Ui/'+(hidden?'icon_eye_closed':'icon_eye'),'eye-pic')],'btn-ghost header-icon-btn at');a.querySelector('.skill-header-icons').append(lit(img(e,26,14)))}
 if(where==='C'){const s=a.querySelector('.scene-card');s.append(lit(img(css(eye('at'),{position:'absolute',right:'8px',bottom:'8px',width:up?'36px':'30px',height:up?'28px':'24px'}),13,7)))}
 if(hidden)area.querySelector('.panel-scroll').style.visibility='hidden';
 await new Promise(r=>requestAnimationFrame(r));await paint(host);
 const q=a.querySelector('.at'),r=q.getBoundingClientRect(),o=a.getBoundingClientRect();
 const m=document.createElement('div');m.style.cssText=`position:absolute;z-index:99;left:${r.left-o.left-7}px;top:${r.top-o.top-7}px;width:${r.width+14}px;height:${r.height+14}px;border:2px solid #ff4fd8;border-radius:4px;box-sizing:border-box`;a.append(m);
 return misfits(a)}});
for(const [n,...o] of [['now','now',false,false],['a','A',false,false],['b','B',false,false],['c','C',false,false],['a-on','A',false,true],['a-phone','A',true,false],['b-phone','B',true,false],['c-phone','C',true,false]]){
 const bad=await p.evaluate(o=>make(...o),o);await p.waitForTimeout(250);await p.locator('#shot').screenshot({path:`${process.argv[2]||__dirname}/${n}.png`});console.log(n,bad.length?bad:'fits')}
await b.close();srv.close()})();
