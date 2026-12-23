// node shot.js [name]: the pictures, preview.html, and anything cut off at every size of screen; `node shot.js gif`: throws.gif (needs ffmpeg).
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const only=process.argv[2],OUT=process.env.OUT||__dirname,want=n=>!only||n.includes(only),root=path.resolve(__dirname,'../..');
const SIZES={'16:9':[1370,836],'16:10':[1210,836],'4:3':[970,836],'21:9':[1870,836],'large text':[1225,754],phone:[480,860,1],'phone large text':[436,780,1]};
const TYPES={'.html':'text/html','.js':'text/javascript','.css':'text/css','.png':'image/png'};
(async()=>{const b=await chromium.launch(),asked=new Set(),srv=http.createServer((q,r)=>{const u=decodeURIComponent(q.url.split('?')[0]);asked.add(u);fs.readFile(path.join(root,u),(e,d)=>{r.writeHead(e?404:200,{'Content-Type':TYPES[path.extname(u)]||'text/plain'});r.end(d)})}).listen(0,'127.0.0.1');
await new Promise(r=>srv.on('listening',r));
const open=async scale=>{const p=await b.newPage({viewport:{width:1600,height:900},deviceScaleFactor:scale});p.on('response',r=>r.status()>399&&!r.url().includes('favicon')&&console.log(r.status(),r.url()));p.on('pageerror',e=>console.log(e.message));p.on('console',m=>console.log(m.text()));await p.goto(`http://127.0.0.1:${srv.address().port}/mockups/bandolier/index.html`);return p};
// one page: laid out, thrown at (o.toss, then o.wait seconds), painted
const lay=(p,s,o)=>p.evaluate(async([[w,h,up],o])=>{document.getElementById('out').innerHTML='<div id="at"></div>';const host=await mount(document.getElementById('at')),f=window._f=await page(host,w,h,up,o);if(o.play)f.play(o.play);if(o.toss){f.S.throwT=99;f.toss(o.toss)}if(o.wait!=null)f.play(o.wait);await new Promise(r=>requestAnimationFrame(r));await paint(host);f.draw();return misfits(f.a)},[s,o]);
const jobs=[];
for(const[n,s,o]of[['1-bandolier',SIZES['16:9'],{play:1,toss:'acid',wait:2.4}],['2-option-b',SIZES['16:9'],{over:1,play:1,toss:'acid',wait:2.4}],['4-popup',SIZES['16:9'],{popup:1,play:1}],['5-phone',[480,900,1],{play:1,toss:'fire',wait:2.1}]])if(want(n))jobs.push(async()=>{const p=await open(2);console.log(n,await lay(p,s,o));await p.locator('#at').screenshot({path:`${OUT}/${n}.png`})});
await Promise.all(jobs.map(j=>j()));
// (the loadout bar's own titles are shortened with "..." in the game)
// each bomb just after it lands, and throws.gif's frames: the scene and the strap only
const LANDED=[['acid',1],['fire',.95],['flash',.72]];
if(want('3-throws')){const p=await open(2),rows=[];for(const[id,t]of LANDED){await lay(p,SIZES['16:9'],{play:.2,toss:id,wait:t});rows.push('data:image/png;base64,'+(await p.locator('.combat-scene-frame').screenshot()).toString('base64'))}
 await p.setContent(`<body style="margin:0;background:#000"><div id="s" style="width:1322px;display:grid;gap:10px">${rows.map(r=>`<img style="width:100%;display:block" src="${r}">`).join('')}</div>`);await p.locator('#s').screenshot({path:OUT+'/3-throws.png'})}
if(only=='gif'){const p=await open(1),dir=path.join(require('os').tmpdir(),'bandolier-frames');fs.rmSync(dir,{recursive:true,force:true});fs.mkdirSync(dir);await lay(p,SIZES['16:10'],{seed:11});let n=0;
 const roll=async(s,id)=>{if(id)await p.evaluate(id=>{const S=_f.S;Object.assign(S,{cool:0,throwT:99,act:null,daze:false});_f.toss(id)},id);for(let i=0;i<s*15;i++){await p.evaluate(()=>_f.play(1/15));await p.locator('.combat-scene-frame').screenshot({path:`${dir}/${String(n++).padStart(3,'0')}.png`})}};
 await roll(.6);for(const[id]of LANDED)await roll(3.2,id);
 require('child_process').execFileSync('ffmpeg',['-y','-loglevel','error','-framerate','15','-i',dir+'/%03d.png','-vf','split[a][b];[a]palettegen=max_colors=160[p];[b][p]paletteuse=dither=none:diff_mode=rectangle',OUT+'/throws.gif']);console.log('throws.gif',Math.round(fs.statSync(OUT+'/throws.gif').size/1024)+' KB')}
// preview.html: both layouts saved as they stand, with only the styles and pictures they use, and fight.js to play them
if(want('preview')){const p=await open(1),stages=[],css=new Set(),used=new Set();for(const[n,z]of[['wide','16:9'],['tall','phone']]){await lay(p,SIZES[z],{popup:1}); // open while it is painted, saved shut
  const r=await p.evaluate(()=>{const root=document.getElementById('at').shadowRoot,rules=[],live=/band|splat|fight|stun|bar-fill/;for(const s of root.styleSheets)for(const c of s.cssRules)try{if(!c.selectorText||live.test(c.selectorText)||c.selectorText.includes(':host')||root.querySelector(c.selectorText.replace(/:(hover|active|focus|disabled|enabled|checked)/g,'')))rules.push(c.cssText)}catch(e){rules.push(c.cssText)}
   const h=[...root.children].find(e=>e.tagName=="DIV");h.querySelector('.band-popup-dim').style.display='none';h.querySelectorAll('.fight-pop').forEach(e=>e.remove());return{html:h.innerHTML,rules,box:_f.box,attrs:h.getAttribute('style')||''}});
  r.rules.forEach(x=>css.add(x));stages.push({n,w:SIZES[z][0],h:SIZES[z][1],html:r.html,box:r.box})}
 let sheet=[...css].join('\n');const img={},name=u=>{u=u.replace(/^https?:\/\/[^/]+/,'');if(!asked.has(u))return null;img[u]=1;return u};
 const swap=(t,q)=>t.replace(/url\((?:&quot;|"|')?((?:https?:\/\/[^/)]+)?\/[^)"'&]+\.png)(?:&quot;|"|')?\)/g,(m,u)=>{const k=name(u);return k?`var(--i${Object.keys(img).indexOf(k)})`:'none'});
 sheet=swap(sheet);for(const g of stages)g.html=swap(g.html);
 const vars=Object.keys(img);for(const u of asked)if(/BackdropFx|Anim\/.*png|bandolier\/art\/small/.test(u))img[u]=1;for(const u in img)img[u]='data:image/png;base64,'+fs.readFileSync(path.join(root,decodeURIComponent(u))).toString('base64');
 const js=t=>JSON.stringify(t).replace(/</g,'\\u003c'),src=f=>fs.readFileSync(path.join(__dirname,f),'utf8');
 fs.writeFileSync(OUT+'/preview.html',src('preview.tpl.html').replace(/\{\{(\w+)\}\}/g,(m,k)=>({sheet:js(sheet),stages:js(stages),img:js(img),vars:js(vars),fight:src('fight.js'),page:src('page.js')})[k]));console.log('preview.html',Math.round(fs.statSync(OUT+'/preview.html').size/1024)+' KB,',Object.keys(img).length,'pictures')}
if(want('fits')){const p=await open(1),bad=[];for(const z in SIZES)for(const o of[{},{toss:'flash',wait:1},{toss:'acid',wait:1},{popup:1},{over:1}])for(const m of await lay(p,SIZES[z],o))if(!m.includes('Cooked Trout ×')&&!m.includes('Whirlwind +1'))bad.push(z+' '+JSON.stringify(o)+': '+m);console.log([...new Set(bad)].join('\n')||'all fits')}
await b.close();srv.close()})();
