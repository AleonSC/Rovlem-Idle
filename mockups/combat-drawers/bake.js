// node bake.js out.html: the clickable page as one file (styles, art and content inside), to open anywhere. Plays through every area to learn which art it needs.
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
(async()=>{const b=await chromium.launch(),root=path.resolve(__dirname,'../..'),read=f=>fs.readFileSync(path.join(root,f)),used=new Set();
const srv=http.createServer((q,r)=>{const f=decodeURIComponent(q.url.split('?')[0]);if(f.endsWith('.png'))used.add(f);fs.readFile(path.join(root,f),(e,d)=>{r.writeHead(e?404:200,{'Content-Type':{'.html':'text/html','.js':'text/javascript','.png':'image/png'}[path.extname(f)]||'text/plain'});r.end(d)})}).listen(0,'127.0.0.1');
await new Promise(r=>srv.on('listening',r));const p=await b.newPage({viewport:{width:1440,height:900}});await p.goto(`http://127.0.0.1:${srv.address().port}/mockups/combat-drawers/index.html?still`);
const css=await p.evaluate(async()=>{const css=(await uss()).replace(/\s+/g,' ');document.body.innerHTML='<div id="x"></div>';const host=await mount(document.getElementById('x'));
 for(const up of[0,1])for(const area of AREAS.keys()){combat(host,up?480:1370,860,{area,open:1,strip:1,up});await paint(host);await new Promise(r=>setTimeout(r,30))}return css});
await p.waitForLoadState('networkidle');
// A scene's loop is a sheet of frames; the mockup shows the first.
const crop=f=>p.evaluate(async f=>{const i=new Image();i.src=f;await i.decode();const c=document.createElement('canvas');c.width=576;c.height=72;c.getContext('2d').drawImage(i,0,0);return c.toDataURL().split(',')[1]},f);
const files={};for(const f of[...used].sort())files[f]=f.includes('living_combat_bar_')?await crop(f):read(f).toString('base64');
const beasts=read('Assets/Resources/Art/Anim/monsters.txt')+'',cs=(read('Assets/Scripts/Core/Content/ContentDb.Monsters.cs')+'').split('\n').filter(l=>/AddMonster\(new|^\s*Area\(c, "/.test(l)).join('\n');
const js=v=>JSON.stringify(v).replace(/</g,'\\u003c'),data=`window._css0=${js(css)};window._beasts=${js(beasts)};window._cs=${js(cs)};\nwindow._files=Object.fromEntries(Object.entries(${js(files)}).map(([k,v])=>[k,URL.createObjectURL(new Blob([Uint8Array.from(atob(v),c=>c.charCodeAt(0))],{type:'image/png'}))]));`;
let h=read('mockups/combat-drawers/index.html')+'';for(const f of['page.js','play.js'])h=h.replace(`<script src="${f}"></script>`,()=>`<script>${f=='page.js'?data+'\n':''}${read('mockups/combat-drawers/'+f)}</script>`);
fs.writeFileSync(process.argv[2],h);console.log(Object.keys(files).length,'pictures,',(h.length/1e6).toFixed(1)+' MB');await b.close();srv.close()})();
